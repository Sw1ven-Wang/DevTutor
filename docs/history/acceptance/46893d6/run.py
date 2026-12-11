"""Run the acceptance overlay on the exact baseline with the current Python environment."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "46893d6907a7305f986ab214bbd53f3a7d6f3e5b"
LIVE = "test_requirements_live_46893d6"


def summarize(report, groups):
    counts = {name: Counter() for name in groups}
    failures = []
    live_cases = []
    skips = Counter()
    for case in ET.parse(report).iter("testcase"):
        module = case.get("classname", "").split(".")[-1]
        name = next((n for n, modules in groups.items() if module in modules), None)
        if name is None:
            name = "collection"
            counts.setdefault(name, Counter())
        status = next(
            (s for s in ("failure", "error", "skipped") if case.find(s) is not None), "passed"
        )
        counts[name][status] += 1
        evidence = case.find("./properties/property[@name='live_evidence']")
        if evidence is not None:
            live_cases.append(
                {"test": case.get("name"), "status": status, **json.loads(evidence.get("value"))}
            )
        stages = case.find("./properties/property[@name='completed_stages']")
        if evidence is not None and stages is not None:
            live_cases[-1]["completed_stages"] = json.loads(stages.get("value"))
        if status == "skipped":
            skips[case.find(status).get("message", "")] += 1
        if status in {"failure", "error"}:
            failures.append({"module": module, "test": case.get("name"), "status": status})
    return {"counts": counts, "failures": failures, "skip_reasons": skips, "live_cases": live_cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--jobs-only", action="store_true", help="run only the two paid job workflows"
    )
    parser.add_argument("--live", action="store_true", help="also run paid model cases")
    parser.add_argument("--output", required=True, type=Path, help="new results directory")
    args = parser.parse_args()
    if (args.live or args.jobs_only) and not os.getenv("OPENAI_API_KEY"):
        parser.error("live workflows require OPENAI_API_KEY")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((HERE / "modules.json").read_text())
    suites = {"offline": {n: ["test_" + m for m in modules] for n, modules in manifest.items()}}
    if args.jobs_only:
        suites.clear()
    if args.live or args.jobs_only:
        suites["live"] = {"真实模型工作台": [LIVE]}
    result = {"commit": BASE, "suites": {}}
    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "source"
        archive = Path(tmp) / "source.tar"
        subprocess.run(["git", "archive", "-o", archive, BASE], cwd=ROOT, check=True)
        with tarfile.open(archive) as tar:
            tar.extractall(base, filter="data")
        shutil.copy(ROOT / "tests" / f"{LIVE}.py", base / "tests")
        case_dir = base / "acceptance/46893d6"
        case_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(HERE / "job_workflows.json", case_dir)
        shutil.copy(HERE / "job-source.zip", case_dir)
        for suite, groups in suites.items():
            report = out / f"{suite}.xml"
            paths = [f"tests/{m}.py" for modules in groups.values() for m in modules]
            command = [sys.executable, "-m", "pytest", "-q", "--tb=short", f"--junitxml={report}"]
            if args.jobs_only:
                command.extend(["-k", "job_workflow"])
            if suite == "offline":
                command.extend(["-n", "4"])
            env = {
                **os.environ,
                "CF468_LIVE": str(int(suite == "live")),
                "PYTHONPATH": str(base / "src"),
            }
            if suite == "offline":
                env.pop("OPENAI_API_KEY", None)
            code = subprocess.run(command + paths, cwd=base, env=env).returncode
            summary = summarize(report, groups) if report.exists() else {}
            result["suites"][suite] = {"exit_code": code, **summary}
            failed |= bool(code)
            (out / "result.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n"
            )
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
