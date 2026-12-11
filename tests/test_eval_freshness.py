from careerforge.services.freshness_mapping import Hunk
from scripts.eval_freshness import gold_range, metrics
from scripts.eval_freshness_live import deterministic_selection


def test_gold_projects_replacements_deletions_and_shifted_lines():
    hunks = [Hunk(0, 0, 1, 2), Hunk(3, 1, 5, 2), Hunk(7, 1, 9, 0)]
    assert gold_range(hunks, 1, 2) == (3, 4)
    assert gold_range(hunks, 3, 3) == (5, 6)
    assert gold_range(hunks, 4, 4) == (7, 7)
    assert gold_range(hunks, 7, 7) is None


def test_detection_denominator_counts_all_questions_and_sampling_spreads_repos():
    rows = [
        {
            "id": identifier,
            "repo": repo,
            "task_type": "locate_symbol",
            "affected": affected,
            "spans": [],
            "predicted": {"file": True, "line_overlap": affected, "content": affected},
        }
        for identifier, repo, affected in [
            ("one", "left", True),
            ("two", "left", False),
            ("three", "right", False),
        ]
    ]
    report = metrics(rows, [{"latency_ms": 5}, {"latency_ms": 15}])
    assert report["strategies"]["content"]["f1"] == 1
    assert report["strategies"]["file"]["work_saved"] == 0
    assert report["strategies"]["content"]["reverify_units"] == 1
    assert report["strategies"]["content"]["full_rebuild_units"] == 3
    assert {row["repo"] for row in deterministic_selection(rows, 2)} == {"left", "right"}
