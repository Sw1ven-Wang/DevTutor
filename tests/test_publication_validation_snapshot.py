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
