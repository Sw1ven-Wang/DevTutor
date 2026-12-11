"""Isolate the effect of carrying upstream rank into bounded consumption on dev."""

import argparse
import asyncio
from collections import Counter
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from careerforge.config import Settings
from careerforge.contracts import TaskType

from .eval_dataset import CACHE, load_dataset
from .eval_report import write_json
from .eval_retrieval import embed_corpus, make_spec, normalize_span
from .eval_scoring import ranked_scores, retrieval_summary
from .eval_workspace import begin, finish, publication_corpus, workspace


async def compare(dataset_path, cache):
    data, snapshots, _, digest = load_dataset(dataset_path, cache)
    tasks = (TaskType.CONCEPT, TaskType.ARCHITECTURE, TaskType.COMPARE)
    selected = [
        next(q for q in data["questions"] if q["split"] == "dev" and q["task_type"] == task)
        for task in tasks
    ]
    settings = Settings.from_env()
    if not settings.local_retrieval_models:
        raise ValueError("Set CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1")
    with workspace(settings) as (app, actor, namespace):
        sources, publications = await publication_corpus(
            app, actor, namespace, data["repositories"], snapshots
        )
        repo_by_source = {value: key for key, value in sources.items()}
        funding = app.runtime.create_funding(actor, namespace, 1000)
        await embed_corpus(app, actor, namespace, funding, publications)
        original = app.cache.singleflight

        async def drop_order(*args, **kwargs):
            payload = await original(*args, **kwargs)
            return {**payload, "ranked_ids": []}

        results = {"without_upstream_order": [], "with_upstream_order": []}
        for index, row in enumerate(selected):
            alternating_arms = list(results)[:: (-1 if index % 2 else 1)]
            for arm in alternating_arms:
                spec = make_spec(row, sources, f"{arm}-{row['id']}")
                run = begin(app, actor, namespace, funding, "research", {}, 4, spec.turn_id)
                with patch.object(
                    app.cache,
                    "singleflight",
                    drop_order if arm == "without_upstream_order" else original,
                ):
                    started = perf_counter()
                    found = await app.retrieval.retrieve(actor, spec, run, step_prefix=arm + ":")
                    elapsed = (perf_counter() - started) * 1_000
                finish(app, run)
                if found["plan"]["fusion"] != "rrf" or found["plan"]["rerank"] != "enabled":
                    raise RuntimeError("Expected local model fusion and reranking")
                gold = [{**span, "commit": row["commits"][span["repo"]]} for span in row["gold"]]
                ranked = []
                for unit in found["knowledge_units"]:
                    locations = []
                    for span in unit["citations"]:
                        repo = repo_by_source[span["source_id"]]
                        locations.append(normalize_span(span, repo, row["commits"][repo]))
                    ranked.append(locations)
                results[arm].append(
                    {
                        "id": row["id"],
                        "task": row["task_type"],
                        "latency_ms": elapsed,
                        "ranked": ranked,
                        "gold": gold,
                        "scores": ranked_scores(ranked, gold),
                    }
                )
    return {
        "dataset_sha256": digest,
        "split": "dev",
        "questions_per_task": Counter(row["task_type"] for row in selected),
        "ablation": "Same reviewed publications, reranker and permissions with or without the upstream ordering hint.",
        "arms": {
            name: {"rows": rows, "metrics": retrieval_summary(rows)}
            for name, rows in results.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--cache", default=CACHE, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    write_json(args.output, asyncio.run(compare(args.dataset, args.cache)))
