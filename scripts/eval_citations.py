"""Benchmark DevTutor's source citation gates and optional live Tutor review."""

import argparse
import asyncio
import json
import os
from itertools import chain
from pathlib import Path

from careerforge.config import Settings
from careerforge.errors import DomainError
from careerforge.services.knowledge import KnowledgeService
from careerforge.services.sources import SourceService

from .eval_dataset import load_dataset, validate_anchor
from .eval_report import write_result
from .eval_retrieval import add_arguments
from .eval_scoring import detection_summary
from .eval_workspace import import_snapshots, workspace

CORRUPTIONS = (
    "wrong_file",
    "shifted_range",
    "out_of_range",
    "absent_quote",
    "unrelated_lines",
    "different_commit",
)
ROLE = "analysis"
SESSION = "public-source-citation-eval"


def window(files, path, start, end):
    return "".join(files[path].splitlines(keepends=True)[start - 1 : end])


def corruption_cases(span, correct, files, alternate_files, alternate_commit, question_spans):
    path, start, end = (correct[k] for k in ("path", "first_line", "last_line"))
    size = len(files[path].splitlines())
    width = end - start + 1
    quote = correct["quote"]
    wrong_paths = [name for name in sorted(files) if name != path]
    wrong_file, wrong_start = next(
        (name, first)
        for first in dict.fromkeys((start, 1))
        for name in wrong_paths
        if len(files[name].splitlines()) >= first + width - 1
        and quote not in window(files, name, first, first + width - 1)
    )
    shifted = next(
        (
            first
            for first in chain((end + 1, start - width), range(1, size - width + 2))
            if 1 <= first <= size - width + 1
            and first != start
            and quote not in window(files, path, first, first + width - 1)
        ),
        None,
    )
    unrelated = next(
        (
            (n, line.rstrip("\n"))
            for n, line in enumerate(files[path].splitlines(keepends=True), 1)
            if len(line.strip()) >= 4
            and not any(
                s["repo"] == span["repo"]
                and s["path"] == path
                and s["first_line"] - 8 <= n <= s["last_line"] + 8
                for s in question_spans
            )
            and line.rstrip("\n") != quote
        ),
        None,
    )
    alt_lines = alternate_files[path].splitlines(keepends=True)
    alt_start = min(start, len(alt_lines))
    alt_end = min(end, len(alt_lines))
    changes = {
        "wrong_file": {
            "path": wrong_file,
            "first_line": wrong_start,
            "last_line": wrong_start + width - 1,
        },
        "out_of_range": {"first_line": size + 1, "last_line": size + width},
        "absent_quote": {"quote": quote + " [absent benchmark text]"},
    }
    if shifted is not None:
        changes["shifted_range"] = {"first_line": shifted, "last_line": shifted + width - 1}
    if unrelated is not None:
        changes["unrelated_lines"] = {
            "first_line": unrelated[0],
            "last_line": unrelated[0],
            "quote": unrelated[1],
        }
    changes["different_commit"] = {
        "commit": alternate_commit,
        "first_line": alt_start,
        "last_line": alt_end,
        "quote": "".join(alt_lines[alt_start - 1 : alt_end]).rstrip("\n"),
    }
    return {
        "control": correct,
        **{key: {**correct, **changes[key]} for key in CORRUPTIONS if key in changes},
    }


def verify(app, actor, namespace, expected_source, cited_source, value, claim):
    try:
        read = app.sources.read_span(
            actor,
            cited_source,
            value["path"],
            value["first_line"],
            value["last_line"],
            ROLE,
            SESSION,
        )
        # The production quote gate checks that a receipt belongs to the
        # expected source/version. A different pinned commit gets a different SourceSet.
        with app.db.transaction() as db:
            diagnostics = SourceService.inspect_quote_from_read(
                db,
                actor,
                expected_source,
                read["read_id"],
                value["quote"],
                ROLE,
                SESSION,
                None,
                claim=claim,
            )
            if diagnostics["match_count"] != 1:
                return diagnostics["code"]
            warning = diagnostics.get("relevance_warning")
            if warning:
                return warning
            evidence = SourceService.evidence_from_read(
                db,
                actor,
                namespace,
                expected_source,
                read["read_id"],
                value["quote"],
                ROLE,
                SESSION,
            )
            citation = KnowledgeService.evidence_dict(db, actor, evidence)
            if (citation["start_line"], citation["end_line"]) != (
                value["first_line"],
                value["last_line"],
            ):
                return "CANONICAL_LOCATOR_MISMATCH"
    except DomainError as error:
        return error.code
    return None


def offline(app, actor, namespace, dataset, rows, snapshots, alternates):
    repositories = dataset["repositories"]
    sources = import_snapshots(app, actor, namespace, repositories, snapshots)
    old_sources = import_snapshots(
        app, actor, namespace, repositories, alternates, "alternate_commit"
    )
    records = []
    unavailable = []
    for question in rows:
        for index, span in enumerate(question["gold"], start=1):
            repo = span["repo"]
            excerpt = validate_anchor(snapshots[repo], span).rstrip("\n")
            correct = {**span, "commit": question["commits"][repo], "quote": excerpt}
            cases = corruption_cases(
                span,
                correct,
                snapshots[repo],
                alternates[repo],
                repositories[repo]["alternate_commit"],
                question["gold"],
            )
            unavailable.extend(
                {"id": question["id"], "gold_span": index, "type": kind}
                for kind in CORRUPTIONS
                if kind not in cases
            )
            for kind, value in cases.items():
                error = verify(
                    app,
                    actor,
                    namespace,
                    sources[repo],
                    old_sources[repo] if kind == "different_commit" else sources[repo],
                    value,
                    excerpt,
                )
                records.append(
                    {
                        "id": question["id"],
                        "gold_span": index,
                        "claim": {"type": "literal_source_excerpt", "text": excerpt},
                        "citation": {key: val for key, val in value.items() if key != "anchor"},
                        "type": kind,
                        "corrupt": kind != "control",
                        "detected": error is not None,
                        "error": error,
                    }
                )
    return {
        "rows": records,
        **({"unavailable_corruptions": unavailable} if unavailable else {}),
        "metrics": {
            "overall": detection_summary(records),
            **{
                kind: detection_summary([r for r in records if r["type"] in {"control", kind}])
                for kind in CORRUPTIONS
            },
        },
    }


async def main(args):
    dataset, snapshots, alternates, digest = load_dataset(args.dataset, args.cache)
    rows = [row for row in dataset["questions"] if row["split"] == args.split]
    if not rows:
        raise ValueError(f"No questions in split {args.split}")
    settings = Settings.from_env()
    with workspace(settings) as context:
        result = offline(*context, dataset, rows, snapshots, alternates)
    from .eval_live_citations import budgeted_live

    if args.live_openai:
        if args.split != "test":
            raise ValueError("Budgeted OpenAI evaluation needs the test split for the final pass")
        live_result = await budgeted_live(
            settings,
            dataset,
            rows,
            snapshots,
            os.getenv("OPENAI_API_KEY"),
            args.output,
            json.loads(args.prior_dry_run.read_text()) if args.prior_dry_run else None,
            unreconciled=args.unreconciled_test_attempt,
            strict_review=args.strict_review,
            citation_claims=args.citation_claims,
            dry_only=args.dry_only,
            resume_dry_run=json.loads(args.resume_dry_run.read_text())
            if args.resume_dry_run
            else None,
            cap_microdollars=args.max_microdollars,
        )
    else:
        live_result = {"status": "skipped", "reason": "Budgeted live mode was not requested"}

    write_result(
        args.output,
        "citations",
        {
            "dataset_sha256": digest,
            "split": args.split,
            "questions": len(rows),
            "offline": result,
            "live": live_result,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    parser.add_argument("--live-openai", action="store_true")
    parser.add_argument("--prior-dry-run", type=Path)
    parser.add_argument("--unreconciled-test-attempt", action="store_true")
    parser.add_argument("--strict-review", action="store_true")
    parser.add_argument("--citation-claims", action="store_true")
    parser.add_argument("--dry-only", action="store_true")
    parser.add_argument("--resume-dry-run", type=Path)
    parser.add_argument("--max-microdollars", type=int, default=4_000_000)
    asyncio.run(main(parser.parse_args()))
