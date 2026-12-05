import asyncio
import threading

import pytest
from conftest import publish_fixture
from test_desk_learning_flow import configured, send
from test_local_web import desk
from test_session_plans_v166 import planner

from careerforge.contracts import ModelOutput
from careerforge.learning_intent import fuse, local_lanes


def classifier(env, intent, secondary=(), confidence=0.98):
    original = env["model"].complete
    seen = []

    async def complete(request):
        if "secondary" in (request.get("schema") or {}).get("properties", {}):
            seen.append(request["context"])
            return ModelOutput(
                structured={
                    "intent": intent,
                    "confidence": confidence,
                    "secondary": list(secondary),
                    "reasoning": "结合历史识别当前意图",
                },
                synthetic=True,
            )
        return await original(request)

    env["model"].complete = complete
    return seen


@pytest.mark.parametrize(
    "confidence,secondary,expected",
    [
        (0.98, ["practice"], ["reexplain", "practice"]),
        (0.3, [], ["unknown"]),
        (0.98, ["advance"], ["unknown"]),
        (0.98, [], ["reexplain"]),
    ],
)
def test_fusion_uncertainty_and_bounded_compound(confidence, secondary, expected):
    a, b = local_lanes("刚才那个我还不懂，换个方式讲，然后给我一道题")
    result = fuse(
        {
            "intent": "reexplain",
            "confidence": confidence,
            "secondary": secondary,
            "reasoning": "test",
        },
        a,
        b,
    )
    assert result["intents"] == expected
    assert result["sources"]["similarity"]["kind"] == "local_character_hash"


@pytest.mark.asyncio
async def test_semantic_reexplain_then_real_practice(env):
    _, pid, _ = await publish_fixture(env)
    planner(env)
    configured(env)
    async with desk(env) as client:
        job, d = await send(client, "使用材料生成计划", publication_ids=[pid])
        cid = job["conversation_id"]
        version = d["flow"]["plan"]["versions"][-1]["version_id"]
        await send(client, "确认学习计划", cid, confirm_version=version)
        seen = classifier(env, "reexplain", ["practice"])
        job, d = await send(client, "刚才那个我还不懂，换个方式讲，然后给我一道题", cid)
        assert d["flow"]["activity"] and d["flow"]["attempt"]
        action = d["actions"][-1]
        assert action["routing"]["intents"] == ["reexplain", "practice"]
        assert [s["status"] for s in action["steps"]] == ["completed", "completed"]
        assert len(d["turns"]) == 2
        assert seen[0]["teaching_history"]
        assert seen[0]["status_snapshot"]["workflow_id"]
        assert seen[0]["plan"]["active_version_id"] == version
        assert "当前模块的已审核源码" in d["turns"][-1]["question"]
        assert "给我一道题" not in d["turns"][-1]["question"]


@pytest.mark.asyncio
@pytest.mark.parametrize("intent", ["confirm_plan", "submit_answer", "advance", "unknown"])
async def test_inferred_consent_never_executes_mutations(env, intent):
    configured(env)
    classifier(env, intent)
    async with desk(env) as client:
        _, d = await send(client, "那就按你刚才说的办吧")
        assert not d["turns"]
        assert not d["flow"].get("plan")
        assert not d["flow"].get("attempt")
        assert d["actions"][-1]["reply"]
        assert not d["actions"][-1].get("steps")


@pytest.mark.asyncio
async def test_semantic_compound_stops_without_accepted_plan(env):
    configured(env)
    classifier(env, "reexplain", ["practice"])
    async with desk(env) as client:
        _, d = await send(client, "刚才那个我没懂，换个方式讲，然后出一道题")
        assert not d["flow"].get("attempt")
        assert d["actions"][-1]["steps"][-1]["status"] in {"blocked", "completed"}


@pytest.mark.asyncio
async def test_focus_change_during_recognition_blocks_old_actions(env):
    configured(env)
    classifier(env, "practice")
    original = env["model"].complete
    release = threading.Event()
    started = threading.Event()

    async def delayed(request):
        if "secondary" in (request.get("schema") or {}).get("properties", {}):
            started.set()
            await asyncio.to_thread(release.wait, 15)
        return await original(request)

    env["model"].complete = delayed
    async with desk(env) as client:
        response = await client.post(
            "/desk/messages",
            json={"question": "考考我之前学的东西", "request_id": "slow-intent", "use_model": True},
        )
        assert response.status_code == 202
        cid = response.json()["conversation_id"]
        try:
            for _ in range(100):
                if started.is_set():
                    break
                await asyncio.sleep(0.05)
            assert started.is_set()
            changed = await client.post(
                "/desk/messages",
                json={
                    "question": "我想学习 Python",
                    "conversation_id": cid,
                    "request_id": "change-focus",
                },
            )
            assert changed.status_code == 202, changed.text
        finally:
            release.set()
        for _ in range(100):
            d = (await client.get("/desk/conversations/" + cid)).json()
            a = next(a for a in d["actions"] if a["question"] == "考考我之前学的东西")
            if a["status"] != "running":
                break
            await asyncio.sleep(0.05)
        assert "焦点已改变" in a["reply"]
        assert not d["flow"].get("attempt")


@pytest.mark.asyncio
@pytest.mark.parametrize("quote_matches", [True, False])
async def test_personal_role_intake_binds_original_scope_and_repository(env, quote_matches):
    from test_desk_projects import configure_review_outputs
    from test_dialogue_workflow_e2e import configure_grouped_extraction

    configured(env)
    configure_grouped_extraction(env)
    configure_review_outputs(env)
    planner(env)
    question = "我应聘的数据维护职位写着熟悉 Python 或 Java，Redis 优先，不要求模型微调。请据此建立我的学习目标。"
    original = env["model"].complete

    async def complete(request):
        if "secondary" in (request.get("schema") or {}).get("properties", {}):
            return ModelOutput(
                structured={
                    "intent": "import_jd",
                    "confidence": 0.99,
                    "secondary": [],
                    "requirement_quote": "熟悉 Python 或 Java"
                    if quote_matches
                    else "虚构的岗位要求",
                    "reasoning": "这是用户本人的目标",
                },
                synthetic=True,
            )
        return await original(request)

    env["model"].complete = complete
    async with desk(env) as client:
        job, detail = await send(client, question)
        view = detail["flow"]["status"]
        if not quote_matches:
            assert not view["goal_version_id"]
            return
        assert view["source_jd_revision_id"] and view["goal_version_id"]
        cid = job["conversation_id"]
        classifier(env, "explain")
        _, saved = await send(client, "请分析 https://github.com/example/datastore 的源码", cid)
        assert saved["flow"]["status"]["milestone"] == view["milestone"]
        _, selected = await send(client, "/language Java", cid)
        after = selected["flow"]["status"]
        assert after["goal_version_id"] == view["goal_version_id"]
        assert after["workflow_id"] == view["workflow_id"]
        assert after["target"] == "https://github.com/example/datastore"
        from sqlalchemy import select

        from careerforge.models import AgentRun

        _, built = await send(client, "确认目标", cid)
        assert built["flow"]["status"]["waiting_user_action"] == "select_compatible_material"
        assert "尚未生成计划" in built["actions"][-1]["reply"]
        with env["app"].db.read() as db:
            build = db.scalars(select(AgentRun).where(AgentRun.workflow == "knowledge_build")).one()
            assert build.input_manifest["goal_version_id"] == view["goal_version_id"]
            assert build.input_manifest["repository_url"] == after["target"]
            assert "熟悉 Python 或 Java" in build.input_manifest["question"]
            assert build.input_manifest["auto_evidence_retry"] is True
        assert after["milestone"] == "awaiting_goal_confirmation"
        _, replacement = await send(client, "https://github.com/example/java-storage", cid)
        bound = replacement["flow"]["status"]
        assert bound["workflow_id"] != after["workflow_id"]
        assert bound["goal_version_id"] == after["goal_version_id"]
        assert bound["target"] == "https://github.com/example/java-storage"
        assert bound["language_profile"]["backend_languages"] == ["java"]
        assert bound["milestone"] == "awaiting_goal_confirmation"


@pytest.mark.asyncio
async def test_applied_guidance_is_private_coaching_separate_from_teaching(env):
    _, pid, _ = await publish_fixture(env)
    configured(env)
    planner(env)
    async with desk(env) as client:
        job, detail = await send(client, "使用材料生成计划", publication_ids=[pid])
        cid = job["conversation_id"]
        version = detail["flow"]["plan"]["versions"][-1]["version_id"]
        await send(client, "确认学习计划", cid, confirm_version=version)
        classifier(env, "explain", ["chat"])
        seen = []

        def advice(request):
            seen.append(request["context"])
            return ModelOutput(
                structured={"reply": "先在样本上验证输入格式，再决定是否迁移。"}, synthetic=True
            )

        env["model"].overrides["coordinator"] = advice
        _, detail = await send(
            client, "解释模块怎样接收输入，再给我一个迁移前可以执行的验证步骤。", cid
        )
        assert detail["turns"] and seen
        assert "先在样本上验证" in detail["actions"][-1]["reply"]
        assert "evidence_pack" not in seen[-1]
        assert detail["flow"]["status"]["publication_count"] == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "question", ["再解释一下上面那段代码", "刚才那个我还不懂，换个方式讲", "你刚刚说的什么意思"]
)
async def test_rephrasing_a_lesson_keeps_the_same_evidence_scope(env, monkeypatch, question):
    import json
    from types import SimpleNamespace

    from careerforge.desk_workflow import recover_desk_job
    from careerforge.learning_intent import teaching_context
    from careerforge.services.dependencies import invalidate

    source, _, _ = await publish_fixture(env)
    configured(env)
    async with desk(env) as client:
        initial, detail = await send(
            client, "请讲解 Tool Calling 返回值示例", agent="tutor", source_ids=[source]
        )
        cid = initial["conversation_id"]
        lesson = detail["turns"][-1]
        block = next(
            e["payload"]["content"]
            for e in lesson["events"]
            if e["type"] == "answer.block.validated"
            and e["payload"]["content"]["kind"] == "repository_fact"
        )
        seen = classifier(env, "reexplain")
        supplements = []

        async def observe_supplement(service, job, persist):
            supplements.append(job["request_id"])

        monkeypatch.setattr("careerforge.desk_gaps.supplement_desk_question", observe_supplement)
        request, after = await send(client, question, cid)
        job = (await client.get("/desk/messages/" + request["request_id"])).json()["job"]
        assert job["reviewed_only"] and not supplements
        journal = env["app"].settings.state_dir / "web-jobs.json"
        persisted = json.loads(journal.read_text())["message:" + request["request_id"]]
        persisted["status"] = "running"
        recover_desk_job(env["app"], persisted)
        assert (
            persisted["status"] == "completed" and persisted["turn_id"] == after["turns"][-1]["id"]
        )
        assert len(after["turns"]) == len(detail["turns"]) + 1
        assert block["citations"][0]["path"] in after["turns"][-1]["question"]
        if seen:
            prior = seen[0]["teaching_history"][-1]
            assert prior["turn_id"] == lesson["id"] and prior["reviewed_excerpts"]
            assert block["text"][:12] in " ".join(prior["reviewed_excerpts"])
            assert any(h["question"] == initial["question"] for h in seen[0]["history"])
        elif question.startswith("刚才那个"):
            pytest.fail("The paraphrase must exercise the model-classified route")
        with env["app"].db.transaction() as db:
            invalidate(db, env["actor"], source, "revoked", "removed")
        run = SimpleNamespace(
            principal_id=env["actor"],
            input_manifest={
                "conversation_id": cid,
                "context": {"teaching_history": [{"turn_id": lesson["id"]}]},
            },
        )
        context, deps = teaching_context(env["app"], run)
        assert not deps
        assert all("reviewed_excerpts" not in h for h in context["teaching_history"])
