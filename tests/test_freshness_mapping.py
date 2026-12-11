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
