"""Rebuild v2 comparisons from immutable, independently measured run artifacts."""

import argparse
import json
from collections import Counter
from pathlib import Path
from shutil import copyfile
from statistics import median

from .eval_report import number, result_table, write_json, write_result

RETRIEVAL_FIELDS = ("recall_at_5", "recall_at_10", "mrr", "ndcg_at_10", "p50_ms", "p95_ms")
CITATION_FIELDS = ("tp", "fp", "fn", "tn", "precision", "recall", "false_rejection_rate")


def read(directory, name):
    return json.loads((directory / f"{name}.json").read_text())


def require_same_run(first, second):
    if any(first[key] != second[key] for key in ("dataset_sha256", "split", "questions")):
        raise ValueError("Evaluation dataset, split, or question count differs")


def merge_local(baseline, local):
    result = read(baseline, "retrieval")
    additional = read(local, "retrieval")
    require_same_run(result, additional)
    if result["indexed_publications"] != additional["indexed_publications"]:
        raise ValueError("Local baseline has a different publication pool")
    result["arms"].update(additional["arms"])
    result["embedding_model"] = additional["embedding_model"]
    result["rerank_model"] = additional["rerank_model"]
    write_result(baseline, "retrieval", result)


def attach_live(final, live):
    result = read(final, "citations")
    remote = read(live, "citations")
    require_same_run(result, remote)
    if result["offline"] != remote["offline"]:
        raise ValueError("The two citation runs disagree on offline cases")
    result["live"] = remote["live"]
    write_result(final, "citations", result)
    if (live / "live-dry-run.json").exists():
        write_json(final / "live-dry-run.json", read(live, "live-dry-run"))
    if (live / "live-usage.jsonl").exists():
        copyfile(live / "live-usage.jsonl", final / "live-usage.jsonl")


def transitions(left, right, keys):
    def fmt(value):
        return str(value) if type(value) is int else number(value)

    return [f"{fmt(left.get(key))} → {fmt(right.get(key))}" for key in keys]


def selection_counts(directory):
    records = read(directory, "retrieval")["arms"]["product_offline"]["rows"]
    size = [len(row["ranked"]) for row in records]
    return {
        "median": median(size),
        "max": max(size),
        "with_6_or_more": sum(n >= 6 for n in size),
        "with_recall_gain_after_5": sum(
            row["scores"]["recall_at_10"] > row["scores"]["recall_at_5"] for row in records
        ),
        "counts": dict(sorted(Counter(size).items())),
    }


def comparison(baseline, final):
    prior, current = read(baseline, "summary"), read(final, "summary")
    for kind in ("retrieval", "citations"):
        require_same_run(prior[kind], current[kind])
    rows = []
    for arm in dict.fromkeys([*prior["retrieval"]["arms"], *current["retrieval"]["arms"]]):
        before = prior["retrieval"]["arms"].get(arm, {}).get("metrics", {})
        after = current["retrieval"]["arms"].get(arm, {}).get("metrics", {})
        for task in dict.fromkeys([*before, *after]):
            left, right = before.get(task, {}), after.get(task, {})
            rows.append(
                [
                    arm,
                    task,
                    right.get("n", left.get("n")),
                    *transitions(left, right, RETRIEVAL_FIELDS),
                ]
            )
    citation_rows = [
        [
            kind,
            *transitions(prior["citations"]["offline"]["metrics"][kind], values, CITATION_FIELDS),
        ]
        for kind, values in current["citations"]["offline"]["metrics"].items()
    ]
    before_size, after_size = selection_counts(baseline), selection_counts(final)
    return "\n\n".join(
        [
            "## Matched v2 baseline → final",
            result_table(
                ["Arm", "Task", "N", "Recall@5", "Recall@10", "MRR", "nDCG@10", "p50 ms", "p95 ms"],
                rows,
            ),
            result_table(
                ["Corruption", "TP", "FP", "FN", "TN", "Precision", "Recall", "False rejection"],
                citation_rows,
            ),
            "Returned full-product units, baseline → final. "
            + f"Median {before_size['median']} → {after_size['median']}, "
            + f"maximum {before_size['max']} → {after_size['max']}, "
            + f"questions with at least six {before_size['with_6_or_more']} → "
            + f"{after_size['with_6_or_more']}.",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--before-local", type=Path)
    parser.add_argument("--live-results", type=Path)
    args = parser.parse_args()
    if args.before_local:
        merge_local(args.before, args.before_local)
    if args.live_results:
        attach_live(args.after, args.live_results)
    from .eval_report import render

    final = read(args.after, "summary")
    report = render(final) + "\n" + comparison(args.before, args.after) + "\n"
    (args.after / "summary.md").write_text(report)
    write_json(
        args.after / "product_result_counts.json",
        {
            "before": selection_counts(args.before),
            "after": selection_counts(args.after),
        },
    )


if __name__ == "__main__":
    main()
