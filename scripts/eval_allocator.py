"""Time the production allocator against its frozen v1 implementation on matched fixtures."""

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from careerforge.services.bounded_evidence import select_bounded_facts

from .eval_report import write_json
from .retrieval_benchmark import percentile


def benchmark(ref, repeats):
    root = Path(__file__).resolve().parents[1]
    # Reuse the existing multi-fact, facet-bearing allocator test material.
    sys.path.insert(0, str(root / "tests"))
    from test_bounded_fact_evidence_v166 import pack

    packs, supports = {}, {}
    for index in range(60):
        pid = f"p{index:02}"
        packs[pid], supports[pid] = pack(pid)
    options = {
        "question": "Alpha circuit",
        "variants": ["Alpha circuit"],
        "limit": 12000,
        "per_project_limit": 1,
        "max_project_samples": 1,
        "selection_manifest_id": "allocator-microbenchmark",
    }
    before_source = subprocess.check_output(
        ["git", "show", f"{ref}:src/careerforge/services/bounded_evidence.py"], cwd=root
    )
    with TemporaryDirectory() as directory:
        source = Path(directory) / "frozen_allocator.py"
        source.write_bytes(before_source)
        spec = importlib.util.spec_from_file_location(
            "careerforge.services._frozen_allocator_benchmark", source
        )
        before = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(before)
        functions = {"before": before.select_bounded_facts, "after": select_bounded_facts}
        results = {
            name: function(packs, supports, **options) for name, function in functions.items()
        }
        if results["before"] != results["after"]:
            raise ValueError("Allocator output changed on the matched fixture")
        samples = {name: [] for name in functions}
        for sample in range(repeats):
            for name in list(functions)[:: (-1 if sample % 2 else 1)]:
                started = perf_counter()
                functions[name](packs, supports, **options)
                samples[name].append((perf_counter() - started) * 1_000)
    return {
        "baseline_ref": ref,
        "publications": len(packs),
        "facts": sum(len(unit["facts"]) for unit in packs.values()),
        "samples_per_arm": repeats,
        "output_identical": True,
        **{
            name: {
                "p50_ms": percentile(times, 50),
                "p95_ms": percentile(times, 95),
                "samples_ms": times,
            }
            for name, times in samples.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ref", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=30)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    write_json(args.output, benchmark(args.baseline_ref, args.repeats))


if __name__ == "__main__":
    main()
