from copy import deepcopy

import pytest

from careerforge.contracts import AnswerPart
from careerforge.services.answer_relevance import RelevantAnswerMixin
from careerforge.services.citation_claim_review import (
    CITATION_CLAIM_CONTRACT,
    LEGACY_CITATION_CLAIM_CONTRACT,
    CitationClaimReview,
)


class CitationGuardProbe(RelevantAnswerMixin):
    def __init__(self, contract):
        self.contract = contract
        self.calls = []

    def _citation_review_enabled(self, run):
        return self.contract

    def _fresh_unit(self, actor, unit, fact_id):
        assert unit["facts"][0]["fact_atom_id"] == fact_id
        return deepcopy(unit)

    def action(self, kind, reasons):
        return {"kind": "evidence_gap", "reasons": reasons}

    async def _check_relevance(
        self, actor, question, draft, unit, run, stage_key, *, strict, claims
    ):
        self.calls.append((draft, claims, unit["citations"]))
        return CitationClaimReview.model_validate(
            {
                "verdicts": [
                    {"citation_id": "line", "supported_claims": [0], "reason": "Scripted positive."}
                ]
            }
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("contract", "publication_ids", "is_supported"),
    [
        (CITATION_CLAIM_CONTRACT, ["publication", "foreign"], True),
        (CITATION_CLAIM_CONTRACT, ["foreign"], False),
        (CITATION_CLAIM_CONTRACT, ["publication", "other"], False),
        (LEGACY_CITATION_CLAIM_CONTRACT, ["publication"], False),
    ],
)
async def test_precheck_preserves_original_safe_claims_with_verified_metadata(
    contract, publication_ids, is_supported
):
    probe = CitationGuardProbe(contract)
    source_line = {"citation_id": "line"}
    units = [
        {
            "publication_id": publication,
            "origin_kind": "repository",
            "facts": [
                {
                    "fact_atom_id": fact,
                    "text": "The exact reviewed lines.",
                    "conditions": ["when enabled"],
                }
            ],
            "citations": [source_line],
            "synthetic": False,
        }
        for publication, fact in (("publication", "fact"), ("other", "other-fact"))
    ]
    block = AnswerPart(
        kind="comparison",
        text="It emits X when enabled. It emits Y.\n\n```go\nmalformed",
        publication_ids=publication_ids,
        fact_atom_ids=["fact", "other-fact"] if len(publication_ids) > 1 else ["fact"],
        conditions=["unconditionally"],
        transformation="exact",
    )
    result = await probe._guard_relevant_block(
        "actor",
        "What does it emit?",
        block,
        units,
        {"explanation_order": "paragraph"},
        ("run", 1, "worker"),
        "check",
    )
    if not is_supported:
        assert result["kind"] == "evidence_gap"
        assert not probe.calls
        return
    submitted, claims, citations = probe.calls[0]
    assert claims == ["It emits X when enabled.", "It emits Y."]
    assert submitted.text == "\n\n".join(claims)
    assert citations == [source_line]
    assert result["text"] == "It emits X when enabled."
    assert result["kind"] == "repository_fact"
    assert result["transformation"] == "paraphrase"
    assert result["conditions"] == ["when enabled"]
    assert result["citations"] == [source_line]
    assert result["fact_atom_ids"] == ["fact"]
    assert result["publication_ids"] == ["publication"]
