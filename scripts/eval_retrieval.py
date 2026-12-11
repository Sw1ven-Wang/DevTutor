"""Run the pinned public-source retrieval benchmark against DevTutor."""

import argparse
import asyncio
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path
from time import perf_counter

from sqlalchemy import func, select

from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.config import Settings
from careerforge.contracts import RetrievalTaskSpec
from careerforge.contracts_retrieval_ext import IndexJobInput
from careerforge.errors import DomainError
from careerforge.models import AgentRun, CodeSymbol
from careerforge.services.retrieval import EmbeddingResult
from careerforge.services.taxonomy import expand_query, resolve_topics
from careerforge.util import tokens

from .eval_dataset import CACHE, DATASET, EVAL, load_dataset
from .eval_report import write_result
from .eval_scoring import ranked_scores, retrieval_summary
from .eval_workspace import (
    begin,
    finish,
    lease,
    publication_corpus,
    scoped_publication_citations,
    workspace,
)

ARMS = (
    "lexical",
    "symbol",
    "vector",
    "product_offline",
    "hybrid_rrf_offline",
    "hybrid_rrf",
    "hybrid_rerank",
)


def add_arguments(parser):
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=EVAL / "results" / date.today().isoformat())
    parser.add_argument("--split", choices=("dev", "test"), default="test")


def configured(settings, role):
    try:
        OpenAICompatibleProvider(settings).validate_config(role)
    except DomainError as error:
        if error.code != "MODEL_NOT_CONFIGURED":
            raise
        return False
    return True


def normalize_span(span, repo, commit):
    return {
        "repo": repo,
        "commit": span.get("commit", commit),
        "path": span["path"],
        "first_line": span["start_line"],
        "last_line": span["end_line"],
        **({"symbol": span["symbol"], "parser": span["parser"]} if "symbol" in span else {}),
    }


def make_spec(row, sources, turn):
    return RetrievalTaskSpec(
        turn_id=turn,
        user_question=row["question"],
        task_type=row["task_type"],
        focus_revision=1,
        project_source_ids=[sources[repo] for repo in row["repos"]],
        per_project_limit=10,
    )


async def embed_corpus(app, actor, namespace, funding, per_repo):
    for repo, pubs in per_repo.items():
        for offset in range(0, len(pubs), 256):
            batch = pubs[offset : offset + 256]
            run = lease(
                app,
                app.retrieval.start_index(
                    actor,
                    IndexJobInput(
                        namespace_id=namespace,
                        funding_id=funding,
                        publication_ids=batch,
                        batch_size=16,
                        call_cap=(len(batch) + 15) // 16,
                        idempotency_key=f"{repo}-{offset}",
                        confirm="INDEX",
                    ),
                ),
            )
            with app.db.read() as db:
                active = db.get(AgentRun, run[0])
            try:
                with app.runtime.maintain_lease(*run):
                    await app.retrieval.execute_index(active, run[1], run[2])
            except DomainError:
                app.runtime.finish(*run, "failed")
                raise
            finish(app, run)


async def channel_query(app, actor, spec, arm, run, citation_index):
    service = app.retrieval
    question = spec.user_question
    variants = expand_query(app.db, question, resolve_topics(app.db, question, actor), actor)
    terms = tokens(" ".join(variants))
    if arm == "vector":
        classes, dependencies = service.gateway.policy_egress_inputs(
            run[0], "embedding", ["learning_state"], []
        )
        response = await service.gateway.call(
            *run,
            "eval-embedding",
            "embedding",
            "Embed the search query.",
            {"texts": [service._embedding_text(" ".join(variants))]},
            EmbeddingResult,
            data_classes=classes,
            access_dependencies=dependencies,
        )
        vectors = EmbeddingResult.model_validate(response.structured).vectors
        service._valid_vectors(vectors, 1)
    with app.db.read() as db:
        if arm == "symbol":
            return [
                [symbol]
                for symbol in service._symbols(
                    db, actor, spec.project_source_ids, terms, exact_query=question
                )
            ], None
        pubs = app.knowledge.selected_publications(db, actor, spec.project_source_ids, [])
        ids = [p.id for p in pubs]
        ranking = (
            service._lexical(db, ids, terms)
            if arm == "lexical"
            else service._vector(db, ids, vectors[0], service.gateway.provider.profile_version)
        )
        return [citation_index[pid] for pid in ranking], None


async def evaluate(
    app,
    actor,
    namespace,
    rows,
    sources,
    per_repo,
    statuses,
    repositories,
    *,
    index_vectors=True,
    recipe_overrides=None,
):
    by_source = {source: repo for repo, source in sources.items()}
    with app.db.read() as db:
        # Resolve immutable, authorized benchmark publications once outside the timer.
        citation_index = {
            pid: scoped_publication_citations(app, actor, db, pid)
            for publications in per_repo.values()
            for pid in publications
        }
    funding = app.runtime.create_funding(actor, namespace, 1000)
    if index_vectors and any(
        arm in statuses and statuses[arm] is None
        for arm in ("vector", "hybrid_rrf", "hybrid_rerank")
    ):
        try:
            await embed_corpus(app, actor, namespace, funding, per_repo)
        except DomainError as error:
            for arm in ("vector", "hybrid_rrf", "hybrid_rerank"):
                if arm in statuses and statuses[arm] is None:
                    statuses[arm] = f"Production indexing failed ({error.code})"
    arms = {}
    for arm, reason in statuses.items():
        records = []
        if reason is None:
            for row in rows:
                spec = make_spec(row, sources, f"{arm}-{row['id']}")
                run = (
                    begin(app, actor, namespace, funding, "research", {}, 4, spec.turn_id)
                    if arm in {"vector", "hybrid_rrf", "hybrid_rerank"}
                    else None
                )
                started = perf_counter()
                try:
                    if arm in {"lexical", "symbol", "vector"}:
                        ranked, plan = await channel_query(
                            app, actor, spec, arm, run, citation_index
                        )
                    else:
                        result = await app.retrieval.retrieve(
                            actor,
                            spec,
                            run,
                            {
                                "vector_enabled": arm != "product_offline",
                                "rerank_enabled": arm == "hybrid_rerank",
                                "offline_rrf": arm == "hybrid_rrf_offline",
                                **(recipe_overrides or {}),
                            },
                            step_prefix=arm + ":",
                        )
                        ranked = [unit["citations"] for unit in result["knowledge_units"]]
                        plan = result["plan"]
                except DomainError as error:
                    if run is None:
                        raise
                    finish(app, run, "failed")
                    records.append({"id": row["id"], "task": row["task_type"], "error": error.code})
                    continue
                latency = (perf_counter() - started) * 1000
                if run:
                    finish(app, run)
                predicted = [
                    [
                        normalize_span(
                            span,
                            (repo := by_source[span["source_id"]]),
                            repositories[repo]["commit"],
                        )
                        for span in unit
                    ]
                    for unit in ranked
                ]
                gold = [{**span, "commit": row["commits"][span["repo"]]} for span in row["gold"]]
                records.append(
                    {
                        "id": row["id"],
                        "task": row["task_type"],
                        "gold": gold,
                        "ranked": predicted,
                        "plan": plan,
                        "latency_ms": latency,
                        "scores": ranked_scores(predicted, gold),
                    }
                )
        errors = Counter(record["error"] for record in records if "error" in record)
        if errors:
            reason = f"Only partial coverage due to provider/service failures: {dict(errors)}"
        arms[arm] = {
            "status": "skipped" if reason else "measured",
            "reason": reason,
            "metrics": {}
            if reason
            else {
                "overall": retrieval_summary(records),
                **{
                    task: retrieval_summary([row for row in records if row["task"] == task])
                    for task in sorted({row["task"] for row in records})
                },
            },
            "rows": records,
        }
    return arms


async def main(args):
    dataset, snapshots, _, digest = load_dataset(args.dataset, args.cache)
    rows = [row for row in dataset["questions"] if row["split"] == args.split]
    if not rows:
        raise ValueError(f"No questions in split {args.split}")
    settings = Settings.from_env()
    embedding = configured(settings, "embedding")
    rerank = configured(settings, "reranker")
    missing_embedding = "No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL"
    statuses = dict.fromkeys(ARMS)
    if not embedding:
        settings = replace(settings, embedding_model="")
        statuses.update(vector=missing_embedding, hybrid_rrf=missing_embedding)
    if not rerank:
        settings = replace(settings, rerank_model="")
    if not embedding or not rerank:
        statuses["hybrid_rerank"] = "; ".join(
            filter(
                None,
                [
                    missing_embedding if not embedding else None,
                    "No configured RERANK_URL, RERANK_API_KEY and RERANK_MODEL"
                    if not rerank
                    else None,
                ],
            )
        )
    with workspace(settings) as (app, actor, namespace):
        sources, per_repo = await publication_corpus(
            app, actor, namespace, dataset["repositories"], snapshots
        )
        arms = await evaluate(
            app,
            actor,
            namespace,
            rows,
            sources,
            per_repo,
            {arm: statuses[arm] for arm in args.arms},
            dataset["repositories"],
        )
        with app.db.read() as db:
            parsers = {
                repo: dict(
                    db.execute(
                        select(CodeSymbol.parser, func.count())
                        .where(CodeSymbol.source_id == source)
                        .group_by(CodeSymbol.parser)
                    ).all()
                )
                for repo, source in sources.items()
            }
    write_result(
        args.output,
        "retrieval",
        {
            "dataset_sha256": digest,
            "split": args.split,
            "questions": len(rows),
            "indexed_publications": {repo: len(items) for repo, items in per_repo.items()},
            "indexed_symbols_by_parser": parsers,
            "embedding_model": settings.embedding_model or None,
            "rerank_model": settings.rerank_model or None,
            "arms": arms,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    parser.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS)
    asyncio.run(main(parser.parse_args()))
