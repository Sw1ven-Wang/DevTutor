import pytest
from test_desk_learning_flow import configured, send
from test_learning_intent import classifier
from test_local_web import desk

from careerforge.desk_projects import repository_question

URL = "https://github.com/earendil-works/pi"


@pytest.mark.parametrize(
    "question",
    [
        URL + "  学这个的架构",
        "请讲解 " + URL + " 的 agent 架构",
        URL + " 学这个项目的 agent 架构：请解释模块职责和核心调用流程，并给出源码引用。",
    ],
)
def test_explicit_project_and_question(question):
    assert repository_question(question, {}) == URL


@pytest.mark.parametrize("question", ["agent架构能力", "帮我讲解 Pi 这个项目的agent架构"])
def test_followup_recovers_caller_repository(question):
    context = {"history": [{"question": URL + " 学这个的架构"}]}
    assert repository_question(question, context) == URL
    assert repository_question(question, {"history": [{"question": "你好", "answer": URL}]}) is None


@pytest.mark.parametrize(
    "question",
    ["不要学习 " + URL, "请解释字符串 " + URL, URL, "讲解 https://github.com/a/b 和 " + URL],
)
def test_ambiguous_or_nonlearning_request_does_not_admit_build(question):
    assert repository_question(question, {}) is None


def test_changed_focus_cannot_start_old_project_build(env):
    from careerforge.desk_projects import prepare_project_question
    from careerforge.errors import DomainError

    cid = env["app"].conversations.create(env["actor"])
    with pytest.raises(DomainError) as error:
        prepare_project_question(
            env["app"],
            {
                "actor": env["actor"],
                "conversation_id": cid,
                "question": URL + " 学架构",
                "funding_id": env["funding"],
                "run_id": "test",
            },
            {"status_snapshot": {"focus_revision": 999}},
            URL,
        )
    assert error.value.code == "REVISION_CONFLICT"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("terminal", "project_state", "reply"),
    [
        ("failed", "needs_evidence", "请告诉我你最想弄懂的模块"),
        ("cancelled", "cancelled", "未启动后续讲解"),
    ],
)
async def test_failed_build_does_not_claim_question_answered(
    env, monkeypatch, terminal, project_state, reply
):
    import careerforge.desk_workflow as worker
    from careerforge.desk_projects import complete_project_question, prepare_project_question

    app = env["app"]
    cid = app.conversations.create(env["actor"])
    job = {
        "actor": env["actor"],
        "conversation_id": cid,
        "question": URL + " 学架构",
        "funding_id": env["funding"],
        "run_id": "test",
    }
    prepare_project_question(app, job, {"status_snapshot": {"focus_revision": 1}}, URL)

    async def failed(service, job, *, status_key="status"):
        job[status_key] = terminal

    monkeypatch.setattr(worker, "execute_desk_job", failed)
    await complete_project_question(app, job, lambda: None)
    assert job["status"] == terminal
    assert job["project_question"]["status"] == project_state
    assert reply in job["reply"]
    assert not job["project_question"].get("answer_turn_id")


def configure_review_outputs(env):
    original_complete = env["model"].complete

    async def complete(request):
        result = await original_complete(request)
        fields = (request.get("schema") or {}).get("properties", {})
        structured = dict(result.structured or {})
        for field, value in {
            "mechanism_edges": [],
            "evidence_read_requests": [],
            "relation_audit": {
                "confirmed_local_issue_indices": [],
                "topic_links": [],
                "facets": [],
            },
        }.items():
            if field in fields:
                structured[field] = value
        return result.model_copy(update={"structured": structured})

    env["model"].complete = complete


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("recognized", "malformed"),
    [("explain", False), ("start", False), ("discover", False), ("explain", True)],
)
async def test_project_question_builds_reviews_and_answers_in_same_conversation(
    env, recognized, malformed
):
    from careerforge.contracts import ModelOutput

    env["model"].overrides["query_rewriter"] = lambda request: ModelOutput(
        structured={
            "variants": ["tool dispatch"],
            "selected_topic_keys": [],
            "reason": "symbol_hint",
        },
        synthetic=True,
    )
    configured(env)
    classifier(env, recognized)
    configure_review_outputs(env)
    if malformed:
        valid = env["model"].complete
        corrections = []

        async def empty_candidate(request):
            result = await valid(request)
            if request["role"] == "analysis" and request.get("schema"):
                if "validation_errors" not in request["context"]:
                    return result.model_copy(update={"structured": {}})
                corrections.append(request["context"]["validation_errors"])
            return result

        env["model"].complete = empty_candidate
    seen = []
    snapshot = env["repos"].snapshot

    async def record(url, run_id, request_cap):
        seen.append(url)
        return await snapshot(url, run_id, request_cap)

    env["repos"].snapshot = record
    async with desk(env) as client:
        question = URL + " 学这个的架构"
        cid = None
        workflow = None
        if recognized == "explain" and not malformed:
            intro, initial = await send(client, "能否帮我学习某个项目")
            cid = intro["conversation_id"]
            workflow = initial["flow"]["status"]["workflow_id"]
            await send(client, URL + " 这个吧", cid)
            _, progress = await send(client, "查询学习进度", cid)
            assert progress["flow"]["status"]["workflow_id"] == workflow
            question = "从整体架构上讲一下"
        job, detail = await send(client, question, cid, expected_status="partially_succeeded")
        if workflow:
            assert detail["flow"]["status"]["workflow_id"] == workflow
        assert seen == [URL]
        from careerforge.models import AgentRun

        with env["app"].db.read() as db:
            root = db.get(AgentRun, detail["actions"][-1]["project_question"]["build_run_id"])
            assert root.input_manifest["auto_evidence_retry"] is True
            assert (
                root.input_manifest["repository_retry_contract"]
                == "single-repository-fixed-snapshot-retry-v1"
            )
        assert detail["flow"]["status"]["target"] == URL
        assert detail["flow"]["status"]["publication_count"] > 0
        assert detail["flow"]["status"]["milestone"] == "project_material_ready"
        if malformed:
            assert len(corrections) == 1
            assert corrections[0][0]["type"] == "missing"
        action = detail["actions"][-1]
        assert action["project_question"]["status"] == "answered", action
        assert detail["turns"][-1]["question"] == question
        assert not detail["flow"].get("plan"), "A project question must not silently create a plan"
        classifier(env, "explain")
        await send(client, "agent架构能力", job["conversation_id"])
        assert seen == [URL], "Bound project follow-up must not rebuild the same repository"


@pytest.mark.parametrize(
    "text",
    [
        "不要选 https://github.com/example/ledger 这个吧",
        "https://github.com/a/b 或者 https://github.com/c/d 这个吧",
        "请解释这句：能否帮我学习某个项目",
    ],
)
def test_project_intake_requires_an_unambiguous_choice(text):
    from careerforge.contracts_conversation_actions_v1 import DialogueMessage
    from careerforge.services.dialogue_routing import explicit_actions

    message = DialogueMessage(text=text, expected_focus_revision=1, idempotency_key="selection")
    assert explicit_actions(message) is None


@pytest.mark.asyncio
async def test_project_intake_survives_progress_and_builds_selected_repository(env):
    configured(env)
    configure_review_outputs(env)
    from test_session_plans_v166 import planner

    from careerforge.models import AgentRun

    planner(env)
    repository = "https://github.com/example/ledger"
    async with desk(env) as client:
        job, detail = await send(client, "能否帮我学习某个项目")
        cid = job["conversation_id"]
        status = detail["flow"]["status"]
        assert status["milestone"] == "awaiting_repository"
        workflow = status["workflow_id"]
        _, detail = await send(client, repository + " 这个吧", cid)
        assert detail["flow"]["status"]["target"] == repository
    async with desk(env) as client:
        for _ in range(3):
            progress, detail = await send(client, "查询学习进度", cid)
            assert repository in progress["reply"]
            assert detail["flow"]["status"]["workflow_id"] == workflow
            assert detail["flow"]["status"]["milestone"] == "awaiting_goal_confirmation"
        assert not env["model"].calls
        _, detail = await send(client, "搜项目并入库", cid, expected_status="partially_succeeded")
        status = detail["flow"]["status"]
        assert status["workflow_id"] == workflow and status["target"] == repository
        assert status["publication_count"] > 0
        assert detail["flow"]["plan"]["versions"]
        with env["app"].db.read() as db:
            roots = [db.get(AgentRun, rid) for rid in status["run_refs"]]
            assert [
                r.input_manifest["repository_url"] for r in roots if r.workflow == "knowledge_build"
            ] == [repository]
            assert all(r.workflow != "project_discovery" for r in roots)


@pytest.mark.asyncio
async def test_exhausted_analysis_budget_reports_terminal_build_with_pinned_source(
    env, monkeypatch
):
    from careerforge.services import investigation_context

    configured(env)
    monkeypatch.setattr(investigation_context, "MODEL_REQUEST_MAX_BYTES", 1_000)
    async with desk(env) as client:
        first, _ = await send(client, "能否帮我学习某个项目")
        cid = first["conversation_id"]
        await send(client, "https://github.com/example/ledger 这个吧", cid)
        _, detail = await send(client, "搜项目并入库", cid, expected_status="failed")
        status = detail["flow"]["status"]
        assert status["milestone"] == "build_incomplete"
        assert status["last_error_code"] == "MODEL_CONTEXT_LIMIT"
        assert status["build_repository"] == "example/ledger"
        assert len(status["source_ids"]) == 1
        assert not status["active_stages"]
        assert status["publication_count"] == 0
        progress, _ = await send(client, "查询学习进度", cid)
        assert "源码已固定" in progress["reply"]
        assert "补证重试" in progress["reply"]

        # Reproduce a scope change on an older conversation without losing its source.
        _, amended = await send(client, "补充 可观测性", cid)
        amended_status = amended["flow"]["status"]
        assert amended_status["workflow_id"] != status["workflow_id"]
        project = amended_status["project_context"]
        assert project["repository_url"] == "https://github.com/example/ledger"
        assert project["source_id"] == status["source_ids"][0]
        assert project["last_build"]["last_error_code"] == "MODEL_CONTEXT_LIMIT"

        _, recovered = await send(client, "切回上一次项目构建", cid)
        assert recovered["flow"]["status"]["workflow_id"] == status["workflow_id"]
        question, stable = await send(client, "补充证明", cid)
        assert "example/ledger" in question["reply"]
        assert "还是想新增一个学习主题" in question["reply"]
        assert stable["flow"]["status"]["workflow_id"] == status["workflow_id"]
        assert (
            stable["flow"]["status"]["focus_revision"]
            == recovered["flow"]["status"]["focus_revision"]
        )
        assert (
            repository_question(
                "按照你的节奏给我讲这个项目", {"status_snapshot": stable["flow"]["status"]}
            )
            == project["repository_url"]
        )

        classifier(env, "start")
        _, followup = await send(client, "按照你的节奏给我讲这个项目", cid)
        assert "你要继续学习的是 example/ledger" in followup["actions"][-1]["reply"]
        assert followup["flow"]["status"]["run_refs"] == status["run_refs"]

        # An older workflow may only have the acquisition receipt (no published materials).
        from careerforge.contracts import TurnInput
        from careerforge.models import Conversation, Turn

        app = env["app"]
        with app.db.transaction() as db:
            conv = db.get(Conversation, cid)
            conv.focus = {**conv.focus, "project_source_ids": []}
            revision = conv.revision
        turn = app.conversations.submit(
            env["actor"],
            cid,
            TurnInput(
                question="请定位 src/ledger.py",
                expected_revision=revision,
                idempotency_key="pinned-followup",
            ),
        )
        with app.db.read() as db:
            focus = db.get(Turn, turn["turn_id"]).focus
            assert (
                focus["project_source_ids"]
                == focus["source_path_source_ids"]
                == [project["source_id"]]
            )


@pytest.mark.parametrize(
    "question", ["从整体架构上讲一下", "请介绍核心模块职责", "执行流程是什么？"]
)
def test_implicit_overview_uses_current_project_only(question):
    active = {"status_snapshot": {"project_context": {"repository_url": URL}}}
    assert repository_question(question, active) == URL
    assert repository_question(question, {"history": [{"question": URL + " 学架构"}]}) is None
    assert repository_question("请介绍 Kafka 的整体架构", active) is None
    assert repository_question("不要讲整体架构", active) is None


@pytest.mark.asyncio
async def test_failed_project_review_keeps_specific_receipt_and_saved_source(env):
    from careerforge.errors import DomainError

    configured(env)
    classifier(env, "explain")
    configure_review_outputs(env)
    original = env["model"].complete

    async def uncertain_review(request):
        if request["role"] == "reviewer" and not request.get("tools"):
            raise DomainError("MODEL_RESULT_UNCERTAIN", "offline uncertain receipt")
        return await original(request)

    env["model"].complete = uncertain_review
    async with desk(env) as client:
        _, detail = await send(client, URL + " 学架构", expected_status="failed")
        action = detail["actions"][-1]
        assert "MODEL_RESULT_UNCERTAIN" in action["project_question"]["failure_codes"]
        assert "MODEL_RESULT_UNCERTAIN" not in action["reply"]
        assert "重新发送刚才的问题" in action["reply"]
        assert "review (failed)" not in action["reply"]
        source = detail["flow"]["status"]["project_context"]["source_id"]
        assert source

        _, retried = await send(
            client, URL + " 学架构", action["conversation_id"], expected_status="failed"
        )
        repeat = retried["actions"][-1]
        assert repeat["project_question"]["repeated_question"]
        assert retried["flow"]["status"]["project_context"]["source_id"] == source
        assert "指出一个文件和函数" in repeat["reply"]
        assert "重新发送" not in repeat["reply"]
        assert "MODEL_RESULT_UNCERTAIN" not in repeat["reply"]
        compact = (
            await client.get("/desk/messages/" + repeat["request_id"], params={"compact": True})
        ).json()["job"]
        assert (
            compact["project_question"]["repeated_question"]
            and compact["workflow_id"] == repeat["workflow_id"]
        )

        # A retry must resume the original tutoring question once review is available.
        from careerforge.contracts import ModelOutput

        env["model"].overrides["query_rewriter"] = lambda _: ModelOutput(
            structured={
                "variants": ["tool dispatch"],
                "selected_topic_keys": [],
                "reason": "symbol_hint",
            },
            synthetic=True,
        )
        env["model"].complete = original
        _, recovered = await send(
            client,
            URL + " 学架构",
            action["conversation_id"],
            expected_status="partially_succeeded",
        )
        completed = recovered["actions"][-1]["project_question"]
        assert completed["status"] == "answered"
        assert completed["source_ids"] == [source]
        assert recovered["turns"][-1]["question"] == URL + " 学架构"


def test_same_project_question_cannot_start_fourth_build(env):
    from careerforge.desk_projects import prepare_project_question
    from careerforge.errors import DomainError
    from careerforge.models import AgentRun

    app, actor = env["app"], env["actor"]
    cid = app.conversations.create(actor)
    for attempt in range(4):
        job = {
            "actor": actor,
            "conversation_id": cid,
            "funding_id": env["funding"],
            "run_id": str(attempt),
            "question": URL + " 学架构",
        }
        context = {"status_snapshot": app.workflows.status(actor, cid)}
        if attempt == 3:
            with pytest.raises(DomainError, match="尝试三次"):
                prepare_project_question(app, job, context, URL)
        else:
            assert prepare_project_question(app, job, context, URL)
            with app.db.transaction() as db:
                db.get(AgentRun, job["project_question"]["build_run_id"]).status = "failed"


@pytest.mark.parametrize("request_text", ["我要学习这个项目", "帮我学一下这个仓库"])
def test_starter_scopes_one_example_and_preserves_specific_questions(request_text):
    from careerforge.desk_projects import project_research_scope

    starter, dimensions = project_research_scope(URL + "，" + request_text)
    assert dimensions == []
    assert "具体行号" in starter
    specific = URL + "，" + request_text + "，请说明请求如何重试"
    question, dimensions = project_research_scope(specific)
    assert question == specific
    assert "call_flow" in dimensions


def test_starter_admits_bounded_build_and_keeps_original_question(env):
    from careerforge.desk_projects import prepare_project_question
    from careerforge.models import AgentRun

    app, actor = env["app"], env["actor"]
    cid = app.conversations.create(actor)
    question = URL + "，我要学习这个项目"
    job = {
        "actor": actor,
        "conversation_id": cid,
        "funding_id": env["funding"],
        "run_id": "starter",
        "question": question,
    }
    assert prepare_project_question(app, job, {"status_snapshot": {"focus_revision": 1}}, URL)
    project = job["project_question"]
    assert project["starter_lesson"] and project["question"] == question
    with app.db.read() as db:
        manifest = db.get(AgentRun, project["build_run_id"]).input_manifest
        assert not manifest.get("auto_evidence_retry")
        assert not manifest["required_dimensions"]
        assert manifest["research_scope"] == "focused"
