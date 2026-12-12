"""Synthetic control-flow/scope tests; never assertions of live model quality."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from conftest import publish_fixture
from sqlalchemy import select

from careerforge.contracts import ImportSourceInput, ModelOutput, RetrievalTaskSpec, TaskType
from careerforge.contracts.retrieval import IndexJobInput
from careerforge.models import KnowledgeEmbedding, Namespace, SourceSet


def task(question, source):
    return RetrievalTaskSpec(
        turn_id="rewrite-test",
        task_type=TaskType.LOCATE,
        user_question=question,
        project_source_ids=[source],
        focus_revision=1,
    )


def active_run(env, *, cap=4, roles=None, classes=None, key="query-rewrite"):
    app, actor, ns = env["app"], env["actor"], env["ns"]
    funding = app.runtime.create_funding(actor, ns, 20, roles=roles, data_classes=classes)
    identifier = app.runtime.create(actor, ns, funding, "research", {}, cap, key)
    epoch = app.runtime.claim(identifier, "test-worker")
    assert epoch is not None
    return identifier, epoch, "test-worker"


@pytest.mark.asyncio
async def test_chinese_alias_fallback_and_exact_symbol_span(env):
    source, publication, _ = await publish_fixture(env)
    app, actor = env["app"], env["actor"]
    before = len(env["model"].calls)
    chinese = task("工具调用", source).model_copy(update={"task_type": TaskType.CONCEPT})
    result = await app.retrieval.retrieve(actor, chinese)
    assert result["knowledge_units"][0]["publication_id"] == publication
    assert "agent.tool_calling" in result["query_normalization"]["selected_topic_keys"]
    assert len(env["model"].calls) == before
    exact = await app.retrieval.retrieve(actor, task("echo", source))
    assert exact["symbols"][0]["symbol"] == "echo"
    assert exact["knowledge_units"][0]["publication_id"] == publication


@pytest.mark.asyncio
async def test_rewriter_actual_gap_path_is_funded_and_scope_limited(env):
    source, publication, _ = await publish_fixture(env)
    env["model"].overrides["query_rewriter"] = lambda request: ModelOutput(
        synthetic=True,
        structured={"variants": ["echo"], "selected_topic_keys": [], "reason": "symbol_hint"},
    )
    run = active_run(env)
    result = await env["app"].retrieval.retrieve(
        env["actor"], task("quux_unknown_locator", source), run
    )
    assert result["knowledge_units"][0]["publication_id"] == publication
    calls = [r for r in env["model"].calls if r["role"] == "query_rewriter"]
    assert len(calls) == 1 and calls[0]["context"]["original_query"] == "quux_unknown_locator"
    assert result["query_normalization"]["facts_approved"] is False
    assert any(stage.startswith("query.rewrite:") for stage in _stage_names(env, run[0]))


def _stage_names(env, run_id):
    from careerforge.models import StageArtifact

    with env["app"].db.read() as db:
        return list(
            db.scalars(select(StageArtifact.stage_key).where(StageArtifact.run_id == run_id))
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "roles,classes,cap", [(["planner"], None, 4), (None, ["learning_state"], 4), (None, None, 1)]
)
async def test_rewriter_cannot_create_authority_or_spend_followup_reserve(env, roles, classes, cap):
    source, _, _ = await publish_fixture(env)
    run = active_run(env, roles=roles, classes=classes, cap=cap)
    before = len(env["model"].calls)
    result = await env["app"].retrieval.rewrite_query(
        env["actor"], task("不存在符号", source), ["不存在符号"], run
    )
    assert result["status"] == "aliases_only" and len(env["model"].calls) == before


@pytest.mark.asyncio
async def test_rewriter_rejects_unapproved_topics_preserves_original(env):
    source, _, _ = await publish_fixture(env)
    env["model"].overrides["query_rewriter"] = lambda request: ModelOutput(
        synthetic=True,
        structured={
            "variants": ["echo"],
            "selected_topic_keys": ["private.stolen"],
            "reason": "symbol_hint",
        },
    )
    result = await env["app"].retrieval.rewrite_query(
        env["actor"], task("查询", source), ["查询"], active_run(env)
    )
    assert result["status"] == "rewrite_unavailable"
    assert result["variants"] == ["查询"] and result["reason"] == "QUERY_REWRITE_SCOPE"


@pytest.mark.asyncio
async def test_batch_index_real_job_and_rebuild_use_frozen_publications(env):
    _, first, _ = await publish_fixture(env, "one", "fixture/one")
    _, second, _ = await publish_fixture(env, "two", "fixture/two", "b" * 40)
    app = env["app"]
    body = IndexJobInput(
        namespace_id=env["ns"],
        funding_id=env["funding"],
        publication_ids=[first, second],
        batch_size=8,
        call_cap=1,
        idempotency_key="index",
        confirm="INDEX",
    )
    run = app.retrieval.start_index(env["actor"], body)
    await app.drain()
    result = app.runtime.stage(run, "result")
    assert result and set(result["indexed"]) == {first, second}
    embedding_calls = [c for c in env["model"].calls if c["role"] == "embedding"]
    assert len(embedding_calls) == 1 and len(embedding_calls[0]["context"]["texts"]) == 2
    with app.db.read() as db:
        expected_dependencies = set().union(
            *(
                set(
                    app.knowledge.pack_dependencies(
                        app.knowledge.publication_pack(db, env["actor"], pid)
                    )
                )
                for pid in [first, second]
            )
        )
    assert expected_dependencies <= set(embedding_calls[0]["access_dependencies"])
    assert result["semantic_quality_validated"] is False
    run2 = app.retrieval.start_index(
        env["actor"], body.model_copy(update={"idempotency_key": "reuse"})
    )
    await app.drain()
    assert set(app.runtime.stage(run2, "result")["already_current"]) == {first, second}
    run3 = app.retrieval.start_index(
        env["actor"], body.model_copy(update={"idempotency_key": "rebuild", "rebuild": True})
    )
    await app.drain()
    assert set(app.runtime.stage(run3, "result")["indexed"]) == {first, second}
    assert len([c for c in env["model"].calls if c["role"] == "embedding"]) == 2
    with app.db.read() as db:
        assert len(db.scalars(select(KnowledgeEmbedding)).all()) == 2


@pytest.mark.asyncio
async def test_index_scope_changes_before_worker_fail_without_model_call(env):
    _, publication, _ = await publish_fixture(env)
    app = env["app"]
    run = app.retrieval.start_index(
        env["actor"],
        IndexJobInput(
            namespace_id=env["ns"],
            funding_id=env["funding"],
            publication_ids=[publication],
            call_cap=1,
            idempotency_key="changed",
            confirm="INDEX",
        ),
    )
    with app.db.transaction() as db:
        db.get(Namespace, env["ns"]).revision += 1
    before = len(env["model"].calls)
    await app.drain()
    assert app.runtime.stage(run, "result") is None
    assert len(env["model"].calls) == before


def test_source_import_in_rolls_back_with_parent_transaction(env):
    app = env["app"]
    with pytest.raises(RuntimeError):
        with app.db.transaction() as db:
            identifier = app.sources.import_source_in(
                db,
                env["actor"],
                ImportSourceInput(
                    namespace_id=env["ns"],
                    repository_key="fixture/atomic",
                    commit_sha="a" * 40,
                    license_id="MIT",
                    files={"x.py": "pass\n"},
                ),
            )
            raise RuntimeError("abort enclosing archive")
    with app.db.read() as db:
        assert db.get(SourceSet, identifier) is None


@pytest.mark.asyncio
async def test_local_snapshot_discovery_is_private_scope_and_not_reviewed(env):
    source, _, _ = await publish_fixture(env)
    app = env["app"]
    local = app.sources.search_snapshots(env["actor"], "repo:fixtures/agent echo")
    assert local["candidates"][0]["source_id"] == source
    assert not local["candidates"][0]["verified_implementation"]
    assert app.sources.search_snapshots(env["actor"], "echo", public_only=True)["candidates"] == []
    with app.db.transaction() as db:
        from careerforge.services.security import create_principal

        outsider, _, _ = create_principal(db, "outsider")
    assert app.sources.search_snapshots(outsider.id, "echo")["candidates"] == []


def test_benchmark_metrics_have_explicit_gold_and_do_not_hide_empty_facets():
    path = Path(__file__).parents[1] / "scripts/retrieval_benchmark.py"
    spec = importlib.util.spec_from_file_location("cf_retrieval_bench", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.metrics(["wrong", "hit"], ["hit", "miss"], ["outside", "in"], ["in"], [], [], 2)
    assert result["recall_at_k"] == 0.5 and result["mrr"] == 0.5
    assert result["project_scope_precision"] == 0.5 and result["facet_coverage"] is None
    with pytest.raises(ValueError):
        module.metrics([], [], [], [], [], [], 5)
    assert module.percentile([1, 2, 3, 4], 95) == pytest.approx(3.85)


@pytest.mark.asyncio
async def test_research_local_observation_counts_zero_actual_http_requests(env):
    from careerforge.models import ResearchNode, SearchObservation

    source, _, _ = await publish_fixture(env)
    env["model"].overrides["planner"] = lambda request: ModelOutput(
        synthetic=True,
        structured={
            "queries": [
                {
                    "channel": "code",
                    "query": "echo",
                    "question": "locate echo",
                    "topic_keys": ["agent.tool_calling"],
                }
            ],
            "stop_reason": None,
        },
    )
    run = active_run(env, cap=1)
    result = await env["app"].research.run(
        env["actor"],
        *run,
        "echo",
        ["agent.tool_calling"],
        max_nodes=2,
        max_depth=1,
        model_cap=1,
        request_cap=5,
    )
    assert result["candidates"][0]["source_id"] == source
    assert not env["repos"].calls
    with env["app"].db.read() as db:
        observation = db.scalar(
            select(SearchObservation).join(ResearchNode).where(ResearchNode.run_id == run[0])
        )
        assert observation.payload["external_request_count"] == 0
        assert observation.payload["external_request_ids"] == []


@pytest.mark.asyncio
async def test_public_system_index_has_no_dependency_on_admin_personal_data(env):
    from careerforge.models.privacy import PrivacyState

    app, actor = env["app"], env["actor"]
    public_ns = env["owner"]["public_namespace_id"]
    _, publication, _ = await publish_fixture(
        env, "public-index", "fixture/public-index", namespace=public_ns
    )
    funding = app.runtime.create_funding(actor, public_ns, 2)
    identifier = app.runtime.create(
        actor, public_ns, funding, "research", {}, 1, "public-index-run"
    )
    epoch = app.runtime.claim(identifier, "system-index")
    with app.db.transaction() as db:
        state = db.get(PrivacyState, actor)
        state.generation += 1
        state.blocked = True
    result = await app.retrieval.index_vectors(
        actor, [publication], (identifier, epoch, "system-index")
    )
    assert result["indexed"] == [publication]


@pytest.mark.asyncio
async def test_optional_rewriter_reserves_vector_rerank_and_answer_calls(env):
    from careerforge.models import AgentRun

    source, _, _ = await publish_fixture(env, "budget-a", "fixture/budget-a")
    other, _, _ = await publish_fixture(env, "budget-b", "fixture/budget-b", "b" * 40)
    model = env["model"]
    model.supports_embeddings = model.supports_reranking = True
    model.overrides["query_rewriter"] = lambda request: ModelOutput(
        synthetic=True,
        structured={"variants": ["echo"], "selected_topic_keys": [], "reason": "symbol_hint"},
    )
    run = active_run(env, cap=3)
    spec = task("quux_unknown_budget_term", source).model_copy(
        update={"task_type": TaskType.CONCEPT, "project_source_ids": [source, other]}
    )
    await env["app"].retrieval.retrieve(env["actor"], spec, run)
    assert not [c for c in model.calls if c["role"] == "query_rewriter"]
    with env["app"].db.read() as db:
        current = db.get(AgentRun, run[0])
        assert current.calls_consumed == 2 and current.call_cap - current.calls_consumed == 1


@pytest.mark.asyncio
async def test_funded_replay_prefix_isolates_both_model_steps_and_cache(env):
    source, _, _ = await publish_fixture(env)
    env["model"].overrides["query_rewriter"] = lambda request: ModelOutput(
        synthetic=True,
        structured={"variants": ["echo"], "selected_topic_keys": [], "reason": "symbol_hint"},
    )
    run = active_run(env, cap=4)
    spec = task("quux_replay_partition", source)
    for prefix in ["base:", "candidate:"]:
        result = await env["app"].retrieval.retrieve(env["actor"], spec, run, step_prefix=prefix)
        assert result["knowledge_units"]
    assert len([c for c in env["model"].calls if c["role"] == "query_rewriter"]) == 2
    names = _stage_names(env, run[0])
    assert any(k.startswith("base:query.rewrite:") for k in names)
    assert any(k.startswith("candidate:query.rewrite:") for k in names)


@pytest.mark.asyncio
@pytest.mark.parametrize("identifier", ["echo", "ech"])
async def test_locate_promotes_only_explicit_symbol_citations(env, monkeypatch, identifier):
    source, publication, _ = await publish_fixture(env)
    app, actor = env["app"], env["actor"]
    actual = app.cache.singleflight

    async def omit_ranked_ids(*args, **kwargs):
        return {**await actual(*args, **kwargs), "ids": []}

    monkeypatch.setattr(app.cache, "singleflight", omit_ranked_ids)
    result = await app.retrieval.retrieve(actor, task(identifier, source))
    assert result["symbols"][0]["symbol"] == "echo"
    selected = [unit["publication_id"] for unit in result["knowledge_units"]]
    assert selected == ([publication] if identifier == "echo" else [])


def test_semantic_reranking_keeps_the_fused_prior_and_preserves_offline_policy():
    from careerforge.services.retrieval import fusion_recipe, reranked_order

    weights, prior = fusion_recipe({}, semantic=True)
    assert weights == {"lexical_weight": 0.25, "topic_weight": 0.05, "vector_weight": 3.0}
    assert fusion_recipe({"vector_weight": 2.0}, semantic=True)[0]["vector_weight"] == 6.0
    initial = ["a", "b", "c", "d"]
    proposed = ["c", "b", "a"]
    assert reranked_order(initial, proposed, prior) == initial
    offline_weights, offline_prior = fusion_recipe({}, semantic=False)
    assert set(offline_weights.values()) == {1.0}
    assert reranked_order(initial, proposed, offline_prior) == ["c", "b", "a", "d"]


def test_comparison_orders_both_sides_before_spending_the_rest_of_the_budget():
    from careerforge.services.retrieval import comparison_order

    ranked = ["a", "b", "c", "x", "y"]
    packs = {pid: {"source_id": "first" if pid in {"a", "b", "c"} else "second"} for pid in ranked}
    assert comparison_order(ranked, packs) == ["a", "x", "b", "y", "c"]


@pytest.mark.asyncio
async def test_named_symbol_vote_stays_within_reviewed_pinned_scope(env):
    from careerforge.services.retrieval import named_symbol_leaves

    assert named_symbol_leaves("echo x.Echo pkg.echo OTHER _private mixedCase") == {
        "Echo",
        "echo",
        "OTHER",
        "_private",
        "mixedCase",
    }
    assert named_symbol_leaves("what does echo do") == set()
    source, publication, _ = await publish_fixture(env)
    other, _, _ = await publish_fixture(env, "other", "fixtures/other", "b" * 40)
    app, actor = env["app"], env["actor"]
    spec = task("How does module.echo work?", source).model_copy(
        update={
            "task_type": TaskType.IMPLEMENTATION,
            "project_source_ids": [source, other],
            "pinned_publication_ids": [publication],
        }
    )
    with app.db.read() as db:
        pack = app.knowledge.publication_pack(db, actor, publication)
        packs = {publication: pack}
        symbols = app.retrieval._scoped_symbols(
            db, actor, spec, packs, [], named_leaves=named_symbol_leaves(spec.user_question)
        )
        assert [(symbol["source_id"], symbol["symbol"]) for symbol in symbols] == [(source, "echo")]
        assert (
            app.retrieval._scoped_symbols(db, actor, spec, packs, [], named_leaves={"ECHO"}) == []
        )
        assert (
            app.retrieval._scoped_symbols(
                db,
                actor,
                spec,
                packs,
                [],
                named_leaves={"echo"},
                path_resolution={"status": "available", "path": "another.py"},
            )
            == []
        )
    assert app.retrieval._symbol_vote([publication], packs, symbols) == [publication]


@pytest.mark.parametrize(
    "question, repositories, expected",
    [
        (
            "Compare Org/Color's terminal check with TOOLS/Colorable’s check.",
            ["org/color", "tools/colorable"],
            "Compare terminal check with check.",
        ),
        (
            "Compare color and colorable, including Color.Set, color.go and src/color.",
            ["org/color", "tools/colorable"],
            "Compare and , including Color.Set, color.go and src/color.",
        ),
        (
            "Which color does colorful use in tools/colorable.go?",
            ["org/color", "tools/colorable"],
            "Which color does colorful use in tools/colorable.go?",
        ),
        ("Compare one/lib with two/lib and lib.", ["one/lib", "two/lib"], "Compare with and lib."),
        ("Compare one/lib with lib.", ["one/lib"], "Compare with lib."),
    ],
)
def test_comparison_model_query_keeps_code_paths_and_unpaired_nouns(
    question, repositories, expected
):
    from careerforge.services.retrieval import comparison_model_query

    assert comparison_model_query(question, repositories) == expected


@pytest.mark.asyncio
async def test_comparison_uses_one_normalized_query_for_both_models(env):
    app, actor, model = env["app"], env["actor"], env["model"]
    first, _, _ = await publish_fixture(env, "left", "fixtures/left")
    second, _, _ = await publish_fixture(env, "right", "fixtures/right", "b" * 40)
    model.supports_embeddings = model.supports_reranking = True
    question = "Compare fixtures/left and RIGHT's return value."
    spec = task(question, first).model_copy(
        update={"task_type": TaskType.COMPARE, "project_source_ids": [first, second]}
    )
    result = await app.retrieval.retrieve(actor, spec, active_run(env))
    embedding = [call["context"] for call in model.calls if call["role"] == "embedding"]
    reranking = [call["context"] for call in model.calls if call["role"] == "reranker"]
    assert embedding == [{"texts": ["Compare and return value."]}]
    assert len(reranking) == 1 and reranking[0]["query"] == embedding[0]["texts"][0]
    assert len(reranking[0]["documents"]) == 2
    assert result["query_normalization"]["original_query"] == question
    assert result["plan"]["query_variants"][0] == question


@pytest.mark.parametrize(
    "local, available, recipe, enabled",
    [
        (True, True, {}, True),
        (False, True, {}, False),
        (True, False, {}, False),
        (True, True, {"rerank_enabled": False}, False),
        (True, True, {"offline_rrf": True}, False),
    ],
)
def test_implementation_reranking_requires_enabled_local_provider(
    local, available, recipe, enabled
):
    from careerforge.services.retrieval import choose_plan

    spec = task("how does this work?", "source").model_copy(
        update={"task_type": TaskType.IMPLEMENTATION}
    )
    plan = choose_plan(spec, recipe, rerank_available=available, local_reranker=local)
    assert (plan.rerank == "enabled") == enabled


@pytest.mark.asyncio
async def test_local_implementation_reranks_once_with_funding(env, monkeypatch):
    from dataclasses import replace

    app, actor, model = env["app"], env["actor"], env["model"]
    first, _, _ = await publish_fixture(env, "left", "fixtures/left")
    second, _, _ = await publish_fixture(env, "right", "fixtures/right", "b" * 40)
    model.supports_reranking = True
    monkeypatch.setattr(app.db, "settings", replace(app.db.settings, local_retrieval_models=True))
    question = "How does echo return its output?"
    spec = task(question, first).model_copy(
        update={"task_type": TaskType.IMPLEMENTATION, "project_source_ids": [first, second]}
    )
    assert (await app.retrieval.retrieve(actor, spec))["plan"]["rerank"] == "disabled"
    assert not [call for call in model.calls if call["role"] == "reranker"]
    funded = await app.retrieval.retrieve(actor, spec, active_run(env))
    reranking = [call["context"] for call in model.calls if call["role"] == "reranker"]
    assert funded["plan"]["rerank"] == "enabled"
    assert len(reranking) == 1 and len(reranking[0]["documents"]) == 2
    assert reranking[0]["query"] == question
