"""Measure two frozen test sets once under one provider journal and hard cap."""

import argparse
import asyncio
import json
import os
from dataclasses import replace
from pathlib import Path

import httpx

from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.config import Settings
from careerforge.services.citation_claim_review import CITATION_CLAIM_CONTRACT

from .eval_api_budget import BASE_URL, MODEL, RATE_CARD, BudgetTransport, stratified
from .eval_dataset import EVAL, load_dataset
from .eval_live_citations import live_rows, summarize_live
from .eval_report import write_json, write_result
from .eval_workspace import publication_corpus, workspace

CAP = 2_000_000
DATASETS = {
    "holdout": EVAL / "datasets/public-source-holdout-v1.json",
    "v2": EVAL / "datasets/public-source-v2.json",
}


def eligible(dataset, split):
    return [
        row
        for row in dataset["questions"]
        if row["split"] == split and row["task_type"] != "locate_symbol"
    ]


def selection(test, calibration_cost, calibration_size):
    estimated_each = calibration_cost / calibration_size
    remaining = CAP / 1e6 - calibration_cost
    weighted_size = sum(map(len, test.values()))
    projected = calibration_cost + weighted_size * estimated_each
    if projected <= CAP / 1e6:
        return test, projected
    allowed = int(remaining * 0.95 / estimated_each)
    result = {}
    for name, rows in test.items():
        count = allowed * len(rows) // weighted_size
        result[name] = stratified(rows, count)
    return result, projected


async def run_rows(settings, provider, transport, loaded, rows, phase):
    dataset, snapshots, _, _ = loaded
    with workspace(settings, provider=provider) as (app, actor, namespace):
        sources, _ = await publication_corpus(
            app, actor, namespace, dataset["repositories"], snapshots
        )
        return await live_rows(
            app,
            actor,
            namespace,
            rows,
            snapshots,
            sources,
            phase,
            transport,
            strict_review=True,
            citation_claims=True,
        )


async def measure(args):
    test_paths = {"holdout": args.test_dataset} if args.test_dataset else DATASETS
    inputs = {
        name: load_dataset(path)
        for name, path in {**DATASETS, **test_paths}.items()
        if name in test_paths or name == "v2"
    }
    digests = {name: loaded[3] for name, loaded in inputs.items()}
    test = {name: eligible(inputs[name][0], "test") for name in test_paths}
    dev = stratified(eligible(inputs["v2"][0], "dev"), 12)
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    journal = out / "live-usage.jsonl"
    calibration_path = out / "live-dry-run.json"
    provider_key = os.getenv("OPENAI_API_KEY")
    if not provider_key:
        raise ValueError("OPENAI_API_KEY is required for this explicit paid evaluation")
    async with httpx.AsyncClient(timeout=30, trust_env=False) as verify:
        response = await verify.get(
            BASE_URL + "/models", headers={"Authorization": f"Bearer {provider_key}"}
        )
    if not response.is_success or MODEL not in {entry["id"] for entry in response.json()["data"]}:
        raise ValueError("The exact required OpenAI model is unavailable")
    settings = replace(
        Settings.from_env(),
        model_base_url=BASE_URL,
        model_api_key=provider_key,
        model_name=MODEL,
        role_models={},
        model_streaming=False,
        model_proxy="",
        model_reasoning_effort="low",
        max_output_tokens=2048,
        local_retrieval_models=False,
    )
    calibration = json.loads(calibration_path.read_text()) if args.resume else None
    identity = {
        "dataset_sha256": digests,
        "cap_usd": CAP / 1e6,
        "model": MODEL,
        "rate_card": RATE_CARD,
        "citation_review_contract": CITATION_CLAIM_CONTRACT,
    }
    if calibration and any(calibration[key] != value for key, value in identity.items()):
        raise ValueError("Datasets, cap, or checker identity changed after dry run")
    transport = BudgetTransport(
        ledger=journal,
        cap_microdollars=CAP,
        completed_dry_run=calibration["dry_run"] if calibration else None,
    )
    async with httpx.AsyncClient(transport=transport, trust_env=False) as client:
        provider = OpenAICompatibleProvider(settings, client=client)
        if not calibration:
            transport.record(
                {
                    "event": "opening_budget",
                    "cap_microdollars": CAP,
                    "known_prior_usd": 0,
                    "unreconciled_holdback_usd": 0,
                }
            )
            dry_rows = await run_rows(settings, provider, transport, inputs["v2"], dev, "dry")
            usage = transport.totals()
            calibration = {**identity, "dry_run": usage, "dry_evaluation": summarize_live(dry_rows)}
            if (
                not usage["cost_usd"]
                or transport.uncertain
                or any("error" in row for row in dry_rows)
            ):
                write_json(calibration_path, calibration)
                raise ValueError("The development dry run did not fully reconcile")
            selected, projected = selection(test, usage["cost_usd"], len(dev))
            calibration.update(
                projected_full_cost_usd=projected,
                selected_questions={
                    name: [row["id"] for row in rows] for name, rows in selected.items()
                },
            )
            write_json(calibration_path, calibration)
            return

        if calibration["dry_evaluation"]["scored_questions"] != len(dev):
            raise ValueError("The recorded calibration did not score all development questions")
        offset = len(transport.calls)
        selected, _ = selection(test, calibration["dry_run"]["cost_usd"], len(dev))
        if {name: [row["id"] for row in rows] for name, rows in selected.items()} != calibration[
            "selected_questions"
        ]:
            raise ValueError("Held-out selection has changed since projection")
        outputs = {"holdout": args.holdout_output}
        if not args.test_dataset:
            outputs["v2"] = args.v2_output
        offline = {
            name: json.loads((path / "citations.json").read_text())
            for name, path in outputs.items()
        }
        if any(result["dataset_sha256"] != digests[name] for name, result in offline.items()):
            raise ValueError("Offline results do not match the frozen dataset")
        # Appending this event fences a second resume even if the run is interrupted.
        transport.record({"event": "dev_calibration_resumed", "prior_calls": offset})
        charges = {}
        for name in test:
            start = len(transport.calls)
            rows = await run_rows(
                settings, provider, transport, inputs[name], selected[name], f"final-{name}"
            )
            charges[name] = transport.totals(start)
            result = offline[name]
            result["live"] = {
                **summarize_live(rows),
                **identity,
                "dry_run": calibration["dry_run"],
                "dry_run_rows": calibration["dry_evaluation"]["rows"],
                "projected_full_cost_usd": calibration["projected_full_cost_usd"],
                "unscored_locate_ids": [
                    row["id"]
                    for row in inputs[name][0]["questions"]
                    if row["split"] == "test" and row["task_type"] == "locate_symbol"
                ],
                "eligible_questions": len(test[name]),
                "selected_question_ids": calibration["selected_questions"][name],
                "paid_test_usage": charges[name],
                "usage_uncertain": transport.uncertain,
            }
            write_result(outputs[name], "citations", result)
        write_json(
            out / "billing.json",
            {
                **calibration,
                "paid_test_usage": charges,
                "total_paid_usage": transport.totals(),
                "usage_uncertain": transport.uncertain,
                "budget_exhausted": transport.exhausted,
            },
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--holdout-output", type=Path, required=True)
    parser.add_argument("--v2-output", type=Path)
    parser.add_argument("--test-dataset", type=Path, help="Use one frozen test dataset")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-only", action="store_true")
    mode.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if bool(args.test_dataset) == bool(args.v2_output):
        parser.error("Use --test-dataset for a single holdout or --v2-output for the original pair")
    asyncio.run(measure(args))


if __name__ == "__main__":
    main()
