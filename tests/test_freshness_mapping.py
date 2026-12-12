import pytest

from careerforge.services.freshness_mapping import CitationMapper, Hunk, git_hunks
from careerforge.util import digest


def test_git_shift_verifies_exact_bytes_and_preserves_blank_line():
    before = "header\nattempt = 2\n\nreturn attempt\n"
    after = "# note\n" + before
    mapper = CitationMapper({"retry.py": before}, {"retry.py": after}, [], [])
    assert git_hunks(before, after) == [Hunk(0, 0, 1, 1)]
    result = mapper.map("retry.py", 2, 3, "attempt = 2\n\n")
    assert result["status"] == "remapped" and not result["hunks"]
    assert result["target"] == {
        "path": "retry.py",
        "start_line": 3,
        "end_line": 4,
        "quote": "attempt = 2\n\n",
        "quote_hash": digest("attempt = 2\n\n"),
        "file_hash": digest(after),
    }


def test_replacement_and_deletion_preserve_the_diff_reason():
    before = {"retry.py": "header\nattempt = 2\nreturn attempt\n"}
    mapper = CitationMapper(before, {"retry.py": "header\nattempt = 8\nreturn attempt\n"}, [], [])
    result = mapper.map("retry.py", 2, 2, "attempt = 2")
    assert result["status"] == "changed"
    assert result["target"]["quote"] == "attempt = 8\n"
    assert result["hunks"] == [{"old_start": 2, "old_count": 1, "new_start": 2, "new_count": 1}]
    gone = CitationMapper(before, {}, [], []).map("retry.py", 2, 2, "attempt = 2")
    assert gone["status"] == "deleted" and gone["target"] is None


def test_move_checks_symbol_identity_and_refuses_unrelated_duplicate():
    original = "def wanted():\n    return 2\n\n"
    replacement = "def unrelated():\n    return 2\n\ndef wanted():\n    return 8\n"
    identity = {"path": "retry.py", "name": "wanted", "kind": "FunctionDef", "parser": "python-ast"}
    old_symbols = [{**identity, "start_line": 1, "end_line": 2}]
    new_symbols = [{**identity, "start_line": 4, "end_line": 5}]
    mapper = CitationMapper(
        {"retry.py": original}, {"retry.py": replacement}, old_symbols, new_symbols
    )
    result = mapper.map("retry.py", 2, 2, "    return 2")
    assert result["status"] == "changed"
    assert result["symbol"] == "wanted"
    assert result["target"]["quote"] == "def wanted():\n    return 8\n"


@pytest.mark.parametrize(
    "edit, extra, expected",
    [
        ("shift", [], "remapped"),
        ("receiver", [], "changed"),
        ("touched", [], "changed"),
        ("moved", [], "changed"),
        ("deleted", [], "deleted"),
        ("shift", [(2, 8)], "deleted"),
    ],
)
def test_same_name_symbols_require_one_intact_shifted_window(edit, extra, expected):
    path = "methods.py"
    before = "def work(self: B):\n    return 2\n\ndef work(self: A):\n    return 1\n"
    after = "# heading\n" + before
    intervals = [(2, 3), (5, 6)]
    if edit == "receiver":
        after = after.replace("self: B", "self: C")
    elif edit == "touched":
        after = after.replace("return 2", "return 7")
    elif edit == "moved":
        after = "# heading\ndef work(self: A):\n    return 2\n\ndef work(self: B):\n    return 7\n"
    elif edit == "deleted":
        after = None

    def symbols(ranges):
        return [
            {
                "path": path,
                "name": "work",
                "parser": "python-ast",
                "kind": "FunctionDef",
                "start_line": first,
                "end_line": last,
            }
            for first, last in ranges
        ]

    mapper = CitationMapper(
        {path: before},
        {path: after} if after else {},
        symbols([(1, 2), (4, 5)]),
        symbols(intervals + extra),
    )
    result = mapper.map(path, 2, 2, "    return 2")
    assert result["status"] == expected
    if expected == "remapped":
        assert result["symbol"] == "work"
        assert result["target"]["start_line"] == 3
        assert result["target"]["quote"] == "    return 2"
