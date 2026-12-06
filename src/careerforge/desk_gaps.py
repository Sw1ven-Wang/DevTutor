"""One bounded, source-pinned supplement per desk question, using native gates."""

from sqlalchemy import select

from .errors import DomainError
from .models import AgentRun, Conversation, FundingAgreement, KnowledgeGap, SourceRead, Turn
from .services.gap_scheduling import process_auto_gap


def gap_recovery_reply(supplement):
    if supplement.get("publication_ids"):
        return "请先阅读本轮已审核的材料，再指出想继续追踪的文件或函数。"
    return "请指出想继续追踪的文件或函数，或贴出相关代码。现有材料不足以回答原问题，不代表整个项目没有该实现。"


async def supplement_desk_question(service, job, persist=lambda: None):
    if not job.get("funding_id") or not job.get("conversation_id"):
        return
    project = job.get("project_question") or {}
    if project.get("starter_lesson") and project.get("publication_ids"):
        # A reviewed first lesson satisfies acquisition. Further research needs a learner question.
        return
    # Confirming a curriculum starts a lesson from its reviewed material. Once
    # delivered, leave the remaining gap visible for a learner-directed follow-up.
    if any(
        item.get("action_type") == "accept_plan"
        and item.get("status") in {"applied", "already_applied"}
        for item in job.get("action_receipts", [])
    ):
        from .desk_workflow import lesson_delivered

        view = service.workflows.status(job["actor"], job["conversation_id"])
        if lesson_delivered(service, job, job, view):
            return
    with service.db.read() as db:
        candidates = list(
            db.execute(
                select(KnowledgeGap, Turn)
                .join(Turn, KnowledgeGap.turn_id == Turn.id)
                .join(AgentRun, Turn.run_id == AgentRun.id)
                .where(
                    AgentRun.funding_id == job["funding_id"],
                    AgentRun.principal_id == job["actor"],
                    Turn.conversation_id == job["conversation_id"],
                    Turn.status == "completed",
                )
                .order_by(Turn.created_at.desc())
            )
        )
        candidates = [(g, t) for g, t in candidates if not t.focus.get("gap_reanswer")]
        if not candidates:
            return
        gap, turn = candidates[0]
        conv = db.get(Conversation, turn.conversation_id)
        if conv.revision != turn.focus_revision + 1:
            job["gap_supplement"] = {"status": "blocked", "reason": "focus_changed"}
            job["reply"] = (
                "本轮回答已结束，仍有证据缺口。会话焦点随后已变化，请查看原轮次正文及引用，再确认要补充的范围。"
            )
            return
        if len(gap.source_ids) != 1:
            job["gap_supplement"] = {"status": "needs_source", "gap_id": gap.id}
            job["reply"] = (
                "暂无法确定本次补充的项目范围。请明确一个固定版本的项目来源，我会帮你按原问题补充提取和审核；目前不能据此判断项目没有该实现。"
            )
            return
        source = service.sources.get(db, job["actor"], gap.source_ids[0])
        scope = {
            "source_id": source.id,
            "repository": source.repository_key,
            "commit": source.commit_sha,
            "available_files": sorted(source.files),
        }
        gap_id = gap.id
        funding = db.get(FundingAgreement, job["funding_id"])
        available = funding.call_cap - funding.calls_consumed - funding.calls_held if funding else 0
        existing_build = db.get(AgentRun, gap.build_run_id) if gap.build_run_id else None
        # Build reservations are released at settlement. A small build may spend
        # less than its 15-call reservation; reanswer admission checks the actual
        # balance again, against its unchanged 24-call contract.
        supplement_cap = (
            existing_build.call_cap if existing_build else max(15, min(18, available - 24))
        )
        # Even the shortest successful build needs analysis and independent review.
        if not existing_build and available < 24 + 2:
            job["gap_supplement"] = {
                "status": "blocked",
                "reason": "insufficient_retry_budget",
                "gap_id": gap_id,
            }
            job["reply"] = (
                "当前模型额度不足以完成独立补证和复答；已保留已审核内容及缺口，尚未启动新的补证。"
            )
            return
    job["status"] = "running"
    job["gap_supplement"] = {"gap_id": gap_id, "status": "extracting", **scope}
    job["reply"] = (
        "现有已审核知识未覆盖你的问题，正在固定源码版本中定向提取并独立审核，随后自动回答原问题。"
    )
    persist()
    try:
        result = service.lifecycle.schedule_gap(
            job["actor"],
            gap_id,
            job["funding_id"],
            supplement_cap,
            "desk-gap:" + gap_id,
            source_id=scope["source_id"],
            max_units_per_project=1,
            duration_minutes=90,
            planning_call_seconds=120,
            desk_supplement=True,
            auto_evidence_retry=bool(
                existing_build and existing_build.input_manifest.get("auto_evidence_retry")
            ),
            auto_reanswer=True,
        )
        from .desk_workflow import execute_desk_job

        await execute_desk_job(service, job, status_key="gap_execution_status")
        if job.get("gap_execution_status") == "cancelled":
            job["gap_supplement"]["status"] = "cancelled"
            job.update(status="cancelled", reply="源码补充已取消，未启动后续复答。")
            persist()
            return
        if job.get("gap_execution_status") == "interrupted":
            job["status"] = "interrupted"
            job["reply"] = "源码补充任务尚未结束，请查看后台状态；当前不能判断该实现不存在。"
            persist()
            return
        process_auto_gap(service.lifecycle, result["run_id"])
        job["status"] = "running"
        job["gap_supplement"]["status"] = "reanswering"
        job["reply"] = "定向补充任务已结束，正在核验审核结果并尝试复答原问题。"
        persist()
        await execute_desk_job(service, job, status_key="gap_execution_status")
        job["status"] = job.get("gap_execution_status", "completed")
        reconciled = service.lifecycle.reconcile_gap(job["actor"], gap_id)
        job["gap_supplement"].update(reconciled)
        with service.db.read() as db:
            reads = list(
                db.scalars(
                    select(SourceRead)
                    .join(AgentRun, SourceRead.run_id == AgentRun.id)
                    .where(
                        AgentRun.funding_id == job["funding_id"],
                        AgentRun.principal_id == job["actor"],
                        AgentRun.workflow.in_(["analysis", "review"]),
                        SourceRead.source_id == scope["source_id"],
                    )
                )
            )
        job["gap_supplement"]["source_reads"] = [
            {"path": r.path, "first_line": r.first_line, "last_line": r.last_line, "role": r.role}
            for r in reads
        ]
        reanswer = reconciled.get("auto_reanswer") or {}
        if (
            reanswer.get("status") == "blocked"
            and reanswer.get("reason_code") == "BUDGET_EXHAUSTED"
        ):
            job["gap_supplement"].update(status="blocked", reason="insufficient_reanswer_budget")
            job["reply"] = (
                "补证已结束，本次调用额度不足以复答。请在本会话重新提出原问题，以新一轮授权使用已审核材料。"
            )
        elif reconciled.get("resolved"):
            job["reply"] = (
                "已完成定向提取、独立审核和原问题复答。请查看新增回答及可点击的源码引用。"
            )
        else:
            job["reply"] = gap_recovery_reply(reconciled)
    except DomainError as exc:
        job["gap_supplement"].update(status="blocked", reason=exc.code)
        job["reply"] = (
            exc.message
            if exc.code == "DESK_SUPPLEMENT_LIMIT"
            else (
                "这次没能补齐讲解材料。请回到当前学习项目，选择可访问的源码，再指出想了解的文件或函数。"
            )
        )
        job["status"] = "completed"
    persist()
