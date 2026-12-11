"""Synthetic allocation/authority regressions; live quality is verified separately."""

from types import SimpleNamespace

import pytest
from test_bounded_fact_evidence_v166 import pack

from careerforge.contracts import AnswerPart
from careerforge.contracts_streaming_ext import RelevantSemanticCheck
from careerforge.errors import DomainError
from careerforge.services.answer_completion import AnswerCompletionMixin
from careerforge.services.answer_relevance import RelevantAnswerMixin
from careerforge.services.bounded_evidence import byte_size, select_bounded_facts
from careerforge.services.question_coverage import (
    QUESTION_COVERAGE_CONTRACT,
    FactCoverageGroup,
    interleave_groups,
    needs_coverage_selection,
)


def test_subquestions_get_a_representative_before_background_additions():
    groups = [
        FactCoverageGroup(question_part="rank", fact_ids=["fusion", "weights"]),
        FactCoverageGroup(question_part="clip", fact_ids=["finalize", "prioritize"]),
        FactCoverageGroup(question_part="external guarantee", fact_ids=[]),
    ]
    ordered, required = interleave_groups(groups)
    assert ordered == ["fusion", "finalize", "weights", "prioritize"]
    assert required == ["fusion", "finalize"]
    assert groups[-1].fact_ids == []


@pytest.mark.parametrize(
    "question",
    [
        "https://github.com/earendil-works/pi   我要学这个的架构",
        "Explain this project's architecture",
        "讲解这个系统的整体设计",
    ],
)
def test_single_architecture_question_needs_semantic_coverage(question):
    assert needs_coverage_selection(question)


def test_repository_url_alone_does_not_trigger_architecture_coverage():
    assert not needs_coverage_selection("https://github.com/example/architecture 请定位 parse 函数")


def test_new_completion_gap_names_missing_requirements_without_rewriting_legacy_text():
    service = SimpleNamespace(action=lambda key, reasons: {"kind": "evidence_gap"})
    assessment = {
        "append_gap": True,
        "status": "partial",
        "gap_category": "evidence",
        "reason_codes": ["incomplete"],
        "binding_hash": "hash",
        "binding": {},
        "unsupported_aspects": ["CrossEncoder 是否使用"],
    }
    old = AnswerCompletionMixin._completion_gap(service, assessment)
    assert "CrossEncoder" not in old["text"]
    assessment["binding"]["question_coverage_contract"] = QUESTION_COVERAGE_CONTRACT
    new = AnswerCompletionMixin._completion_gap(service, assessment)
    assert "CrossEncoder 是否使用" in new["text"]
    assert "不表示项目没有" in new["text"]


def allocate(value, support, **extra):
    return select_bounded_facts(
        {"p": value},
        {"p": support},
        question="Alpha circuit",
        variants=["Alpha circuit"],
        limit=12000,
        per_project_limit=1,
        max_project_samples=1,
        selection_manifest_id="test-selection",
        **extra,
    )


def test_semantic_preference_recovers_a_nonlexical_fact_without_trimming_its_support():
    value, support = pack("p")
    units, trace = allocate(
        value,
        support,
        coverage_contract=QUESTION_COVERAGE_CONTRACT,
        preferred_fact_ids=["p-b", "p-a"],
    )
    assert {f["fact_atom_id"] for f in units[0]["facts"]} == {"p-a", "p-b"}
    assert trace["facts_approved"] is False
    assert trace["selected_bytes"] == sum(byte_size(u) for u in units) <= 12000
    assert {c["citation_id"] for c in units[0]["citations"]} == {"p-e0", "p-e1", "p-e2"}
    assert trace["units"][0]["fact_support"]["p-a"]["counterevidence_refs"] == ["p-e2"]
    legacy, _ = allocate(value, support)
    assert "p-b" not in {f["fact_atom_id"] for u in legacy for f in u["facts"]}


@pytest.mark.parametrize("ids", [["foreign"], ["p-a", "p-a"]])
def test_model_preferences_cannot_widen_fact_identity_scope(ids):
    value, support = pack("p")
    with pytest.raises(DomainError):
        allocate(
            value, support, coverage_contract=QUESTION_COVERAGE_CONTRACT, preferred_fact_ids=ids
        )


def test_preference_does_not_override_the_original_zero_byte_budget():
    value, support = pack("p")
    units, _ = select_bounded_facts(
        {"p": value},
        {"p": support},
        question="Alpha",
        variants=[],
        limit=0,
        per_project_limit=1,
        max_project_samples=1,
        selection_manifest_id="test",
        coverage_contract=QUESTION_COVERAGE_CONTRACT,
        preferred_fact_ids=["p-a"],
    )
    assert units == []
    assert needs_coverage_selection("A是什么？B如何工作？")
    assert not needs_coverage_selection("A是什么？")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "relevant,contract,kind",
    [(True, True, "repository_fact"), (True, False, "evidence_gap"), (False, True, "evidence_gap")],
)
async def test_partial_fact_requires_independent_relevance_and_preserves_legacy_behavior(
    relevant, contract, kind
):
    value, _ = pack("p")
    value["facts"] = value["facts"][:1]

    async def check(*args, strict=False):
        assert not strict
        return RelevantSemanticCheck(
            evidence_relevant=relevant,
            supported=True,
            conditions_preserved=True,
            quantifiers_preserved=True,
            no_new_project_facts=True,
            reasons=[],
        )

    service = SimpleNamespace(
        _fresh_unit=lambda actor, unit, fid: unit,
        _check_relevance=check,
        _citation_review_enabled=lambda _run: False,
        action=lambda action, details: {"kind": "evidence_gap", "details": details},
    )
    block = AnswerPart(
        kind="evidence_gap",
        text="Untrusted model gap text",
        fact_atom_ids=["p-a"],
        publication_ids=["p"],
        conditions=value["facts"][0]["conditions"],
        transformation="paraphrase",
    )
    result = await RelevantAnswerMixin._guard_relevant_block(
        service,
        "owner",
        "Alpha?",
        block,
        [value],
        {},
        ("run", 1, "worker"),
        "check",
        scope_focus={"question_coverage_contract": QUESTION_COVERAGE_CONTRACT} if contract else {},
    )
    assert result["kind"] == kind
    if kind == "repository_fact":
        assert result["text"] == value["facts"][0]["text"]
        assert result["conditions"] == value["facts"][0]["conditions"]
        assert result["citations"] == value["citations"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault", ["optional_timeout", "invalid_fact_id", "complementary", "invalid_kind"]
)
async def test_funded_answer_survives_optional_failures_without_trusting_invalid_text(env, fault):
    from conftest import publish_fixture
    from sqlalchemy import select

    from careerforge.contracts import ModelOutput, TurnInput
    from careerforge.models import AgentRun, ModelReceipt

    app, actor = env["app"], env["actor"]
    for key in ("grain", "warehouse"):
        await publish_fixture(env, key=key, repository="fixtures/" + key)
    model = env["model"]
    native = model.complete
    proposals = []
    guarded = []

    async def complete(request):
        context = request["context"]
        if "facts_approved_by_this_proposal" in context:
            proposals.append(request)
            if fault == "optional_timeout":
                raise DomainError("MODEL_RESULT_UNCERTAIN", "unconfirmed ranking")
            return ModelOutput(
                synthetic=True,
                structured={
                    "groups": [
                        {
                            "question_part": "跨步骤",
                            "fact_ids": [c["fact_atom_id"] for c in context["candidates"][:2]],
                        }
                    ]
                    if fault == "complementary"
                    else [
                        {"question_part": "返回值", "fact_ids": [c["fact_atom_id"]]}
                        for c in context["candidates"][:2]
                    ],
                    "reason": "fixture",
                },
            )
        result = await native(request)
        if request["role"] == "tutor" and fault == "invalid_kind":
            result.structured["blocks"][0].update(kind="comparison", text="unverified draft")
        if request["role"] == "tutor" and fault == "invalid_fact_id":
            block = result.structured["blocks"][0]
            block.update(text="unverified draft", fact_atom_ids=["unrelated-id"])
        if request["role"] == "tutor" and fault == "complementary":
            result.structured["complete"] = True
        if request["role"] == "answer_checker" and "proposed_block" in context:
            guarded.append(context["proposed_block"])
        return result

    model.complete = complete
    cid = app.conversations.create(actor)
    turn = app.conversations.submit(
        actor,
        cid,
        TurnInput(
            question="Tool Calling 如何返回 value？调用后还能确认什么？",
            expected_revision=1,
            funding_id=env["funding"],
            idempotency_key="funded-fallback",
        ),
    )
    await app.execute(turn["run_id"])
    with app.db.read() as db:
        assert db.get(AgentRun, turn["run_id"]).status == "succeeded"
        receipts = db.scalars(
            select(ModelReceipt).where(
                ModelReceipt.run_id == turn["run_id"],
                ModelReceipt.stage_key.like("question.coverage:%"),
            )
        ).all()
        assert len(proposals) == len(receipts) == 1
        assert receipts[0].status == ("unknown" if fault == "optional_timeout" else "completed")
    assert guarded
    assert all(
        b["text"] != "unverified draft" and "unrelated-id" not in b["fact_atom_ids"]
        for b in guarded
    )
    if fault in {"complementary", "invalid_fact_id"}:
        assert len({b["fact_atom_ids"][0] for b in guarded}) >= 2


def test_secondary_facts_after_six_representatives_still_reach_bounded_allocator():
    groups = [
        FactCoverageGroup(question_part=str(i), fact_ids=[f"source{i}", f"sink{i}"])
        for i in range(6)
    ]
    preferred, required = interleave_groups(groups, include_all=True)
    assert preferred == required + [f"sink{i}" for i in range(6)]
    assert interleave_groups(groups)[0] == required


def test_single_mechanism_question_uses_reviewed_fact_preferences():
    assert needs_coverage_selection("这个解码器如何工作？")
    assert needs_coverage_selection("How is the retry queue implemented?")
    assert not needs_coverage_selection("请定位 decode 函数")
