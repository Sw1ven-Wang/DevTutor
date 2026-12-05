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
