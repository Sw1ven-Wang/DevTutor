"""Benchmark line, file, and exact-citation refresh on frozen real Git descendants."""

import argparse
import asyncio
import json
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles
from time import perf_counter

from careerforge.models import SourceSet
from careerforge.services.freshness_mapping import (
    PRESERVED,
    CitationMapper,
    line_window,
    parse_hunks,
)
from careerforge.services.sources import SourceService

from .eval_dataset import CACHE, EVAL, git, load_dataset, snapshot_files, validate_anchor
from .eval_report import result_table, write_json
from .eval_scoring import detection_summary

MANIFEST = EVAL / "datasets/freshness-v1.json"
ARMS = ("file", "line_overlap", "content")


def open_history(key, spec, cache):
    directory = cache / f"{key}.git"
    if not directory.exists():
        directory.mkdir(parents=True)
        git(directory, "init", "--quiet", "--bare")
    for sha in (spec["commit"], *(item["commit"] for item in spec["targets"])):
        if len(sha) != 40 or any(character not in "0123456789abcdef" for character in sha):
            raise ValueError("Expected full hexadecimal Git object ID")
        try:
            git(directory, "cat-file", "-e", sha + "^{commit}")
        except subprocess.CalledProcessError:
            git(directory, "fetch", "--quiet", "--no-tags", spec["url"], sha)
    return directory


def git_diff(directory, base, target, *options, path=None):
    return git(
        directory,
        "--literal-pathspecs",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        *options,
        base,
        target,
        "--",
        *([path] if path else []),
    )


def gold_range(hunks, first, last):
    """Independent histogram diff projection of source lines, including replacements."""
    lines = set()
    for number in range(first, last + 1):
        shift = 0
        for hunk in hunks:
            if hunk.old_count and hunk.old_start <= number < hunk.old_start + hunk.old_count:
                lines.update(range(hunk.new_start, hunk.new_start + hunk.new_count))
                break
            if hunk.old_start < number and hunk.old_start + hunk.old_count <= number:
                shift += hunk.new_count - hunk.old_count
        else:
            lines.add(number + shift)
    return (min(lines), max(lines)) if lines else None


def load_history(manifest_path, cache):
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    questions = {}
    pins = {}
    originals = {}
    for name in manifest["question_datasets"]:
        dataset, snapshots, _, _ = load_dataset(EVAL / "datasets" / name)
        for key, spec in dataset["repositories"].items():
            pins[key] = spec
            originals[key] = snapshots[key]
            questions[key] = [row for row in dataset["questions"] if key in row["repos"]]
    histories = {}
    for key, spec in manifest["repositories"].items():
        if (pins[key]["commit"], pins[key]["url"]) != (spec["commit"], spec["url"]):
            raise ValueError(f"Unexpected baseline repository or pin for {key}")
        directory = open_history(key, spec, cache)
        histories[key] = (directory, spec["targets"])
    return sha256(raw).hexdigest(), pins, questions, originals, histories


def measure(loaded):
    digest, pins, questions, originals, histories = loaded
    commit_rows = []
    all_units = []
    for repo, (history, commits) in histories.items():
        base = pins[repo]["commit"]
        before = originals[repo]
        old_idx = SourceService.static_index(SourceSet(id="old", files=before))[1]
        # Validation has already checked the exact anchors in pinned A.
        cited_paths = {
            span["path"] for q in questions[repo] for span in q["gold"] if span["repo"] == repo
        }
        for commit in commits:
            sha = commit["commit"]
            git(history, "merge-base", "--is-ancestor", base, sha)
            after = snapshot_files(history, sha)
            changed = set(
                git_diff(history, base, sha, "--name-only", "--no-renames").decode().splitlines()
            )
            if sorted(changed & cited_paths) != commit["cited_files_changed"]:
                raise ValueError(f"Changed files differ from frozen manifest at {sha}")
            oracle = {
                path: parse_hunks(
                    git_diff(
                        history, base, sha, "--histogram", "--unified=0", "--no-renames", path=path
                    )
                )
                for path in sorted(changed & cited_paths)
            }
            started = perf_counter()
            mapper = CitationMapper(
                before,
                after,
                old_idx,
                SourceService.static_index(SourceSet(id="new", files=after))[1],
            )
            elapsed = perf_counter() - started
            commit_units = []
            for question in questions[repo]:
                unit = {
                    "id": f"{repo}:{sha}:{question['id']}",
                    "repo": repo,
                    "base": base,
                    "commit": sha,
                    "question": question["question"],
                    "task_type": question["task_type"],
                    "split": question["split"],
                    "spans": [],
                }
                for index, span in enumerate(question["gold"]):
                    if span["repo"] != repo:
                        continue
                    path, first, last = span["path"], span["first_line"], span["last_line"]
                    quote = validate_anchor(before, span)
                    oracle_hunks = oracle.get(path, [])
                    gold = gold_range(oracle_hunks, first, last) if path in after else None
                    excerpt = (
                        line_window(after[path].splitlines(keepends=True), *gold) if gold else ""
                    )
                    expected = span["anchor"] not in excerpt
                    tick = perf_counter()
                    mapped = mapper.map(path, first, last, quote)
                    elapsed += perf_counter() - tick
                    unit["spans"].append(
                        {
                            **span,
                            "citation_id": f"span-{index}",
                            "old_quote": quote,
                            "gold_range": gold,
                            "gold_affected": expected,
                            "file_affected": path in changed,
                            "line_overlap_affected": any(
                                hunk.touches(first, last) for hunk in oracle_hunks
                            ),
                            "content_affected": mapped["status"] not in PRESERVED,
                            "shifted_unchanged": bool(
                                gold and gold != (first, last) and excerpt == quote
                            ),
                            "mapping": mapped,
                        }
                    )
                unit["affected"] = any(span["gold_affected"] for span in unit["spans"])
                unit["predicted"] = {
                    arm: any(span[f"{arm}_affected"] for span in unit["spans"]) for arm in ARMS
                }
                commit_units.append(unit)
            counted = Counter(unit["affected"] for unit in commit_units)
            commit_rows.append(
                {
                    "repo": repo,
                    **commit,
                    "units": len(commit_units),
                    "gold_affected": counted[True],
                    "gold_unaffected": counted[False],
                    "latency_ms": 1000 * elapsed,
                }
            )
            all_units.extend(commit_units)
    return {
        "dataset_sha256": digest,
        "commits": commit_rows,
        "units": all_units,
        "metrics": metrics(all_units, commit_rows),
    }


def metrics(units, commits):
    arms = {}
    for strategy in ARMS:
        detections = detection_summary(
            [{"corrupt": row["affected"], "detected": row["predicted"][strategy]} for row in units]
        )
        precision, recall = detections["precision"], detections["recall"]
        review = sum(row["predicted"][strategy] for row in units)
        arms[strategy] = {
            **detections,
            "f1": 2 * precision * recall / (precision + recall) if precision and recall else 0,
            "reverify_units": review,
            "full_rebuild_units": len(units),
            "work_saved": (len(units) - review) / len(units),
        }
    shifts = [span for unit in units for span in unit["spans"] if span["shifted_unchanged"]]
    correct = sum(
        span["mapping"]["status"] == "remapped"
        and span["mapping"]["target"]["path"] == span["path"]
        and (span["mapping"]["target"]["start_line"], span["mapping"]["target"]["end_line"])
        == tuple(span["gold_range"])
        for span in shifts
    )
    times = [row["latency_ms"] for row in commits]
    return {
        "strategies": arms,
        "shifted_exact_remaps": correct,
        "shifted_unchanged_spans": len(shifts),
        "p50_ms": median(times),
        "p95_ms": quantiles(times, n=20, method="inclusive")[18],
    }


def render(result, live):
    data = result["metrics"]
    return (
        "\n\n".join(
            [
                "# Knowledge freshness evaluation",
                f"Frozen Git targets SHA-256 `{result['dataset_sha256']}`. Detection is scored by question "
                "and target commit, restricted to that repository's original gold spans. A question is "
                "affected if any gold anchor is absent from its histogram-diff projected span at B.",
                result_table(
                    [
                        "Repository",
                        "Targets",
                        "No cited files changed",
                        "Pairs",
                        "Affected",
                        "Unaffected",
                    ],
                    [
                        [
                            repo,
                            len(group),
                            sum(not row["cited_files_changed"] for row in group),
                            *[
                                sum(row[key] for row in group)
                                for key in ("units", "gold_affected", "gold_unaffected")
                            ],
                        ]
                        for repo in dict.fromkeys(row["repo"] for row in result["commits"])
                        if (group := [row for row in result["commits"] if row["repo"] == repo])
                    ],
                ),
                result_table(
                    [
                        "Strategy",
                        "TP",
                        "FP",
                        "FN",
                        "TN",
                        "Precision",
                        "Recall",
                        "F1",
                        "Reverify / build all",
                        "Work saved",
                    ],
                    [
                        [
                            strategy,
                            *[stats[key] for key in ("tp", "fp", "fn", "tn")],
                            *[f"{stats[key]:.2%}" for key in ("precision", "recall", "f1")],
                            f"{stats['reverify_units']}/{stats['full_rebuild_units']}",
                            f"{stats['work_saved']:.2%}",
                        ]
                        for strategy, stats in data["strategies"].items()
                    ],
                ),
                f"Exact remaps of shifted, unchanged spans {data['shifted_exact_remaps']}/"
                f"{data['shifted_unchanged_spans']}. Detector p50/p95 "
                f"{data['p50_ms']:.2f}/{data['p95_ms']:.2f} ms per commit, including target symbol indexing "
                "and production Git diff and mapping. Git object fetch, gold scoring and model calls are outside the timer.",
                "## Detector latency by target commit",
                result_table(
                    ["Repository", "Commit B", "PR head", "Gold affected / pairs", "Detector ms"],
                    [
                        [
                            row["repo"],
                            "`" + row["commit"][:12] + "`",
                            ", ".join(str(number) for number in row["prs"]) or "—",
                            f"{row['gold_affected']}/{row['units']}",
                            f"{row['latency_ms']:.2f}",
                        ]
                        for row in result["commits"]
                    ],
                ),
                "## Live re-verification",
                live,
            ]
        )
        + "\n"
    )


def update_readme(readme, result, live):
    data = result["metrics"]
    content = data["strategies"]["content"]
    table = result_table(
        [
            "Knowledge freshness",
            "Affected precision / recall",
            "Exact remaps",
            "Review units avoided",
            "Detector p50 / p95",
            "Live re-verification",
        ],
        [
            [
                f"{len(result['commits'])} descendant commits",
                f"{content['precision']:.2%} / {content['recall']:.2%}",
                f"{data['shifted_exact_remaps']}/{data['shifted_unchanged_spans']}",
                f"{content['full_rebuild_units'] - content['reverify_units']}/{content['full_rebuild_units']} ({content['work_saved']:.2%})",
                f"{data['p50_ms']:.2f} / {data['p95_ms']:.2f} ms",
                f"{live['selected_units']} units, USD {live['paid_test_usage']['cost_usd']:.6f}"
                if live.get("status") == "measured"
                else "—",
            ]
        ],
    )
    marker = "<!-- freshness headline -->"
    text = readme.read_text()
    if marker in text:
        head, _, tail = text.split(marker, 2)
        text = head + marker + "\n" + table + "\n" + marker + tail
    else:
        anchor = "<!-- headline results -->"
        first = text.index(anchor)
        end = text.index(anchor, first + len(anchor)) + len(anchor)
        text = text[:end] + "\n\n" + marker + "\n" + table + "\n" + marker + text[end:]
    readme.write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=MANIFEST)
    parser.add_argument("--cache", type=Path, default=CACHE / "freshness-history")
    parser.add_argument("--output", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", choices=("dry", "resume"))
    mode.add_argument("--report", action="store_true")
    parser.add_argument("--readme", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.report:
        from .eval_freshness_live import live_markdown

        result = json.loads((args.output / "freshness.json").read_text())
        live_file = args.output / "live.json"
        live = (
            json.loads(live_file.read_text())
            if live_file.exists()
            else {
                "status": "skipped",
                "reason": "Skipped. Paid live mode was not requested.",
            }
        )
        (args.output / "summary.md").write_text(render(result, live_markdown(live)))
        if args.readme:
            update_readme(args.readme, result, live)
        return
    loaded = load_history(args.dataset, args.cache)
    if args.live:
        from .eval_freshness_live import measure_live

        asyncio.run(measure_live(args, loaded))
        return
    result = measure(loaded)
    write_json(args.output / "freshness.json", result)
    write_json(
        args.output / "summary.json",
        {key: value for key, value in result.items() if key != "units"},
    )
    (args.output / "summary.md").write_text(
        render(result, "Skipped. Paid live mode was not requested.")
    )


if __name__ == "__main__":
    main()
