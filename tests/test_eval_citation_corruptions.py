from scripts.eval_citations import corruption_cases


def test_short_source_still_supports_an_overlapping_shift():
    correct = {
        "path": "first.py",
        "repo": "repo",
        "first_line": 1,
        "last_line": 3,
        "quote": "line one\nline two\nline three",
    }
    files = {
        "first.py": "line one\nline two\nline three\nline four\n",
        "second.py": "other one\nother two\nother three\n",
    }
    cases = corruption_cases(correct, correct, files, files, "before", [correct])
    assert cases["shifted_range"]["first_line"] == 2
    assert cases["shifted_range"]["last_line"] == 4
    assert cases["shifted_range"]["quote"] == correct["quote"]
    assert "unrelated_lines" not in cases


def test_whole_file_gold_has_no_shift_within_the_file():
    correct = {
        "path": "first.py",
        "repo": "repo",
        "first_line": 1,
        "last_line": 1,
        "quote": "the only line",
    }
    files = {"first.py": "the only line\n", "second.py": "other line\n"}
    cases = corruption_cases(correct, correct, files, files, "before", [correct])
    assert cases["control"] == correct
    assert "shifted_range" not in cases and "unrelated_lines" not in cases
    assert cases["out_of_range"]["first_line"] == 2
