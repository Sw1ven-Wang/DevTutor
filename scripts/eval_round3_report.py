"""Generate the round-three comparison from frozen evaluation artifacts."""

import argparse
import json
from pathlib import Path

from .eval_compare import (
    CITATION_FIELDS,
    RETRIEVAL_FIELDS,
    read,
    require_same_run,
    selection_counts,
)
from .eval_report import number, render, result_table, write_json, write_result


def values(series, key):
    return " → ".join(
        str(value) if type(value := fields.get(key)) is int else number(value) for fields in series
    )


def comparison(directories):
    summaries = [read(directory, "summary") for directory in directories]
    for key in ("retrieval", "citations"):
        for summary in summaries[1:]:
            require_same_run(summaries[0][key], summary[key])
    series = [summary["retrieval"]["arms"] for summary in summaries]
    rows = []
    for arm in dict.fromkeys(arm for arms in series for arm in arms):
        metrics = [arms.get(arm, {}).get("metrics", {}) for arms in series]
        for task in dict.fromkeys(task for run in metrics for task in run):
            task_series = [run.get(task, {}) for run in metrics]
            rows.append(
                [arm, task, *[values(task_series, key) for key in ("n", *RETRIEVAL_FIELDS)]]
            )

    offline = [summary["citations"]["offline"]["metrics"] for summary in summaries]
    citation_rows = [
        [
            kind,
            *[values([stage.get(kind, {}) for stage in offline], key) for key in CITATION_FIELDS],
        ]
        for kind in dict.fromkeys(kind for stage in offline for kind in stage)
    ]
    tasks = {
        row["id"]: row["task"]
        for row in read(directories[-1], "retrieval")["arms"]["product_offline"]["rows"]
    }
    live_rows = []
    common_rows = []
    common = None
    all_live = [read(directory, "citations")["live"] for directory in directories]
    for live in all_live:
        if live["status"] == "measured":
            scored = {row["id"] for row in live["rows"] if "error" not in row}
            common = scored if common is None else common & scored
    for name, live in zip(("v2 baseline", "round 2", "round 3"), all_live, strict=True):
        if live["status"] != "measured":
            live_rows.append([name, "all", "—", "—", "—", "—", "—"])
            continue
        scored = [row for row in live["rows"] if "error" not in row]
        for task in ["all", *sorted(set(tasks.values()))]:
            subset = [row for row in scored if task == "all" or tasks[row["id"]] == task]
            live_rows.append(live_counts(name, task, subset))
            matched = [row for row in subset if row["id"] in (common or ())]
            common_rows.append(live_counts(name, task, matched))

    depths = []
    for name, directory in zip(("v2 baseline", "round 2", "round 3"), directories, strict=True):
        counts = selection_counts(directory)
        depths.append(
            [
                name,
                counts["median"],
                counts["max"],
                counts["with_6_or_more"],
                counts["with_recall_gain_after_5"],
            ]
        )
    return "\n\n".join(
        [
            "## v2 baseline → round 2 → round 3",
            result_table(
                [
                    "Arm",
                    "Task",
                    "Questions",
                    "Recall@5",
                    "Recall@10",
                    "MRR",
                    "nDCG@10",
                    "p50 ms",
                    "p95 ms",
                ],
                rows,
            ),
            result_table(
                ["Corruption", "TP", "FP", "FN", "TN", "Precision", "Recall", "False rejection"],
                citation_rows,
            ),
            "### Offline product evidence depth",
            result_table(
                [
                    "Round",
                    "Median units",
                    "Maximum units",
                    "At least six units",
                    "Questions gaining recall after rank 5",
                ],
                depths,
            ),
            "### Live citation results on each round's scored questions",
            live_table(live_rows),
            "### Live citation results on the same question IDs",
            live_table(common_rows),
            "A dash indicates an unavailable result or zero denominator.",
        ]
    )


def live_counts(name, task, rows):
    record = [name, task, len(rows)]
    for phase in ("before", "after"):
        citations = [citation for row in rows for citation in row[phase]]
        errors = sum(citation["error"] is not None for citation in citations)
        record.extend(
            [f"{errors}/{len(citations)}", number(errors / len(citations) if citations else None)]
        )
    return record


def live_table(rows):
    return result_table(
        [
            "Round",
            "Task",
            "Questions",
            "Before errors / citations",
            "Before error rate",
            "After errors / citations",
            "After error rate",
        ],
        rows,
    )


def profile_rows(paths):
    rounds = {path.parent.name: json.loads(path.read_text()) for path in paths}
    selected = None
    rows = []
    for name, profile in rounds.items():
        ordered = {query["id"]: query["selected"] for query in profile}
        if selected is None:
            selected = ordered
        if ordered != selected:
            raise ValueError(
                f"Different selected publications after pure performance change in {name}"
            )
        for query in profile:
            fields = {
                spot["function"]: spot["cumulative_seconds"]
                for spot in reversed(query["project_hotspots"])
                if spot["function"]
                in {
                    "publication_pack",
                    "selected_publications",
                    "manifest",
                    "require_object",
                    "_check_closure",
                    "check_closure",
                    "visible_topics",
                }
            }
            rows.append(
                [
                    name,
                    query["task"],
                    query["id"],
                    number(query["wall_seconds_with_profiler"]),
                    *[
                        number(fields.get(field))
                        for field in (
                            "publication_pack",
                            "selected_publications",
                            "require_object",
                            "check_closure",
                            "visible_topics",
                            "manifest",
                        )
                    ],
                ]
            )
    return rows, selected


def profile_comparison(paths, output, later_paths):
    rows, selected = profile_rows(paths)
    later, selected_after_rank_change = profile_rows(later_paths) if later_paths else ([], None)
    result = "Ordered publication IDs matched after every pure performance change on each of the five profiled dev queries.\n\n"
    result += result_table(
        [
            "Run",
            "Task",
            "Question",
            "Wall s under cProfile",
            "Pack s",
            "Pool s",
            "Object s",
            "Closure s",
            "Taxonomy s",
            "Manifest s",
        ],
        [*rows, *later],
    )
    (output / "profile-comparison.md").write_text(result + "\n")
    write_json(
        output / "profile-comparison.json",
        {
            "matched_ordered_publications": selected,
            "matched_ordered_publications_after_symbol_order_change": selected_after_rank_change,
        },
    )


def development(directories, locate_directory, output):
    baseline, survivor, weighted, blended = [
        read(directory, "retrieval") for directory in directories
    ]
    for run in (survivor, weighted, blended):
        require_same_run(baseline, run)
    original = baseline["arms"]["product_offline"]
    faster = survivor["arms"]["product_offline"]

    def ranks(arm):
        return {row["id"]: row["ranked"] for row in arm["rows"]}

    if ranks(original) != ranks(faster):
        raise ValueError(
            "The complete offline development rank lists diverged during performance work"
        )
    retrieval = [
        run["arms"]["hybrid_rerank"]["metrics"] for run in (baseline, survivor, weighted, blended)
    ]
    rows = [
        [
            task,
            retrieval[0][task]["n"],
            *[number(run[task]["recall_at_5"]) for run in retrieval],
            *[
                number(baseline["arms"][arm]["metrics"][task]["recall_at_5"])
                for arm in ("lexical", "symbol", "vector")
            ],
        ]
        for task in retrieval[0]
    ]
    locate = read(locate_directory, "retrieval")["arms"]["product_offline"]["metrics"][
        "locate_symbol"
    ]
    original_locate = original["metrics"]["locate_symbol"]
    original_time, faster_time = [arm["metrics"]["overall"] for arm in (original, faster)]
    sections = [
        "# Frozen development results",
        "The first table reports Recall@5 by task and retrieval arm.",
        result_table(
            [
                "Task",
                "N",
                "Original hybrid",
                "Vector candidates kept",
                "Weighted hybrid",
                "Blended rerank and exact LOCATE",
                "Lexical",
                "Symbol",
                "Vector",
            ],
            rows,
        ),
        "The complete ordered offline evidence lists matched on all "
        f"{len(original['rows'])} development questions before exact LOCATE ordering.",
        result_table(
            ["Measured dev arm", "Before", "After"],
            [
                [
                    "Offline p50 (ms)",
                    number(original_time["p50_ms"]),
                    number(faster_time["p50_ms"]),
                ],
                [
                    "Offline p95 (ms)",
                    number(original_time["p95_ms"]),
                    number(faster_time["p95_ms"]),
                ],
                [
                    "Exact LOCATE Recall@5",
                    number(original_locate["recall_at_5"]),
                    number(locate["recall_at_5"]),
                ],
            ],
        ),
        "Each variant used independent cold queries on the same indexed fixture. Concurrent machine load differed.",
    ]
    (output / "dev-comparison.md").write_text("\n\n".join(sections) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--round2", type=Path, required=True)
    parser.add_argument("--final", type=Path, required=True)
    parser.add_argument("--retrieval", type=Path, required=True)
    parser.add_argument("--profiles", nargs="+", type=Path, required=True)
    parser.add_argument("--post-ranking-profiles", nargs="+", type=Path)
    parser.add_argument("--dev", nargs=4, type=Path)
    parser.add_argument("--dev-locate", type=Path)
    args = parser.parse_args()
    retrieval = read(args.retrieval, "retrieval")
    require_same_run(read(args.final, "citations"), retrieval)
    write_result(args.final, "retrieval", retrieval)
    profile_comparison(args.profiles, args.final, args.post_ranking_profiles)
    if args.dev and args.dev_locate:
        development(args.dev, args.dev_locate, args.final)
    report = render(read(args.final, "summary"))
    report += "\n" + comparison([args.baseline, args.round2, args.final]) + "\n"
    (args.final / "summary.md").write_text(report)


if __name__ == "__main__":
    main()
