"""Fetch public Git objects and validate the frozen source-evidence labels."""

import argparse
import json
import re
import subprocess
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "eval"
DATASET = EVAL / "datasets/public-source-v1.json"
CACHE = EVAL / ".cache"


def git(directory, *args):
    return subprocess.check_output(["git", "-C", str(directory), *args])


@contextmanager
def snapshot_cache(repository, cache=CACHE):
    """Use Git objects directly so a worktree edit cannot alter a benchmark snapshot."""
    cache.mkdir(exist_ok=True, parents=True)
    name = repository["cache_name"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError(f"Invalid snapshot cache name: {name}")
    directory = cache / name
    if not (directory / ".git").is_dir():
        git(cache, "init", "--quiet", directory.name)
    for key in ("commit", "alternate_commit"):
        commit = repository[key]
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ValueError(f"Expected full commit SHA: {commit}")
        try:
            git(directory, "rev-parse", "--verify", "--quiet", commit + "^{commit}")
        except subprocess.CalledProcessError:
            git(directory, "fetch", "--quiet", "--no-tags", "--depth=1", repository["url"], commit)
        if git(directory, "rev-parse", commit + "^{commit}").decode().strip() != commit:
            raise ValueError(f"Pin is not a commit: {commit}")
    yield directory


def snapshot_files(directory, commit):
    entries = git(directory, "ls-tree", "-r", "-z", commit).decode().split("\0")
    files = {}
    for entry in filter(None, entries):
        metadata, path = entry.split("\t", 1)
        mode, kind, blob = metadata.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            continue
        body = git(directory, "cat-file", "blob", blob)
        if b"\0" in body:
            continue
        try:
            files[path] = body.decode("utf-8")
        except UnicodeDecodeError:
            continue
    return files


def validate_anchor(files, span):
    body = files.get(span["path"])
    if body is None:
        raise ValueError(f"Path not found: {span['path']}")
    lines = body.splitlines(keepends=True)
    first, last = span["first_line"], span["last_line"]
    if type(first) is not int or type(last) is not int or not 1 <= first <= last <= len(lines):
        raise ValueError(f"Invalid line range: {span['path']}:{first}-{last}")
    excerpt = "".join(lines[first - 1 : last])
    if not span["anchor"] or span["anchor"] not in excerpt:
        raise ValueError(f"Anchor absent: {span['path']}:{first}-{last}")
    return excerpt


def load_dataset(path=DATASET, cache=CACHE):
    raw = path.read_bytes()
    dataset = json.loads(raw)
    snapshots, alternates = {}, {}
    for key, repository in dataset["repositories"].items():
        with snapshot_cache(repository, cache) as directory:
            snapshots[key] = snapshot_files(directory, repository["commit"])
            alternates[key] = snapshot_files(directory, repository["alternate_commit"])
    seen = set()
    for row in dataset["questions"]:
        try:
            if row["id"] in seen or not row["gold"] or row["split"] not in {"dev", "test"}:
                raise ValueError("Duplicate ID, empty gold, or unknown split")
            seen.add(row["id"])
            expected = {r: dataset["repositories"][r]["commit"] for r in row["repos"]}
            if row["commits"] != expected or set(expected) != {
                span["repo"] for span in row["gold"]
            }:
                raise ValueError("Repository scope or commit mismatch")
            for span in row["gold"]:
                validate_anchor(snapshots[span["repo"]], span)
        except ValueError as error:
            raise ValueError(f"{row['id']}: {error}") from error
    return dataset, snapshots, alternates, sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=DATASET, type=Path)
    parser.add_argument("--cache", default=CACHE, type=Path)
    args = parser.parse_args()
    dataset, _, _, fingerprint = load_dataset(args.dataset, args.cache)
    questions = dataset["questions"]
    print(
        f"Validated {sum(len(q['gold']) for q in questions)} anchors for "
        f"{len(questions)} questions (SHA-256 {fingerprint})."
    )


if __name__ == "__main__":
    main()
