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
