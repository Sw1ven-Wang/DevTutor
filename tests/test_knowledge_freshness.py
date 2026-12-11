import pytest
from conftest import publish_fixture
from sqlalchemy import select
from support import CODE, FILES

from careerforge.contracts import ImportSourceInput, ModelOutput
from careerforge.models import Impact, ObjectRow, Outbox
from careerforge.services.knowledge_freshness import RefreshInput


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("replacement", "affected", "status"),
    [
        ("# intro\n" + CODE, False, "remapped"),
        (CODE.replace("return value", "return value + 1"), True, "needs_revision"),
    ],
)
async def test_refresh_propagates_selectively_and_uses_one_checker(
    env, replacement, affected, status
):
    app, actor, namespace = env["app"], env["actor"], env["ns"]
    old, publication_id, _ = await publish_fixture(env)
    new = app.sources.import_source(
        actor,
        ImportSourceInput(
            namespace_id=namespace,
            repository_key="fixtures/agent",
            commit_sha="b" * 40,
            license_id="MIT",
            files={**FILES, "src/tools.py": replacement},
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
    run = app.freshness.start(actor, value)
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
    assert len(checks) == int(affected)
    detail = app.freshness.get(actor, run["refresh_id"])
    if affected:
        assert detail["run_status"] == "succeeded"
        assert detail["results"]["units"][0]["status"] == status
        assert checks[0]["context"]["cited_source_lines"][0]["source_id"] == new
    else:
        assert detail["run_id"] is None
    with app.db.read() as db:
        impacts = db.scalars(select(Impact).where(Impact.source_id == publication_id)).all()
        assert bool(impacts) is affected
