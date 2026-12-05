from copy import deepcopy

from careerforge.services import investigation_context
from careerforge.util import canonical


def test_compacts_utf8_request_without_modifying_read_receipts(env, monkeypatch):
    gateway = env["app"].gateway
    limit = 14_000
    monkeypatch.setattr(investigation_context, "MODEL_REQUEST_MAX_BYTES", limit)
    pages = [
        {
            "read_id": key,
            "path": f"{key}.py",
            "start_line": 2,
            "end_line": 2,
            "commit": "a" * 40,
            "content": "源" * 1200,
        }
        for key in ("old", "new")
    ]
    for bundle_key in (None, "reading", "independent_bundle"):
        if bundle_key is None:
            context = {
                "observations": [{"tool": "read_span", "args": {}, "value": p} for p in pages]
            }
        else:
            context = {bundle_key: {"reads": pages}}
        original = deepcopy(context)
        scoped = investigation_context.bounded_evidence_context(
            gateway, "analysis", "Use exact source", context, bundle_key=bundle_key
        )
        request = gateway.request_payload("analysis", "Use exact source", scoped)
        assert len(canonical(request).encode("utf-8")) <= limit
        assert original == context
        if bundle_key is None:
            old, new = scoped["observations"]
            assert old["detail_omitted"]
            assert "content" not in old["value"]
            assert old["value"]["start_line"] == 2
            assert new["value"] == pages[1]
        else:
            assert scoped[bundle_key]["reads"] == [pages[1]]
            assert scoped[bundle_key]["omitted_reads"][0]["read_id"] == "old"

    small = {"observations": []}
    assert (
        investigation_context.bounded_evidence_context(gateway, "analysis", "Instructions", small)
        is small
    )


def test_coverage_keeps_support_and_counterevidence_or_fails_closed():
    import pytest

    from careerforge.errors import DomainError

    reads = [
        {"read_id": key, "path": key, "content": "全文"}
        for key in ("support", "other", "contrary", "recent")
    ]
    review = {
        "claim_decisions": [
            {
                "independent_reads": [{"read_id": "support"}],
                "counterevidence": [{"read_id": "contrary"}],
            }
        ]
    }
    context = {"subject": {"scope_elements": ["all"]}, "review": review, "independent_reads": reads}
    original = deepcopy(context)
    scoped = investigation_context.fit_coverage_reads(
        context, lambda v: len(v["independent_reads"]) <= 3
    )
    assert scoped["independent_reads"] == [reads[0], reads[2], reads[3]]
    assert scoped["omitted_read_locations"] == [{"read_id": "other", "path": "other"}]
    assert scoped["subject"] == original["subject"] and scoped["review"] == review
    assert context == original
    with pytest.raises(DomainError) as error:
        investigation_context.fit_coverage_reads(context, lambda v: len(v["independent_reads"]) < 2)
    assert error.value.code == "MODEL_CONTEXT_LIMIT"


def test_reviewer_prefers_independent_pages_for_distinct_claims_and_keeps_counterexample():
    reads = [
        dict(
            source_id="s",
            commit="rev",
            path=path,
            start_line=1,
            end_line=4,
            read_id=path,
            content=path,
        )
        for path in ("support", "against", "unrelated")
    ]

    def ref(index):
        return {**reads[index], "quote": reads[index]["content"]}

    subject = {"analysis_evidence": [{"support": [ref(0)], "counterevidence": [ref(1)]}]}
    context = {"subject": subject, "independent_bundle": {"reads": reads}}
    value = investigation_context.fit_evidence_context(
        context,
        lambda v: len(v["independent_bundle"]["reads"]) <= 2,
        bundle_key="independent_bundle",
    )
    assert value["independent_bundle"]["reads"] == reads[:2]
    assert value["subject"]["analysis_evidence"][0]["counterevidence"] == [ref(1)]
    assert context["subject"]["analysis_evidence"][0]["support"][0]["quote"] == "support"
