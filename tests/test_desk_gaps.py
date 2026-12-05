"""Desk integration admission tests; synthetic fixtures do not assert real answers."""

from datetime import timedelta

import pytest
from conftest import publish_fixture
from sqlalchemy import select
from test_gap_schedule_v166 import gap_fixture, no_calls

from careerforge.desk_gaps import supplement_desk_question
from careerforge.models import AgentRun, Conversation, FundingAgreement, KnowledgeGap, Turn
from careerforge.util import now


@pytest.mark.asyncio
async def test_gap_reanswer_retrieves_new_topic_despite_old_module_tags(env, monkeypatch):
    from careerforge.contracts import TurnInput

    source, publication, build_id = await publish_fixture(env)
    app, actor = env["app"], env["actor"]
    cid = app.conversations.create(actor)
    captured = []
    retrieve = app.retrieval.retrieve

    async def observe(actor, spec, *args, **kwargs):
        result = await retrieve(actor, spec, *args, **kwargs)
        captured.append((spec, result))
        return result

    monkeypatch.setattr(app.retrieval, "retrieve", observe)
    # Synthetic service binding tests retrieval plumbing, not publication approval.
    outcome = app.conversations.submit_gap_reanswer(
        actor,
        cid,
        TurnInput(
            question="Tool Calling 返回值示例",
            expected_revision=1,
            funding_id=env["funding"],
            idempotency_key="synthetic-gap-reanswer",
        ),
        {
            "source_id": source,
            "publication_ids": [publication],
            "topic_keys": ["rag.rerank"],
            "build_run_id": build_id,
        },
    )
    await app.execute(outcome["run_id"])
    assert captured
    spec, result = captured[0]
    assert spec.pinned_publication_ids == [publication]
    assert spec.project_source_ids == [source]
    assert spec.topic_keys == []
    assert result["knowledge_units"]


def test_analysis_wire_schema_enforces_frozen_unit_budget():
    from careerforge.contracts_research_v163 import ResearchAnalysisOutput
    from careerforge.services.build import BuildService

    schema = BuildService._analysis_schema(
        [], ResearchAnalysisOutput, max_units=1, required_dimensions=[]
    )
    assert schema["properties"]["units"]["maxItems"] == 1
    assert schema["$defs"]["ResearchCoverageDraft"]["properties"]["dimensions"]["maxItems"] == 0


@pytest.mark.parametrize(
    "text",
    [
        "我想学习 cognee 的 RRF 排名融合是怎么实现的。",
        "请分析 https://github.com/topoteretes/cognee 中 add 如何实现文档导入",
    ],
)
def test_implementation_question_is_not_a_goal_command(text):
    from careerforge.contracts_conversation_actions_v1 import DialogueMessage
    from careerforge.services.dialogue_routing import explicit_actions

    assert (
        explicit_actions(
            DialogueMessage(text=text, expected_focus_revision=1, idempotency_key="route")
        )
        is None
    )


def origin(env):
    gap, tid, source = gap_fixture(env, question="Explain the missing implementation exactly")
    app = env["app"]
    rid = app.runtime.create(
        env["actor"], env["ns"], env["funding"], "chat", {}, 8, "original-desk-question"
    )
    with app.db.transaction() as db:
        funding = db.get(FundingAgreement, env["funding"])
        funding.call_cap = 80
        funding.expires_at = now() + timedelta(hours=2)
        turn = db.get(Turn, tid)
        turn.run_id = rid
        conv = db.get(Conversation, turn.conversation_id)
        conv.revision = turn.focus_revision + 1
        cid = conv.id
    no_calls(env)
    return (
        gap,
        tid,
        source,
        {
            "actor": env["actor"],
            "funding_id": env["funding"],
            "conversation_id": cid,
            "status": "completed",
        },
    )


@pytest.mark.asyncio
async def test_desk_schedules_exact_gap_once_and_preserves_source(env, monkeypatch):
    gap, tid, source, job = origin(env)

    async def admission_only(*args, **kwargs):
        pass

    monkeypatch.setattr("careerforge.desk_workflow.execute_desk_job", admission_only)
    monkeypatch.setattr("careerforge.desk_gaps.process_auto_gap", lambda *a: None)
    await supplement_desk_question(env["app"], job)
    await supplement_desk_question(env["app"], job)
    with env["app"].db.read() as db:
        builds = list(db.scalars(select(AgentRun).where(AgentRun.workflow == "knowledge_build")))
        assert len(builds) == 1
        contract = builds[0].input_manifest["gap_schedule"]
        assert contract["origin"]["turn_id"] == tid
        assert contract["selected_source_id"] == source
        assert contract["request"]["auto_reanswer"] is True
        grant = db.get(FundingAgreement, job["funding_id"])
        assert grant.call_cap - grant.calls_consumed - grant.calls_held >= 24
        assert builds[0].input_manifest["question"] == "Explain the missing implementation exactly"
    assert "不代表整个项目没有" in job["reply"]


@pytest.mark.asyncio
async def test_cancelled_supplement_stops_before_reanswer(env, monkeypatch):
    _, _, _, job = origin(env)

    async def cancelled(service, job, *, status_key):
        job[status_key] = "cancelled"

    monkeypatch.setattr("careerforge.desk_workflow.execute_desk_job", cancelled)
    monkeypatch.setattr(
        "careerforge.desk_gaps.process_auto_gap", lambda *args: pytest.fail("Unexpected reanswer")
    )
    await supplement_desk_question(env["app"], job)
    assert job["status"] == job["gap_supplement"]["status"] == "cancelled"


@pytest.mark.asyncio
@pytest.mark.parametrize("fence", ["ambiguous", "stale", "foreign_grant", "reanswer"])
async def test_desk_does_not_expand_scope_or_loop(env, fence):
    gap, tid, source, job = origin(env)
    with env["app"].db.transaction() as db:
        if fence == "ambiguous":
            db.get(KnowledgeGap, gap).source_ids = [source, "other"]
        elif fence == "stale":
            db.get(Conversation, job["conversation_id"]).revision += 1
        elif fence == "reanswer":
            db.get(Turn, tid).focus = {"gap_reanswer": {"gap_id": gap}}
        else:
            job["funding_id"] = "another-grant"
    await supplement_desk_question(env["app"], job)
    with env["app"].db.read() as db:
        assert db.get(KnowledgeGap, gap).build_run_id is None


@pytest.mark.asyncio
async def test_gap_reanswer_keeps_prior_and_new_same_source_evidence(env, monkeypatch):
    from careerforge.contracts import TurnInput

    source, prior, _ = await publish_fixture(env)
    source2, fresh, build_id = await publish_fixture(env, key="fresh-gap")
    assert source2 == source
    app = env["app"]
    captured = []
    retrieve = app.retrieval.retrieve

    async def observe(actor, spec, *args, **kwargs):
        captured.append(spec)
        return await retrieve(actor, spec, *args, **kwargs)

    monkeypatch.setattr(app.retrieval, "retrieve", observe)
    cid = app.conversations.create(env["actor"])
    outcome = app.conversations.submit_gap_reanswer(
        env["actor"],
        cid,
        TurnInput(
            question="Tool Calling 返回值示例",
            expected_revision=1,
            funding_id=env["funding"],
            idempotency_key="cumulative-gap",
        ),
        {
            "source_id": source,
            "publication_ids": [fresh],
            "evidence_publication_ids": sorted({prior, fresh}),
            "topic_keys": [],
            "build_run_id": build_id,
        },
    )
    await app.execute(outcome["run_id"])
    assert captured[0].pinned_publication_ids == sorted({prior, fresh})
    assert captured[0].project_source_ids == [source]


@pytest.mark.asyncio
async def test_ranked_gap_reanswer_checks_fresh_fact_without_an_extra_draft(env, monkeypatch):
    from careerforge.contracts import TurnInput
    from careerforge.services.question_coverage import QUESTION_COVERAGE_CONTRACT

    source, publication, build = await publish_fixture(env, repository="fixtures/dispatch")
    app, actor = env["app"], env["actor"]
    cid = app.conversations.create(actor)

    async def rank(actor, spec, packs, run, prefix, **kwargs):
        fid = packs[publication]["facts"][0]["fact_atom_id"]
        return {
            "contract": QUESTION_COVERAGE_CONTRACT,
            "status": "model_proposed",
            "preferred_fact_ids": [fid],
            "required_fact_ids": [fid],
            "groups": [{"question_part": "dispatch", "fact_ids": [fid]}],
        }

    monkeypatch.setattr(app.retrieval, "_question_fact_proposal", rank)
    original = env["model"].complete

    async def complete(request):
        response = await original(request)
        if (request.get("schema") or {}).get("title") == "ConnectionAspectCheck":
            response.structured.update(
                connection_status="incomplete", missing_connections=["后续消费点"]
            )
        return response

    monkeypatch.setattr(env["model"], "complete", complete)
    env["model"].calls.clear()
    outcome = app.conversations.submit_gap_reanswer(
        actor,
        cid,
        TurnInput(
            question="Tool Calling 如何返回？结果如何进入下一步？",
            expected_revision=1,
            funding_id=env["funding"],
            idempotency_key="extract-and-check",
        ),
        {
            "source_id": source,
            "publication_ids": [publication],
            "topic_keys": ["agent.tool_calling"],
            "build_run_id": build,
        },
    )
    await app.execute(outcome["run_id"])
    result = app.runtime.stage(outcome["run_id"], "result")
    assert result and result["answer_coverage_status"] == "partial"
    assert "后续消费点" in result["unsupported_aspects"]
    calls = env["model"].calls
    assert not any(r["role"] == "tutor" for r in calls)
    checked = [r for r in calls if "proposed_block" in r["context"]]
    assert (
        len(checked) == 1 and checked[0]["context"]["proposed_block"]["transformation"] == "exact"
    )
    assert sum(r.get("schema", {}).get("title") == "ConnectionAspectCheck" for r in calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("remaining,expected_build_cap", [(37, 15), (26, 15), (25, None)])
async def test_supplement_respects_remaining_message_budget(
    env, monkeypatch, remaining, expected_build_cap
):
    gap, _, _, job = origin(env)
    app = env["app"]
    with app.db.transaction() as db:
        grant = db.get(FundingAgreement, job["funding_id"])
        grant.call_cap = grant.calls_consumed + grant.calls_held + remaining

    async def admission_only(*args, **kwargs):
        pass

    monkeypatch.setattr("careerforge.desk_workflow.execute_desk_job", admission_only)
    monkeypatch.setattr("careerforge.desk_gaps.process_auto_gap", lambda *args: None)
    await supplement_desk_question(app, job)
    with app.db.read() as db:
        build_id = db.get(KnowledgeGap, gap).build_run_id
        if expected_build_cap is None:
            assert build_id is None
            assert job["gap_supplement"]["reason"] == "insufficient_retry_budget"
        else:
            build = db.get(AgentRun, build_id)
            assert build.call_cap == expected_build_cap


@pytest.mark.asyncio
async def test_acceptance_with_delivered_lesson_keeps_gap_without_starting_research(
    env, monkeypatch
):
    gap, _, _, job = origin(env)
    job["action_receipts"] = [{"action_type": "accept_plan", "status": "applied"}]
    monkeypatch.setattr("careerforge.desk_workflow.lesson_delivered", lambda *args: True)
    await supplement_desk_question(env["app"], job)
    with env["app"].db.read() as db:
        assert db.get(KnowledgeGap, gap).build_run_id is None
    assert "gap_supplement" not in job


def test_repeated_turns_cannot_reopen_automatic_research(env):
    from test_gap_schedule_v166 import schedule

    from careerforge.errors import DomainError

    gap, tid, source, job = origin(env)
    app = env["app"]

    def admit(identifier):
        return schedule(env, identifier, source, auto_reanswer=True, desk_supplement=True)

    def another(question):
        with app.db.transaction() as db:
            parent = db.get(Turn, tid)
            turn = Turn(
                conversation_id=job["conversation_id"],
                question=question,
                focus_revision=1,
                focus=parent.focus,
                policy_versions={},
                status="completed",
                idempotency_key=question,
            )
            db.add(turn)
            db.flush()
            new = KnowledgeGap(
                principal_id=job["actor"],
                namespace_id=env["ns"],
                turn_id=turn.id,
                source_ids=[source],
                topic_keys=[],
                reason_codes=["no_relevant_reviewed_evidence"],
            )
            db.add(new)
            db.flush()
            return new.id

    with app.db.transaction() as db:
        db.get(FundingAgreement, job["funding_id"]).expires_at = now() + timedelta(hours=6)
    first = admit(gap)
    assert admit(gap)["run_id"] == first["run_id"]
    with pytest.raises(DomainError, match="补读过一次"):
        admit(another("  Explain the missing implementation exactly？"))
    admit(another("Where does decoding begin?"))
    admit(another("Where is the buffer consumed?"))
    refused = another("Describe the pipeline another way")
    with pytest.raises(DomainError, match="三次自动补读"):
        admit(refused)
    with app.db.read() as db:
        assert db.get(KnowledgeGap, refused).build_run_id is None
