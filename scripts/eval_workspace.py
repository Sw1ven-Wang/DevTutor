"""Disposable application, real source import and synthetic publication materialization."""

from contextlib import contextmanager
from dataclasses import replace
from itertools import count
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from careerforge.adapters.model import ModelGateway
from careerforge.application import Application
from careerforge.contracts import AnalysisOutput, ImportSourceInput, ModelOutput
from careerforge.contracts.scoped_review import (
    REVIEW_READ_COMPLETION,
    SCOPED_REVIEW_VERSION,
    ScopedCoverageOutput,
    ScopedReviewOutput,
)
from careerforge.models import UnitVersion
from careerforge.services.consumer_context import CONSUMER_CONTEXT_CONTRACT, standalone_fact_ids
from careerforge.services.sources import LICENSE_ALLOWLIST, READ_MAX_CHARACTERS
from careerforge.util import fingerprint

WORKER = "public-source-eval"
PUBLICATION_BATCH = 5
CHUNK_LINES = 16


class ExactExcerptFixture:
    """Deterministic review receipts for verbatim one-fact fixtures, only."""

    profile_version = "public-source-excerpt-fixture-v1"
    synthetic = True

    async def complete(self, request):
        if request["role"] not in {"reviewer", "coverage"}:
            raise AssertionError("Unexpected fixture role")
        return ModelOutput(synthetic=True, structured=request["context"]["fixture_output"])


@contextmanager
def workspace(settings, *, provider=None):
    with TemporaryDirectory(prefix="devtutor-public-eval-") as directory:
        app = Application(
            replace(
                settings,
                mode="test",
                database_url=f"sqlite+pysqlite:///{directory}/eval.db",
                state_dir=Path(directory),
                allow_fixture_publication=True,
                workflow_engine="legacy",
                session_graph_version="knowledge-session-v1",
                learning_graph_version=None,
                evolution_graph_enabled=False,
            ),
            provider=provider,
        )
        owner = app.bootstrap()
        try:
            yield app, owner["principal_id"], owner["namespace_id"]
        finally:
            app.db.engine.dispose()


def import_snapshots(app, actor, namespace, repositories, snapshots, pin="commit"):
    return {
        name: app.sources.import_source(
            actor,
            ImportSourceInput(
                namespace_id=namespace,
                repository_key=repo["repository_key"],
                commit_sha=repo[pin],
                license_id=repo["license"],
                files=snapshots[name],
                rights_confirmed=repo["license"] not in LICENSE_ALLOWLIST,
                source_metadata={"evaluation_snapshot": True},
            ),
        )
        for name, repo in repositories.items()
    }


def begin(app, actor, namespace, funding, workflow, manifest, cap, key):
    identifier = app.runtime.create(actor, namespace, funding, workflow, manifest, cap, key)
    return lease(app, identifier)


def lease(app, identifier):
    epoch = app.runtime.claim(identifier, WORKER)
    if epoch is None:
        raise RuntimeError(f"Could not lease {identifier}")
    return identifier, epoch, WORKER


def finish(app, run, status="succeeded"):
    if not app.runtime.finish(*run, status):
        raise RuntimeError(f"Could not finish {run[0]}")


def source_chunks(files, language):
    """Cover all tracked source-language files, including tests, in path order."""
    suffix = {"go": ".go", "python": ".py"}[language]
    for path, text in sorted(files.items()):
        if not path.endswith(suffix):
            continue
        lines = text.splitlines(keepends=True)
        for offset in range(0, len(lines), CHUNK_LINES):
            block = lines[offset : offset + CHUNK_LINES]
            quote = "".join(block).rstrip("\n")
            if len(quote.strip()) < 4:
                continue
            if len(quote) > min(2000, READ_MAX_CHARACTERS - 1):
                raise ValueError(f"Source block exceeds fixture contract: {path}:{offset + 1}")
            yield path, offset + 1, offset + len(block), quote


async def materialize_batch(app, gateway, actor, namespace, funding, source, language, chunks, key):
    review_calls = 2 * len(chunks)
    parent = begin(app, actor, namespace, funding, "knowledge_build", {}, review_calls + 1, key)
    analysis = lease(
        app,
        app.runtime.create_child(
            *parent,
            "analysis",
            "analysis",
            {"source_ids": [source], "max_units": len(chunks)},
            1,
        ),
    )
    units = []
    for path, start, end, quote in chunks:
        read = app.sources.read_span(actor, source, path, start, end, "analysis", key, analysis[0])
        units.append(
            {
                "subject_key": f"chunk-{len(units)}",
                "title": f"{path}:{start}-{end}",
                "applicability": f"{path}:{start}",
                "unit_type": "implementation",
                "claims": [
                    {
                        "key": "excerpt",
                        "statement": quote,
                        "kind": "source_fact",
                        "support": [{"read_id": read["read_id"], "quote": quote}],
                    }
                ],
                "topics": [{"topic_key": f"code.{language}", "relation": "mentions"}],
            }
        )
    versions = app.knowledge.save_analysis(
        actor, *analysis, source, key, AnalysisOutput.model_validate({"units": units}), True
    )
    finish(app, analysis)
    reviewer = lease(
        app,
        app.runtime.create_child(
            *parent,
            "review",
            "review",
            {
                "unit_version_ids": versions,
                "knowledge_review_contract_version": SCOPED_REVIEW_VERSION,
                "review_read_completion": REVIEW_READ_COMPLETION,
                "model_profile": gateway.provider.profile_version,
            },
            review_calls,
        ),
    )
    reviews = []
    for version, (path, start, end, quote) in zip(versions, chunks, strict=True):
        session = "reviewer:" + version
        read = app.sources.read_span(
            actor, source, path, start, end, "reviewer", session, reviewer[0]
        )
        if read["content"].rstrip("\n") != quote:
            raise ValueError(f"Fixture excerpt differs from independent read: {path}:{start}")
        bundle = {"role": "reviewer", "session_key": session, "reads": [read]}
        app.runtime.save_stage(*reviewer, "independent:" + version, bundle)
        with app.db.read() as db:
            subject = app.knowledge._scope_subject_in(db, actor, db.get(UnitVersion, version))
        (element,) = subject["elements"]
        claim_id = element["claim_id"]
        identity = {key: subject[key] for key in ("unit_version_id", "content_hash", "render_hash")}
        review_reply = await gateway.call(
            *reviewer,
            "review.final:" + version,
            "reviewer",
            "Synthetic exact excerpt fixture.",
            {
                "fixture_output": {
                    "claim_decisions": [
                        {
                            "claim_id": claim_id,
                            "outcome": "supported_within_scope",
                            "independent_reads": [{"read_id": read["read_id"], "quote": quote}],
                            "boundary": "Synthetic publication fixture containing verbatim source bytes.",
                        }
                    ],
                    "accepted_topic_link_ids": subject["topic_link_ids"],
                    "accepted_facet_ids": [],
                    "blocking_issues": [],
                    "decision": "accept_scoped",
                    "scope_review": {
                        **identity,
                        "standalone_claim_ids": [claim_id],
                        "issue_scopes": [],
                        "global_blocking_issues": [],
                    },
                }
            },
            ScopedReviewOutput,
            data_classes=["private_source"],
            access_dependencies=[version],
        )
        review = ScopedReviewOutput.model_validate(review_reply.structured)
        coverage_reply = await gateway.call(
            *reviewer,
            "coverage:" + version,
            "coverage",
            "Synthetic exact excerpt fixture.",
            {
                "fixture_output": {
                    "all_facts_bound": True,
                    "conditions_preserved": True,
                    "uncovered_elements": [],
                    "unsupported_titles": [],
                    "rationale_codes": [],
                    "scope_audit": {
                        **identity,
                        "reviewer_output_hash": fingerprint(review.model_dump(mode="json")),
                        "elements": [
                            {
                                **{
                                    k: element[k]
                                    for k in ("element_id", "claim_id", "fact_atom_id")
                                },
                                "fact_bound": True,
                                "conditions_preserved": True,
                                "standalone": True,
                                "reason": "Fixture fact is the verbatim source excerpt.",
                            }
                        ],
                        "global_blocking_issues": [],
                    },
                }
            },
            ScopedCoverageOutput,
            data_classes=["private_source"],
            access_dependencies=[version],
        )
        review_id = app.knowledge.save_review(
            actor,
            *reviewer,
            version,
            session,
            bundle,
            review,
            ScopedCoverageOutput.model_validate(coverage_reply.structured),
        )
        reviews.append(review_id)
    finish(app, reviewer)
    publications = []
    for review_id in reviews:
        publication = app.knowledge.publish(actor, *parent, review_id)
        if not publication:
            raise RuntimeError(f"Synthetic publication fixture rejected: {review_id}")
        app.retrieval.index_lexical(actor, publication)
        publications.append(publication)
    finish(app, parent)
    return publications


async def publication_corpus(app, actor, namespace, repositories, snapshots):
    # Ranking uses publication/fact IDs to break ties. Fix fixture IDs only while
    # materializing the input; everything downstream uses the unmodified ranker.
    sequence = count(1)

    def fixture_id():
        return f"eval{next(sequence):028x}"

    with (
        patch("careerforge.services.dependencies.uid", fixture_id),
        patch("careerforge.services.knowledge.uid", fixture_id),
    ):
        gateway = ModelGateway(app.runtime, ExactExcerptFixture(), app.settings)
        sources = import_snapshots(app, actor, namespace, repositories, snapshots)
        funding = app.runtime.create_funding(actor, namespace, 10000)
        per_repo = {}
        for name, repo in repositories.items():
            chunks = list(source_chunks(snapshots[name], repo["language"]))
            publications = []
            for pos in range(0, len(chunks), PUBLICATION_BATCH):
                publications.extend(
                    await materialize_batch(
                        app,
                        gateway,
                        actor,
                        namespace,
                        funding,
                        sources[name],
                        repo["language"],
                        chunks[pos : pos + PUBLICATION_BATCH],
                        f"eval-{name}-{pos}",
                    )
                )
            per_repo[name] = publications
    return sources, per_repo


def scoped_publication_citations(app, actor, db, publication):
    pack = app.knowledge.publication_pack(
        db, actor, publication, consumer_context_contract=CONSUMER_CONTEXT_CONTRACT
    )
    if len(standalone_fact_ids(pack)) != 1:
        raise RuntimeError(f"Fixture has no eligible standalone fact: {publication}")
    return pack["citations"]
