"""Keep source receipts intact while bounding the evidence sent in one model request."""

from ..adapters.request_contract import MODEL_REQUEST_MAX_BYTES
from ..errors import DomainError
from ..util import canonical


def bounded_evidence_context(
    gateway, role, system, context, output=None, *, bundle_key=None, **kwargs
):
    def size(candidate):
        request = gateway.request_payload(role, system, candidate, output, **kwargs)
        return len(canonical(request).encode("utf-8"))

    # Retain exact request hashes for decisions that already fit the contract.
    if size(context) <= MODEL_REQUEST_MAX_BYTES:
        return context
    # The gateway adds the authority envelope after creating the request.
    return fit_evidence_context(
        context,
        lambda candidate: size(candidate) <= MODEL_REQUEST_MAX_BYTES - 4096,
        bundle_key=bundle_key,
    )


async def investigate_with_budget(
    gateway, run_id, epoch, worker, key, role, system, context, **kwargs
):
    scoped = bounded_evidence_context(gateway, role, system, context, **kwargs)
    return await gateway.call(run_id, epoch, worker, key, role, system, scoped, **kwargs)


def _read_location(read):
    return {
        key: read[key]
        for key in (
            "read_id",
            "source_id",
            "commit",
            "path",
            "line",
            "start_line",
            "end_line",
            "continuation",
        )
        if key in read
    }


def _observation_location(observation):
    value = observation["value"]
    location = _read_location(value)
    for key in ("error_code", "stop_reason", "pending_ranges", "truncated", "next_offset"):
        if key in value:
            location[key] = value[key]
    for key in ("files", "results"):
        if key in value:
            location[key] = [_read_location(row) for row in value[key][:4]]
    return {**observation, "value": location, "detail_omitted": True}


def fit_evidence_context(context, fits, *, bundle_key=None):
    """Keep exact line pages, newest first, alongside locations for older reads."""
    projected = {**context}
    inventory = context.get("repo_map")
    if isinstance(inventory, dict) and isinstance(inventory.get("files"), list):
        projected["repo_map"] = {
            **inventory,
            "files": [],
            "file_listing_omitted": True,
        }

    if bundle_key is None:
        observations = context["observations"]
        locations = [_observation_location(item) for item in observations]
        projected["observations"] = locations.copy()
        projected["observation_notice"] = (
            "标记 detail_omitted 的记录仅供定位。需要原文时按固定文件和行号重新读取；"
            "搜索结果和行号本身不能用作源码证据。"
        )
        if not fits(projected):
            raise _context_limit()
        for index in reversed(range(len(observations))):
            projected["observations"][index] = observations[index]
            if not fits(projected):
                projected["observations"][index] = locations[index]
        return projected

    bundle = context[bundle_key]
    reads = bundle["reads"]
    subject = context.get("subject", {})
    if bundle_key == "independent_bundle" and subject.get("analysis_evidence"):
        # Reviewers already have the exact candidate claims and their conditions.
        # Keep every adverse excerpt; positive candidate quotes are locators.
        # Spend the remaining space on independent, citable source pages.
        projected["subject"] = {
            **subject,
            "analysis_evidence": [
                {
                    **claim,
                    "support": [
                        {k: v for k, v in ref.items() if k != "quote"} for ref in claim["support"]
                    ],
                }
                for claim in subject["analysis_evidence"]
            ],
        }
        projected["candidate_evidence_notice"] = (
            "候选的支持摘录仅列原始位置与哈希，反证保留。判断每个命题必须引用独立读取的原文。"
        )
        if fits(projected):
            return projected
    locations = [_read_location(read) for read in reads]
    selected = set()
    projected_bundle = {**bundle, "reads": [], "omitted_reads": locations}
    projected[bundle_key] = projected_bundle
    projected["evidence_notice"] = (
        "omitted_reads 仅记录本次未发送的原文位置。只引用 reads 中的精确原文；"
        "未显示的原文若是结论所必需，请明确记录证据缺口。"
    )
    if not fits(projected):
        raise _context_limit()
    order = list(reversed(range(len(reads))))
    if bundle_key == "independent_bundle":
        # Cover distinct candidate claims before spending space on repeat pages.
        evidence = subject.get("analysis_evidence", [])
        preferred = []
        for kind in ("counterevidence", "support"):
            for claim in evidence:
                refs = claim.get(kind, [])
                for i in order:
                    read = reads[i]
                    if any(
                        all(read.get(k) == ref[k] for k in ("source_id", "commit", "path"))
                        and read["start_line"]
                        <= ref["start_line"]
                        <= ref["end_line"]
                        <= read["end_line"]
                        for ref in refs
                    ):
                        preferred.append(i)
                        break
        order = list(dict.fromkeys([*preferred, *order]))
    for index in order:
        selected.add(index)
        projected_bundle["reads"] = [reads[i] for i in sorted(selected)]
        projected_bundle["omitted_reads"] = [
            row for i, row in enumerate(locations) if i not in selected
        ]
        if not fits(projected):
            selected.remove(index)
    projected_bundle["reads"] = [reads[i] for i in sorted(selected)]
    projected_bundle["omitted_reads"] = [
        row for i, row in enumerate(locations) if i not in selected
    ]
    if reads and not selected:
        raise _context_limit()
    return projected


def _context_limit():
    return DomainError("MODEL_CONTEXT_LIMIT", "必要的分析范围或源码证据无法放入请求预算。", 413)


async def audit_coverage(
    gateway, run_id, epoch, worker, key, role, system, context, output, **kwargs
):
    """Preserve every cited independent page when an audit has more reads than fit."""
    reads = context.get("independent_reads")
    if reads:

        def size(candidate):
            request = gateway.request_payload(role, system, candidate, output, **kwargs)
            return len(canonical(request).encode("utf-8"))

        if size(context) > MODEL_REQUEST_MAX_BYTES:
            context = fit_coverage_reads(
                context, lambda candidate: size(candidate) <= MODEL_REQUEST_MAX_BYTES - 4096
            )
    return await gateway.call(run_id, epoch, worker, key, role, system, context, output, **kwargs)


def fit_coverage_reads(context, fits):
    """Keep approved and contrary citations intact, then spend remaining space on other pages."""
    reads = context["independent_reads"]
    known_ids = {r["read_id"] for r in reads}
    required = set()
    pending = [context["review"]]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, str) and value in known_ids:
            required.add(value)

    def projection(selected):
        return {
            **context,
            "independent_reads": [r for r in reads if r["read_id"] in selected],
            "omitted_read_locations": [
                _read_location(r) for r in reads if r["read_id"] not in selected
            ],
            "evidence_notice": "所有审核引用及反证引用均保留原文。其余只给位置的读取不能作为证据。若裁决需要未显示的原文，应记录缺口。",
        }

    selected = required.copy()
    result = projection(selected)
    if not fits(result):
        raise _context_limit()
    for read in reversed(reads):
        if read["read_id"] in selected:
            continue
        candidate = selected | {read["read_id"]}
        value = projection(candidate)
        if fits(value):
            selected, result = candidate, value
    if not result["independent_reads"]:
        raise _context_limit()
    return result
