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
