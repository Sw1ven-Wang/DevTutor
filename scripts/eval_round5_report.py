"""Generate the fresh holdout headline and five-round v2 continuity report."""

import argparse
from collections import Counter
from os.path import relpath
from pathlib import Path

from .eval_compare import read, require_same_run
from .eval_live_citations import summarize_live
from .eval_report import result_table, write_json, write_result
from .eval_round3_report import comparison
from .eval_round4_report import percentage, removal_evidence, retention

V2_LABELS = ("v2 baseline", "round 2", "round 3", "round 4", "round 5")
LIVE_NOTE = (
    "The v2 test split is **development-contaminated after round 2** for live citation "
    "metrics. Earlier held-out outputs informed later review changes. The fresh holdout "
    "uses different repositories and supplies the independent held-out estimate."
)


def ratio(numerator, denominator):
    return (
        f"{numerator}/{denominator} ({percentage(numerator / denominator)})" if denominator else "—"
    )


def headline(holdout, continuity):
    rows = []
    for name, path in (("Fresh holdout", holdout), ("V2 continuity", continuity)):
        summary = read(path, "summary")
        arms = summary["retrieval"]["arms"]
        hybrid = arms["hybrid_rerank"]["metrics"]["overall"]
        offline = arms["product_offline"]["metrics"]["overall"]
        citation = summary["citations"]
        detection = citation["offline"]["metrics"]["overall"]
        live = citation["live"]
        after = live.get("metrics", {}).get("after", {})
        rows.append(
            [
                name,
                summary["retrieval"]["questions"],
                f"{percentage(hybrid['recall_at_5'])} / {hybrid['mrr']:.4f}",
                f"{hybrid['p50_ms'] / 1000:.2f} / {hybrid['p95_ms'] / 1000:.2f} s",
                f"{offline['p50_ms'] / 1000:.2f} / {offline['p95_ms'] / 1000:.2f} s",
                ratio(detection["tp"], detection["tp"] + detection["fn"]),
                ratio(after.get("errors", 0), after.get("citations", 0)),
                ratio(
                    live.get("retained_supported_draft_citations", 0),
                    live.get("supported_draft_citations", 0),
                ),
                after.get("questions_with_citations", "—"),
            ]
        )
    return result_table(
        [
            "Round-5 dataset",
            "Retrieval N",
            "Hybrid rerank R@5 / MRR",
            "Hybrid p50 / p95",
            "Offline p50 / p95",
            "Corruptions detected",
            "Reviewed citation error",
            "Supported retained",
            "Reviewed cited questions",
        ],
        rows,
    )


def citation_table(datasets, *, by_task=False):
    rows = []
    for label, directory in datasets:
        live = read(directory, "citations")["live"]
        tasks = {
            row["id"]: row["task"]
            for row in read(directory, "retrieval")["arms"]["product_offline"]["rows"]
        }
        for task in ("overall", *sorted(set(tasks.values()))) if by_task else ("overall",):
            records = [
                row
                for row in live.get("rows", [])
                if row.get("id") in tasks and (task == "overall" or tasks[row["id"]] == task)
            ]
            summary = summarize_live(records)
            metrics = summary.get("metrics", {})
            kept, supported = retention({**summary, "rows": records})
            rows.append(
                [
                    label,
                    task,
                    summary.get("scored_questions", 0),
                    *[
                        ratio(m["errors"], m["citations"]) if (m := metrics.get(stage)) else "—"
                        for stage in ("before", "after")
                    ],
                    ratio(kept, supported),
                    *[
                        metrics.get(stage, {}).get("questions_with_citations", "—")
                        for stage in ("before", "after")
                    ],
                ]
            )
    return result_table(
        [
            "Dataset / round",
            "Task",
            "Scored",
            "Draft errors",
            "Reviewed errors",
            "Supported retained",
            "Draft cited questions",
            "Reviewed cited questions",
        ],
        rows,
    )


def score_audits(datasets):
    rows = []
    for label, directory in datasets:
        live = read(directory, "citations")["live"]
        removals = removal_evidence(live)
        write_json(directory / "review-removals.json", removals)
        counts = Counter(
            (
                row["independent_grade"],
                (row["checker_trace"] or {}).get("disposition", "missing_trace"),
            )
            for row in removals
        )
        rows.extend(
            [label, grade, status, count] for (grade, status), count in sorted(counts.items())
        )
    return result_table(["Set", "Draft grade", "Disposition", "Removed citations"], rows)


def billing_table(billing):
    charges = {
        "V2 dev projection sample": billing["dry_run"],
        **billing["paid_test_usage"],
        "Total": billing["total_paid_usage"],
    }
    return result_table(
        [
            "Phase",
            "Requests",
            "Input tokens",
            "Cached input tokens",
            "Output tokens",
            "Recorded USD",
        ],
        (
            [
                name,
                usage["calls"],
                usage["input_tokens"],
                usage["cached_input_tokens"],
                usage["output_tokens"],
                f"{usage['cost_usd']:.6f}",
            ]
            for name, usage in charges.items()
        ),
    )


def continuity_check(before, after):
    old, new = (read(path, "retrieval")["arms"] for path in (before, after))
    unequal = []
    compared = 0
    for arm, data in old.items():
        original = {row["id"]: row["ranked"] for row in data.get("rows", [])}
        final = {row["id"]: row["ranked"] for row in new[arm].get("rows", [])}
        if final.keys() != original.keys():
            raise ValueError(f"Different continuity questions in {arm}")
        compared += len(original)
        unequal.extend({"arm": arm, "id": key} for key in original if original[key] != final[key])
    return {
        "compared": compared,
        "unequal": unequal,
        "offline_rows_equal": read(before, "citations")["offline"]["rows"]
        == read(after, "citations")["offline"]["rows"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v2-runs", nargs=5, type=Path, required=True)
    parser.add_argument("--holdout", type=Path, required=True)
    parser.add_argument("--paid", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--readme", type=Path, required=True)
    args = parser.parse_args()
    continuity = args.v2_runs[-1]
    current = (("Fresh holdout", args.holdout), ("V2 continuity", continuity))
    for _, directory in current:
        retrieval, citations = read(directory, "retrieval"), read(directory, "citations")
        require_same_run(retrieval, citations)
        write_result(directory, "retrieval", retrieval)
        write_result(directory, "citations", citations)
    top = headline(args.holdout, continuity)
    historical = [
        ("V2 baseline" if name == V2_LABELS[0] else f"V2 {name}", path)
        for name, path in zip(V2_LABELS, args.v2_runs, strict=True)
    ]
    billing = read(args.paid, "billing")
    ranks = continuity_check(args.v2_runs[-2], continuity)
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(
        args.output / "summary.json",
        {
            "holdout": read(args.holdout, "summary"),
            "continuity": read(continuity, "summary"),
            "continuity_check": ranks,
            "total_paid_usage": billing["total_paid_usage"],
            "projected_full_cost_usd": billing["projected_full_cost_usd"],
        },
    )
    (args.output / "summary.md").write_text(
        "\n\n".join(
            [
                "# Five-round public-source evaluation",
                "## Headline results",
                top,
                LIVE_NOTE,
                "## Live citation outcomes",
                citation_table([current[0], *historical]),
                "## Round-5 citation outcomes by task",
                citation_table(current, by_task=True),
                "The direct LOCATE route bypasses Tutor review. The rest of the counts come from "
                "one scored attempt per selected question.",
                "## Round-5 citation removal attribution",
                score_audits(current),
                "## Paid usage",
                f"The shared USD {billing['cap_usd']:.2f} cap covered both passes and the dev dry "
                f"run. The dry-run full projection was USD {billing['projected_full_cost_usd']:.6f}.",
                billing_table(billing),
                "## Ranking and offline continuity",
                f"Round 4 and round 5 returned identical ranked evidence in "
                f"{ranks['compared'] - len(ranks['unequal'])}/{ranks['compared']} v2 arm/question pairs. "
                f"The offline citation case rows {'matched exactly' if ranks['offline_rows_equal'] else 'differed'}.",
                "## Fresh holdout detail",
                "[Per-arm and per-task retrieval and offline citation results]"
                f"({relpath(args.holdout / 'summary.md', args.output)}).",
                comparison(args.v2_runs, V2_LABELS),
            ]
        )
        + "\n"
    )
    marker = "<!-- headline results -->"
    before, _, after = args.readme.read_text().split(marker, 2)
    args.readme.write_text(
        before
        + marker
        + "\n## Headline results\n\n"
        + top
        + "\n\n"
        + LIVE_NOTE
        + "\n"
        + marker
        + after
    )


if __name__ == "__main__":
    main()
