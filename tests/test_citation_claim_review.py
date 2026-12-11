import pytest

from careerforge.errors import DomainError
from careerforge.services.citation_claim_review import (
    CitationClaimReview,
    checked_claims,
    claim_fragments,
)


def verdict(citation_id, indices):
    return {"citation_id": citation_id, "supported_claims": indices, "reason": "scripted"}


def test_citation_review_preserves_only_checked_claims_and_their_sources():
    draft = "It returns the value. It never allocates. It accepts an argument."
    citations = [{"citation_id": value} for value in ["returns", "unrelated", "argument"]]
    result = CitationClaimReview.model_validate(
        {"verdicts": [verdict("returns", [0]), verdict("unrelated", []), verdict("argument", [2])]}
    )
    text, kept, claims = checked_claims(result, draft, claim_fragments(draft), citations)
    assert text == "It returns the value.\n\nIt accepts an argument."
    assert kept == [citations[0], citations[2]]
    assert claims == {"returns": "It returns the value.", "argument": "It accepts an argument."}


@pytest.mark.parametrize(
    "verdicts",
    [
        [],
        [verdict("foreign", [0])],
        [verdict("allowed", [1])],
        [verdict("allowed", [0]), verdict("allowed", [0])],
    ],
)
def test_checker_cannot_invent_an_authority_or_a_claim(verdicts):
    with pytest.raises(DomainError, match="checker"):
        checked_claims(
            CitationClaimReview.model_validate({"verdicts": verdicts}),
            "Source.",
            ["Source."],
            [{"citation_id": "allowed"}],
        )


def test_full_approval_preserves_original_code_display():
    draft = "It returns an example.\n\n```python\n    x = 'x. Quote'\n\n    return x\n```"
    fragments = claim_fragments(draft)
    assert fragments == [
        "It returns an example.",
        "```python\n    x = 'x. Quote'\n\n    return x\n```",
    ]
    response = CitationClaimReview.model_validate({"verdicts": [verdict("allowed", [0, 1])]})
    rendered, _, covered = checked_claims(response, draft, fragments, [{"citation_id": "allowed"}])
    assert rendered == draft and covered == {"allowed": draft}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("repair_entries", "supports_repaired"),
    [
        ([verdict("repair", [1]), verdict("keep", [])], True),
        ([verdict("repair", [3]), verdict("keep", [])], False),
        (None, False),
    ],
)
async def test_invalid_entry_gets_one_repair_and_cannot_replace_verified_verdict(
    repair_entries, supports_repaired
):
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from careerforge.services.answer_relevance import RelevantAnswerMixin
    from careerforge.services.citation_claim_review import CITATION_REPAIR_SUFFIX

    service = RelevantAnswerMixin()
    gateway_call = AsyncMock(
        return_value=SimpleNamespace(structured={"verdicts": repair_entries}),
        side_effect=DomainError("MODEL_SCHEMA", "Invalid repair.")
        if repair_entries is None
        else None,
    )
    service.gateway = SimpleNamespace(call=gateway_call)
    response = await service._repair_citation_verdicts(
        ("run", 1, "worker"),
        "check",
        {"draft_claims": ["Claim one.", "Claim two."]},
        {
            "verdicts": [
                verdict("keep", [0]),
                verdict("reject", []),
                verdict("repair", [0, 5]),
                verdict("foreign", [1]),
                {"citation_id": "missing", "supported_claims": [True]},
                verdict("duplicate", [0]),
                verdict("duplicate", [1]),
                999,
            ]
        },
        ["keep", "reject", "repair", "missing", "duplicate"],
        2,
        ["public"],
        ["closed"],
    )
    assert gateway_call.await_count == 1
    args, kwargs = gateway_call.await_args
    assert args[3] == "check" + CITATION_REPAIR_SUFFIX
    assert args[6]["repair_citation_ids"] == ["repair", "missing", "duplicate"]
    assert kwargs == {
        "data_classes": ["public"],
        "access_dependencies": ["closed"],
        "allow_schema_correction": False,
    }
    assert {item.citation_id: item.supported_claims for item in response.verdicts} == {
        "keep": [0],
        "reject": [],
        "repair": [1] if supports_repaired else [],
        "missing": [],
        "duplicate": [],
    }
