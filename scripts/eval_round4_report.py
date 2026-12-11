"""Build matched round-four summaries from the frozen artifacts."""

import argparse
from collections import Counter, defaultdict, deque
from pathlib import Path

from .eval_compare import read, require_same_run
from .eval_report import render, result_table, write_json, write_result
from .eval_review_audit import audit
from .eval_round3_report import comparison

NAMES = ("v2 baseline", "round 2", "round 3", "round 4")


def percentage(value):
    return "—" if value is None else f"{value:.2%}"


def retention(live):
    if live["status"] != "measured":
        return None, None
    pairs = audit([row for row in live["rows"] if "error" not in row])
    drafts = [
        match for match in pairs if match["before"] is not None and match["before"]["error"] is None
    ]
    return sum(
        match["after"] is not None and match["after"]["error"] is None for match in drafts
    ), len(drafts)


def headline(directories):
    rows = []
    for name, path in zip(NAMES, directories, strict=True):
        arm = read(path, "retrieval")["arms"]["hybrid_rerank"]["metrics"].get("overall")
        offline = read(path, "retrieval")["arms"]["product_offline"]["metrics"]["overall"]
        citations = read(path, "citations")
        live = citations["live"]
        reviewed = live.get("metrics", {}).get("after", {})
        kept, supported = retention(live)
        detection = citations["offline"]["metrics"]["overall"]
        rows.append(
            [
                name,
                f"{percentage(arm['recall_at_5'])} / {arm['mrr']:.4f}" if arm else "—",
                f"{arm['p50_ms'] / 1000:.2f} / {arm['p95_ms'] / 1000:.2f} s" if arm else "—",
                f"{offline['p50_ms'] / 1000:.2f} / {offline['p95_ms'] / 1000:.2f} s",
                f"{detection['tp']}/{detection['tp'] + detection['fn']}",
                percentage(reviewed.get("error_rate")),
                f"{kept}/{supported} ({percentage(kept / supported)})" if supported else "—",
                reviewed.get("questions_with_citations", "—"),
            ]
        )
    return result_table(
        [
            "Round",
            "Hybrid-rerank R@5 / MRR",
            "Hybrid p50 / p95",
            "Offline p50 / p95",
            "Corruptions detected",
            "Reviewed citation error",
            "Supported retained",
            "Cited questions",
        ],
        rows,
    )


def live_retention_table(directories):
    tasks = {
        row["id"]: row["task"]
        for row in read(directories[-1], "retrieval")["arms"]["product_offline"]["rows"]
    }
    table = []
    for name, path in zip(NAMES, directories, strict=True):
        live = read(path, "citations")["live"]
        if live["status"] != "measured":
            table.append([name, "overall", "—", "—", "—", "—"])
            continue
        for task in ("overall", *sorted(set(tasks.values()))):
            records = [
                row
                for row in live["rows"]
                if "error" not in row and (task == "overall" or tasks[row["id"]] == task)
            ]
            final = [citation for row in records for citation in row["after"]]
            errors = sum(citation["error"] is not None for citation in final)
            kept, supported = retention({"status": "measured", "rows": records})
            table.append(
                [
                    name,
                    task,
                    len(records),
                    f"{errors}/{len(final)} ({percentage(errors / len(final))})" if final else "—",
                    f"{kept}/{supported} ({percentage(kept / supported)})" if supported else "—",
                    sum(bool(row["after"]) for row in records),
                ]
            )
    return result_table(
        [
            "Round",
            "Task",
            "Graded questions",
            "Reviewed error",
            "Supported retained",
            "Cited questions",
        ],
        table,
    )


def removal_evidence(live):
    """Associate each discarded occurrence with its recorded gate or verdict."""
    removed = []
    for row in live.get("rows", []):
        if "error" in row:
            continue
        traces = defaultdict(deque)
        for event in row.get("checker_verdicts", []):
            traces[event["citation_id"], event["draft_claim"]].append(event)
        for match in audit([row]):
            if match["before"] is None:
                continue
            original = match["before"]
            citation = original["citation"]
            key = (citation["citation_id"] if citation else None, original["claim"])
            trace = traces[key].popleft() if traces[key] else None
            if match["status"] == "removed":
                removed.append(
                    {
                        "id": row["id"],
                        "citation": citation,
                        "draft_claim": original["claim"],
                        "independent_grade": original["error"] or "supported",
                        "checker_trace": trace,
                    }
                )
    return removed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs=4, required=True)
    parser.add_argument("--retrieval", type=Path, required=True)
    parser.add_argument("--readme", type=Path)
    args = parser.parse_args()
    final = args.runs[-1]
    retrieval = read(args.retrieval, "retrieval")
    citations = read(final, "citations")
    require_same_run(retrieval, citations)
    write_result(final, "citations", citations)
    write_result(final, "retrieval", retrieval)
    top = headline(args.runs)
    result = render(read(final, "summary"))
    removals = removal_evidence(citations["live"])
    write_json(final / "review-removals.json", removals)
    removal_counts = Counter(
        (
            row["independent_grade"],
            row["checker_trace"]["disposition"] if row["checker_trace"] else "no_trace",
        )
        for row in removals
    )
    (final / "summary.md").write_text(
        "# Four-round evaluation\n\n## Headline results\n\n"
        + top
        + "\n\n"
        + result
        + "\n"
        + comparison(args.runs, NAMES)
        + "\n\n## Citation retention by task\n\n"
        + live_retention_table(args.runs)
        + "\n\n## Round 4 citation removal attribution\n\n"
        + result_table(
            ["Draft grade", "Removal stage", "Occurrences"],
            ([grade, stage, count] for (grade, stage), count in sorted(removal_counts.items())),
        )
        + "\n"
    )
    if args.readme:
        marker = "<!-- headline results -->"
        existing, updated = args.readme.read_text(), "## Headline results\n\n" + top
        if marker in existing:
            head, _, tail = existing.split(marker, 2)
            existing = head + marker + "\n" + updated + "\n" + marker + tail
        else:
            head, tail = existing.split("\n", 1)
            existing = head + "\n\n" + marker + "\n" + updated + "\n" + marker + "\n" + tail
        args.readme.write_text(existing)


if __name__ == "__main__":
    main()
