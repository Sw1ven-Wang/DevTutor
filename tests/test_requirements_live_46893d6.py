"""Opt-in desk acceptance against the explicitly requested model."""

import asyncio
import hashlib
import json
import os
from dataclasses import replace
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

import pytest
from conftest import publish_fixture
from sqlalchemy import select
from test_local_web import desk

from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.application import Application
from careerforge.contracts import ImportSourceInput
from careerforge.models import ModelReceipt, RunEvent

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.getenv("CF468_LIVE") != "1", reason="requires opt-in paid inference"),
]


class LowEffortProvider(OpenAICompatibleProvider):
    def _chat_body(self, request):
        return {**super()._chat_body(request), "reasoning_effort": "low"}


def live_app(env):
    settings = replace(
        env["app"].settings,
        model_name="gpt-6.2-sol",
        model_base_url=os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1",
        model_api_key=os.environ["OPENAI_API_KEY"],
        structured_output="json_object",
    )
    provider = LowEffortProvider(settings)
    return Application(settings, provider, env["repos"], database=env["app"].db)


@pytest.fixture
def connected(env, request):
    app = live_app(env)
    yield {**env, "app": app}
    with app.db.read() as db:
        receipts = db.scalars(
            select(ModelReceipt).where(ModelReceipt.profile_version == app.provider.profile_version)
        ).all()
        events = db.scalars(select(RunEvent).where(RunEvent.event_type == "model.http_error")).all()
        evidence = {
            "model": app.settings.model_name,
            "reasoning_effort": "low",
            "receipts": [{"role": r.role, "status": r.status, "usage": r.usage} for r in receipts],
            "http_errors": [
                {"role": e.payload.get("role"), "status": e.payload.get("http_status")}
                for e in events
            ],
        }
    request.node.user_properties.append(("live_evidence", json.dumps(evidence)))
    assert receipts, "No live model receipt recorded"


async def send(client, question, cid=None, **fields):
    response = await client.post(
        "/desk/messages",
        json={
            "question": question,
            "request_id": uuid4().hex,
            "use_model": True,
            "conversation_id": cid,
            **fields,
        },
    )
    assert response.status_code == 202
    ticket = response.json()
    async with asyncio.timeout(240):
        while True:
            overview = (await client.get("/desk/overview")).json()
            job = next(j for j in overview["jobs"] if j["request_hash"] == ticket["request_hash"])
            if job["status"] != "running":
                break
            await asyncio.sleep(0.5)
    assert job["status"] == "completed", job.get("status")
    detail = (await client.get("/desk/conversations/" + ticket["conversation_id"])).json()
    return job, detail


@pytest.mark.parametrize(
    "question,expected",
    [
        ("我接受刚才展示的这份学习计划。", "confirm_plan"),
        ("我写完了，请把刚才那段解释作为本题作答交上去。", "submit_answer"),
        ("先停一下正在进行的学习任务。", "pause"),
        ("JD：熟悉 Python 或 Java，Redis 优先，不要求模型微调", "jd"),
    ],
    ids=["confirm", "submit", "pause", "jd"],
)
async def test_live_request(connected, question, expected):
    async with desk(connected) as client:
        job, detail = await send(client, question)
        if expected == "jd":
            flow = detail["flow"]
            assert flow["status"]["goal_version_id"]
            requirements = flow["goal"]["requirements"]
            assert {r["technology"].lower() for r in requirements} >= {"python", "java", "redis"}
        else:
            routing = job["routing"]
            assert routing["sources"]["llm"]["intent"] == expected
            assert routing["intents"] == [expected]
            assert job["reply"] and not job.get("steps")
            assert not detail["flow"].get("attempt") and not detail["flow"].get("plan")


async def test_reviewed_material_to_learning_progress(env, connected):
    _, publication, _ = await publish_fixture(env)
    async with desk(connected) as client:
        job, detail = await send(client, "使用所选材料生成计划", publication_ids=[publication])
        cid = job["conversation_id"]
        plan = detail["flow"]["plan"]
        assert plan["active_version_id"] is None
        version = plan["versions"][-1]["version_id"]
        _, detail = await send(client, "确认学习计划", cid, confirm_version=version)
        assert detail["flow"]["plan"]["active_version_id"] == version
        assert detail["flow"]["teaching"]["delivery_status"] == "completed"
        _, detail = await send(client, "开始练习", cid)
        attempt = detail["flow"]["attempt"]["attempt_id"]
        _, detail = await send(client, "提交答案：函数返回传入的 value。", cid)
        assert detail["flow"]["attempt"]["state"] == "submitted"
        _, detail = await send(client, "评估我的答案", cid)
        result = detail["flow"]["assessment"]["result"]
        assert result["attempt_id"] == attempt and result["rubric_item_decisions"]
        await send(client, "接受材料缺口并确认阅读完成，进入下一模块", cid)
        _, detail = await send(client, "查询学习进度", cid)
        assert detail["flow"]["status"]["milestone"] == "learning_completed"


async def test_source_to_reviewed_plan(env, connected):
    from test_dialogue_workflow_e2e import fixed_source

    source = fixed_source(env, "live-tool-calling")
    async with desk(connected) as client:
        job, _ = await send(client, "我想学习 Tool Calling")
        _, detail = await send(client, "确认目标", job["conversation_id"], source_ids=[source])
        status = detail["flow"]["status"]
        assert status["publication_count"] > 0
        assert {"build", "plan"} <= set(status["completed_stages"])
        assert detail["flow"]["plan"]["versions"]
        assert detail["flow"]["plan"]["active_version_id"] is None


ROOT = Path(__file__).resolve().parents[1]
JOB_CASES = json.loads((ROOT / "docs/history/acceptance/46893d6/job_workflows.json").read_text())


@pytest.mark.parametrize("case", JOB_CASES, ids=lambda row: row["id"])
async def test_job_workflow(connected, case, request):
    app = connected["app"]
    files = {}
    with ZipFile(ROOT / "docs/history/acceptance/46893d6/job-source.zip") as snapshot:
        for path, digest in case["source_files"].items():
            data = snapshot.read(path)
            assert hashlib.sha256(data).hexdigest() == digest, path
            files[path] = data.decode()
    source = app.sources.import_source(
        connected["actor"],
        ImportSourceInput(
            namespace_id=connected["ns"],
            repository_key="Sw1ven-Wang/mainDev",
            commit_sha="46893d6907a7305f986ab214bbd53f3a7d6f3e5b",
            license_id="MIT",
            rights_confirmed=True,
            files=files,
        ),
    )
    completed = ["source_import"]
    try:
        async with desk(connected) as client:
            job, detail = await send(client, case["jd"])
            cid = job["conversation_id"]
            assert detail["flow"]["status"]["goal_version_id"]
            assert detail["flow"]["goal"]["requirements"]
            completed.append("jd_extracted")
            _, detail = await send(client, "确认目标", cid, source_ids=[source])
            flow = detail["flow"]
            assert flow["status"]["publication_count"] > 0
            assert {"build", "plan"} <= set(flow["status"]["completed_stages"])
            plan = flow["plan"]
            assert plan["active_version_id"] is None
            version = plan["versions"][-1]["version_id"]
            completed.append("reviewed_publication_and_plan")
            _, detail = await send(client, "确认学习计划", cid, confirm_version=version)
            assert detail["flow"]["plan"]["active_version_id"] == version
            assert detail["flow"]["teaching"]["delivery_status"] == "completed"
            completed.append("plan_accepted_and_taught")
            _, detail = await send(client, "开始练习", cid)
            attempt = detail["flow"]["attempt"]["attempt_id"]
            completed.append("practice_opened")
            _, detail = await send(client, "提交答案：" + case["learner_answer"], cid)
            assert detail["flow"]["attempt"]["state"] == "submitted"
            completed.append("answer_submitted")
            _, detail = await send(client, "评估我的答案", cid)
            assessment = detail["flow"]["assessment"]["result"]
            assert assessment["attempt_id"] == attempt and assessment["rubric_item_decisions"]
            completed.append("assessment_recorded")
            await send(client, "接受材料缺口并确认阅读完成，进入下一模块", cid)
            _, detail = await send(client, "查询学习进度", cid)
            assert detail["flow"]["module_ack"]
            assert detail["flow"]["assessment"]["historical"]
            assert detail["flow"]["assessment"]["result"]["attempt_id"] == attempt
            completed.append("progress_recorded")
    finally:
        request.node.user_properties.append(("completed_stages", json.dumps(completed)))
