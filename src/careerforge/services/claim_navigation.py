"""Select independent reviewer read leads from claim wording and the fixed source tree."""

import ast
import re
from collections import Counter
from pathlib import PurePosixPath

CONTRACT = "independent-claim-windows-v4"
_IDENTIFIER = re.compile(r"[a-zA-Z_][a-zA-Z_0-9]*")


TRANSFORM_CONTRACT = "optional-transform-branches-v6"
ASSEMBLY_CONTRACT = "collection-and-helper-windows-v5"


def claim_windows(files, claims, limit, *, helper_bodies=False):
    """Allocate one window per claim before looking for additional unexamined identifiers."""
    claims = claims[:24]
    terms = []
    for claim in claims:
        statement = claim["statement"]
        terms.append(
            {
                word
                for word in _IDENTIFIER.findall(statement)
                if len(word) > 2
                and (
                    "_" in word
                    or any(c.isupper() for c in word[1:])
                    or re.search(r"\b" + re.escape(word) + r"\s*\(", statement)
                )
            }
        )
    needed = set().union(*terms)
    if not needed or limit <= 0:
        return []
    # Source text is used only to locate candidate spans. Independent read_span
    # receipts and subsequent review establish what these spans actually say.
    inventory = {}
    helpers = []
    for path, content in sorted(files.items()):
        lines = content.splitlines()
        skipped = set()
        if path.endswith(".py"):
            try:
                tree = ast.parse(content)
            except (SyntaxError, ValueError, RecursionError):
                continue
            for node in ast.walk(tree):
                if (
                    helper_bodies
                    and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and node.name in needed
                    and node.end_lineno - node.lineno <= 24
                ):
                    helpers.append((node.name, path, node.lineno, node.end_lineno))
                if isinstance(node, (ast.Import, ast.ImportFrom)) or (
                    isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                ):
                    skipped.update(range(node.lineno, node.end_lineno + 1))
        inventory[path] = (
            len(lines),
            [
                (n, hits)
                for n, line in enumerate(lines, 1)
                if n not in skipped
                and not line.lstrip().startswith(("#", "//"))
                and (hits := needed.intersection(_IDENTIFIER.findall(line)))
            ],
        )
    options = []
    for claim, keys in zip(claims, terms, strict=True):
        candidates = []
        for path, (length, rows) in inventory.items():
            named = PurePosixPath(path).stem in _IDENTIFIER.findall(claim["statement"])
            matches = [(line, overlap) for line, hits in rows if (overlap := keys & hits)]
            counts = Counter()
            right = 0
            for line, overlap in matches:
                while right < len(matches) and matches[right][0] < line + 15:
                    counts.update(matches[right][1])
                    right += 1
                if len(counts) >= 2:
                    candidates.append(
                        (set(counts), named, path, max(1, line - 3), min(length, line + 18))
                    )
                counts.subtract(overlap)
                counts += Counter()
        options.append(candidates)
    chosen = []
    remaining_terms = [keys.copy() for keys in terms]
    for _ in range(2):
        for candidates, remaining in zip(options, remaining_terms, strict=True):
            if len(chosen) >= limit:
                break
            best = max(candidates, key=lambda c: (len(c[0] & remaining), c[1]), default=None)
            if best and best[0] & remaining:
                words, _, path, start, end = best
                remaining.difference_update(words)
                if (path, start, end) not in chosen:
                    chosen.append((path, start, end))
    extra = []
    for keys in terms:
        matches = [(path, start, end) for name, path, start, end in helpers if name in keys]
        if len(matches) == 1 and matches[0] not in chosen + extra and len(extra) < 2:
            extra.append(matches[0])
    return chosen + extra
