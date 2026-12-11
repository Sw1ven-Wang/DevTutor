"""Local desk boundary and native learning operations, isolated from delivery data."""

import json
from dataclasses import replace

import httpx
import pytest
from conftest import publish_fixture

from careerforge.contracts.job_description import JDImportInput
from careerforge.local_web import create_local_web
from careerforge.services.security import create_principal


def desk(env):
    (env["app"].settings.state_dir / "client.json").write_text(
        json.dumps(env["owner"]), encoding="utf-8"
    )
    app = create_local_web(env["app"])
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://127.0.0.1:8001",
        headers={"X-CareerForge-Desk": "1"},
    )


@pytest.mark.asyncio
async def test_local_boundary_rejects_cross_origin_and_hides_credentials(env):
    async with desk(env) as client:
        home = await client.get("/")
        assert home.status_code == 200
        assert "Content-Security-Policy" in home.headers
        assert env["owner"]["token"] not in home.text
        response = await client.get("/desk/overview")
        assert response.status_code == 200
        assert env["owner"]["token"] not in response.text
        assert "token" not in response.json()
        assert (
            await client.get("/desk/overview", headers={"Origin": "https://evil.example"})
        ).status_code == 403
        assert (
            await client.get("/desk/overview", headers={"X-CareerForge-Desk": ""})
        ).status_code == 403
        assert (
            await client.get("/desk/overview", headers={"Host": "evil.example"})
        ).status_code == 400
        assert (
            await client.post(
                "/desk/goals",
                content="x=y",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        ).status_code == 415
        for media_type, expected in [
            ("application/json-extra", 415),
            ("Application/JSON; charset=UTF-8", 422),
        ]:
            response = await client.post(
                "/desk/messages", content="{}", headers={"Content-Type": media_type}
            )
            assert response.status_code == expected
        assert (await client.get("/assets/../../private/client.json")).status_code != 200


@pytest.mark.asyncio
async def test_missing_model_configuration_is_actionable_before_funding(env):
    service = env["app"]
    service.settings = replace(
        service.settings, model_api_key="private-test-value", model_name="   ", model_base_url=""
    )
    async with desk(env) as client:
        overview = (await client.get("/desk/overview")).json()
        hint = overview["model_setup_hint"]
        assert not overview["model_configured"]
        assert "MODEL_NAME" in hint and "OPENAI_BASE_URL" in hint
        assert "OPENAI_API_KEY" not in hint and "private-test-value" not in str(overview)
        response = await client.post(
            "/desk/goals/any/extract", json={"confirm": "AUTHORIZE", "request_id": "no-model"}
        )
        assert response.status_code == 503
        assert response.json()["detail"] == hint
        assert not (await client.get("/desk/overview")).json()["jobs"]


@pytest.mark.asyncio
async def test_desk_goals_and_conversations_stay_in_current_owner_scope(env):
    app = env["app"]
    with app.db.transaction() as db:
        other, other_ns, _ = create_principal(db, "other")
        other_id, ns_id = other.id, other_ns.id
    app.jd.import_jd(
        other_id,
        JDImportInput(namespace_id=ns_id, jd_id="other-jd", raw_text="Private other-owner JD"),
    )
    cid = app.conversations.create(other_id)
    async with desk(env) as client:
        response = await client.get("/desk/goals")
        assert response.status_code == 200
        assert "Private other-owner JD" not in response.text
        assert (await client.get("/desk/conversations/" + cid)).status_code == 404
        own = await client.post(
            "/desk/goals",
            json={
                "title": "Example role",
                "text": "Python application development",
                "request_id": "local-jd",
            },
        )
        assert own.status_code == 200
        assert (await client.get("/desk/goals")).json()["documents"][0][
            "raw_text"
        ] == "Python application development"


@pytest.mark.asyncio
async def test_evidence_chat_is_durable_and_idempotent_without_model_calls(env):
    async with desk(env) as client:
        body = {"question": "解释 Tool Calling", "request_id": "smoke", "use_model": False}
        first = await client.post("/desk/messages", json=body)
        assert first.status_code == 202, first.text
        second = await client.post("/desk/messages", json=body)
        assert second.json()["turn_id"] == first.json()["turn_id"]
        conflict = await client.post("/desk/messages", json={**body, "question": "different"})
        assert conflict.status_code == 409
        history = await client.get("/desk/conversations/" + first.json()["conversation_id"])
        assert len(history.json()["turns"]) == 1
        assert history.json()["turns"][0]["status"] == "completed"
        assert len(env["model"].calls) == 0


@pytest.mark.asyncio
async def test_plan_requires_acceptance_and_reflection_does_not_claim_mastery(env):
    _, publication_id, _ = await publish_fixture(env)
    async with desk(env) as client:
        overview = (await client.get("/desk/overview")).json()
        assert len(overview["publications"]) == 1
        proposal = await client.post(
            "/desk/plans",
            json={
                "publication_ids": [publication_id],
                "title": "Learning test",
                "learning_intent": "learn_project",
            },
        )
        assert proposal.status_code == 200, proposal.text
        p = proposal.json()
        assert p["accepted"] is False
        before = (await client.get("/desk/overview")).json()["plans"][0]
        assert before["active_version_id"] is None
        bad = await client.post(
            f"/desk/plans/{p['plan_id']}/accept",
            json={"version_id": p["version_id"], "expected_revision": 99},
        )
        assert bad.status_code >= 400
        accepted = await client.post(
            f"/desk/plans/{p['plan_id']}/accept",
            json={"version_id": p["version_id"], "expected_revision": p["revision"]},
        )
        assert accepted.status_code == 200
        observed = await client.post(
            "/desk/observations",
            json={
                "module_id": p["module_ids"][0],
                "response": "I traced the input conditions.",
                "rubric": {},
                "help_mode": "assisted",
            },
        )
        assert observed.status_code == 200
        overview = (await client.get("/desk/overview")).json()
        assert overview["plans"][0]["active_version_id"] == p["version_id"]
        assert overview["observations"][0]["competence_verified"] is False


@pytest.mark.asyncio
async def test_desk_navigation_reads_snapshot_and_rejects_invalid_evidence(env):
    from test_learning_events_v166 import navigation_block

    from careerforge.services.dependencies import invalidate

    block = await navigation_block(env)
    app = env["app"]
    async with desk(env) as client:
        path = "/desk/navigation/" + block.id
        response = await client.get(path)
        assert response.status_code == 200, response.text
        target = response.json()
        with app.db.read() as db:
            source = app.sources.get(db, env["actor"], target["source_id"])
            body = source.files[target["path"]]
            assert target["repository"] == source.repository_key
        assert target["display"]["text"] == "".join(
            body.splitlines(keepends=True)[target["start_line"] - 1 : target["end_line"]]
        )
        assert target["display"]["content_complete"]
        assert not target["client_highlight_ack"]
        viewer = (await client.get(path, params={"workspace": True})).json()["workspace"]
        assert viewer["lines"] == body.splitlines()
        assert viewer["paths"] == sorted(source.files)
        for name in viewer["paths"]:
            file_response = await client.get(path, params={"workspace": True, "file": name})
            assert file_response.json()["workspace"]["lines"] == source.files[name].splitlines()
        assert (
            await client.get(path, params={"workspace": True, "file": "../outside"})
        ).status_code == 404
        assert (
            await client.put(path, json={"file": target["path"], "text": "changed"})
        ).status_code == 405
        assert (await client.get(path + "?citation_index=100")).status_code == 422
        assert (await client.get(path + "?citation_index=-1")).status_code == 422
        assert (await client.get("/desk/navigation/missing")).status_code == 404
        with app.db.transaction() as db:
            other, _, token = create_principal(db, "source-other")
        config = app.settings.state_dir / "client.json"
        config.write_text(json.dumps({"token": token}), encoding="utf-8")
        assert (await client.get(path, params={"workspace": True})).status_code == 404
        config.write_text(json.dumps(env["owner"]), encoding="utf-8")
        with app.db.transaction() as db:
            invalidate(db, env["actor"], target["source_id"], "revoked", "navigation_test")
        assert (await client.get(path, params={"workspace": True})).status_code != 200


@pytest.mark.asyncio
async def test_restart_revokes_unsettled_funding_for_completed_job(env):
    from careerforge.models import FundingAgreement

    service = env["app"]
    journal = service.settings.state_dir / "web-jobs.json"
    job = {"status": "completed", "actor": env["actor"], "funding_id": env["funding"]}
    journal.write_text(json.dumps({"finished": job}))
    desk_app = create_local_web(service)
    async with desk_app.router.lifespan_context(desk_app):
        with service.db.read() as db:
            assert db.get(FundingAgreement, env["funding"]).status == "revoked"
        assert json.loads(journal.read_text())["finished"]["funding_revoked"]
        assert journal.stat().st_mode & 0o077 == 0


@pytest.mark.asyncio
async def test_extraction_requires_request_id_before_allocating_funding(env):
    async with desk(env) as client:
        response = await client.post("/desk/goals/unknown/extract", json={"confirm": "AUTHORIZE"})
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", "request_id"]


@pytest.mark.asyncio
async def test_request_receipt_recovers_first_conversation_and_duplicate_submission(env):
    async with desk(env) as client:
        request = {"question": "查询学习进度", "request_id": "lost-first-ack"}
        prior = (await client.get("/desk/messages/lost-first-ack")).json()
        assert prior["job"] is None
        accepted = (await client.post("/desk/messages", json=request)).json()
        receipt = (await client.get("/desk/messages/lost-first-ack")).json()
        assert receipt["instance_id"] == prior["instance_id"]
        assert receipt["job"]["request_id"] == request["request_id"]
        assert receipt["job"]["conversation_id"] == accepted["conversation_id"]
        assert (await client.post("/desk/messages", json=request)).json() == accepted
        overview = (await client.get("/desk/overview")).json()
        assert len(overview["jobs"]) == len(overview["conversations"]) == 1
        assert overview["instance_id"] == receipt["instance_id"]
        compact = (await client.get("/desk/messages/lost-first-ack?compact=true")).json()["job"]
        detail = (
            await client.get(f"/desk/conversations/{accepted['conversation_id']}?compact=true")
        ).json()
        assert detail["actions"] == [compact]
        assert compact["request_id"] == request["request_id"]
        assert compact["reply"] == accepted["reply"]
        assert "request_hash" not in compact


@pytest.mark.asyncio
async def test_recovery_post_requires_same_server_and_no_uncertain_admission(env):
    async with desk(env) as client:
        path = "/desk/messages"
        body = {
            "question": "评估我的答案",
            "request_id": "unconfirmed",
            "conversation_id": "unknown",
        }
        receipt = (await client.get(path + "/unconfirmed")).json()
        assert receipt["can_retry"]
        refused = await client.post(path, json=body, headers={"X-Desk-Retry-Instance": "old"})
        assert refused.status_code == 409
        assert (await client.post(path, json=body)).status_code == 404
        receipt = (await client.get(path + "/unconfirmed")).json()
        assert not receipt["can_retry"] and receipt["job"] is None
        replay = await client.post(
            path, json=body, headers={"X-Desk-Retry-Instance": receipt["instance_id"]}
        )
        assert replay.status_code == 409


@pytest.mark.asyncio
async def test_standalone_extracted_goal_opens_one_owned_resumable_conversation(env):
    from test_jd_lineage_v166 import configure_extractor

    from careerforge.contracts.job_description import JDExtractionInput

    app, actor = env["app"], env["actor"]
    configure_extractor(env)
    doc = app.jd.import_jd(
        actor,
        JDImportInput(
            namespace_id=env["ns"], jd_id="queue-role", job_title="队列开发", raw_text="熟悉队列。"
        ),
    )
    run = app.jd.start_extraction(
        actor,
        JDExtractionInput(
            namespace_id=env["ns"],
            funding_id=env["funding"],
            jd_revision_id=doc["jd_revision_id"],
            idempotency_key="extract-queue",
        ),
    )
    await app.drain()
    goal = app.runtime.stage(run["run_id"], "result")["goal_version_id"]
    async with desk(env) as client:
        path = f"/desk/goal-versions/{goal}/conversation"
        listed = (await client.get("/desk/goals")).json()["goals"]
        assert any(
            g["version_id"] == goal and g["title"] == "队列开发" and g["can_resume"] for g in listed
        )
        calls = len(env["model"].calls)
        first = await client.post(path, json={})
        assert first.status_code == 200, first.text
        cid = first.json()["conversation_id"]
        assert (await client.post(path, json={})).json() == first.json()
        assert len(env["model"].calls) == calls
        detail = (await client.get(f"/desk/conversations/{cid}")).json()
        assert detail["flow"]["goal"]["goal_version_id"] == goal
        assert cid in [
            c["id"] for c in (await client.get("/desk/overview")).json()["conversations"]
        ]
        with app.db.transaction() as db:
            _, _, token = create_principal(db, "another-goal-owner")
        (app.settings.state_dir / "client.json").write_text(json.dumps({"token": token}))
        assert (await client.post(path, json={})).status_code == 404


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("workflows", "expected"),
    [
        ([("desk_intent", "succeeded")], "interrupted"),
        ([("desk_intent", "succeeded"), ("analysis", "failed")], "failed"),
        ([("desk_intent", "succeeded"), ("chat", "queued")], "interrupted"),
        ([("desk_intent", "succeeded"), ("chat", "cancelled")], "cancelled"),
        ([("desk_intent", "succeeded"), ("chat", "partially_succeeded")], "partially_succeeded"),
    ],
)
async def test_restart_reconciles_whole_request_before_reporting_success(env, workflows, expected):
    from careerforge.models import AgentRun

    app = env["app"]
    ids = [
        app.runtime.create(env["actor"], env["ns"], env["funding"], workflow, {}, 1, workflow)
        for workflow, _ in workflows
    ]
    with app.db.transaction() as db:
        for rid, (_, status) in zip(ids, workflows, strict=True):
            db.get(AgentRun, rid).status = status
    journal = app.settings.state_dir / "web-jobs.json"
    journal.write_text(
        json.dumps(
            {
                "message:r": {
                    "actor": env["actor"],
                    "funding_id": env["funding"],
                    "run_id": ids[0],
                    "status": "running",
                    "request_id": "r",
                }
            }
        )
    )
    web = create_local_web(app)
    async with web.router.lifespan_context(web):
        saved = json.loads(journal.read_text())["message:r"]
        assert saved["status"] == expected
        assert set(saved["run_refs"]) == set(ids)
        assert saved["funding_revoked"]
        assert not env["model"].calls


@pytest.mark.asyncio
async def test_history_keeps_old_lessons_when_newer_conversations_are_empty(env):
    from careerforge.models import Conversation, Turn

    app = env["app"]
    oldest = app.conversations.create(env["actor"])
    with app.db.transaction() as db:
        db.add(
            Turn(
                conversation_id=oldest,
                question="第一堂课的源码入口",
                focus_revision=1,
                focus={},
                policy_versions={},
                status="completed",
                idempotency_key="intro",
            )
        )
        db.flush()
        db.add_all(
            [Conversation(principal_id=env["actor"], namespace_id=env["ns"]) for _ in range(65)]
        )
    async with desk(env) as client:
        history = (await client.get("/desk/overview?compact=true")).json()["conversations"]
        assert [(c["id"], c["title"]) for c in history] == [(oldest, "第一堂课的源码入口")]


@pytest.mark.asyncio
async def test_material_question_creates_separate_pinned_desk_turn(env, monkeypatch):
    app, actor = env["app"], env["actor"]
    source, material, _ = await publish_fixture(env)
    prior = app.conversations.create(actor)
    current = app.conversations.detail(actor, prior)
    retrieved = []
    retrieve = app.retrieval.retrieve

    async def record(actor, spec, *args, **kwargs):
        retrieved.append((spec.project_source_ids, spec.pinned_publication_ids))
        return await retrieve(actor, spec, *args, **kwargs)

    monkeypatch.setattr(app.retrieval, "retrieve", record)
    async with desk(env) as client:
        body = {
            "question": "解释所选材料",
            "request_id": "read-selection",
            "study_publication_id": material,
        }
        result = await client.post("/desk/messages", json=body)
        assert result.status_code == 202, result.text
        receipt = result.json()
        assert receipt["conversation_id"] != prior
        assert (await client.post("/desk/messages", json=body)).json()["turn_id"] == receipt[
            "turn_id"
        ]
        opened = (await client.get("/desk/conversations/" + receipt["conversation_id"])).json()
        assert opened["turns"][0]["status"] == "completed"
        assert opened["flow"]["status"]["project_context"]["source_id"] == source
        assert retrieved == [([source], [material])]
        mixed = await client.post(
            "/desk/messages", json={**body, "request_id": "mix", "conversation_id": prior}
        )
        assert mixed.status_code == 422
        assert app.conversations.detail(actor, prior) == current


@pytest.mark.asyncio
async def test_completed_course_question_can_reuse_original_turn_without_model(env, monkeypatch):
    from test_session_tutor_binding_v166 import accepted

    app, actor = env["app"], env["actor"]
    cid, value, _ = await accepted(env)
    original = app.conversations.submit_session(actor, cid, value)
    await app.execute(original["run_id"])
    monkeypatch.setattr(
        "careerforge.services.checker_evidence.checker_evidence_identity",
        lambda: {"implementation_hash": "changed"},
    )
    calls = len(env["model"].calls)
    async with desk(env) as client:
        result = await client.post(
            "/desk/messages",
            json={
                "question": value.question,
                "conversation_id": cid,
                "request_id": "course-repeat",
                "use_model": False,
            },
        )
        assert result.status_code == 202, result.text
        assert result.json()["reused_turn_id"] == original["turn_id"]
        assert result.json()["status"] == "completed"
        assert not result.json().get("run_id")
        assert len(env["model"].calls) == calls


@pytest.mark.asyncio
async def test_offline_topic_can_describe_how_a_mechanism_works(env):
    topic = "媒体文件如何分片，以及播放器怎么按时取到下一段"
    async with desk(env) as client:
        saved = await client.post(
            "/desk/messages", json={"question": "我想学习 " + topic + "。", "request_id": "topic"}
        )
        assert saved.status_code == 202, saved.text
        cid = saved.json()["conversation_id"]
        opened = (await client.get("/desk/conversations/" + cid)).json()
        assert opened["flow"]["status"]["target"] == topic
        assert opened["flow"]["status"]["milestone"] == "awaiting_goal_confirmation"
        practice = await client.post(
            "/desk/messages",
            json={"question": "开始练习", "conversation_id": cid, "request_id": "early-practice"},
        )
        assert "还没有学习计划" in practice.json()["reply"]
        assert "选择已审核材料" in practice.json()["reply"]
        assert not env["model"].calls
