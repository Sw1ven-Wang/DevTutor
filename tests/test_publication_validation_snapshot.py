import pytest
from sqlalchemy import event

from careerforge.errors import DomainError
from careerforge.services.dependencies import (
    check_closure,
    invalidate,
    publication_validation_snapshot,
)


@pytest.mark.asyncio
async def test_validation_snapshot_memoizes_a_closure_but_revalidates_between_scans(env):
    from conftest import publish_fixture

    app, actor = env["app"], env["actor"]
    _, publication, _ = await publish_fixture(env)
    recursive_queries = []

    def observe(_connection, _cursor, statement, *_):
        if statement.startswith("WITH RECURSIVE dependency_closure"):
            recursive_queries.append(statement)

    event.listen(app.db.engine, "before_cursor_execute", observe)
    try:
        with app.db.read() as db, publication_validation_snapshot(db):
            assert check_closure(db, actor, [publication]) == check_closure(
                db, actor, [publication]
            )
        assert len(recursive_queries) == 1
        with app.db.transaction() as db:
            invalidate(db, actor, publication, "revoked", "test")
        with app.db.read() as db, publication_validation_snapshot(db):
            with pytest.raises(DomainError) as error:
                check_closure(db, actor, [publication])
            assert error.value.code == "EVIDENCE_UNAVAILABLE"
    finally:
        event.remove(app.db.engine, "before_cursor_execute", observe)


@pytest.mark.asyncio
async def test_validated_object_remains_in_the_snapshot_identity_map(env):
    from conftest import publish_fixture

    from careerforge.models import ObjectRow

    app, actor = env["app"], env["actor"]
    _, publication, _ = await publish_fixture(env)
    with app.db.read() as db, publication_validation_snapshot(db):
        check_closure(db, actor, [publication])
        version = next(
            row
            for row in db.identity_map.values()
            if isinstance(row, ObjectRow) and row.kind == "knowledge_unit_version"
        )
        assert version.state == "active"
    with app.db.read() as db:
        assert not db.identity_map


@pytest.mark.asyncio
async def test_validation_retains_source_rows_only_until_the_scan_ends(env, monkeypatch):
    from weakref import ref

    from conftest import publish_fixture

    from careerforge.models import SourceSet
    from careerforge.services import dependencies

    first, _, _ = await publish_fixture(env)
    second, _, _ = await publish_fixture(env, "second", "fixtures/second", "b" * 40)
    app = env["app"]
    monkeypatch.setattr(dependencies, "VALIDATION_ROW_LIMIT", 1)
    with app.db.read() as db:
        with publication_validation_snapshot(db):
            retained = ref(db.get(SourceSet, first))
            over_limit = ref(db.get(SourceSet, second))
            assert retained() is not None
            assert over_limit() is None
            assert db.get(SourceSet, first) is retained()
        assert retained() is None
        after_scan = ref(db.get(SourceSet, first))
        assert after_scan() is None

    with app.db.transaction() as db:
        db.get(SourceSet, first).metadata_json = {"updated": True}
    with app.db.read() as db, publication_validation_snapshot(db):
        assert db.get(SourceSet, first).metadata_json == {"updated": True}
