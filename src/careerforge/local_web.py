"""Loopback-only learning desk. Credentials stay in the local private store.

The desk uses existing domain services and authenticated API contracts. Only runs
created here are executed; historical pending jobs are never drained implicitly.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import tempfile
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .api import create_app
from .application import Application
from .config import Settings
from .errors import DomainError
from .models import (
    AgentRun,
    CareerGoal,
    Conversation,
    GoalVersion,
    LearningPlan,
    ModelReceipt,
    ObjectRow,
    Publication,
    TeachingObservation,
    Turn,
)
from .services.privacy import assert_personal_access
from .services.security import accessible_namespaces, authenticate, private_namespace
from .util import fingerprint

log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "web"
TERMINAL = {"succeeded", "failed", "partially_succeeded", "budget_stopped", "cancelled"}


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = None
    request_id: str = Field(min_length=1, max_length=100)
    use_model: bool = False
    agent: Literal["auto", "dialogue", "tutor"] = "auto"
    publication_ids: list[str] = Field(default_factory=list, max_length=20)
    study_publication_id: str | None = Field(default=None, min_length=1, max_length=100)
    confirm_version: str | None = None
    source_ids: list[str] = Field(default_factory=list, max_length=2)


class ExtractionRequest(BaseModel):
    request_id: str = Field(min_length=1, max_length=100)
    confirm: Literal["AUTHORIZE"]


def create_local_web(service: Application | None = None) -> FastAPI:
    injected = service is not None
    service = service or Application(Settings.from_env())
    if service.settings.mode != "development" and not (
        injected and service.settings.mode == "test"
    ):
        raise RuntimeError("The local learning desk requires development mode.")
    missing_model_settings = [
        name
        for name, value in (
            ("MODEL_NAME", service.settings.model_name),
            ("OPENAI_BASE_URL", service.settings.model_base_url),
            ("OPENAI_API_KEY", service.settings.model_api_key),
        )
        if not (value or "").strip()
    ]
    model_setup_hint = (
        "请在启动工作台的终端设置 " + "、".join(missing_model_settings) + "，然后重启工作台。"
        if missing_model_settings
        else ""
    )
    native = create_app(service)
    state_dir = service.settings.state_dir
    journal_path = state_dir / "web-jobs.json"
    jobs = json.loads(journal_path.read_text(encoding="utf-8")) if journal_path.exists() else {}
    tasks: set[asyncio.Task] = set()
    admission = asyncio.Lock()
    instance_id = str(uuid4())
    # A request that entered admission but left no journal entry may have committed native work.
    unacknowledged: set[tuple[str, str]] = set()

    journal_lock = Lock()

    def persist():
        state_dir.mkdir(parents=True, exist_ok=True)
        with journal_lock:
            descriptor, name = tempfile.mkstemp(prefix=".web-jobs-", dir=state_dir)
            tmp = Path(name)
            try:
                with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                    handle.write(json.dumps(jobs, ensure_ascii=False))
                    handle.flush()
                    os.fsync(handle.fileno())
                tmp.replace(journal_path)
            finally:
                tmp.unlink(missing_ok=True)

    def identity():
        config = json.loads((state_dir / "client.json").read_text(encoding="utf-8"))
        with service.db.read() as db:
            user = authenticate(db, config["token"])
            assert_personal_access(db, user.id)
            namespace = private_namespace(db, user.id)
            return {
                "id": user.id,
                "namespace_id": namespace.id,
                "token": config["token"],
                "name": user.name,
            }

    async def call(user, method, path, body=None):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=native), base_url="http://local"
        ) as client:
            response = await client.request(
                method, path, json=body, headers={"Authorization": "Bearer " + user["token"]}
            )
        if not response.is_success:
            value = response.json()
            raise HTTPException(
                response.status_code, detail=value.get("error", value.get("detail", "请求未完成"))
            )
        return response.json()

    async def execute(key):
        # The public journal keeps a coherent snapshot while the worker assembles its reply.
        job = deepcopy(jobs[key])

        def publish_progress():
            jobs[key] = {**deepcopy(job), "status": "running"}
            persist()

        try:
            # Run the existing worker on its own event loop/thread so its SQLite
            # operations cannot block browser polling or UI requests.
            from .desk_workflow import execute_desk_job

            if job.get("agent") == "intent":
                phase = dict(job)
                await asyncio.to_thread(
                    lambda phase=phase: asyncio.run(execute_desk_job(service, phase))
                )
                job["run_refs"] = phase.get("run_refs", [])
                await execute_intent(key, job, phase["status"], publish_progress)
                if job["status"] == "running":
                    job["status"] = "completed"
            else:
                await asyncio.to_thread(
                    lambda: asyncio.run(
                        execute_desk_job(service, job, status_key="execution_status")
                    )
                )
                job["status"] = job.pop("execution_status")
            if (
                job["status"] in {"completed", "partially_succeeded"}
                and not any(step["status"] == "blocked" for step in job.get("steps", []))
                and job.get("agent") != "dialogue"
                and not job.get("reviewed_only")
            ):
                from .desk_gaps import supplement_desk_question

                initial_status = job["status"]
                job["status"] = "running"
                await asyncio.to_thread(
                    lambda: asyncio.run(supplement_desk_question(service, job, publish_progress))
                )
                if job["status"] in {"running", "completed"}:
                    job["status"] = initial_status
            if job.get("agent") == "workflow":
                receipts = list(job.get("action_receipts", []))
                for step in job.get("steps", []):
                    receipts.extend(step.get("result", {}).get("action_receipts", []))
                if job["status"] in {"failed", "interrupted"}:
                    with service.db.read() as db:
                        errors = db.execute(
                            select(AgentRun.workflow, AgentRun.status).where(
                                AgentRun.id.in_(job["run_refs"]),
                                AgentRun.principal_id == job["actor"],
                                AgentRun.status.in_(["failed", "budget_stopped"]),
                            )
                        ).all()
                    if any(
                        r["action_type"] == "accept_plan"
                        and r["status"] in {"applied", "already_applied"}
                        for r in receipts
                    ):
                        job["reply"] = (
                            "计划版本已激活，本次讲解尚未完成。请点击「开始当前模块讲解」重试。"
                        )
                    elif (
                        any(r["action_type"] == "start_tutor" for r in receipts)
                        and any(name == "chat" for name, _ in errors)
                        and not job.get("gap_supplement")
                    ):
                        job["reply"] = "本轮讲解未完成。可查看已有讲解，或重试当前问题。"
                    elif not (
                        job.get("reply")
                        and (
                            job.get("gap_supplement")
                            or (job.get("project_question") or {}).get("status") == "needs_evidence"
                        )
                    ):
                        job["reply"] = "这一步未完成。请查询学习进度，按当前阶段继续。"
                        if receipts and receipts[-1].get("workflow_id"):
                            from .desk_dialogue import workflow_result_reply

                            flow = await asyncio.to_thread(
                                flow_detail, {"id": job["actor"]}, job["conversation_id"]
                            )
                            if receipts[-1]["workflow_id"] == flow["status"].get("workflow_id"):
                                summary = workflow_result_reply(
                                    {r["action_type"] for r in receipts},
                                    flow,
                                    failed_workflows={name for name, _ in errors},
                                )
                                if summary:
                                    job["reply"] = summary
                elif job["status"] == "cancelled":
                    job["reply"] = "本轮已取消。可在会话中查看取消前已保存的内容。"
                elif (
                    job["status"] in {"completed", "partially_succeeded"}
                    and receipts
                    and all(r["status"] in {"applied", "already_applied"} for r in receipts)
                    and not job.get("gap_supplement")
                    and all(
                        step["status"] in {"completed", "partially_succeeded"}
                        for step in job.get("steps", [])
                    )
                ):
                    from .desk_dialogue import workflow_result_reply

                    user = {"id": job["actor"]}
                    flow = await asyncio.to_thread(flow_detail, user, job["conversation_id"])
                    if receipts[-1].get("workflow_id") == flow["status"].get("workflow_id"):
                        summary = workflow_result_reply({r["action_type"] for r in receipts}, flow)
                        if summary:
                            job["reply"] = summary
                            if job["status"] == "partially_succeeded":
                                job["reply"] += "\n本轮有步骤仅部分完成，详情可在运行记录中查看。"
            if (
                job["status"] in {"completed", "partially_succeeded"}
                and (job.get("routing") or {}).get("application_guidance")
                and (
                    any(step["status"] == "completed" for step in job.get("steps", []))
                    or (job.get("project_question") or {}).get("answer_turn_id")
                )
            ):
                from .desk_dialogue import application_advice

                advice = await asyncio.to_thread(
                    lambda: asyncio.run(application_advice(service, job))
                )
                job["reply"] += "\n" + advice
            if job.get("agent") == "dialogue" and job.get("run_id") and not job.get("routing"):
                result = service.runtime.stage(job["run_id"], "result")
                job["reply"] = (
                    result["reply"]
                    if result
                    else "对话协调 agent 本次回复未完成，请查看任务状态后重试；不会重复启动教学任务。"
                )
        except Exception as exc:
            job["status"] = "interrupted"
            job["error"] = getattr(exc, "code", type(exc).__name__)
            log.error("Desk job %s stopped: %s", key, job["error"])
        finally:
            if job.get("funding_id"):
                service.runtime.revoke_funding(job["actor"], job["funding_id"])
                job["funding_revoked"] = True
            jobs[key] = job
            persist()

    def delivered_turn_id(job):
        for step in reversed(job.get("steps", [])):
            if turn_id := step.get("result", {}).get("turn_id"):
                return turn_id
        return (job.get("project_question") or {}).get("answer_turn_id") or job.get("turn_id")

    def reference_context(user, cid, kind):
        view = dialogue_status(user, cid)
        history = [
            {
                "question": j["question"],
                "turn_id": delivered_turn_id(j),
                "has_reply": bool(j.get("reply")),
            }
            for j in jobs.values()
            if j["actor"] == user["id"] and j.get("conversation_id") == cid
        ]
        turns = []
        if kind == "code" or (
            kind == "clarify"
            and history
            and history[-1]["turn_id"]
            and not history[-1]["has_reply"]
        ):
            with service.db.read() as db:
                latest = db.scalar(
                    select(Turn.id)
                    .where(Turn.conversation_id == cid)
                    .order_by(Turn.created_at.desc(), Turn.id.desc())
                    .limit(1)
                )
            if latest and (kind == "code" or latest == history[-1]["turn_id"]):
                try:
                    turns.append(service.answers.events(user["id"], latest))
                except DomainError:
                    turns.append({"status": "blocked", "events": []})
        return {"flow": {"status": view}, "actions": history, "turns": turns}

    def repeated_course_lesson(user, cid, text):
        from .desk_dialogue import recent_lessons
        from .models_learning_ext import LearningProfile

        actor = user["id"]
        with service.db.read() as db:
            conv = service.conversations._owned(db, actor, cid)
            turn = db.scalar(
                select(Turn)
                .where(
                    Turn.conversation_id == cid, Turn.question == text, Turn.status == "completed"
                )
                .order_by(Turn.created_at.desc(), Turn.id.desc())
                .limit(1)
            )
            if (
                not turn
                or turn.status != "completed"
                or turn.question.strip() != text
                or not turn.focus.get("session_tutor_binding")
                or turn.focus.get("active_workflow_id") != conv.focus.get("active_workflow_id")
            ):
                return None
            tid = turn.id
        try:
            module = service.conversations.session_binding(actor, tid)["module"]
            with service.db.read() as db:
                profile = db.scalar(
                    select(LearningProfile).where(LearningProfile.principal_id == actor)
                )
                plan = db.get(LearningPlan, module["plan_id"])
                if (
                    not profile
                    or profile.active_plan_id != module["plan_id"]
                    or profile.active_module_id != module["module_id"]
                    or not plan
                    or plan.principal_id != actor
                    or plan.active_version_id != module["version_id"]
                    or plan.revision != module["plan_revision"]
                ):
                    return None
            events = service.answers.events(actor, tid)
        except DomainError:
            return None
        lessons = recent_lessons(
            [{"id": tid, "question": text, **events}], {"source_ids": [module["source_id"]]}
        )
        return lessons[0] if lessons else None

    def supplemented_lesson(user, cid, text):
        prior = next(
            (
                j
                for j in reversed(jobs.values())
                if j.get("actor") == user["id"]
                and j.get("conversation_id") == cid
                and j.get("status") in {"completed", "partially_succeeded"}
                and (j.get("gap_supplement") or {}).get("status") in {"resolved", "unresolved"}
                and j["question"].strip() == text
            ),
            None,
        )
        if not prior:
            return None
        detail = conversation(cid, user, compact=True)
        flow = detail["flow"]
        source = (flow.get("status", {}).get("project_context") or {}).get("source_id")
        if flow.get("plan") or not source or prior["gap_supplement"].get("source_id") != source:
            return None
        from .desk_dialogue import recent_lessons

        matches = [turn for turn in detail["turns"] if turn["question"].strip() == text]
        lessons = recent_lessons(matches, flow["status"])
        return lessons[0] if lessons else None

    def intent_context(user, cid, text):
        detail = conversation(cid, user)
        history = [
            {"question": a["question"], "answer": (a.get("reply") or "")[:1500]}
            for a in detail["actions"]
        ][-6:]
        # Include actual teaching turns, not only the coordination journal.
        questions = {
            delivered_turn_id(j): j["question"] for j in detail["actions"] if delivered_turn_id(j)
        }
        teaching = []
        for turn in detail["turns"][-3:]:
            if turn.get("status") == "blocked":
                continue
            teaching.append(
                {
                    "turn_id": turn["id"],
                    "question": questions.get(turn["id"], turn["question"])[:2000],
                    "status": turn["status"],
                }
            )
        flow = detail.get("flow", {})
        plan = flow.get("plan") or {}
        return {
            "question": text,
            "history": history,
            "teaching_history": teaching,
            "status_snapshot": flow.get("status", {}),
            "plan": {
                "plan_id": plan.get("plan_id"),
                "active_version_id": plan.get("active_version_id"),
            },
            "snapshot_at": datetime.now(UTC).isoformat(),
        }

    async def execute_intent(key, job, classification_status, publish_progress):
        from .contracts_conversation_actions_v1 import DialogueMessage
        from .desk_workflow import execute_desk_job

        decision = service.runtime.stage(job["run_id"], "result")
        job["routing"] = decision or {"intents": ["unknown"], "reasoning": "意图识别未完成"}
        if not decision or classification_status != "completed":
            job["status"] = (
                "failed" if classification_status == "completed" else classification_status
            )
            if not decision and classification_status == "completed":
                job["error"] = "INTENT_RESULT_MISSING"
            job["reply"] = "意图识别未完成，尚未启动学习动作。请重试或选择对话对象。"
            return
        user = {"id": job["actor"], "namespace_id": job["namespace_id"]}
        cid = job["conversation_id"]
        with service.db.read() as db:
            route_run = db.get(AgentRun, job["run_id"])
            context = route_run.input_manifest["context"]
        intents = decision["intents"]
        job["agent"] = "dialogue"
        from .desk_projects import (
            complete_project_question,
            prepare_project_question,
            repository_question,
        )

        repository = repository_question(job["question"], context)
        view = context["status_snapshot"]
        if (
            intents == ["start"]
            and repository == (view.get("project_context") or {}).get("repository_url")
            and repository
        ):
            from .desk_dialogue import start_reply

            guidance = start_reply(flow_detail(user, cid), False)
            if guidance and (view.get("project_context") or {}).get("last_build"):
                job["reply"] = guidance
                return
        if (
            repository
            and repository in job["question"]
            and intents in (["explain"], ["discover"], ["start"], ["plan"])
            and view.get("goal_version_id")
            and view["milestone"] in {"awaiting_language_choice", "awaiting_goal_confirmation"}
            and view.get("target") in {None, repository}
            and not view.get("source_ids")
        ):
            intents = ["set_repository"]
        elif repository and intents in (
            ["explain"],
            ["unknown"],
            ["start"],
            ["discover"],
        ):
            try:
                async with admission:
                    if any(
                        job_key != key
                        and j["actor"] == user["id"]
                        and j["status"] == "running"
                        and j.get("agent") not in {"dialogue", "intent"}
                        for job_key, j in jobs.items()
                    ):
                        job["reply"] = "项目学习任务仍在运行，未重复启动。你可以查询进度。"
                        return
                    prepared = prepare_project_question(service, job, context, repository)
                    if prepared:
                        publish_progress()
                if prepared:
                    await asyncio.to_thread(
                        lambda: asyncio.run(
                            complete_project_question(service, job, publish_progress)
                        )
                    )
                    return
                if intents in (["unknown"], ["start"], ["discover"]):
                    intents = ["explain"]
                    job["routing"] = {
                        **decision,
                        "intents": intents,
                        "context_resolution": "bound_project_question",
                    }
            except DomainError as exc:
                job.update(status="completed", reply=exc.message, error=exc.code)
                return
        if intents == ["progress"]:
            job["reply"], job["lesson_ids"], job["assessment_ref"] = learning_progress(
                user, cid, False
            )
            return
        advisory = (
            intents == ["change_goal"]
            or intents == ["unknown"]
            and not decision.get("error")
            and re.search(r"[？?]|怎么|如何|能否|是否", job["question"])
            or not view.get("workflow_id")
            and intents in (["plan"], ["assessment"])
            or intents in (["explain"], ["reexplain"])
            and not repository
            and not context["plan"].get("active_version_id")
            and not view.get("publication_count")
            and not context["teaching_history"]
            and not view.get("target")
        )
        if intents == ["chat"] or advisory:
            job["status"] = "running"
            job["reply"] = "已识别为一般交流，交给对话协调 Agent。"
            manifest = {
                "conversation_id": cid,
                "model_profile": service.provider.profile_version,
                "data_classes": ["learning_state", "private_jd"],
                "access_dependencies": [],
                "context": context,
            }
            rid = service.runtime.create(
                user["id"],
                user["namespace_id"],
                job["funding_id"],
                "desk_dialogue",
                manifest,
                1,
                "intent-chat:" + job["run_id"],
            )
            job["dialogue_run_id"] = rid
            job["run_refs"] = list(dict.fromkeys([*job["run_refs"], rid]))
            publish_progress()
            phase = dict(job)
            await asyncio.to_thread(
                lambda phase=phase: asyncio.run(execute_desk_job(service, phase))
            )
            job["run_refs"] = phase.get("run_refs", [])
            job["status"] = phase["status"]
            result = service.runtime.stage(rid, "result")
            job["reply"] = result["reply"] if result else "对话回复未完成，请查看任务状态。"
            return
        instructions = {
            "confirm_plan": "请查看当前计划，并点击「确认此版本并开始学习」。",
            "submit_answer": "请用「提交答案：你的完整答案」明确提交。",
            "advance": "请点击当前模块的阅读完成确认按钮。",
            "discover": "请发送「搜项目并入库」，以明确授权项目调研。",
            "change_goal": "请发送新的「JD：岗位要求」或「我想学习 具体主题」。",
            "pause": "请发送「暂停当前任务」。",
            "resume": "请发送「/resume」。",
            "cancel": "请发送「取消当前任务」。",
            "unknown": "暂无法确定你希望执行的操作。请说明想学习的项目或模块，以及希望讲解、练习还是查询进度，我会帮你匹配下一步；尚未启动新的学习动作。",
        }
        if any(i in instructions for i in intents):
            job["reply"] = "\n".join(instructions[i] for i in intents if i in instructions)
            return
        expected = context["status_snapshot"].get("focus_revision")
        frozen_workflow = context["status_snapshot"].get("workflow_id")
        replies = []
        job["steps"] = []
        for index, intent in enumerate(intents):
            async with admission:
                view = service.workflows.status(user["id"], cid)
                if view["focus_revision"] != expected or view.get("workflow_id") != frozen_workflow:
                    replies.append("识别期间会话焦点已改变，未继续操作；请重新提出请求。")
                    break
                if any(
                    job_key != key
                    and j["actor"] == user["id"]
                    and j["status"] == "running"
                    and j.get("agent") not in {"dialogue", "intent"}
                    for job_key, j in jobs.items()
                ):
                    replies.append(
                        "教学任务仍在执行，未重复启动。你可以继续询问进度或与协调 Agent 交谈。"
                    )
                    break
                previous_runs = list(job["run_refs"])
                if (
                    index
                    and intent == "practice"
                    and intents[index - 1] in {"explain", "reexplain"}
                ):
                    from .desk_workflow import lesson_delivered

                    if not lesson_delivered(service, job, job["steps"][-1]["result"], view):
                        job["steps"].append(
                            {
                                "intent": intent,
                                "status": "blocked",
                                "code": "LESSON_DELIVERY_REQUIRED",
                            }
                        )
                        job["status"] = "partially_succeeded"
                        replies.append(
                            "本轮讲解尚无可用的已审核内容，未自动出题。请先补充讲解依据。"
                        )
                        break
                flow = flow_detail(user, cid)
                from .desk_dialogue import last_code_location, reexplain_question, start_reply

                topic = None
                if intent == "start" and not view.get("workflow_id") and not repository:
                    from .services.dialogue_routing import _TOPIC

                    match = _TOPIC.fullmatch(job["question"].strip().rstrip("。！!"))
                    if match and job["question"].lstrip().startswith("我想学"):
                        topic = match.group(1).strip()
                        intent = "set_learning_topic"
                if intent == "start":
                    guidance = start_reply(flow, False)
                    if guidance:
                        replies.append(guidance)
                        break
                    intent = "reexplain"
                text = job["question"]
                actions = {
                    "practice": "start_practice",
                    "assessment": "assess_practice",
                    "plan": "propose_plan",
                }
                forced = [(actions[intent], {})] if intent in actions else None
                if intent == "set_learning_topic" and topic:
                    forced = [("set_learning_topic", {"target": topic})]
                elif intent == "set_repository":
                    forced = [("set_repository", {"target": repository})]
                elif intent == "import_jd":
                    quote = decision["sources"]["llm"].get("requirement_quote", "").strip()
                    if view["milestone"] != "awaiting_jd" or not quote or quote not in text:
                        replies.append("请用「JD：岗位原文」明确要导入的目标和具体职责。")
                        break
                    forced = [("import_jd", {"text": text})]
                elif intent in {"explain", "reexplain"}:
                    if (flow.get("plan") or {}).get("active_version_id") and intents[
                        index + 1 :
                    ] == ["practice"]:
                        # Split the current user request before adding prior teaching context.
                        topic = re.split(
                            r"[，,。；;]?\s*(?:然后|接着|随后|再给我|并给我)", text, maxsplit=1
                        )[0]
                        text = "请依据当前模块的已审核源码回答：" + topic
                    if intent == "reexplain":
                        job["reviewed_only"] = "reexplain" in intents
                        history = context.get("teaching_history") or []
                        if history:
                            prior = history[-1]
                            location = None
                            if prior.get("turn_id"):
                                events = service.answers.events(user["id"], prior["turn_id"])
                                if events["status"] == "blocked":
                                    replies.append("上一轮教学记录当前不可用，请指出要讲解的内容。")
                                    break
                                location = last_code_location({"turns": [events], "flow": flow})
                            text = reexplain_question(text, location, prior["question"])
                    if (flow.get("plan") or {}).get("active_version_id"):
                        text = "开始讲解，" + text
                        forced = [("start_tutor", {})]
                elif intent not in actions:
                    replies.append("此意图尚未支持自动执行，请使用页面操作。")
                    break
                try:
                    outcome = service.dialogue.dispatch(
                        user["id"],
                        cid,
                        DialogueMessage(
                            text=text,
                            expected_focus_revision=expected,
                            authorization_ref=job["funding_id"],
                            idempotency_key=f"intent:{route_run.id}:{index}",
                        ),
                        forced_actions=forced,
                        workflow_id=frozen_workflow,
                        expected_workflow_revision=(
                            context["status_snapshot"].get("workflow_revision")
                            if index == 0
                            else view.get("workflow_revision")
                        ),
                    )
                except DomainError as exc:
                    from .desk_capabilities import blocked_reply

                    replies.append(blocked_reply(exc.code, exc.message))
                    job["steps"].append({"intent": intent, "status": "blocked", "code": exc.code})
                    break
                replies.append(outcome.get("reply", "已交给教学工作流。"))
                job["steps"].append({"intent": intent, "status": "running", "result": outcome})
                job["run_refs"] = list(
                    dict.fromkeys([*job.get("run_refs", []), *outcome.get("run_refs", [])])
                )
                if outcome.get("status") in {"waiting_confirmation", "failed"} or any(
                    r.get("status") in {"failed", "rejected", "waiting_confirmation"}
                    for r in outcome.get("action_receipts", [])
                ):
                    job["steps"][-1]["status"] = "blocked"
                    break
                job["agent"] = "workflow"
                job["status"] = "running"
                job["reply"] = "\n".join(replies)
                publish_progress()
            phase = {**job, "prior_step_runs": previous_runs}
            await asyncio.to_thread(
                lambda phase=phase: asyncio.run(execute_desk_job(service, phase))
            )
            job["run_refs"] = phase.get("run_refs", [])
            job["steps"][-1]["status"] = phase["status"]
            if phase["status"] not in {"completed", "partially_succeeded"}:
                job["status"] = phase["status"]
                replies.append(
                    "前一步未完成，后续动作未执行。"
                    if index + 1 < len(intents)
                    else "本步骤未完成。"
                )
                break
            if phase["status"] == "partially_succeeded":
                replies.append("本步骤仅部分完成。")
            expected = service.workflows.status(user["id"], cid)["focus_revision"]
        finished = [
            step["status"]
            for step in job["steps"]
            if step["status"] in {"completed", "partially_succeeded"}
        ]
        if (
            job["status"] == "running"
            and finished
            and ("partially_succeeded" in finished or len(finished) < len(intents))
        ):
            job["status"] = "partially_succeeded"
        job["reply"] = "\n".join(replies)

    @asynccontextmanager
    async def lifespan(_):
        # Do not silently repeat an uncertain paid attempt after restart.
        for job in jobs.values():
            if job.get("status") == "running":
                from .desk_workflow import recover_desk_job

                recover_desk_job(service, job)
            if job.get("funding_id") and not job.get("funding_revoked"):
                service.runtime.revoke_funding(job["actor"], job["funding_id"])
                job["funding_revoked"] = True
        if jobs:
            persist()
        yield
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.service = service
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )

    @app.middleware("http")
    async def local_boundary(request: Request, call_next):
        if request.url.path.startswith("/desk/"):
            origin = request.headers.get("origin")
            expected = f"{request.url.scheme}://{request.headers.get('host')}"
            if (origin and origin != expected) or request.headers.get("x-careerforge-desk") != "1":
                return JSONResponse({"detail": "仅接受本机工作台请求。"}, status_code=403)
            media_type = request.headers.get("content-type", "").partition(";")[0].strip().lower()
            if request.method not in {"GET", "HEAD"} and media_type != "application/json":
                return JSONResponse({"detail": "需要 JSON 请求。"}, status_code=415)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        )
        return response

    @app.exception_handler(DomainError)
    async def domain_error(request, exc):
        return JSONResponse(
            {"detail": {"code": exc.code, "message": exc.message}}, status_code=exc.status
        )

    def public_job(job, compact=False):
        project = job.get("project_question") or {}
        if (
            project.get("status") == "needs_evidence"
            and not project.get("publication_ids")
            and not job.get("gap_supplement")
        ):
            from .desk_projects import project_recovery_reply

            job = {**job, "reply": project_recovery_reply(project)}
        elif job.get("gap_supplement") and (job.get("reply") or "").startswith(
            "已尝试按原问题补充，但证据仍未充分覆盖问题。"
        ):
            from .desk_gaps import gap_recovery_reply

            job = {**job, "reply": gap_recovery_reply(job["gap_supplement"])}
        if compact:
            # Browser cards and receipt polling do not need historical evidence bundles.
            fields = {
                "conversation_id",
                "request_id",
                "status",
                "agent",
                "question",
                "reply",
                "created_at",
                "turn_id",
                "run_id",
                "renewal_notice",
                "lesson_ids",
                "reused_turn_id",
                "assessment_ref",
            }
            view = {k: v for k, v in job.items() if k in fields}
            if project.get("status") == "needs_evidence":
                view["workflow_id"] = job.get("workflow_id")
                view["project_question"] = {
                    "status": project["status"],
                    "repeated_question": bool(project.get("repeated_question")),
                }
            supplement = job.get("gap_supplement") or {}
            if supplement.get("publication_ids") and not supplement.get("resolved"):
                view["gap_supplement"] = {
                    k: supplement.get(k)
                    for k in ("source_id", "commit", "publication_ids", "resolved")
                }
            if job.get("routing"):
                view["routing"] = {"intents": job["routing"].get("intents", [])}
            view["action_receipts"] = [
                {"status": r["status"], "failure_code": r.get("failure_code")}
                for r in job.get("action_receipts", [])
            ]
            return view
        return {k: v for k, v in job.items() if k not in {"actor", "funding_id"}}

    @app.get("/desk/overview")
    def overview(user=Depends(identity), compact: bool = False):
        with service.db.read() as db:
            namespaces = [n.id for n in accessible_namespaces(db, user["id"])]
            ids = list(
                db.scalars(select(Publication.id).where(Publication.namespace_id.in_(namespaces)))
            )
            plans = list(
                db.scalars(
                    select(LearningPlan.id)
                    .where(
                        LearningPlan.principal_id == user["id"],
                        LearningPlan.namespace_id == user["namespace_id"],
                    )
                    .order_by(LearningPlan.created_at.desc())
                )
            )
            from .models_dialogue import WorkflowSession

            titles: dict[str, str] = {}
            for job in jobs.values():
                if job["actor"] == user["id"] and job.get("conversation_id"):
                    titles.setdefault(job["conversation_id"], job.get("question") or "学习流程")
            first_question = (
                select(Turn.question)
                .where(Turn.conversation_id == Conversation.id)
                .order_by(Turn.created_at, Turn.id)
                .limit(1)
                .scalar_subquery()
            )
            history = db.execute(
                select(
                    Conversation.id,
                    Conversation.created_at,
                    first_question,
                    WorkflowSession.target["desk_goal_title"].as_string(),
                )
                .outerjoin(
                    WorkflowSession,
                    (WorkflowSession.id == Conversation.focus["active_workflow_id"].as_string())
                    & (WorkflowSession.conversation_id == Conversation.id)
                    & (WorkflowSession.principal_id == Conversation.principal_id)
                    & (WorkflowSession.namespace_id == Conversation.namespace_id),
                )
                .where(
                    Conversation.principal_id == user["id"],
                    Conversation.namespace_id == user["namespace_id"],
                )
                .order_by(Conversation.created_at.desc(), Conversation.id.desc())
            )
            conversations = [
                {"id": identifier, "title": title[:70], "created_at": created.isoformat()}
                for identifier, created, question, goal in history.tuples()
                if (title := titles.get(identifier) or question or goal)
            ]
            observations = db.scalars(
                select(TeachingObservation).where(TeachingObservation.principal_id == user["id"])
            ).all()
        publications, unavailable = [], 0
        for identifier in ids:
            try:
                with service.db.read() as db:
                    pack = service.knowledge.publication_pack(db, user["id"], identifier)
                publications.append(pack)
            except DomainError:
                unavailable += 1
        return {
            "instance_id": instance_id,
            "name": user["name"],
            "model": service.settings.model_name,
            "model_configured": not missing_model_settings,
            "model_setup_hint": model_setup_hint,
            "publications": publications,
            "unavailable_publications": unavailable,
            "plans": [service.learning.detail(user["id"], p) for p in plans],
            "conversations": conversations,
            "observations": [
                {
                    "module_id": o.module_id,
                    "response": o.response,
                    "created_at": o.created_at.isoformat(),
                    "competence_verified": o.competence_verified,
                }
                for o in observations
            ],
            "jobs": [public_job(j, compact) for j in jobs.values() if j["actor"] == user["id"]],
        }

    def dialogue_status(user, cid):
        view = service.workflows.status(user["id"], cid)
        stages = list(view.get("active_stages", []))
        linked = set(view.get("run_refs", []))
        labels = {
            "chat": "教学 Agent：检索、讲解与证据核验",
            "desk_dialogue": "对话协调 Agent：组织回复",
            "desk_intent": "识别学习意图与上下文",
            "learning_plan": "生成学习计划",
        }
        labels.update(
            knowledge_build="按知识缺口补充固定源码",
            analysis="定向提取源码知识",
            review="独立审核新增知识",
        )
        with service.db.read() as db:
            for job in jobs.values():
                if (
                    job["actor"] != user["id"]
                    or job.get("conversation_id") != cid
                    or job["status"] != "running"
                ):
                    continue
                for rid in job.get("run_refs", []) or [job.get("run_id")]:
                    if not rid or rid in linked:
                        continue
                    run = db.get(AgentRun, rid)
                    if run and run.principal_id == user["id"] and run.status not in TERMINAL:
                        stages.append(
                            {
                                "run_id": rid,
                                "label": labels.get(run.workflow, run.workflow),
                                "status": run.status,
                            }
                        )
                        linked.add(rid)
        return {**view, "active_stages": stages}

    def learning_progress(user, cid, running):
        from .desk_dialogue import progress_reply

        detail = conversation(cid, user, compact=True)
        flow = detail["flow"]
        view = flow["status"]

        if view["milestone"] == "awaiting_jd" and detail["recent_lessons"]:
            view = {**view, "milestone": "self_directed_learning"}
        reply = progress_reply(view, running or bool(view["active_stages"]))
        for lesson in detail["recent_lessons"]:
            reply += f"\n已讲过「{lesson['question']}」。具体讲解和源码位置可在学习流程的「最近讲过」查看。"
            if lesson["partial"]:
                reply += " 这一题仍有证据缺口。"
        result = (flow.get("assessment") or {}).get("result")
        if result:
            decisions = result["rubric_item_decisions"]
            reply += f"\n已完成练习评估，共 {len(decisions)} 项反馈，可在评估区逐项查看。"
            pending = [
                item["explanation"] for item in decisions if item["outcome"] != "demonstrated"
            ]
            if pending:
                reply += (
                    "\n建议先复习："
                    + pending[0]
                    + " 请打开对应源码，重新解释条件和结果，再开始一次练习。"
                )
        if view["milestone"] == "learning_completed" and flow.get("plan"):
            plan = flow["plan"]
            version = next(
                (v for v in plan["versions"] if v["version_id"] == plan.get("active_version_id")),
                None,
            )
            gaps = (version or {}).get("uncovered_goal_requirements") or []
            remaining = next(
                (
                    g["requirement"]["quote"]
                    for g in gaps
                    if (g.get("requirement") or {}).get("quote")
                ),
                None,
            )
            if remaining:
                reply += f"\n尚未完整覆盖「{remaining}」。下一步请在知识库选择能说明这一目标的材料，生成下一份计划；练习时用一个新案例解释代码的行为和依据。"
            else:
                reply += "\n下一步可打开本次材料，自选一个与练习不同的输入，先写下预期结果，再用源码核对。"
        if (
            (flow.get("plan") or {}).get("active_version_id")
            and not (flow.get("teaching") or {}).get("delivery")
            and view["milestone"] != "learning_completed"
            and not view["active_stages"]
            and not running
        ):
            reply += (
                "\n当前模块尚无可确认的教学交付。请点击「开始当前模块讲解」，完成后再确认阅读。"
            )
        return (
            reply,
            [lesson["turn_id"] for lesson in detail["recent_lessons"]],
            (flow["assessment"]["run_id"] if result else None),
        )

    def flow_detail(user, cid):
        from .models_dialogue import WorkflowRunLink, WorkflowSession

        view = dialogue_status(user, cid)
        with service.db.read() as db:
            w = (
                db.get(WorkflowSession, view.get("workflow_id"))
                if view.get("workflow_id")
                else None
            )
            target = dict(w.target) if w else {}
        data = {"status": view}
        if view.get("goal_version_id"):
            with service.db.read() as db:
                from .services.research_coverage import read_goal_version

                data["goal"] = read_goal_version(db, user["id"], view["goal_version_id"])
                if w and target.get("user_topics") and target.get("goal_addendum_id"):
                    from .models_dialogue import GoalAddendum

                    amendment = db.get(GoalAddendum, target["goal_addendum_id"])
                    if (
                        amendment
                        and amendment.workflow_id == w.id
                        and amendment.author_id == user["id"]
                        and amendment.source_goal_version_id == view["goal_version_id"]
                    ):
                        data["goal_addendum"] = {
                            "topics": target["user_topics"],
                            "latest_topic": amendment.manifest["topic"],
                            "depth": amendment.manifest.get("required_depth"),
                        }
        if view.get("goal_version_id"):
            from .services.project_pool import ProjectPoolService

            with service.db.read() as db:
                data["projects"] = ProjectPoolService(service).list_in(
                    db, user["id"], view["goal_version_id"], include_pending=False
                )
        proposal = target.get("proposal")
        if proposal:
            data["plan"] = service.learning.detail(user["id"], proposal["plan_id"])
        if target.get("activity_id"):
            data["activity"] = service.learning.activity_detail(user["id"], target["activity_id"])
        if target.get("attempt_id"):
            data["attempt"] = service.learning.attempt_detail(user["id"], target["attempt_id"])
        if target.get("last_tutor_turn_id"):
            try:
                binding = service.conversations.session_binding(
                    user["id"], target["last_tutor_turn_id"]
                )
                data["teaching"] = service.conversations.teaching_session(
                    user["id"], binding["learning_session_id"]
                )
            except DomainError as exc:
                data["teaching_error"] = {"code": exc.code, "message": exc.message}
        assessment_run_id = target.get("assessment_run_id")
        if not assessment_run_id and w:
            with service.db.read() as db:
                assessment_run_id = db.scalar(
                    select(WorkflowRunLink.run_id)
                    .where(
                        WorkflowRunLink.workflow_id == w.id,
                        WorkflowRunLink.milestone == "assessment",
                    )
                    .order_by(WorkflowRunLink.ordinal.desc())
                    .limit(1)
                )
        if assessment_run_id:
            with service.db.read() as db:
                run = db.get(AgentRun, assessment_run_id)
                result = service.runtime.stage(run.id, "result")
                data["assessment"] = {
                    "status": run.status,
                    "run_id": run.id,
                    "historical": not bool(target.get("assessment_run_id")),
                }
                if result:
                    data["assessment"]["result"] = service.assessments.validate_result(
                        db, user["id"], run, result
                    )
            if reviewed := data["assessment"].get("result"):
                assessed = service.learning.activity_detail(user["id"], reviewed["activity_id"])
                data["assessment"]["prompt"] = assessed["specification"].get("prompt", "")
        if target.get("last_module_ack"):
            data["module_ack"] = target["last_module_ack"]
        return data

    @app.get("/desk/navigation/{block_id}")
    def navigation(
        block_id: str,
        citation_index: int = Query(0, ge=0, le=100),
        workspace: bool = False,
        file: str | None = None,
        user=Depends(identity),
    ):
        # Native navigation rechecks ownership, evidence closure and snapshot integrity.
        target = service.learning.navigation_status(user["id"], block_id, citation_index)
        with service.db.read() as db:
            source = service.sources.get(db, user["id"], target["source_id"])
            target["repository"] = source.repository_key
            if workspace:
                path = target["path"] if file is None else file
                if path not in source.files:
                    raise HTTPException(404, "固定快照中没有该文件。")
                target["workspace"] = {
                    "paths": sorted(source.files),
                    "path": path,
                    "lines": source.files[path].splitlines(),
                }
        return target

    @app.get("/desk/conversations/{identifier}")
    def conversation(identifier: str, user=Depends(identity), compact: bool = False):
        detail = service.conversations.detail(user["id"], identifier)
        with service.db.read() as db:
            turns = list(
                db.scalars(
                    select(Turn).where(Turn.conversation_id == identifier).order_by(Turn.created_at)
                )
            )
        rows = []
        for turn in turns:
            try:
                events = service.answers.events(user["id"], turn.id)
                if compact:
                    events = {
                        **events,
                        "events": [e for e in events["events"] if e["type"] != "answer.delta"],
                    }
                rows.append(
                    {
                        "id": turn.id,
                        "question": turn.question
                        if events["status"] != "blocked"
                        else "此历史记录当前不可用",
                        "run_id": turn.run_id,
                        **events,
                    }
                )
            except DomainError as exc:
                rows.append(
                    {
                        "id": turn.id,
                        "question": "此历史记录当前不可用",
                        "status": "blocked",
                        "events": [],
                        "error": exc.code,
                    }
                )
        for row in rows:
            if freshness := service.freshness.turn_review(user["id"], row["id"]):
                row["freshness"] = freshness
        actions = [
            public_job(j, compact)
            for j in jobs.values()
            if j["actor"] == user["id"]
            and j.get("conversation_id") == identifier
            and (
                j.get("reply")
                or delivered_turn_id(j)
                or j["status"] in {"cancelled", "partially_succeeded"}
            )
        ]
        try:
            flow = flow_detail(user, identifier)
        except DomainError as exc:
            flow = {"error": {"code": exc.code, "message": exc.message}}
        from .desk_dialogue import recent_lessons

        lessons = recent_lessons(rows, flow["status"]) if "status" in flow else []
        if (
            detail["preferences"].get("predecessor_conversation_id")
            and len(lessons) < 5
            and "status" in flow
        ):
            from .desk_continuation import learning_history_ids

            with service.db.read() as db:
                current = service.conversations._owned(db, user["id"], identifier)
                ancestors = learning_history_ids(db, user["id"], current)[1:]
                earlier = db.execute(
                    select(Turn.id, Turn.question)
                    .where(Turn.conversation_id.in_(ancestors), Turn.status == "completed")
                    .order_by(Turn.created_at.desc(), Turn.id.desc())
                ).all()
            seen = {lesson["question"] for lesson in lessons}
            for tid, question in earlier:
                if question[:200] in seen:
                    continue
                try:
                    events = service.answers.events(user["id"], tid)
                except DomainError:
                    continue
                previous = recent_lessons(
                    [{"id": tid, "question": question, **events}], flow["status"]
                )
                if previous:
                    lessons.extend(previous)
                    seen.add(question[:200])
                    if len(lessons) == 5:
                        break
        return {
            **detail,
            "turns": rows,
            "actions": actions,
            "flow": flow,
            "recent_lessons": lessons,
        }

    async def start_job(user, key, operation, use_model, request_hash, call_cap=8, read_only=False):
        if key in jobs:
            if jobs[key]["actor"] != user["id"]:
                raise HTTPException(409, "请求身份冲突")
            if jobs[key].get("request_hash") != request_hash:
                raise HTTPException(409, "相同请求编号不能用于不同内容。")
            return public_job(jobs[key])
        if not read_only and any(
            j["actor"] == user["id"]
            and j["status"] == "running"
            and j.get("agent") not in {"dialogue", "intent"}
            for j in jobs.values()
        ):
            raise HTTPException(409, "当前任务正在执行，请等待完成后再提交。")
        if use_model and missing_model_settings:
            raise HTTPException(503, model_setup_hint)
        funding_id = None
        if use_model:
            funding = await call(
                user,
                "POST",
                "/api/v1/funding",
                {
                    "namespace_id": user["namespace_id"],
                    "call_cap": call_cap,
                    "hours": 2 if call_cap >= 40 else 1,
                    "allowed_roles": [
                        "coordinator",
                        "planner",
                        "tutor",
                        "answer_checker",
                        "query_rewriter",
                        "coverage",
                        "evaluation",
                        "extract",
                        "reflector",
                        "learning_planner",
                        "analysis",
                        "reviewer",
                    ],
                    "data_classes": [
                        "public_source",
                        "private_source",
                        "private_jd",
                        "learning_state",
                    ],
                    "confirm": "AUTHORIZE",
                },
            )
            funding_id = funding["funding_id"]
        try:
            result = await operation(funding_id)
            if result.get("conversation_id"):
                detail = service.conversations.detail(user["id"], result["conversation_id"])
                if detail["preferences"].get("renewal_notice"):
                    result["renewal_notice"] = detail["preferences"]["renewal_notice"]
                    result["predecessor_conversation_id"] = detail["preferences"][
                        "predecessor_conversation_id"
                    ]
            job = {
                **result,
                "actor": user["id"],
                "funding_id": funding_id,
                "request_hash": request_hash,
                **(
                    {"request_id": key.removeprefix("message:")}
                    if key.startswith("message:")
                    else {}
                ),
                "status": "running"
                if result.get("run_id") or result.get("run_refs")
                else "completed",
                "created_at": datetime.now(UTC).isoformat(),
            }
            jobs[key] = job
            persist()
            unacknowledged.discard((user["id"], key))
        except (Exception, asyncio.CancelledError):
            jobs.pop(key, None)
            if funding_id:
                service.runtime.revoke_funding(user["id"], funding_id)
            raise
        if job.get("run_id") or job.get("run_refs"):
            task = asyncio.create_task(execute(key))
            tasks.add(task)
            task.add_done_callback(tasks.discard)
        elif funding_id:
            service.runtime.revoke_funding(user["id"], funding_id)
            job["funding_revoked"] = True
            persist()
        return public_job(job)

    async def with_terminal_flow(user, job, include_flow):
        if include_flow and job and job.get("conversation_id") and job["status"] != "running":
            try:
                flow = await asyncio.to_thread(flow_detail, user, job["conversation_id"])
            except DomainError as exc:
                flow = {"error": {"code": exc.code, "message": exc.message}}
            return {**job, "flow": flow}
        return job

    @app.get("/desk/messages/{request_id}")
    async def message_receipt(
        request_id: str, user=Depends(identity), compact: bool = False, include_flow: bool = False
    ):
        async with admission:
            job = jobs.get("message:" + request_id)
            visible = job and job["actor"] == user["id"]
            receipt = {
                "instance_id": instance_id,
                "job": public_job(job, compact) if visible else None,
                "can_retry": not visible
                and (user["id"], "message:" + request_id) not in unacknowledged,
            }

        receipt["job"] = await with_terminal_flow(user, receipt["job"], include_flow)
        return receipt

    @app.post("/desk/messages", status_code=202)
    async def message(
        body: Message, request: Request, user=Depends(identity), include_flow: bool = False
    ):
        job = await admit_message(body, request, user)
        return await with_terminal_flow(user, job, include_flow)

    async def admit_message(body, request, user):
        if not body.question.strip():
            raise HTTPException(422, "请输入学习问题。")
        async with admission:
            from . import desk_dialogue
            from .contracts_conversation_actions_v1 import DialogueMessage
            from .services.dialogue_routing import explicit_actions

            key = "message:" + body.request_id
            request_hash = fingerprint(
                body.model_dump(
                    exclude=set() if body.study_publication_id else {"study_publication_id"}
                )
            )
            if key in jobs:
                if (
                    jobs[key]["actor"] != user["id"]
                    or jobs[key].get("request_hash") != request_hash
                ):
                    raise HTTPException(409, "相同请求编号不能用于不同内容。")
                return public_job(jobs[key])
            expected_instance = request.headers.get("X-Desk-Retry-Instance")
            if expected_instance and expected_instance != instance_id:
                raise HTTPException(409, "服务已重新启动，请核对会话历史后再提交。")
            if expected_instance and (user["id"], key) in unacknowledged:
                raise HTTPException(409, "此前请求已进入处理，请先核对会话记录。")
            unacknowledged.add((user["id"], key))
            cid = body.conversation_id
            if body.study_publication_id:
                if cid or body.source_ids or body.publication_ids or body.confirm_version:
                    raise HTTPException(422, "请在新的材料会话中提问。")

                def study(funding_id):
                    from .contracts import TurnInput
                    from .db import locked
                    from .models import Principal

                    actor = user["id"]
                    with service.db.transaction() as db:
                        locked(db, Principal, actor)
                        pack = service.knowledge.publication_pack(
                            db, actor, body.study_publication_id
                        )
                        new_id = service.conversations.create(actor, db=db)
                        new = service.conversations._owned(db, actor, new_id)
                        scope = service.workflows.create_in(
                            db,
                            new,
                            target={
                                "target": "https://github.com/" + pack["repository"],
                                "source_ids": [pack["source_id"]],
                                "publication_ids": [pack["publication_id"]],
                                "catalog_publication_id": pack["publication_id"],
                            },
                        )
                        scope.milestone = "project_material_ready"
                        result = service.conversations._submit(
                            actor,
                            new_id,
                            TurnInput(
                                question=body.question.strip(),
                                expected_revision=new.revision,
                                funding_id=funding_id,
                                idempotency_key="web:" + body.request_id,
                            ),
                            db=db,
                        )
                        return {
                            **result,
                            "conversation_id": new_id,
                            "question": body.question,
                            "agent": "tutor",
                            "reviewed_only": True,
                        }

                async def start_material(funding_id):
                    result = await asyncio.to_thread(study, funding_id)
                    if result["run_id"] is None:
                        try:
                            await service.conversations.process(result["turn_id"])
                        except DomainError as exc:
                            service.conversations.mark_failed(result["turn_id"], exc.code)
                            raise
                    return result

                return await start_job(
                    user, key, start_material, body.use_model, request_hash, call_cap=24
                )
            if cid is None:
                cid = (await call(user, "POST", "/api/v1/conversations", {"auto_build": False}))[
                    "conversation_id"
                ]
            from .desk_continuation import renew_if_stale

            text = body.question.strip()
            typed = bool(
                body.publication_ids
                or body.source_ids
                or body.confirm_version
                or re.match(
                    r"(?:提交答案|这是我的练习答案|我的答案)[：:]|(?:接受材料缺口并)?确认阅读完成",
                    text,
                )
            )
            conv = await call(user, "GET", "/api/v1/conversations/" + cid)
            known = explicit_actions(
                DialogueMessage(
                    text=text, expected_focus_revision=conv["revision"], idempotency_key="route"
                )
            )
            running = any(
                j["actor"] == user["id"]
                and j.get("conversation_id") == cid
                and j["status"] == "running"
                for j in jobs.values()
            )
            reference = desk_dialogue.reference_kind(text) if not typed and not known else None
            previous_lesson = (
                (repeated_course_lesson(user, cid, text) or supplemented_lesson(user, cid, text))
                if not typed and not known and not reference and not running
                else None
            )
            read_only_history = not typed and (
                desk_dialogue.reference_kind(text) == "recall"
                or (body.agent != "tutor" and known == [("query_progress", {})])
            )
            if not read_only_history and previous_lesson is None:
                cid = renew_if_stale(
                    service,
                    user["id"],
                    cid,
                    busy=running,
                )
            if not known and not typed:
                from .services.learning_language import bare_language_choice

                if (
                    bare_language_choice(text)
                    and service.workflows.status(user["id"], cid).get("milestone")
                    == "awaiting_language_choice"
                ):
                    known = [("select_implementation_language", {})]
            if (
                not typed
                and not (known and known[0][0] == "import_jd")
                and re.search(r"不要|不想|别给|然后|并且|同时", text)
            ):
                known = None
            offline_topic = None
            if not (known or typed or body.use_model or reference or previous_lesson or running):
                declaration = re.fullmatch(
                    r"(?:我想学习|我想学(?!习))\s*(\S.{0,299})", text.rstrip("。！!")
                )
                if declaration and body.agent != "tutor":
                    view = dialogue_status(user, cid)
                    if view["milestone"] == "awaiting_jd" and not (
                        view.get("target") or view.get("source_ids")
                    ):
                        offline_topic = declaration.group(1).strip()
                        known = [("set_learning_topic", {"target": offline_topic})]
            reply = None
            override = None
            coordinator = False
            lesson_ids = []
            assessment_ref = None
            from .desk_capabilities import HELP_REPLY, intake_reply

            guidance = (
                intake_reply(text, dialogue_status(user, cid))
                if not typed and not known and not reference
                else None
            )
            if previous_lesson:
                from .services.learning_ext import _no_independent_assistance

                with service.db.read() as db:
                    _no_independent_assistance(db, user["id"])
                lesson_ids = [previous_lesson["turn_id"]]
                reply = "已找到这个问题的已审核讲解。已沿用原答案和源码引用，本次没有使用模型额度。"
                if previous_lesson["partial"]:
                    reply += " 尚未核实的部分继续保留为缺口。"
            elif reference:
                detail = await asyncio.to_thread(reference_context, user, cid, reference)
                prior_lesson = (
                    reference == "clarify"
                    and detail["turns"]
                    and desk_dialogue.reviewed_blocks(detail["turns"][-1], detail["flow"]["status"])
                )
                if reference == "code" or prior_lesson:
                    from .services.learning_ext import _no_independent_assistance

                    with service.db.read() as db:
                        _no_independent_assistance(db, user["id"])
                location = desk_dialogue.last_code_location(detail)
                if (location or prior_lesson) and body.use_model:
                    reference = "code"
                    previous = detail["actions"][-1]["question"] if prior_lesson else None
                    override = desk_dialogue.reexplain_question(text, location, previous)
                    if (flow_detail(user, cid).get("plan") or {}).get("active_version_id"):
                        override = "开始讲解，" + override
                elif location:
                    reply = f"上一段讲解对应 {location}。可以点击原回答的源码引用查看高亮行；如需换个例子讲解，请开启 AI。"
                else:
                    reply = desk_dialogue.reference_reply(
                        reference, detail, running, use_model=body.use_model
                    )
                    coordinator = reply is None
            elif not typed and body.agent != "tutor":
                if guidance:
                    reply = guidance
                elif desk_dialogue.START.fullmatch(text):
                    saved = conversation(cid, user, compact=True)
                    flow = saved["flow"]
                    if (
                        not running
                        and not flow.get("plan")
                        and saved["recent_lessons"]
                        and flow.get("status", {}).get("control_state", "active") == "active"
                    ):
                        last = saved["recent_lessons"][0]
                        reply = f"上次已经讲过「{last['question']}」。可以打开学习流程中的「最近讲过」回顾，然后指出想继续的那一步。"
                    else:
                        reply = desk_dialogue.start_reply(flow, running)
                    if reply is None:
                        override = "开始讲解"
                elif (known == [("query_progress", {})]) or re.fullmatch(
                    r"(?:现在|当前)?(?:在做什么|还在运行吗|还需要多久)[？?]?", text
                ):
                    reply, lesson_ids, assessment_ref = learning_progress(user, cid, running)
                elif desk_dialogue.HELP.fullmatch(text):
                    reply = HELP_REPLY
                elif not known and body.agent == "dialogue":
                    coordinator = True
                elif not known and body.use_model:

                    async def recognize(funding_id):
                        from .services.learning_ext import _no_independent_assistance

                        with service.db.read() as db:
                            _no_independent_assistance(db, user["id"])
                        context = await asyncio.to_thread(intent_context, user, cid, text)
                        rid = service.runtime.create(
                            user["id"],
                            user["namespace_id"],
                            funding_id,
                            "desk_intent",
                            {
                                "conversation_id": cid,
                                "model_profile": service.provider.profile_version,
                                "data_classes": ["learning_state", "private_jd"],
                                "access_dependencies": [],
                                "context": context,
                            },
                            1,
                            "desk-intent:" + body.request_id,
                        )
                        return {
                            "conversation_id": cid,
                            "namespace_id": user["namespace_id"],
                            "question": body.question,
                            "agent": "intent",
                            "run_id": rid,
                            "reply": "正在结合对话历史与学习状态识别意图…",
                        }

                    return await start_job(
                        user, key, recognize, True, request_hash, call_cap=80, read_only=True
                    )
                elif not known and not desk_dialogue.TEACH.search(text):
                    reply = "暂无法在关闭 AI 时理解这条自由表达。请开启 AI 并说明项目与学习目标，我会帮你识别下一步；你也可以直接发送「开始学习」「查询进度」「开始练习」。"
            if reply is not None or coordinator:

                async def coordinate(funding_id):
                    result = {
                        "conversation_id": cid,
                        "question": body.question,
                        "agent": "dialogue",
                        **({"lesson_ids": lesson_ids} if lesson_ids else {}),
                        **({"assessment_ref": assessment_ref} if assessment_ref else {}),
                        **(
                            {"reused_turn_id": previous_lesson["turn_id"]}
                            if previous_lesson
                            else {}
                        ),
                        "reply": reply or "对话协调 agent 正在回复；后台教学任务独立执行。",
                    }
                    if coordinator and funding_id:
                        from .services.learning_ext import _no_independent_assistance

                        with service.db.read() as db:
                            _no_independent_assistance(db, user["id"])
                        history = [
                            {"question": j["question"], "reply": (j.get("reply") or "")[:2000]}
                            for j in jobs.values()
                            if j["actor"] == user["id"] and j.get("conversation_id") == cid
                        ][-8:]
                        result["run_id"] = service.runtime.create(
                            user["id"],
                            user["namespace_id"],
                            funding_id,
                            "desk_dialogue",
                            {
                                "conversation_id": cid,
                                "model_profile": service.provider.profile_version,
                                "data_classes": ["learning_state", "private_jd"],
                                "access_dependencies": [],
                                "context": {
                                    "question": text,
                                    "history": history,
                                    "status_snapshot": dialogue_status(user, cid),
                                    "snapshot_at": datetime.now(UTC).isoformat(),
                                },
                            },
                            1,
                            "desk-dialogue:" + body.request_id,
                        )
                    elif coordinator:
                        result["reply"] = (
                            "自由对话需要开启 AI。你仍可询问「当前进度」或发送「开始学习」，这些由协调层直接读取后台状态回答。"
                        )
                    return result

                return await start_job(
                    user,
                    key,
                    coordinate,
                    coordinator and body.use_model,
                    request_hash,
                    call_cap=1,
                    read_only=True,
                )

            async def operation(funding_id):
                conv = await call(user, "GET", "/api/v1/conversations/" + cid)
                text = override or body.question.strip()
                payload = {
                    "text": text,
                    "expected_focus_revision": conv["revision"],
                    "authorization_ref": funding_id,
                    "idempotency_key": "web:" + body.request_id,
                    "publication_ids": body.publication_ids,
                    "source_ids": body.source_ids,
                }
                if offline_topic:
                    payload.update(kind="topic", text=offline_topic)
                from .services.dialogue_routing import _ASSESS_SUFFIX, _MATERIAL_PLAN

                # Reserve one directed evidence retry inside the same fixed source and grant.
                if funding_id and known == [("start_build", {})]:
                    scope = service.workflows.status(user["id"], cid)
                    if (
                        scope.get("goal_version_id")
                        and (
                            len(body.source_ids) == 1
                            or (
                                not body.source_ids
                                and (scope.get("target") or "").startswith("https://github.com/")
                            )
                        )
                        and scope["milestone"] == "awaiting_goal_confirmation"
                    ):
                        payload["auto_evidence_retry"] = True
                selection = _MATERIAL_PLAN.fullmatch(text)
                if selection and not body.publication_ids:
                    repository = selection.group("repo").casefold()
                    focus = re.search(r"先学习(.+?)(?:[，,]|再学习|[。]|$)", text)
                    keywords = re.findall(r"[A-Za-z0-9_]+", focus.group(1)) if focus else []
                    materials = []
                    with service.db.read() as db:
                        ids = db.scalars(
                            select(Publication.id).where(
                                Publication.namespace_id == user["namespace_id"]
                            )
                        )
                        for pid in ids:
                            try:
                                pack = service.knowledge.publication_pack(db, user["id"], pid)
                            except DomainError:
                                continue
                            if (pack.get("repository") or "").casefold() != repository:
                                continue
                            content = json.dumps(
                                [pack["title"], pack["facts"], pack["citations"], pack["facets"]],
                                ensure_ascii=False,
                            ).casefold()
                            if all(word.casefold() in content for word in keywords):
                                materials.append(pid)
                    if not materials or len(materials) > 20:
                        raise HTTPException(409, "请从该项目选择 1 至 20 份已审核材料。")
                    payload["publication_ids"] = materials
                if body.confirm_version:
                    current = flow_detail(user, cid).get("plan")
                    if not current or current["versions"][-1]["version_id"] != body.confirm_version:
                        raise HTTPException(409, "计划版本已变化，请刷新后确认。")
                answer = re.fullmatch(r"(?:提交答案|这是我的练习答案|我的答案)[：:]([\s\S]+)", text)
                if answer:
                    payload["submission"] = {
                        "response": _ASSESS_SUFFIX.sub("", answer.group(1)).strip(),
                        "external_help": "unknown",
                    }
                if text in {
                    "确认阅读完成，进入下一模块",
                    "接受材料缺口并确认阅读完成，进入下一模块",
                }:
                    flow = flow_detail(user, cid)
                    teaching = flow.get("teaching")
                    if not teaching or not teaching.get("delivery"):
                        raise HTTPException(
                            409,
                            "当前模块尚无可确认的教学交付。请点击「开始当前模块讲解」，完成后再确认阅读。",
                        )
                    m, d = teaching["module"], teaching["delivery"]
                    payload["module_ack"] = {
                        "learning_session_id": teaching["learning_session_id"],
                        "turn_id": teaching["turn_id"],
                        "namespace_id": user["namespace_id"],
                        "plan_id": m["plan_id"],
                        "version_id": m["version_id"],
                        "module_id": m["module_id"],
                        "expected_plan_revision": m["plan_revision"],
                        "expected_profile_revision": teaching["current_profile_revision"],
                        "binding_snapshot_hash": teaching["session_tutor_binding"]["snapshot_hash"],
                        "completion_assessment_hash": d["completion_assessment_hash"],
                        "delivery_hash": d["delivery_hash"],
                        "confirm": "ACKNOWLEDGE_MODULE_AND_ADVANCE",
                        "accept_incomplete_material": text.startswith("接受材料缺口"),
                        "attempt_id": flow.get("attempt", {}).get("attempt_id"),
                        "idempotency_key": "web-ack:" + body.request_id,
                    }
                result = await call(user, "POST", f"/api/v1/conversations/{cid}/messages", payload)
                return {
                    **result,
                    "conversation_id": cid,
                    "question": body.question,
                    "agent": "workflow" if known or override or typed else "tutor",
                    **({"reviewed_only": True} if reference == "code" and override else {}),
                    "run_id": result.get("run_id") or next(iter(result.get("run_refs", [])), None),
                }

            return await start_job(
                user,
                "message:" + body.request_id,
                operation,
                body.use_model
                and not (known and known[0][0] in {"set_learning_topic", "set_repository"}),
                request_hash,
                call_cap=32
                if re.fullmatch(
                    r"确认目标|确认岗位要求|开始研究这份岗位要求|/build|搜项目并入库|搜索项目并入库|/projects|补证重试",
                    body.question.strip(),
                )
                else 40,
            )

    @app.get("/desk/runs")
    async def runs(user=Depends(identity)):
        result = await call(user, "GET", "/api/v1/runs")
        for row in result:
            job = next(
                (
                    j
                    for j in jobs.values()
                    if j.get("run_id") == row["id"] and j["actor"] == user["id"]
                ),
                None,
            )
            row["from_desk"] = job is not None
            if job:
                row["desk_status"] = job["status"]
            with service.db.read() as db:
                receipts = db.scalars(
                    select(ModelReceipt).where(ModelReceipt.run_id == row["id"])
                ).all()
                row["calls"] = len(receipts)
                row["roles"] = [{"role": r.role, "status": r.status} for r in receipts]
        return result

    @app.get("/desk/runs/{identifier}")
    async def run_detail(identifier: str, user=Depends(identity)):
        return await call(user, "GET", "/api/v1/runs/" + identifier)

    @app.post("/desk/plans")
    async def propose(body: dict, user=Depends(identity)):
        return await call(user, "POST", "/api/v1/plans", body)

    @app.post("/desk/plans/{identifier}/accept")
    async def accept(identifier: str, body: dict, user=Depends(identity)):
        return await call(user, "POST", f"/api/v1/plans/{identifier}/accept", body)

    @app.post("/desk/observations")
    async def observe(body: dict, user=Depends(identity)):
        return await call(user, "POST", "/api/v1/learning/observations", body)

    @app.get("/desk/goals")
    def goals(user=Depends(identity)):
        from .services.research_coverage import read_goal_version

        with service.db.read() as db:
            ids = list(
                db.scalars(
                    select(ObjectRow.id).where(
                        ObjectRow.kind == "jd_revision",
                        ObjectRow.namespace_id == user["namespace_id"],
                        ObjectRow.state == "active",
                    )
                )
            )
            documents = {i: service.jd.read_in(db, user["id"], i) for i in ids}
            versions = []
            for goal in db.scalars(
                select(CareerGoal).where(
                    CareerGoal.principal_id == user["id"],
                    CareerGoal.namespace_id == user["namespace_id"],
                )
            ):
                for version in db.scalars(
                    select(GoalVersion)
                    .where(GoalVersion.goal_id == goal.id)
                    .order_by(GoalVersion.version.desc())
                    .limit(1)
                ):
                    try:
                        read_goal_version(db, user["id"], version.id)
                    except DomainError:
                        continue
                    run = db.get(AgentRun, version.run_id) if version.run_id else None
                    document = (
                        documents.get(run.input_manifest.get("jd_revision_id"))
                        if run and run.workflow == "jd_extract"
                        else None
                    )
                    versions.append(
                        {
                            "title": (document or {}).get("job_title") or goal.title,
                            "version_id": version.id,
                            "can_resume": bool(document and run and run.status == "succeeded"),
                            "requirements": version.requirements,
                        }
                    )
        return {"documents": list(documents.values()), "goals": versions}

    @app.post("/desk/goal-versions/{identifier}/conversation")
    def resume_goal(identifier: str, user=Depends(identity)):
        return {
            "conversation_id": service.continuation.resume_extracted_goal(user["id"], identifier)
        }

    @app.post("/desk/goals")
    async def import_goal(body: dict, user=Depends(identity)):
        return await call(
            user,
            "POST",
            "/api/v1/jds",
            {
                "namespace_id": user["namespace_id"],
                "jd_id": body.get("request_id", str(uuid4())),
                "job_title": body.get("title"),
                "raw_text": body.get("text", ""),
            },
        )

    @app.post("/desk/goals/{identifier}/extract", status_code=202)
    async def extract(identifier: str, body: ExtractionRequest, user=Depends(identity)):
        async with admission:

            async def operation(funding_id):
                return await call(
                    user,
                    "POST",
                    "/api/v1/jds/extractions",
                    {
                        "namespace_id": user["namespace_id"],
                        "funding_id": funding_id,
                        "jd_revision_id": identifier,
                        "idempotency_key": "web-extract:" + body.request_id,
                        "max_attempts": 3,
                    },
                )

            return await start_job(
                user,
                "extract:" + body.request_id,
                operation,
                True,
                fingerprint({"jd": identifier, **body.model_dump()}),
                call_cap=3,
            )

    @app.get("/desk-worker.js")
    def desk_worker():
        return FileResponse(STATIC / "desk-worker.js", media_type="text/javascript")

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    app.mount("/assets", StaticFiles(directory=STATIC), name="assets")
    return app
