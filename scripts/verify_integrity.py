"""Check exact repository payload bytes against the checked-in manifest."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("docs/history/repository-manifest.sha256")


def file_digest(name: str) -> str:
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing or unsafe manifest path: {name}")
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def tracked_files() -> set[str]:
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    return set(names) - {"", MANIFEST.as_posix()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh from the Git index paths")
    args = parser.parse_args()
    manifest = ROOT / MANIFEST
    if args.write:
        names = sorted(tracked_files())
        manifest.write_text(
            "".join(f"{file_digest(name)}  {name}\n" for name in names), encoding="utf-8"
        )
        print(f"Recorded {len(names)} files in {MANIFEST}")
        return 0

    failed = []
    seen = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, _, name = line.partition("  ")
        if not re.fullmatch(r"[0-9a-f]{64}", expected) or not name or name in seen:
            raise ValueError(f"Invalid or duplicate manifest entry: {line}")
        seen.add(name)
        try:
            actual = file_digest(name)
        except ValueError:
            failed.append(name)
        else:
            if actual != expected:
                failed.append(name)
    if (ROOT / ".git").exists():
        failed.extend(sorted(seen ^ tracked_files()))
    print(f"Checked {len(seen)} files. Mismatches {len(set(failed))}.")
    for name in sorted(set(failed)):
        print(name)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
