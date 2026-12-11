"""Prepare a deterministic review sample and ingest annotations without editing labels."""

import argparse
import csv
import json
import random
import re
from collections import Counter
from pathlib import Path

from .eval_dataset import CACHE, EVAL, load_dataset, validate_anchor
from .eval_report import write_json

SEED = 20261211
FIELDS = (
    "id",
    "task",
    "repositories",
    "question",
    "gold spans",
    "label correct? (Y/N)",
    "missing evidence?",
    "notes",
)
ANNOTATIONS = FIELDS[-3:]


def sample(dataset, seed=SEED):
    rng = random.Random(seed)
    held_out = sorted(
        (row for row in dataset["questions"] if row["split"] == "test"),
        key=lambda row: row["id"],
    )
    all_repos = Counter()
    selected = []
    for task in sorted({row["task_type"] for row in held_out}):
        choices = [row for row in held_out if row["task_type"] == task]
        rng.shuffle(choices)
        task_repos = Counter()
        for _ in range(6):
            row = min(
                choices,
                key=lambda item: (
                    sum(task_repos[repo] for repo in item["repos"]),
                    sum(all_repos[repo] for repo in item["repos"]),
                ),
            )
            selected.append(row)
            choices.remove(row)
            task_repos.update(row["repos"])
            all_repos.update(row["repos"])
    return selected


def review_rows(dataset, snapshots):
    for question in sample(dataset):
        gold = [
            {
                **span,
                "commit": question["commits"][span["repo"]],
                "source_lines": validate_anchor(snapshots[span["repo"]], span),
            }
            for span in question["gold"]
        ]
        yield {
            "id": question["id"],
            "task": question["task_type"],
            "repositories": ", ".join(question["repos"]),
            "question": question["question"],
            "gold spans": json.dumps(gold, ensure_ascii=False),
            **dict.fromkeys(ANNOTATIONS, ""),
        }


def pack(dataset, snapshots, output):
    rows = list(review_rows(dataset, snapshots))
    output.mkdir(parents=True, exist_ok=True)
    with (output / "human-review-sample.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    text = [
        "# Held-out evidence review",
        f"Thirty questions, six per task, chosen with seed {SEED}. Within each task, "
        "selection favors underrepresented repositories. Comparisons count for both sides.",
        "Judge whether the gold spans support the question and flag missing evidence. "
        "Record potentially missing paths or lines in the notes. Leave uncertain judgments blank. "
        "Use the CSV for machine-readable annotations.",
    ]
    for row in rows:
        text += [f"## {row['id']} · {row['task']}", row["question"]]
        for span in json.loads(row["gold spans"]):
            lines = span["source_lines"].splitlines()
            width = len(str(span["last_line"]))
            fenced = (
                max((len(m.group()) for line in lines for m in re.finditer(r"`+", line)), default=2)
                + 1
            )
            fence = "`" * fenced
            text += [
                f"{span['repo']} · `{span['commit']}` · `{span['path']}:{span['first_line']}–{span['last_line']}`",
                f"{fence}text\n"
                + "\n".join(
                    f"{number:{width}}  {line}"
                    for number, line in enumerate(lines, span["first_line"])
                )
                + f"\n{fence}",
            ]
        text.append(
            "| label correct? (Y/N) | missing evidence? | notes |\n| --- | --- | --- |\n| | | |"
        )
    (output / "human-review-sample.md").write_text("\n\n".join(text) + "\n", encoding="utf-8")


def record(dataset, snapshots, source_digest, annotations):
    expected = {row["id"]: row for row in review_rows(dataset, snapshots)}
    by_id = {row["id"]: row for row in annotations}
    if len(by_id) != len(annotations) or set(by_id) != set(expected):
        raise ValueError("Expected one annotation row for each sampled question")
    for question_id, row in by_id.items():
        original = expected[question_id]
        if any(row.get(field) != original[field] for field in FIELDS if field not in ANNOTATIONS):
            raise ValueError(f"Review source fields changed for {question_id}")
        for field in ANNOTATIONS[:2]:
            row[field] = row[field].strip().upper()
            if row[field] not in {"", "Y", "N"}:
                raise ValueError(f"Expected Y, N, or blank for {question_id} [{field}]")
    correct = Counter(row[ANNOTATIONS[0]] for row in annotations)
    missing = Counter(row[ANNOTATIONS[1]] for row in annotations)
    judged = correct["Y"] + correct["N"]
    dataset["provenance"]["human_review_agreement"] = {
        "source_dataset_sha256": source_digest,
        "seed": SEED,
        "scope": "held-out sample, agreement of one reviewer with original labels",
        "labeled": judged,
        "agreed": correct["Y"],
        "agreement": correct["Y"] / judged if judged else None,
        "missing_evidence": missing["Y"],
        "missing_evidence_judgments": missing["Y"] + missing["N"],
        "annotations": {
            key: {field: row[field] for field in ANNOTATIONS} for key, row in by_id.items()
        },
    }
    return dataset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=EVAL / "datasets/public-source-v2.json")
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=EVAL / "review")
    parser.add_argument("--apply", type=Path, help="Apply completed CSV annotations")
    parser.add_argument("--output-dataset", type=Path, help="Write a separate annotated dataset")
    args = parser.parse_args()
    dataset, snapshots, _, digest = load_dataset(args.dataset, args.cache)
    if args.apply:
        if not args.output_dataset or args.output_dataset.resolve() == args.dataset.resolve():
            parser.error("--apply requires a distinct --output-dataset")
        with args.apply.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != list(FIELDS):
                raise ValueError("Review CSV columns do not match the template")
            write_json(args.output_dataset, record(dataset, snapshots, digest, list(reader)))
    else:
        pack(dataset, snapshots, args.output)


if __name__ == "__main__":
    main()
