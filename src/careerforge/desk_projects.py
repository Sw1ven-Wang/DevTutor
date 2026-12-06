"""Bind explicit project learning requests before attempting source-grounded teaching."""

import re

from .contracts import KnowledgeBuildInput, TurnInput
from .errors import DomainError
from .models import AgentRun, RunEvent
from .services.dialogue_routing import project_learning_request

REPOSITORY = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)(?![\w/-])", re.I)
LEARN = re.compile(
    r"学|讲解|讲一下|讲讲|讲这个|讲该项目|解释|分析|架构|源码|实现|architecture", re.I
)

# A subjectless structural question can inherit a saved project. Anchor both
# ends so a named framework, comparison, or unrelated lesson cannot inherit it.
_PROJECT_ASPECT = r"(?:整体|总体|核心|主要)?(?:架构|目录结构|模块职责|调用流程|工作流程|执行流程)"
_EXPLAIN = r"(?:讲(?:解|讲|一下)?|介绍|分析|解释|梳理|说明)(?:一下)?"
_PROJECT_OVERVIEW = re.compile(
    rf"(?:请|帮我|先)?(?:从{_PROJECT_ASPECT}(?:上|方面|角度)?{_EXPLAIN}|"
    rf"{_EXPLAIN}(?:其|它的|项目的)?{_PROJECT_ASPECT}|{_PROJECT_ASPECT}(?:是怎样的|是什么|怎么设计的))"
    r"(?:吧|呢)?[。？?！!]*"
)


def project_research_scope(question):
    request = REPOSITORY.sub("", question).strip(" /，,。:：；;\t\n")
    if project_learning_request(request):
        return (
            "为初学者选择固定源码中的一个入门例子。指出应先打开的文件，"
            "用具体行号说明其中一处可以观察到的行为，作为第一课。"
            "本次只需核验这一个例子。",
            [],
        )
    return question, ["project_structure", "module_responsibilities", "call_flow"]


def repository_question(text, context):
    # Never interpret quoted examples, negations or unrelated executable actions.
    if re.search(r"不要|不想|别|字符串|引用示例|举例|例如|部署|修改|删除|执行命令", text):
        return None
    urls = REPOSITORY.findall(text)
    if urls:
        if len(set(urls)) != 1 or not LEARN.search(REPOSITORY.sub("", text)):
            return None
        return "https://github.com/" + urls[0].removesuffix(".git")
    status = context.get("status_snapshot", {})
    active = (status.get("project_context") or {}).get("repository_url") or status.get("target")
    if active and REPOSITORY.fullmatch(active) and _PROJECT_OVERVIEW.fullmatch(text.strip()):
        return active
    if not LEARN.search(text):
        return None
    target = active or ""
    candidates = [target] if REPOSITORY.fullmatch(target) else []
    if not candidates:
        # Recover previously unbound URLs only from caller messages, never agent replies.
        for item in reversed(context.get("history", [])):
            previous = item.get("question", "")
            if REPOSITORY.search(previous):
                selected = repository_question(previous, {})
                candidates = [selected] if selected else []
                break
    if len(candidates) != 1:
        return None
    repo = candidates[0]
    name = repo.rsplit("/", 1)[-1]
    if re.search(r"这个|该项目|它|^agent\s*架构(?:能力)?$", text, re.I) or re.search(
        rf"(?<![\w]){re.escape(name)}(?![\w])", text, re.I
    ):
        return repo
    return None


def project_recovery_reply(info):
    codes = set(info.get("failure_codes", []))
    if codes & {"GITHUB_UNAVAILABLE", "SOURCE_POLICY", "GITHUB_RATE_LIMIT"}:
        return "请确认仓库地址可以访问。你也可以直接贴一段想读的代码，我们从这段开始。"
    if info.get("repeated_question"):
        return "这个问题再试一次仍没能讲清楚。请先贴出你想读的一小段代码，或指出一个文件和函数，我们从这一处开始。仓库地址已保存。"
    if codes & {"MODEL_RESULT_UNCERTAIN", "MODEL_HTTP_ERROR"}:
        return "本次讲解没能准备好。请在当前会话重新发送刚才的问题；不用再发仓库地址。重试会使用模型额度。"
    return "目前的材料还不足以回答这个问题。请告诉我你最想弄懂的模块，或贴一段相关代码；不用重新发送仓库地址。"


def prepare_project_question(app, job, context, repository):
    """Native owner/revision/budget admission. Returns False for an already bound source."""
    actor, cid = job["actor"], job["conversation_id"]
    with app.db.transaction() as db:
        conv = app.workflows.conversation(db, actor, cid, lock=True)
        expected = context["status_snapshot"].get("focus_revision")
        if conv.revision != expected:
            raise DomainError("REVISION_CONFLICT", "学习目标已变化，请重新提出项目问题。", 409)
        previous = app.workflows.owned_in(db, conv)
        if previous and previous.control_state != "active":
            raise DomainError("WORKFLOW_NOT_ACTIVE", "请先恢复当前工作流，再开始项目学习。", 409)
        if (
            previous
            and previous.target.get("target") == repository
            and (previous.target.get("source_ids") or previous.goal_version_id)
        ):
            return False
        from sqlalchemy import select

        from .desk_continuation import learning_history_ids
        from .models_dialogue import WorkflowRunLink, WorkflowSession
        from .services.gap_scheduling import question_key

        attempts = db.execute(
            select(AgentRun.input_manifest["question"].as_string(), AgentRun.status)
            .join(WorkflowRunLink, WorkflowRunLink.run_id == AgentRun.id)
            .join(WorkflowSession, WorkflowSession.id == WorkflowRunLink.workflow_id)
            .where(
                WorkflowSession.conversation_id.in_(learning_history_ids(db, actor, conv)),
                AgentRun.principal_id == actor,
                AgentRun.workflow == "knowledge_build",
                WorkflowSession.target["target"].as_string() == repository,
                WorkflowSession.target["desk_project_question"].as_string().is_not(None),
            )
        ).all()
        key = question_key(job["question"])
        if sum(question_key(original or "") == key for original, _ in attempts) >= 3:
            raise DomainError(
                "DESK_PROJECT_LIMIT",
                "这个项目问题已尝试三次。请回顾已有内容，或指出要学习的具体文件和函数。",
                409,
            )
        if (
            sum(
                status in {"failed", "partially_succeeded", "budget_stopped"}
                for _, status in attempts
            )
            >= 3
        ):
            project = context["status_snapshot"].get("project_context") or {}
            if project.get("repository_url") == repository and project.get("source_id"):
                return False
            raise DomainError(
                "DESK_PROJECT_LIMIT",
                "这个仓库的自动构建已尝试三次。请先确认仓库可访问，或贴出想学习的代码。",
                409,
            )
        fixed_source = None
        repeated_question = False
        if previous and previous.target.get("target") == repository:
            prior_builds = db.scalars(
                select(AgentRun)
                .join(WorkflowRunLink, WorkflowRunLink.run_id == AgentRun.id)
                .where(
                    WorkflowRunLink.workflow_id == previous.id,
                    AgentRun.workflow == "knowledge_build",
                )
            )
            for prior in prior_builds:
                if prior.status not in {"failed", "partially_succeeded", "budget_stopped"}:
                    continue
                saved = app.runtime.stage(prior.id, "sources") or {}
                if previous.target.get("desk_project_question") == job["question"]:
                    repeated_question = True
                ids = saved.get("source_ids") or (
                    [prior.input_manifest["source_id"]]
                    if prior.input_manifest.get("source_id")
                    else []
                )
                if len(ids) == 1:
                    candidate = app.sources.get(db, actor, ids[0])
                    if "https://github.com/" + candidate.repository_key == repository:
                        fixed_source = candidate.id
        target = {
            "entry": "set_repository",
            "target": repository,
            "desk_project_question": job["question"],
            "funding_ref": job["funding_id"],
        }
        if (
            previous
            and previous.target.get("entry") == "set_repository"
            and previous.target.get("target") == repository
            and previous.milestone == "awaiting_goal_confirmation"
            and not previous.source_jd_revision_id
        ):
            workflow = previous
            workflow.target = {**workflow.target, **target}
            workflow.target.pop("waiting_user_action", None)
            workflow.revision += 1
            app.workflows.focus_in(db, conv, workflow)
        else:
            workflow = app.workflows.create_in(db, conv, parent=previous, target=target)
        # This question requests explanation, not a new plan or external project search.
        research_question, dimensions = project_research_scope(job["question"])
        run_id = app.build.start(
            actor,
            KnowledgeBuildInput(
                namespace_id=conv.namespace_id,
                funding_id=job["funding_id"],
                repository_url=None if fixed_source else repository,
                source_id=fixed_source,
                question=research_question,
                research_scope="focused",
                call_cap=34,
                # The starter can publish its first approved example without a second build.
                auto_evidence_retry=bool(dimensions),
                max_projects=1,
                max_units_per_project=1,
                required_dimensions=dimensions,
                duration_minutes=90,
                planning_call_seconds=120,
                idempotency_key="desk-project:" + job["run_id"],
            ),
            db=db,
        )
        app.workflows.link_in(db, workflow, db.get(AgentRun, run_id), "build")
        workflow.milestone = "building"
        job.update(
            agent="workflow",
            workflow_id=workflow.id,
            status="running",
            project_question={
                "repository": repository,
                "question": job["question"],
                "build_run_id": run_id,
                "status": "building",
                "starter_lesson": not dimensions,
                "repeated_question": repeated_question,
            },
            reply="已绑定指定项目，正在固定源码版本、提取并独立审核；完成后回答你的原问题。",
        )
        job["run_refs"] = [*job.get("run_refs", []), run_id]
        job["project_question"]["focus_revision"] = conv.revision
    return True


async def complete_project_question(app, job, persist):
    from .desk_workflow import desk_run_status, execute_desk_job

    persist()
    await execute_desk_job(app, job, status_key="project_execution_status")
    info = job["project_question"]
    if job["project_execution_status"] in {"cancelled", "interrupted"}:
        info["status"] = job["project_execution_status"]
        job.update(
            status=job["project_execution_status"], reply="项目构建已取消或中断，未启动后续讲解。"
        )
        return
    with app.db.transaction() as db:
        conv = app.workflows.conversation(db, job["actor"], job["conversation_id"], lock=True)
        workflow = app.workflows.owned_in(db, conv, job["workflow_id"])
        if (
            conv.focus.get("active_workflow_id") != workflow.id
            or conv.revision != info["focus_revision"]
            or workflow.control_state != "active"
        ):
            job.update(
                status="completed",
                reply="项目知识任务已结束，但会话目标或状态已改变，未向新目标自动追加回答。",
            )
            info["status"] = "focus_changed"
            return
        publications = app.continuation.publications(
            db, job["actor"], workflow.target.get("publication_ids", [])
        )
        if not publications:
            info["status"] = "needs_evidence"
            from sqlalchemy import select

            failures = db.scalars(
                select(RunEvent)
                .join(AgentRun, RunEvent.run_id == AgentRun.id)
                .where(
                    AgentRun.funding_id == job["funding_id"], RunEvent.event_type == "run.finished"
                )
            )
            codes = list(
                dict.fromkeys(e.payload["code"] for e in failures if e.payload.get("code"))
            )
            info["failure_codes"] = codes
            job.update(
                status=job.get("project_execution_status", "failed"),
                reply=project_recovery_reply(info),
            )
            return
        sources = list(
            dict.fromkeys(
                app.knowledge.publication_pack(db, job["actor"], p)["source_id"]
                for p in publications
            )
        )
        workflow.target = {**workflow.target, "source_ids": sources}
        app.workflows.focus_in(db, conv, workflow)
        revision = conv.revision
    outcome = app.conversations.submit(
        job["actor"],
        job["conversation_id"],
        TurnInput(
            question=info["question"],
            expected_revision=revision,
            funding_id=job["funding_id"],
            idempotency_key="desk-project-answer:" + info["build_run_id"],
        ),
    )
    info.update(
        status="answering",
        source_ids=sources,
        publication_ids=publications,
        answer_turn_id=outcome["turn_id"],
    )
    job.update(status="running", reply="指定项目的知识已通过审核发布，正在依据源码回答原问题。")
    persist()
    answer_phase = {**job, "prior_step_runs": list(job["run_refs"])}
    await execute_desk_job(app, answer_phase, status_key="project_answer_status")
    job.update(
        run_refs=answer_phase["run_refs"],
        project_answer_status=answer_phase["project_answer_status"],
    )
    events = app.answers.events(job["actor"], outcome["turn_id"])
    answered = any(
        e.get("type") == "answer.completed"
        and e.get("payload", {}).get("task_satisfied") is True
        and e.get("payload", {}).get("answer_coverage_status") == "complete"
        for e in events["events"]
    )
    info["status"] = "answered" if answered else "needs_evidence"
    job["status"] = desk_run_status([job["project_execution_status"], job["project_answer_status"]])
    job["reply"] = (
        "已完成指定项目的知识提取、独立审核和原问题讲解，请查看回答及源码引用。"
        if answered
        else "项目已有审核材料，但本次回答尚未完整覆盖原问题，尚不能视为讲解完成；无需重复提供项目地址。"
    )
    if info.get("starter_lesson") and not answered:
        job["reply"] = (
            "第一课的源码材料已审核入库。打开「项目知识库」即可查看固定版本与行号，"
            "也可以勾选这份材料生成学习计划。本轮讲解仍有未覆盖的内容。"
        )
