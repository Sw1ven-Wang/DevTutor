"""Map immutable citation bytes over a Git diff without executing source."""

import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from ..errors import DomainError
from ..util import digest
from .sources import quote_occurrences

PRESERVED = frozenset({"unchanged", "remapped"})


@dataclass(frozen=True)
class Hunk:
    old_start: int
    old_count: int
    new_start: int
    new_count: int

    def touches(self, first: int, last: int) -> bool:
        if self.old_count == 0:
            return first <= self.old_start < last
        return self.old_start <= last and self.old_start + self.old_count - 1 >= first


_HUNK = re.compile(rb"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", re.MULTILINE)
_LINE_ENDS = "\r\n\v\f\x1c\x1d\x1e\x85\u2028\u2029"


def parse_hunks(patch: bytes) -> list[Hunk]:
    return [
        Hunk(int(old), int(old_count or 1), int(new), int(new_count or 1))
        for old, old_count, new, new_count in _HUNK.findall(patch)
    ]


def git_hunks(before: str, after: str) -> list[Hunk]:
    with TemporaryDirectory(prefix="careerforge-citation-diff-") as directory:
        workdir = Path(directory)
        (workdir / "before").write_bytes(before.encode())
        (workdir / "after").write_bytes(after.encode())
        try:
            result = subprocess.run(
                [
                    "git",
                    "--literal-pathspecs",
                    "-c",
                    "core.attributesFile=/dev/null",
                    "diff",
                    "--no-index",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--text",
                    "--diff-algorithm=myers",
                    "--no-indent-heuristic",
                    "--unified=0",
                    "--",
                    "before",
                    "after",
                ],
                cwd=directory,
                capture_output=True,
                check=False,
                timeout=20,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise DomainError(
                "FRESHNESS_DIFF", "Cannot compute the snapshot Git diff.", 503
            ) from error
    if result.returncode not in {0, 1}:
        raise DomainError("FRESHNESS_DIFF", "Cannot compute the snapshot Git diff.", 503)
    return parse_hunks(result.stdout)


def shifted_line(line: int, hunks: list[Hunk]) -> int:
    return line + sum(
        hunk.new_count - hunk.old_count
        for hunk in hunks
        if hunk.old_start + max(hunk.old_count, 1) <= line
    )


def line_window(lines: list[str], start: int, end: int) -> str:
    return "".join(lines[start - 1 : end]) if 1 <= start <= end <= len(lines) else ""


class CitationMapper:
    def __init__(
        self,
        before: dict[str, str],
        after: dict[str, str],
        old_symbols: list[dict[str, Any]],
        new_symbols: list[dict[str, Any]],
    ):
        self.before = before
        self.after = after
        self.old_symbols = old_symbols
        self.new_symbols = new_symbols
        self.diffs: dict[str, list[Hunk]] = {}

    def hunks(self, path: str) -> list[Hunk]:
        if path not in self.diffs:
            before, after = self.before.get(path, ""), self.after.get(path, "")
            self.diffs[path] = git_hunks(before, after) if before != after else []
        return self.diffs[path]

    def symbols(
        self, path: str, target: str, first: int, last: int
    ) -> tuple[dict | None, dict | None]:
        enclosing = [
            symbol
            for symbol in self.old_symbols
            if symbol["path"] == path
            and symbol["start_line"] <= first <= last <= symbol["end_line"]
        ]
        if not enclosing:
            return None, None
        old = min(enclosing, key=lambda item: item["end_line"] - item["start_line"])
        identity = ("name", "kind", "parser")
        candidates = [
            symbol
            for symbol in self.new_symbols
            if symbol["path"] == target and all(symbol[k] == old[k] for k in identity)
        ]
        if len(candidates) == 1:
            return old, candidates[0]
        if len(candidates) < 2 or path != target:
            return old, None
        hunks = self.hunks(path)
        if not hunks or any(hunk.touches(first, last) for hunk in hunks):
            return old, None
        start = shifted_line(first, hunks)
        end = start + last - first
        enclosing = [
            symbol
            for symbol in candidates
            if symbol["start_line"] <= start <= end <= symbol["end_line"]
        ]
        if len(enclosing) != 1:
            return old, None
        new = enclosing[0]
        old_lines = self.before[path].splitlines(keepends=True)
        new_lines = self.after[target].splitlines(keepends=True)
        old_open, new_open = old["start_line"], new["start_line"]
        if line_window(old_lines, old_open, old_open) == line_window(
            new_lines, new_open, new_open
        ) and line_window(old_lines, first, last) == line_window(new_lines, start, end):
            return old, new
        return old, None

    @staticmethod
    def locate(
        lines: list[str], first: int, last: int, quote: str, left: bool, right: bool
    ) -> tuple[int, int] | None:
        window = line_window(lines, first, last)
        exact = [
            position
            for position in quote_occurrences(window, quote)
            if (not left or position == 0 or window[position - 1] in _LINE_ENDS)
            and (
                not right
                or position + len(quote) == len(window)
                or window[position + len(quote)] in _LINE_ENDS
            )
        ]
        if len(exact) != 1:
            return None
        pos = exact[0]
        return (
            first + len(window[: pos + 1].splitlines()) - 1,
            first + len(window[: pos + len(quote)].splitlines()) - 1,
        )

    def map(self, path: str, first: int, last: int, quote: str) -> dict[str, Any]:
        prior = self.before[path]
        old_lines = prior.splitlines(keepends=True)
        # A legacy locator can end before trailing blank lines that are present in its receipt.
        old_window = line_window(
            old_lines, first, min(len(old_lines), max(last, first + len(quote.splitlines()) - 1))
        )
        positions = quote_occurrences(old_window, quote)
        if len(positions) != 1:
            raise DomainError(
                "FRESHNESS_OLD_SPAN", "Cannot bind the citation to its original span."
            )
        last = max(last, first + len(quote.splitlines()) - 1)
        position = positions[0]
        quote_end = position + len(quote)
        left = position == 0 or old_window[position - 1] in _LINE_ENDS
        right = quote[-1] not in _LINE_ENDS and (
            quote_end == len(old_window) or old_window[quote_end] in _LINE_ENDS
        )
        hunks = self.hunks(path)
        touched = [hunk for hunk in hunks if hunk.touches(first, last)]
        target = path
        if path not in self.after:
            exact_renames = [
                name
                for name, text in self.after.items()
                if name not in self.before and text == prior
            ]
            if len(exact_renames) == 1:
                target = exact_renames[0]
            else:
                return {
                    "status": "deleted",
                    "hunks": [asdict(hunk) for hunk in touched],
                    "target": None,
                }
        body = self.after[target]
        lines = body.splitlines(keepends=True)
        projected = shifted_line(first, hunks)
        old_symbol, symbol = self.symbols(path, target, first, last)
        preserved: tuple[int, int] | None
        if target != path:
            preserved = (first, last)
        elif not touched:
            preserved = self.locate(lines, projected, projected + last - first, quote, left, right)
        else:
            preserved = None
        if (
            preserved
            and symbol
            and not (symbol["start_line"] <= preserved[0] <= preserved[1] <= symbol["end_line"])
        ):
            preserved = None
        if old_symbol and not symbol and hunks and target == path:
            preserved = None
        if preserved is None and not touched and old_symbol:
            touched = [
                hunk
                for hunk in hunks
                if hunk.touches(old_symbol["start_line"], old_symbol["end_line"])
            ]
        if preserved is None and symbol:
            preserved = self.locate(
                lines, symbol["start_line"], symbol["end_line"], quote, left, right
            )
        if preserved:
            new_first, new_last = preserved
            status = (
                "unchanged" if (target, new_first, new_last) == (path, first, last) else "remapped"
            )
            new_quote = quote
        else:
            status = "changed"
            changes = [hunk for hunk in touched if hunk.new_count]
            if symbol:
                new_first, new_last = symbol["start_line"], symbol["end_line"]
            elif changes:
                new_first = min(hunk.new_start for hunk in changes)
                new_last = max(hunk.new_start + hunk.new_count - 1 for hunk in changes)
            else:
                return {
                    "status": "deleted",
                    "hunks": [asdict(hunk) for hunk in touched],
                    "target": None,
                }
            new_quote = line_window(lines, new_first, new_last)
        return {
            "status": status,
            "hunks": [asdict(hunk) for hunk in touched],
            "target": {
                "path": target,
                "start_line": new_first,
                "end_line": new_last,
                "quote": new_quote,
                "quote_hash": digest(new_quote),
                "file_hash": digest(body),
            },
            **({"symbol": symbol["name"]} if symbol else {}),
        }
