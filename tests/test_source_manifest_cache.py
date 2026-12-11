import pytest

from careerforge.contracts import ImportSourceInput
from careerforge.errors import DomainError
from careerforge.services import sources


def test_manifest_cache_reuses_only_verified_bytes_in_the_current_transaction(env, monkeypatch):
    app, actor = env["app"], env["actor"]
    source_id = app.sources.import_source(
        actor,
        ImportSourceInput(
            namespace_id=env["ns"],
            origin_kind="repository",
            repository_key="example/manifest",
            commit_sha="a" * 40,
            license_id="MIT",
            rights_confirmed=True,
            files={"main.py": "answer = 42\n"},
        ),
    )
    original = sources.manifest
    calls = []

    def observed(files):
        calls.append(dict(files))
        return original(files)

    monkeypatch.setattr(sources, "manifest", observed)
    with app.db.factory() as db:
        for _ in range(2):
            with db.begin():
                snapshot = app.sources.get(db, actor, source_id)
                assert app.sources.get(db, actor, source_id) is snapshot
        assert len(calls) == 2
        with db.begin():
            snapshot = app.sources.get(db, actor, source_id)
            snapshot.files["main.py"] = "answer = 0\n"
            with pytest.raises(DomainError) as error:
                app.sources.get(db, actor, source_id)
            assert error.value.code == "SOURCE_HASH"
