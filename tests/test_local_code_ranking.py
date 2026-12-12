from dataclasses import replace

import pytest
from conftest import publish_fixture
from test_retrieval_v16 import active_run

from careerforge.contracts import RetrievalTaskSpec, TaskType
from careerforge.models import ObjectRow, SourceSet
from careerforge.services import retrieval


@pytest.mark.parametrize(
    "question,expected",
    [
        ("How does eviction work?", ["source", "test"]),
        ("Which test checks eviction?", ["test", "source"]),
        ("What does `test_eviction` assert?", ["test", "source"]),
        ("Describe `TestEviction`", ["test", "source"]),
        ("Explain the setup in lru_test.go", ["test", "source"]),
    ],
)
def test_test_path_prior_is_soft_and_skips_test_requests(question, expected):
    packs = {
        "test": {"citations": [{"path": "tests/lru_test.go"}]},
        "source": {"citations": [{"path": "lru.go"}]},
    }
    assert retrieval.apply_test_prior(question, ["test", "source"], packs) == expected


def test_comparison_side_keeps_shared_and_unresolved_names_in_either_order():
    question = "Compare `py_only` and `goOnly` using `shared` and `unresolved`."
    owners = {
        "py_only": {"py"},
        "goOnly": {"go"},
        "shared": {"py", "go"},
    }
    queries = {
        source: retrieval.comparison_side_query(question, source, language, owners)
        for source, language in [("go", "Go"), ("py", "Python")]
    }
    assert queries["go"] == "Go: Compare and `goOnly` using `shared` and `unresolved`."
    assert queries["py"] == "Python: Compare `py_only` and using `shared` and `unresolved`."


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", [True, False])
async def test_hydration_backfills_ineligible_packs_and_keeps_lexical_fallback(
    env, monkeypatch, standalone
):
    app, actor = env["app"], env["actor"]
    first_source, first, _ = await publish_fixture(env, "first", "fixture/first")
    second_source, second, _ = await publish_fixture(env, "second", "fixture/second")
    monkeypatch.setattr(app.db, "settings", replace(app.db.settings, local_retrieval_models=True))
    monkeypatch.setattr(env["model"], "supports_embeddings", True)
    monkeypatch.setattr(retrieval, "LOCAL_HYDRATION_LIMIT", 1)
    spec = RetrievalTaskSpec(
        turn_id="test-bounded-local",
        task_type=TaskType.IMPLEMENTATION,
        user_question="How does echo implement tool calling?",
        focus_revision=1,
        project_source_ids=[first_source, second_source],
        max_project_samples=1,
        per_project_limit=1,
    )
    original = app.retrieval._ranking_projections

    def first_before_second(db, pubs):
        packs = original(db, pubs)
        assert set(packs) == {first, second}
        assert all(pack["citations"] and pack["facts"] for pack in packs.values())
        return {pid: packs[pid] for pid in [first, second]}

    monkeypatch.setattr(app.retrieval, "_ranking_projections", first_before_second)
    monkeypatch.setattr(app.retrieval, "_vector", lambda *args: [first, second])
    if standalone:
        with app.db.transaction() as db:
            pack = app.knowledge.publication_pack(db, actor, first)
            db.get(ObjectRow, pack["citations"][0]["citation_id"]).state = "revoked"
    else:
        publication_pack = app.knowledge.publication_pack

        def review_without_standalone(db, actor, pid, **kwargs):
            pack = publication_pack(db, actor, pid, **kwargs)
            if pid == first:
                for fact in pack["consumer_context"]["facts"].values():
                    fact["standalone"] = False
            return pack

        monkeypatch.setattr(app.knowledge, "publication_pack", review_without_standalone)
    selected = await app.retrieval.retrieve(actor, spec, active_run(env, key="bounded-scope"))
    assert [pack["publication_id"] for pack in selected["knowledge_units"]] == [second]
    assert selected["candidate_count"] == 1

    monkeypatch.setattr(app.retrieval, "_vector", lambda *args: [])
    spec = spec.model_copy(update={"user_question": "Explain echo tool calling implementation"})
    fallback = await app.retrieval.retrieve(actor, spec, active_run(env, key="no-vectors"))
    assert [pack["publication_id"] for pack in fallback["knowledge_units"]] == [second]


@pytest.mark.asyncio
async def test_scoped_head_query_keeps_selection_checks(env):
    app, actor = env["app"], env["actor"]
    source, selected, _ = await publish_fixture(env, "head-scoped", "fixture/scoped")
    other_source, other, _ = await publish_fixture(env, "head-unrelated", "fixture/unrelated")
    with app.db.read() as db:
        assert db.get(SourceSet, other_source)
        assert {pub.id for pub in app.knowledge.selected_publications(db, actor)} == {
            selected,
            other,
        }
        assert [pub.id for pub in app.knowledge.selected_publications(db, actor, [source])] == [
            selected
        ]
