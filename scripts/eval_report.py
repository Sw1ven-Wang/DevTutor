"""Write raw data and regenerate shared Markdown and JSON summaries."""

import argparse
import json
from pathlib import Path


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def result_table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
    return "\n".join(lines)


def number(value):
    return "—" if value is None else f"{value:.4f}"


def render(summary):
    sections = ["# Public-source benchmark results"]
    for kind, run in summary.items():
        sections.append(
            f"## {kind.title()}\n\n"
            f"Dataset SHA-256 `{run['dataset_sha256']}`\n\n"
            f"Split `{run['split']}`, {run['questions']} questions."
        )
        if kind == "retrieval":
            rows, skipped = [], []
            for arm, result in run["arms"].items():
                if result["status"] != "measured":
                    skipped.append(f"- `{arm}` skipped. {result['reason']}.")
                for group, metrics in result["metrics"].items():
                    rows.append(
                        [
                            arm,
                            group,
                            metrics["n"],
                            *[
                                number(metrics[key])
                                for key in (
                                    "recall_at_5",
                                    "recall_at_10",
                                    "mrr",
                                    "ndcg_at_10",
                                    "p50_ms",
                                    "p95_ms",
                                )
                            ],
                        ]
                    )
            sections.append(
                result_table(
                    [
                        "Arm",
                        "Task",
                        "N",
                        "Recall@5",
                        "Recall@10",
                        "MRR",
                        "nDCG@10",
                        "p50 ms",
                        "p95 ms",
                    ],
                    rows,
                )
            )
            if skipped:
                sections.append("\n".join(skipped))
        else:
            sections.append(
                result_table(
                    [
                        "Corruption",
                        "TP",
                        "FP",
                        "FN",
                        "TN",
                        "Precision",
                        "Recall",
                        "False rejection",
                    ],
                    [
                        [
                            kind,
                            *[metrics[k] for k in ("tp", "fp", "fn", "tn")],
                            *[
                                number(metrics[k])
                                for k in ("precision", "recall", "false_rejection_rate")
                            ],
                        ]
                        for kind, metrics in run["offline"]["metrics"].items()
                    ],
                )
            )
            live = run["live"]
            if live["status"] != "measured":
                sections.append(f"Live citation evaluation skipped. {live['reason']}.")
            else:
                sections.append(
                    result_table(
                        [
                            "Stage",
                            "Citations",
                            "Errors",
                            "Citation error rate",
                            "Questions with citations",
                        ],
                        [
                            [
                                stage,
                                metrics["citations"],
                                metrics["errors"],
                                number(metrics["error_rate"]),
                                metrics["questions_with_citations"],
                            ]
                            for stage, metrics in live["metrics"].items()
                        ],
                    )
                )
            if live.get("model"):
                totals = live.get("paid_test_usage", {})
                dry = live["dry_run"]
                sections.append(
                    f"Live model `{live['model']}`. The {len(live['dry_run_rows'])}-question dev dry run recorded "
                    f"{dry['input_tokens']} input and {dry['output_tokens']} output tokens."
                )
                projection = live.get("projected_full_cost_usd")
                if projection is not None:
                    sections.append(
                        f"Projected round cost including prior reserves was ${projection:.6f}. "
                        f"The configured hard reservation cap was ${live['cap_usd']:.2f}."
                    )
                if totals:
                    sections.append(
                        f"The scored attempt recorded {totals['calls']} paid test calls, "
                        f"{totals['input_tokens']} input tokens (including "
                        f"{totals['cached_input_tokens']} cached) and {totals['output_tokens']} "
                        f"output tokens, priced at ${totals['cost_usd']:.6f}. "
                        f"Graded questions {live.get('scored_questions', 0)}, "
                        f"failed questions {live.get('failed_questions', 0)}, "
                        f"direct LOCATE questions excluded {len(live['unscored_locate_ids'])}."
                    )
                if live.get("unreconciled_spend_holdback_usd"):
                    sections.append(
                        f"The interrupted attempt has unreconciled usage. The resumed run "
                        f"reserved ${live['unreconciled_spend_holdback_usd']:.6f} for it. "
                        "That holdback is an estimate based on the dry run."
                    )
    return "\n\n".join(sections) + "\n"


def write_result(output: Path, kind, result):
    output.mkdir(exist_ok=True, parents=True)
    summary_file = output / "summary.json"
    summary = json.loads(summary_file.read_text()) if summary_file.exists() else {}
    for previous in summary.values():
        if (previous["dataset_sha256"], previous["split"]) != (
            result["dataset_sha256"],
            result["split"],
        ):
            raise ValueError("Use a different output directory for a different dataset or split")
    write_json(output / f"{kind}.json", result)

    def without_rows(value):
        if isinstance(value, dict):
            return {key: without_rows(item) for key, item in value.items() if key != "rows"}
        return value

    summary[kind] = without_rows(result)
    summary = {key: summary[key] for key in ("retrieval", "citations") if key in summary}
    write_json(summary_file, summary)
    rendered = render(summary)
    (output / "summary.md").write_text(rendered)
    print(rendered, end="")


def update_readme(summary_file, readme):
    opening = "<!-- benchmark-results:start -->"
    closing = "<!-- benchmark-results:end -->"
    content = readme.read_text()
    before, tail = content.split(opening, 1)
    _, after = tail.split(closing, 1)
    summary = json.loads(summary_file.read_text())
    tables = render(summary).split("\n\n", 1)[1]
    readme.write_text(before + opening + "\n\n" + tables + "\n" + closing + after)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Refresh generated README benchmark tables")
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--readme", type=Path, required=True)
    args = parser.parse_args()
    update_readme(args.summary, args.readme)
