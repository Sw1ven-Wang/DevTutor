import httpx
import pytest
from conftest import publish_fixture
from sqlalchemy import select
from support import CODE, FILES
from test_source_navigation_v163 import import_navigation_source, raw_blocks, submit_navigation

from careerforge.api import create_app
from careerforge.contracts import ImportSourceInput, ModelOutput
from careerforge.models import Impact, ObjectRow, Outbox, Turn
from careerforge.services.knowledge_freshness import RefreshInput


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("replacement", "affected", "status"),
    [
        ("# intro\n" + CODE, False, "remapped"),
        ("# intro\n" + CODE + "\n\ndef echo(other):\n    return other\n", False, "remapped"),
        (CODE.replace("return value", "return value + 1"), True, "needs_revision"),
        (None, True, "invalid"),
    ],
)
async def test_refresh_propagates_selectively_and_uses_one_checker(
    env, replacement, affected, status
):
    app, actor, namespace = env["app"], env["actor"], env["ns"]
    old, publication_id, _ = await publish_fixture(env)
    conversation = app.conversations.create(actor)
    with app.db.transaction() as db:
        turn = Turn(
            conversation_id=conversation,
            question="What does echo return?",
            focus_revision=1,
            focus={},
            policy_versions={},
            idempotency_key="refresh-turn",
        )
        db.add(turn)
        db.flush()
        turn_id = turn.id
        pack = app.knowledge.publication_pack(db, actor, publication_id)
    answer_id = app.answers.commit_block(
        actor,
        turn_id,
        {
            "kind": "repository_fact",
            "checked": "exact",
            "text": pack["facts"][0]["text"],
            "fact_atom_ids": [pack["facts"][0]["fact_atom_id"]],
            "publication_ids": [publication_id],
            "citations": pack["citations"],
        },
        None,
        0,
    )
    files = (
        {**FILES, "src/tools.py": replacement}
        if replacement is not None
        else {path: text for path, text in FILES.items() if path != "src/tools.py"}
    )
    new = app.sources.import_source(
        actor,
        ImportSourceInput(
            namespace_id=namespace,
            repository_key="fixtures/agent",
            commit_sha="b" * 40,
            license_id="MIT",
            files=files,
        ),
    )
    env["model"].calls.clear()
    checks = []

    def scripted(request):
        checks.append(request)
        return ModelOutput(
            structured={
                "verdicts": [
                    {
                        "citation_id": citation["citation_id"],
                        "supported_claims": [],
                        "reason": "changed",
                    }
                    for citation in request["context"]["cited_source_lines"]
                ]
            },
            synthetic=True,
        )

    env["model"].overrides["answer_checker"] = scripted
    value = RefreshInput(
        repository="fixtures/agent",
        from_commit="a" * 40,
        to_commit="b" * 40,
        funding_id=env["funding"],
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=create_app(app)),
        base_url="http://test",
        headers={"Authorization": "Bearer " + env["owner"]["token"]},
    ) as client:
        response = await client.post("/api/v1/knowledge/refresh", json=value.model_dump())
        assert response.status_code == 200, response.text
        run = response.json()
        response = await client.get("/api/v1/knowledge/refresh/" + run["refresh_id"])
        assert response.status_code == 200
        assert response.json()["refresh_id"] == run["refresh_id"]
    assert run["old_source_id"] == old and run["new_source_id"] == new
    assert len(run["units"]) == 1 and run["units"][0]["affected"] is affected
    assert app.freshness.start(actor, value)["refresh_id"] == run["refresh_id"]
    with app.db.read() as db:
        assert (db.get(ObjectRow, publication_id).state == "suspended") is affected
        assert db.get(ObjectRow, old).state == "active"
        events = db.scalars(
            select(Outbox).where(
                Outbox.kind == "invalidation", Outbox.aggregate_id == publication_id
            )
        ).all()
        assert len(events) == int(affected)
        if not affected:
            assert app.knowledge.publication_pack(db, actor, publication_id)["source_id"] == old
            projected = app.freshness.publication_locations(db, actor, publication_id, old)
            assert projected["status"] == status
            assert projected["citations"][0]["source_id"] == new
    await app.drain()
    app.process_projections()
    needs_model = affected and replacement is not None
    assert len(checks) == int(needs_model)
    detail = app.freshness.get(actor, run["refresh_id"])
    if needs_model:
        assert detail["run_status"] == "succeeded"
        assert detail["results"]["units"][0]["status"] == status
        assert checks[0]["context"]["cited_source_lines"][0]["source_id"] == new
    else:
        assert detail["run_id"] is None
    history = app.freshness.turn_review(actor, turn_id)
    assert history[0]["status"] == status
    assert history[0]["citations"][0]["before"]["source_id"] == old
    if replacement is None:
        assert history[0]["citations"][0]["after"] is None
        assert detail["units"][0]["deterministic_status"] == "invalid"
    else:
        assert history[0]["citations"][0]["after"]["source_id"] == new
    with app.db.read() as db:
        impacts = db.scalars(select(Impact).where(Impact.source_id == publication_id)).all()
        assert bool(impacts) is affected
        assert any(impact.consumer_id == answer_id for impact in impacts) is affected


@pytest.mark.asyncio
@pytest.mark.parametrize("changed", [False, True])
async def test_refresh_maps_standalone_navigation_without_a_model(env, changed):
    app, actor = env["app"], env["actor"]
    old = import_navigation_source(env)
    turn_id = submit_navigation(env, old)["turn_id"]
    await app.conversations.process(turn_id)
    assert raw_blocks(env, turn_id)
    with app.db.read() as db:
        original = app.sources.get(db, actor, old).files["src/agent.py"]
    new = app.sources.import_source(
        actor,
        ImportSourceInput(
            namespace_id=env["ns"],
            repository_key="fixtures/navigation",
            commit_sha="c" * 40,
            license_id="MIT",
            files={
                "src/agent.py": original.replace("42", "17") if changed else "# header\n" + original
            },
        ),
    )
    notice = app.freshness.start(
        actor,
        RefreshInput(
            repository="fixtures/navigation",
            from_commit="b" * 40,
            to_commit="c" * 40,
        ),
    )
    assert not notice["units"] and notice["run_id"] is None
    item = app.freshness.turn_review(actor, turn_id)[0]
    assert item["status"] == ("needs_revision" if changed else "remapped")
    assert item["citations"][0]["after"]["source_id"] == new
    with app.db.read() as db:
        assert db.get(ObjectRow, item["answer_block_id"]).state == (
            "suspended" if changed else "active"
        )
