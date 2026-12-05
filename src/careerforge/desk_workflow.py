"""Read-only desk projections and explicitly bounded workflow execution."""

from sqlalchemy import select

from .models import AgentRun, Outbox, Turn
from .models_dialogue import WorkflowRunLink
from .services.runtime import TERMINAL


def desk_run_status(statuses):
    states = set(statuses)
    if states & {"failed", "budget_stopped"}:
        return "failed"
    if "cancelled" in states:
        return "cancelled"
    if states - TERMINAL - {"completed"}:
        return "interrupted"
    if "partially_succeeded" in states:
        return "partially_succeeded"
    return "completed"


async def execute_desk_job(service, job, *, status_key="status"):
    # Only this newly granted request and descendants may execute, never drain old jobs.
    seeds = set(job.get("run_refs", [])) | ({job["run_id"]} if job.get("run_id") else set())
    for _ in range(250):
        with service.db.read() as db:
            ids = (
                set(
                    db.scalars(
                        select(AgentRun.id).where(
                            AgentRun.principal_id == job["actor"],
                            AgentRun.funding_id == job["funding_id"],
                        )
                    )
                )
                if job.get("funding_id")
                else seeds
            )
            messages = list(
                db.scalars(
                    select(Outbox).where(
                        Outbox.kind == "workflow.milestone",
                        Outbox.aggregate_id.in_(ids),
                        Outbox.delivered.is_(False),
                    )
                )
            )
            linked = set(
                db.scalars(select(WorkflowRunLink.run_id).where(WorkflowRunLink.run_id.in_(ids)))
            )
        for m in messages:
            if m.aggregate_id in linked:
                service.continuation.consume(m.id, m.aggregate_id)
        with service.db.read() as db:
            # Continuation can enqueue a plan under the SAME bounded grant.
            rows = list(
                db.scalars(
                    select(AgentRun).where(
                        AgentRun.principal_id == job["actor"],
                        (AgentRun.funding_id == job["funding_id"])
                        if job.get("funding_id")
                        else AgentRun.id.in_(seeds),
                    )
                )
            )
            pending = next((r for r in rows if r.status == "queued"), None)
        job["run_refs"] = [r.id for r in rows]
        if pending:
            await service.execute(pending.id)
            continue
        previous = set(job.get("prior_step_runs", []))
        job[status_key] = desk_run_status(r.status for r in rows if r.id not in previous)
        if job[status_key] == "interrupted":
            job["error"] = "WAITING_FOR_EXTERNAL_WORKER"
        return
    job[status_key] = "interrupted"
    job["error"] = "DESK_EXECUTION_LIMIT"


def lesson_delivered(service, job, outcome, view):
    from .desk_dialogue import reviewed_blocks

    turn_id = outcome.get("turn_id")
    if not turn_id:
        return False
    with service.db.read() as db:
        turn = db.get(Turn, turn_id)
        if (
            not turn
            or turn.conversation_id != job["conversation_id"]
            or turn.run_id not in outcome.get("run_refs", [])
            or turn.run_id not in job["run_refs"]
        ):
            return False
    events = service.answers.events(job["actor"], turn_id)
    return events["status"] == "completed" and any(
        block.get("publication_ids") and block.get("fact_atom_ids")
        for block in reviewed_blocks(events, view)
    )


def recover_desk_job(service, job):
    """Reconcile an unfinished desk receipt without repeating any paid or learning action."""
    refs = set(job.get("run_refs", []))
    refs.update(rid for rid in (job.get("run_id"), job.get("dialogue_run_id")) if rid)
    funding = job.get("funding_id")
    with service.db.read() as db:
        runs = db.scalars(
            select(AgentRun)
            .where(
                AgentRun.principal_id == job["actor"],
                AgentRun.funding_id == funding if funding else AgentRun.id.in_(refs),
            )
            .order_by(AgentRun.created_at, AgentRun.id)
        ).all()
        job["run_refs"] = [run.id for run in runs]
        outcome = desk_run_status(run.status for run in runs)
        if outcome in {"failed", "cancelled", "partially_succeeded"}:
            labels = {
                "failed": "有失败的步骤",
                "cancelled": "有已取消的步骤",
                "partially_succeeded": "仅部分完成",
            }
            states = {"failed", "budget_stopped"} if outcome == "failed" else {outcome}
            names = "、".join(sorted({run.workflow for run in runs if run.status in states}))
            job.update(
                status=outcome,
                reply=f"本轮{labels[outcome]}（{names}）。可在会话中查看已保存的记录。",
            )
            return
        all_succeeded = bool(runs) and outcome == "completed"
        steps = job.get("steps") or []
        single_reread = (job.get("routing") or {}).get("intents", ["reexplain"]) == ["reexplain"]
        if (
            all_succeeded
            and job.get("reviewed_only")
            and single_reread
            and not (job.get("routing") or {}).get("application_guidance")
        ):
            turn_id = job.get("turn_id") or (
                steps[-1]["result"].get("turn_id") if steps and steps[-1].get("result") else None
            )
            turn = db.get(Turn, turn_id) if turn_id else None
            if (
                turn
                and turn.conversation_id == job.get("conversation_id")
                and turn.run_id in job["run_refs"]
                and turn.status == "completed"
            ):
                if steps:
                    steps[-1]["status"] = "completed"
                job.update(status="completed", turn_id=turn.id, reply="")
                return
        # A saved coordination result is a final deliverable. A classifier result,
        # including a successful one, is only a handoff to another stage.
        reply_id = job.get("dialogue_run_id") or job.get("run_id")
        complete_reply = (
            any(run.id == reply_id and run.workflow == "desk_dialogue" for run in runs)
            and all_succeeded
        )
    if complete_reply:
        result = service.runtime.stage(reply_id, "result")
        if result and result.get("reply"):
            job.update(status="completed", reply=result["reply"])
            return
    job.update(
        status="interrupted", reply="工作台重启前未保存本轮最终回执。可查看已交付的内容和运行记录。"
    )
