import pytest

from careerforge.contracts import ImportSourceInput
from careerforge.services.knowledge import KnowledgeService
from careerforge.services.sources import SourceService


@pytest.mark.parametrize("separator", ["\n", "\r\n"])
def test_new_evidence_retains_a_trailing_blank_line(env, separator):
    app, actor, ns = env["app"], env["actor"], env["ns"]
    path = "retry.py"
    source = app.sources.import_source(
        actor,
        ImportSourceInput(
            namespace_id=ns,
            repository_key="team/retry",
            commit_sha="a" * 40,
            license_id="MIT",
            files={path: separator.join(("header", "attempt = 2", "", "return attempt", ""))},
        ),
    )
    read = app.sources.read_span(actor, source, path, 2, 3, "analysis", "trailing-line")
    with app.db.transaction() as db:
        evidence = SourceService.evidence_from_read(
            db,
            actor,
            ns,
            source,
            read["read_id"],
            "attempt = 2" + separator * 2,
            "analysis",
            "trailing-line",
        )
    with app.db.read() as db:
        citation = KnowledgeService.evidence_dict(db, actor, evidence)
        assert (citation["start_line"], citation["end_line"]) == (2, 3)
