"""Profile one frozen dev query per task and reuse the indexed fixture for paired runs."""

import argparse
import asyncio
import cProfile
import json
import pstats
import sqlite3
from dataclasses import replace
from pathlib import Path
from time import perf_counter

from sqlalchemy import func, select

from careerforge.application import Application
from careerforge.config import Settings
from careerforge.models import KnowledgeEmbedding, SourceSet

from .eval_dataset import CACHE, load_dataset
from .eval_report import write_json, write_result
from .eval_retrieval import ARMS, embed_corpus, evaluate, make_spec
from .eval_workspace import publication_corpus, workspace


async def prepare(settings, checkpoint, dataset, snapshots):
    with workspace(settings) as (app, actor, namespace):
        sources, publications = await publication_corpus(
            app, actor, namespace, dataset["repositories"], snapshots
        )
        funding = app.runtime.create_funding(actor, namespace, 1000)
        await embed_corpus(app, actor, namespace, funding, publications)
        checkpoint.mkdir(exist_ok=True)
        with sqlite3.connect(app.settings.database_url.split("///", 1)[1]) as src:
            with sqlite3.connect(checkpoint / "eval.db") as dest:
                src.backup(dest)
        write_json(checkpoint / "context.json", [actor, namespace, sources, publications])


async def profile(app, actor, namespace, sources, questions):
    tasks = dict.fromkeys(row["task_type"] for row in questions)
    representative = [next(row for row in questions if row["task_type"] == task) for task in tasks]
    rows = []
    for question in representative:
        spec = make_spec(question, sources, f"profile-{question['id']}")
        prof = cProfile.Profile()
        started = perf_counter()
        prof.enable()
        result = await app.retrieval.retrieve(actor, spec)
        prof.disable()
        elapsed = perf_counter() - started
        stats = pstats.Stats(prof)
        hotspots = [
            {
                "file": file.split("/src/")[-1].split("/site-packages/")[-1],
                "line": line,
                "function": name,
                "calls": calls,
                "cumulative_seconds": cumulative,
                "self_seconds": own,
            }
            for (file, line, name), (_, calls, own, cumulative, _) in sorted(
                stats.stats.items(), key=lambda item: -item[1][3]
            )
        ]
        rows.append(
            {
                "id": question["id"],
                "task": question["task_type"],
                "wall_seconds_with_profiler": elapsed,
                "top_cumulative": hotspots[:35],
                "project_hotspots": [
                    entry for entry in hotspots if entry["file"].startswith("careerforge/")
                ][:35],
                "selected": [unit["publication_id"] for unit in result["knowledge_units"]],
            }
        )
    return rows


async def main(args):
    dataset, snapshots, _, digest = load_dataset(args.dataset, args.cache)
    if (args.weights or args.rerank_prior_weight is not None) and args.split != "dev":
        raise ValueError("Channel weighting experiments are restricted to dev")
    overrides = (
        dict(zip(("lexical_weight", "topic_weight", "vector_weight"), args.weights, strict=True))
        if args.weights
        else {}
    )
    if args.rerank_prior_weight is not None:
        overrides["rerank_prior_weight"] = args.rerank_prior_weight
    settings = Settings.from_env()
    if not settings.local_retrieval_models:
        raise ValueError("The frozen evaluation fixture requires the pinned local models")
    checkpoint = args.checkpoint.resolve()
    if not (checkpoint / "context.json").exists():
        await prepare(settings, checkpoint, dataset, snapshots)
    actor, namespace, sources, publications = json.loads((checkpoint / "context.json").read_text())
    # Run each experiment on a byte-for-byte fresh copy of the same indexed
    # fixture. Receipts, cache state, and selection writes cannot leak between runs.
    args.output.mkdir(exist_ok=True, parents=True)
    with workspace(settings) as (temporary, _, _):
        path = temporary.settings.state_dir / "snapshot.db"
        with sqlite3.connect(checkpoint / "eval.db") as src, sqlite3.connect(path) as dest:
            src.backup(dest)
        app = Application(replace(temporary.settings, database_url=f"sqlite+pysqlite:///{path}"))
        try:
            questions = [row for row in dataset["questions"] if row["split"] == args.split]
            if args.task:
                if args.split != "dev":
                    raise ValueError("Task filters are for development runs")
                questions = [row for row in questions if row["task_type"] == args.task]
                if not questions:
                    raise ValueError(f"No dev questions for {args.task}")
            if args.profile:
                if args.split != "dev":
                    raise ValueError("Use dev questions for profiling")
                write_json(
                    args.output / "profile.json",
                    await profile(app, actor, namespace, sources, questions),
                )
            if args.arms:
                with app.db.read() as db:
                    for repo, source_id in sources.items():
                        source = db.get(SourceSet, source_id)
                        if (
                            source is None
                            or source.commit_sha != dataset["repositories"][repo]["commit"]
                        ):
                            raise ValueError(
                                f"Checkpoint does not match the dataset revision for {repo}"
                            )
                    indexed = db.scalar(
                        select(func.count()).where(
                            KnowledgeEmbedding.model_version == app.provider.profile_version
                        )
                    )
                    if indexed != sum(len(roster) for roster in publications.values()):
                        raise ValueError("Checkpoint does not contain the complete embedded corpus")
                arms = await evaluate(
                    app,
                    actor,
                    namespace,
                    questions,
                    sources,
                    publications,
                    dict.fromkeys(args.arms),
                    dataset["repositories"],
                    index_vectors=False,
                    recipe_overrides=overrides,
                )
                write_result(
                    args.output,
                    "retrieval",
                    {
                        "dataset_sha256": digest,
                        "split": args.split,
                        "questions": len(questions),
                        "embedding_model": settings.embedding_model,
                        "rerank_model": settings.rerank_model,
                        "indexed_publications": {
                            repo: len(items) for repo, items in publications.items()
                        },
                        "arms": arms,
                        "dev_recipe_overrides": overrides,
                    },
                )
        finally:
            app.db.engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--cache", default=CACHE, type=Path)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--task", help="Evaluate a single task on dev")
    parser.add_argument(
        "--weights",
        type=float,
        nargs=3,
        metavar=("LEXICAL", "TOPIC", "VECTOR"),
        help="Dev-only multipliers on the current fusion recipe",
    )
    parser.add_argument("--arms", nargs="+", choices=ARMS, default=[])
    parser.add_argument("--rerank-prior-weight", type=float)
    asyncio.run(main(parser.parse_args()))
