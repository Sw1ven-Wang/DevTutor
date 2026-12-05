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
    for index in reversed(range(len(reads))):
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
