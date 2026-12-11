"""Match recorded v2 citation occurrences by frozen locator, then by claim text."""

import argparse
import json
from collections import Counter
from pathlib import Path

from careerforge.services.sources import citation_relevance

from .eval_report import result_table, write_json


def locator(item):
    citation = item["citation"]
    if citation is None:
        return None
    return tuple(
        citation[key]
        for key in ("repository", "commit", "path", "start_line", "end_line", "quote_hash")
    )


def audit(rows):
    table = []
    for row in rows:
        available = list(enumerate(row["after"]))
        pairs = list(enumerate(row["before"]))
        matches = {}
        for exact in (True, False):
            for index, prior in pairs:
                if index in matches:
                    continue
                for pair in available:
                    _, final = pair
                    if locator(prior) == locator(final) and (
                        not exact or prior["claim"] == final["claim"]
                    ):
                        matches[index] = pair
                        available.remove(pair)
                        break
        for index, prior in pairs:
            matched = matches.get(index)
            final = matched[1] if matched else None
            disposition = (
                "removed"
                if not final
                else "rewritten"
                if prior["claim"] != final["claim"]
                else "unchanged"
            )
            table.append({"id": row["id"], "status": disposition, "before": prior, "after": final})
        table.extend(
            {"id": row["id"], "status": "introduced", "before": None, "after": final}
            for _, final in available
        )
    for record in table:
        for stage in ("before", "after"):
            item = record[stage]
            record[f"{stage}_advisory"] = (
                citation_relevance(item["claim"], item["citation"]["quote"])
                if item and item["citation"]
                else None
            )
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = audit(json.loads(args.input.read_text())["live"]["rows"])
    counts = Counter(
        (
            r["status"],
            "missing" if not r["before"] else "error" if r["before"]["error"] else "correct",
            "missing" if not r["after"] else "error" if r["after"]["error"] else "correct",
        )
        for r in rows
    )
    write_json(
        args.output / "review-audit.json",
        {"counts": [list(k) + [n] for k, n in sorted(counts.items())], "rows": rows},
    )
    details = []
    for row in rows:
        if row["status"] != "removed" and not (row["after"] and row["after"]["error"]):
            continue
        prior, final = row["before"], row["after"]
        sample = final or prior
        c = sample["citation"]
        location = f"{c['path']}:{c['start_line']}-{c['end_line']}" if c else "unresolved"
        details.append(
            [
                row["id"],
                row["status"],
                location,
                ("—" if prior is None else (prior["error"] or "supported")),
                ("—" if final is None else (final["error"] or "supported")),
            ]
        )
    report = (
        "# Recorded round-2 review audit\n\n"
        "Citation occurrences match within each question by pinned locator and quote hash. Exact claims match first. "
        "The classifications use the archived independent grader and preserve unresolved references. The JSON contains the exact claims, quotes and reconstructed advisories.\n\n"
        + result_table(
            ["Disposition", "Before judgment", "After judgment", "Count"],
            [list(k) + [n] for k, n in sorted(counts.items())],
        )
        + "\n\n"
        + result_table(["Question", "Disposition", "Lines", "Before grade", "After grade"], details)
        + "\n"
    )
    (args.output / "review-audit.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
