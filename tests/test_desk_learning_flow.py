"""Web conversation actions persist actual learning effects, not canned replies."""

import asyncio
from dataclasses import replace
from uuid import uuid4

import pytest
from conftest import publish_fixture
from test_dialogue_workflow_e2e import configure_grouped_extraction
from test_local_web import desk
from test_model_assessment_v166 import setup_model
from test_session_plans_v166 import planner


async def send(client, question, cid=None, *, expected_status="completed", **extra):
    response = await client.post(
        "/desk/messages?include_flow=true",
        json={
            "question": question,
            "conversation_id": cid,
            "request_id": uuid4().hex,
            "use_model": True,
            **extra,
        },
    )
    assert response.status_code == 202, response.text
    job = response.json()
    request_id = job["request_id"]
    current = job
    try:
        async with asyncio.timeout(120):
            while current["status"] == "running":
                await asyncio.sleep(0.25)
                receipt = await client.get(f"/desk/messages/{request_id}", params={"compact": True})
                assert receipt.status_code == 200, receipt.text
                current = receipt.json()["job"]
                assert current and current["request_id"] == request_id, current
    except TimeoutError:
        pytest.fail(
            f"Desk request {request_id} still pending after 120s; "
            f"run={current.get('run_id')}, status={current['status']}, "
            f"actions={current.get('action_receipts', [])}"
        )
    assert current["status"] == expected_status, current
    response = await client.get("/desk/conversations/" + job["conversation_id"])
    assert response.status_code == 200, response.text
    return job, response.json()


def configured(env):
    env["app"].settings = replace(
        env["app"].settings,
        model_name="fixture",
        model_api_key="fixture",
        model_base_url="http://fixture.invalid",
    )


@pytest.mark.asyncio
async def test_conversation_learning_plan_practice_feedback_and_advance(env, monkeypatch):
    _, pid, _ = await publish_fixture(env)
    planner(env)
    setup_model(env)
    configured(env)
    async with desk(env) as client:
        job, detail = await send(client, "使用所选材料生成计划", publication_ids=[pid])
        cid = job["conversation_id"]
        assert detail["flow"]["plan"]["active_version_id"] is None
        version = detail["flow"]["plan"]["versions"][-1]["version_id"]
        bad = await client.post(
            "/desk/messages",
            json={
                "question": "确认学习计划",
                "conversation_id": cid,
                "request_id": "stale",
                "confirm_version": "old",
            },
        )
        assert bad.status_code == 409
        from careerforge.contracts import ModelOutput

        complete = env["model"].complete
        invalid_responses = []

        async def malformed_once(request):
            if request["role"] == "tutor" and not invalid_responses:
                invalid_responses.append(request)
                return ModelOutput(structured={"blocks": "invalid"}, synthetic=True)
            answer = await complete(request)
            if request.get("schema", {}).get("title") == "WorkedExampleOutput":
                blocks = answer.structured["blocks"]
                answer.structured["next_step_quote"] = blocks[0]["text"] if blocks else None
            return answer

        env["model"].complete = malformed_once
        _, detail = await send(client, "确认学习计划", cid, confirm_version=version)
        assert len(invalid_responses) == 1
        assert any("上一次 JSON" in r["messages"][0]["content"] for r in env["model"].calls)
        assert detail["flow"]["plan"]["active_version_id"] == version
        assert detail["flow"]["teaching"]["delivery_status"] == "completed"
        # An ordinary checker upgrade must not redirect an accepted course.
        monkeypatch.setattr(
            "careerforge.desk_continuation.ordinary_checker_identity",
            lambda: {"implementation_hash": "new-ordinary-checker"},
        )
        prior_turn = detail["flow"]["teaching"]["turn_id"]
        followup = "请用一个具体例子换个方式讲解当前模块"
        _, detail = await send(client, "开始讲解，" + followup, cid)
        teaching = detail["flow"]["teaching"]
        assert teaching["delivery_status"] == "completed" and teaching["turn_id"] != prior_turn
        assert any(
            t["id"] == teaching["turn_id"] and t["question"] == followup for t in detail["turns"]
        )
        count = len((await client.get("/desk/overview")).json()["plans"])
        _, detail = await send(client, "我确认采用刚才的学习计划", cid)
        assert len((await client.get("/desk/overview")).json()["plans"]) == count
        practice, detail = await send(client, "开始练习", cid)
        assert (
            practice["flow"]["activity"]["specification"]["prompt"]
            == detail["flow"]["activity"]["specification"]["prompt"]
        )
        attempt = detail["flow"]["attempt"]["attempt_id"]
        _, again = await send(client, "开始练习", cid)
        assert again["flow"]["attempt"]["attempt_id"] == attempt
        _, detail = await send(client, "提交答案：函数返回传入的 value。", cid)
        assert detail["flow"]["attempt"]["state"] == "submitted"
        _, detail = await send(client, "评估我的答案", cid)
        assert detail["flow"]["assessment"]["result"]["competence_verified"] is False
        assert detail["flow"]["assessment"]["result"]["rubric_item_decisions"]
        ack, detail = await send(client, "接受材料缺口并确认阅读完成，进入下一模块", cid)
        assert ack["flow"]["module_ack"] == detail["flow"]["module_ack"]
        assert "activity" not in ack["flow"]
        assert "module_ack" in detail["flow"], detail["actions"][-1].get("reply")
        assert detail["flow"]["module_ack"]["plan_progress_status"] == "finished_by_user_ack"
        assert detail["flow"]["module_ack"]["competence_verified"] is False
        assert detail["flow"]["assessment"]["historical"] is True
        assert detail["flow"]["assessment"]["result"]["attempt_id"] == attempt
        _, detail = await send(client, "查询学习进度", cid)
        assert detail["flow"]["status"]["milestone"] == "learning_completed"
        assert "已完成练习评估" in detail["actions"][-1]["reply"]
        assert "下一步" in detail["actions"][-1]["reply"]


@pytest.mark.asyncio
async def test_conversation_jd_is_imported_extracted_and_resumable(env):
    configured(env)
    configure_grouped_extraction(env)
    async with desk(env) as client:
        job, detail = await send(client, "JD：熟悉 Python 或 Java，Redis 优先，不要求模型微调")
        assert detail["flow"]["status"]["source_jd_revision_id"]
        assert detail["flow"]["status"]["goal_version_id"]
        assert detail["flow"]["goal"]["requirements"]
        reply = detail["actions"][-1]["reply"]
        assert "已提取" in reply and "备选分支" in reply and "优先" in reply
        cid = job["conversation_id"]
        _, amended = await send(client, "增加 Kafka，要求熟悉", cid)
        assert (
            amended["flow"]["goal"]["goal_version_id"] == detail["flow"]["goal"]["goal_version_id"]
        )
        assert amended["flow"]["goal_addendum"] == {
            "topics": ["Kafka"],
            "latest_topic": "Kafka",
            "depth": "熟悉",
        }
        history = (await client.get("/desk/overview")).json()["conversations"]
        assert any(c["id"] == job["conversation_id"] for c in history)
    async with desk(env) as fresh:
        detail = (await fresh.get("/desk/conversations/" + job["conversation_id"])).json()
        assert detail["actions"] and detail["flow"]["status"]["goal_version_id"]


@pytest.mark.asyncio
async def test_poll_and_duplicate_request_wait_for_terminal_reply(env, monkeypatch):
    from threading import Event

    configured(env)
    configure_grouped_extraction(env)
    started, resume = Event(), Event()

    async def finishing(service, job, persist):
        job["status"] = "completed"
        persist()
        started.set()
        assert await asyncio.to_thread(resume.wait, 10)

    monkeypatch.setattr("careerforge.desk_gaps.supplement_desk_question", finishing)
    body = {
        "question": "JD：熟悉 Python 或 Java，Redis 优先，不要求模型微调",
        "request_id": "terminal-reply",
        "use_model": True,
    }
    async with desk(env) as client:
        try:
            await client.post("/desk/messages", json=body)
            assert await asyncio.to_thread(started.wait, 10)
            duplicate = (await client.post("/desk/messages", json=body)).json()
            overview = (await client.get("/desk/overview")).json()
            assert duplicate["status"] == overview["jobs"][0]["status"] == "running"
        finally:
            resume.set()
        for _ in range(100):
            final = (await client.post("/desk/messages", json=body)).json()
            if final["status"] != "running":
                break
            await asyncio.sleep(0.05)
        assert final["status"] == "completed" and "已提取" in final["reply"]


@pytest.mark.asyncio
async def test_natural_jd_and_scoped_project_practice(env):
    _, pid, _ = await publish_fixture(env)
    planner(env)
    setup_model(env)
    configure_grouped_extraction(env)
    configured(env)
    with env["app"].db.read() as db:
        pack = env["app"].knowledge.publication_pack(db, env["actor"], pid)
    async with desk(env) as client:
        job, detail = await send(
            client,
            "请导入这个岗位 JD 并提取技术要求：熟悉 Python 或 Java，Redis 优先，不要求模型微调",
        )
        cid = job["conversation_id"]
        assert detail["flow"]["goal"]["requirements"]
        _, detail = await send(
            client, f"请基于已有的 {pack['repository']} 检索知识，为我创建一份学习计划", cid
        )
        assert detail["flow"]["plan"]["versions"]
        _, detail = await send(
            client, "我确认采用刚才的学习计划，请启用它并开始第一个学习模块。", cid
        )
        assert detail["flow"]["plan"]["active_version_id"]
        _, detail = await send(
            client, "请为函数返回值生成一道练习题，并记录为当前学习模块的练习。", cid
        )
        assert detail["flow"]["attempt"]["attempt_id"]
        _, detail = await send(
            client,
            "这是我的练习答案：函数返回传入的 value。请评估答案、记录练习反馈并更新学习进度。",
            cid,
        )
        assert detail["flow"]["assessment"]["result"]["rubric_item_decisions"]


@pytest.mark.asyncio
async def test_scoped_worker_never_executes_other_funding_or_historical_jobs(env):
    from careerforge.contracts import TurnInput
    from careerforge.desk_workflow import execute_desk_job
    from careerforge.models import AgentRun

    app = env["app"]
    actor = env["actor"]
    historical_cid = app.conversations.create(actor)
    old = app.conversations.submit(
        actor,
        historical_cid,
        TurnInput(
            question="解释 Tool Calling",
            expected_revision=1,
            idempotency_key="old",
            funding_id=env["funding"],
        ),
    )
    funding = app.runtime.create_funding(actor, env["ns"], 8)
    cid = app.conversations.create(actor)
    new = app.conversations.submit(
        actor,
        cid,
        TurnInput(
            question="解释 Tool Calling",
            expected_revision=1,
            idempotency_key="new",
            funding_id=funding,
        ),
    )
    job = {"actor": actor, "funding_id": funding, "run_id": new["run_id"]}
    await execute_desk_job(app, job)
    with app.db.read() as db:
        assert db.get(AgentRun, old["run_id"]).status == "queued"
        assert db.get(AgentRun, new["run_id"]).status in {"succeeded", "partially_succeeded"}
    assert old["run_id"] not in job["run_refs"]


@pytest.mark.asyncio
async def test_new_source_build_review_publication_and_plan_in_same_chat(env):
    from test_dialogue_workflow_e2e import fixed_source

    configured(env)
    planner(env)
    source = fixed_source(env, "desk-new-source")
    async with desk(env) as client:
        job, _ = await send(client, "我想学习 Tool Calling")
        _, detail = await send(
            client,
            "确认目标",
            job["conversation_id"],
            source_ids=[source],
            expected_status="partially_succeeded",
        )
        assert detail["flow"]["status"]["publication_count"] > 0, detail["flow"]
        assert detail["flow"]["plan"]["active_version_id"] is None
        assert "build" in detail["flow"]["status"]["completed_stages"]
        assert "plan" in detail["flow"]["status"]["completed_stages"]


@pytest.mark.asyncio
async def test_technical_learning_direction_survives_repository_selection(env):
    from sqlalchemy import select

    from careerforge.models import AgentRun

    configured(env)
    planner(env)
    topic = "事件分发与回调异常处理"
    repo = "https://github.com/example/events"
    async with desk(env) as client:
        job, detail = await send(client, "我想学习 " + topic)
        cid = job["conversation_id"]
        workflow = detail["flow"]["status"]["workflow_id"]
        progress, _ = await send(client, "查询学习进度", cid)
        assert topic in progress["reply"] and "知识库" in progress["reply"]
        _, detail = await send(client, repo + " 这个吧", cid)
        status = detail["flow"]["status"]
        assert status["workflow_id"] == workflow
        assert status["learning_topic"] == topic and status["target"] == repo
        await send(client, "确认目标", cid, expected_status="partially_succeeded")
        with env["app"].db.read() as db:
            build = db.scalars(select(AgentRun).where(AgentRun.workflow == "knowledge_build")).one()
            assert build.input_manifest["question"] == topic
            assert build.input_manifest["repository_url"] == repo
