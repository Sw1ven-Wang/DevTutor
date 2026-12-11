import math
import subprocess

import pytest

from careerforge.config import Settings
from scripts.eval_dataset import snapshot_cache, snapshot_files, validate_anchor
from scripts.eval_retrieval import make_spec
from scripts.eval_scoring import detection_summary, overlaps, ranked_scores
from scripts.eval_workspace import publication_corpus, workspace


def span(first, last, *, path="example.py", repo="r", commit="a"):
    return {
        "repo": repo,
        "commit": commit,
        "path": path,
        "first_line": first,
        "last_line": last,
    }


def test_overlap_uses_closed_intervals_and_pinned_identity():
    gold = span(4, 7)
    assert overlaps([span(2, 4)], gold)
    assert overlaps([span(7, 8)], gold)
    assert not overlaps([span(8, 8)], gold)
    assert not overlaps([span(4, 7, path="other.py")], gold)
    assert not overlaps([span(4, 7, repo="other")], gold)
    assert not overlaps([span(4, 7, commit="b")], gold)


def test_scores_keep_misses_and_duplicate_hits_in_rank_slots():
    first, second, miss = span(1, 2), span(10, 11), span(4, 5)
    scores = ranked_scores([[miss], [first], [first], [miss], [miss], [second]], [first, second])
    assert scores["recall_at_5"] == 0.5
    assert scores["recall_at_10"] == 1
    assert scores["mrr"] == 0.5
    assert scores["ndcg_at_10"] == pytest.approx(
        (1 / math.log2(3) + 1 / math.log2(7)) / (1 + 1 / math.log2(3))
    )


def test_scores_handle_empty_ranking_and_first_hit_after_ten():
    gold = span(10, 11)
    assert ranked_scores([], [gold]) == dict.fromkeys(
        ("recall_at_5", "recall_at_10", "mrr", "ndcg_at_10"), 0
    )
    scores = ranked_scores([[]] * 10 + [[gold]], [gold])
    assert scores["recall_at_10"] == scores["ndcg_at_10"] == 0
    assert scores["mrr"] == pytest.approx(1 / 11)


def test_multiple_spans_in_one_unit_earn_recall_but_one_dcg_gain():
    scores = ranked_scores([[span(1, 5)]], [span(1, 1), span(5, 5)])
    assert scores["recall_at_5"] == 1
    assert scores["mrr"] == 1
    assert scores["ndcg_at_10"] == pytest.approx(1 / (1 + 1 / math.log2(3)))


def test_detection_precision_and_false_rejection_use_distinct_denominators():
    result = detection_summary(
        [
            {"corrupt": True, "detected": True},
            {"corrupt": True, "detected": False},
            {"corrupt": False, "detected": True},
            {"corrupt": False, "detected": False},
            {"corrupt": False, "detected": False},
        ]
    )
    assert result["precision"] == result["recall"] == 0.5
    assert result["false_rejection_rate"] == pytest.approx(1 / 3)
    assert detection_summary([{"corrupt": True, "detected": False}])["precision"] is None


@pytest.mark.parametrize(
    "changes,error",
    [
        ({"path": "missing.py"}, "Path not found"),
        ({"first_line": 0}, "Invalid line range"),
        ({"first_line": True}, "Invalid line range"),
        ({"first_line": 2, "last_line": 1}, "Invalid line range"),
        ({"last_line": 3}, "Invalid line range"),
        ({"anchor": "elsewhere"}, "Anchor absent"),
        ({"anchor": ""}, "Anchor absent"),
    ],
)
def test_anchor_rejects_invalid_evidence(changes, error):
    label = {**span(1, 1), "anchor": "expected", **changes}
    with pytest.raises(ValueError, match=error):
        validate_anchor({"example.py": "expected\nelsewhere\n"}, label)


def test_validator_reads_pinned_git_blob_despite_dirty_checkout(tmp_path):
    remote = tmp_path / "upstream"
    remote.mkdir()

    def git(*args):
        return subprocess.check_output(["git", "-C", str(remote), *args], text=True).strip()

    git("init", "--quiet")
    path = remote / "example.py"
    path.write_text("heading\r\nexpected\r\n")
    git("add", path.name)
    git(
        "-c",
        "user.name=Eval",
        "-c",
        "user.email=eval@example.invalid",
        "commit",
        "--quiet",
        "-m",
        "fixture",
    )
    commit = git("rev-parse", "HEAD")
    path.write_text("dirty\n")
    repo = {
        "cache_name": "example",
        "url": remote.as_uri(),
        "commit": commit,
        "alternate_commit": commit,
    }
    with snapshot_cache(repo, tmp_path / "cache") as directory:
        files = snapshot_files(directory, commit)
    assert validate_anchor(files, {**span(2, 2), "anchor": "expected"}) == "expected\r\n"


async def test_source_fixture_is_eligible_for_current_product_selector():
    repository = {
        "repository_key": "fixture/r",
        "commit": "a" * 40,
        "license": "MIT",
        "language": "python",
    }
    with workspace(Settings()) as (app, actor, namespace):
        sources, publications = await publication_corpus(
            app,
            actor,
            namespace,
            {"r": repository},
            {"r": {"example.py": "def greeting():\n    return 'hello'\n"}},
        )
        spec = make_spec(
            {
                "question": "What does greeting return?",
                "task_type": "teach_concept",
                "repos": ["r"],
            },
            sources,
            "public-eval-test",
        )
        result = await app.retrieval.retrieve(actor, spec)
        (unit,) = result["knowledge_units"]
        assert unit["publication_id"] == publications["r"][0]
        assert unit["synthetic"] and unit["citations"][0]["commit"] == repository["commit"]


async def test_offline_fusion_uses_product_channels_without_model_calls():
    repo = {
        "repository_key": "fixture/r",
        "commit": "a" * 40,
        "license": "MIT",
        "language": "python",
    }
    with workspace(Settings()) as (app, actor, namespace):
        sources, _ = await publication_corpus(
            app,
            actor,
            namespace,
            {"r": repo},
            {"r": {"example.py": "def greeting():\n    return 'hello'\n"}},
        )
        spec = make_spec(
            {"question": "Explain greeting", "task_type": "teach_concept", "repos": ["r"]},
            sources,
            "offline-rrf",
        )
        result = await app.retrieval.retrieve(actor, spec, recipe={"offline_rrf": True})
        assert result["plan"]["fusion"] == "rrf"
        assert result["plan"]["allowed_channels"] == ["postgres_fts", "ast_symbol"]
        assert result["plan"]["rerank"] == "disabled"
        assert result["knowledge_units"][0]["citations"][0]["path"] == "example.py"


async def test_quote_relevance_warning_is_advisory_and_keeps_exact_controls():
    from careerforge.contracts import ImportSourceInput
    from careerforge.services.sources import SourceService

    with workspace(Settings()) as (app, actor, namespace):
        source = app.sources.import_source(
            actor,
            ImportSourceInput(
                namespace_id=namespace,
                repository_key="fixture/relevance",
                license_id="MIT",
                commit_sha="a" * 40,
                files={"math.py": "count = accumulator + delta\n"},
            ),
        )
        read = app.sources.read_span(actor, source, "math.py", 1, 1, "analysis", "unit")
        with app.db.read() as db:
            for claim, warning in (
                ("Uses a color formatter", "CITATION_LEXICAL_NEEDS_REVIEW"),
                ("Update the accumulator", None),
                ("count = accumulator + delta", None),
                ("计算数量", None),
            ):
                found = SourceService.inspect_quote_from_read(
                    db,
                    actor,
                    source,
                    read["read_id"],
                    "count = accumulator + delta",
                    "analysis",
                    "unit",
                    None,
                    claim=claim,
                )
                assert found["match_count"] == 1
                assert found.get("relevance_warning") == warning
