"""Re-verify the affected exact-source fixture units under one paid ceiling."""

import json
import os
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256

import httpx

from careerforge.adapters.model import OpenAICompatibleProvider
from careerforge.config import Settings
from careerforge.errors import DomainError
from careerforge.services.knowledge_freshness import (
    CONTRACT,
    can_check,
    classification,
    verify_changed_claims,
    versioned_citation,
)

from .eval_api_budget import BASE_URL, MODEL, RATE_CARD, BudgetTransport
from .eval_dataset import snapshot_files
from .eval_freshness import render
from .eval_report import result_table, write_json
from .eval_workspace import begin, import_snapshots, workspace

CAP = 1_500_000


def deterministic_selection(rows, maximum):
    groups = defaultdict(list)
    for row in sorted(rows, key=lambda entry: sha256(entry["id"].encode()).digest()):
        groups[row["repo"], row["task_type"]].append(row)
    return [
        group[index]
        for index in range(max(map(len, groups.values()), default=0))
        for _, group in sorted(groups.items())
        if index < len(group)
    ][:maximum]


def target_fields(span):
    return {**span["mapping"], "before": {"citation_id": span["citation_id"]}}


def unit_is_checkable(row):
    return any(
        can_check(span["mapping"]["target"]) for span in row["spans"] if span["mapping"]["target"]
    )


async def check_batch(settings, client, transport, loaded, rows, phase):
    _, pins, _, originals, histories = loaded
    provider = OpenAICompatibleProvider(settings, client=client)
    results = []
    with workspace(settings, provider=provider) as (app, actor, namespace):
        funding = app.runtime.create_funding(actor, namespace, max(1, 2 * len(rows)))
        imported = {}
        for row in rows:
            if transport.uncertain or transport.exhausted:
                break
            if not row["predicted"]["content"]:
                raise ValueError("Only content-affected units may enter verification")
            repo, sha = row["repo"], row["commit"]
            for target in (row["base"], sha):
                if (repo, target) not in imported:
                    files = (
                        originals[repo]
                        if target == row["base"]
                        else snapshot_files(histories[repo][0], target)
                    )
                    imported[repo, target] = import_snapshots(
                        app,
                        actor,
                        namespace,
                        {repo: {**pins[repo], "commit": target}},
                        {repo: files},
                    )[repo]
            old, new = imported[repo, row["base"]], imported[repo, sha]
            with app.db.read() as db:
                source = app.sources.get(db, actor, new)
                citations = [
                    versioned_citation(source, target_fields(span))
                    for span in row["spans"]
                    if span["mapping"]["target"]
                ]
            bounded = [citation for citation in citations if can_check(citation)]
            facts = [
                {"text": span["old_quote"], "conditions": [], "support_ids": [span["citation_id"]]}
                for span in row["spans"]
            ]
            recorded = {
                "id": row["id"],
                "repo": repo,
                "old_commit": row["base"],
                "new_commit": sha,
                "citations": citations,
            }
            if bounded:
                run = begin(
                    app,
                    actor,
                    namespace,
                    funding,
                    "knowledge_refresh",
                    {},
                    2,
                    phase + "-" + row["id"],
                )
                try:
                    with app.runtime.maintain_lease(*run):
                        verdicts = await verify_changed_claims(
                            app,
                            run,
                            "benchmark-review",
                            facts,
                            bounded,
                            [old, new],
                            app.sources.data_classes(actor, new),
                        )
                        app.runtime.finish(*run, "succeeded")
                    recorded.update(
                        status=classification(facts, verdicts, has_replacement=True),
                        verdicts=[verdict.model_dump(mode="json") for verdict in verdicts],
                    )
                except DomainError as error:
                    app.runtime.finish(*run, "failed")
                    recorded["error"] = error.code
            else:
                recorded["status"] = classification(facts, [], has_replacement=bool(citations))
                recorded["deterministic"] = True
            transport.record({"event": "question_settled", "phase": phase, "question": recorded})
            results.append(recorded)
    return results


def live_markdown(live):
    if live["status"] != "measured":
        return live["reason"]
    return "\n\n".join(
        [
            "The checker re-verified frozen literal excerpt units against B, with no new answers "
            "generated. The full-rebuild estimate prices one equivalent checker pass per test unit "
            "at the observed development cost per unit. It excludes analysis and indexing.",
            result_table(
                [
                    "Eligible",
                    "Selected",
                    "Settled",
                    "Still valid",
                    "Needs revision",
                    "Invalid",
                    "Errors",
                ],
                [
                    [
                        live["eligible_units"],
                        live["selected_units"],
                        len(live["rows"]),
                        *[
                            live["classifications"].get(key, 0)
                            for key in ("still_valid", "needs_revision", "invalid", "error")
                        ],
                    ]
                ],
            ),
            result_table(
                [
                    "Phase",
                    "Requests",
                    "Input tokens",
                    "Cached input tokens",
                    "Output tokens",
                    "Recorded USD",
                ],
                [
                    [
                        name,
                        totals["calls"],
                        totals["input_tokens"],
                        totals["cached_input_tokens"],
                        totals["output_tokens"],
                        f"{totals['cost_usd']:.6f}",
                    ]
                    for name, totals in (
                        ("V2 dev", live["dry_run"]),
                        ("Affected test units", live["paid_test_usage"]),
                        ("Total", live["total_paid_usage"]),
                    )
                ],
            ),
            f"Projected affected pass including calibration USD {live['projected_affected_usd']:.6f}. "
            f"Projected full rebuild equivalent USD {live['projected_rebuild_usd']:.6f}. "
            f"Hard cap USD {live['cap_usd']:.2f}. "
            f"Budget stop {live['budget_exhausted']}. Uncertain usage {live['usage_uncertain']}.",
        ]
    )


async def measure_live(args, loaded):
    out = args.output
    raw = (out / "freshness.json").read_bytes()
    result = json.loads(raw)
    if result["dataset_sha256"] != loaded[0]:
        raise ValueError("Run the frozen detection evaluation first")
    all_test = [row for row in result["units"] if row["split"] == "test"]
    impacted = [row for row in all_test if row["predicted"]["content"]]
    dry = deterministic_selection(
        [
            row
            for row in result["units"]
            if row["split"] == "dev" and row["predicted"]["content"] and unit_is_checkable(row)
        ],
        8,
    )
    if not dry:
        raise ValueError("There are no dev affected units with a bounded replacement to calibrate")
    calibration_path = out / "live-dry-run.json"
    path = out / "live.json"
    identity = {
        "offline_sha256": sha256(raw).hexdigest(),
        "review_contract": CONTRACT,
        "cap_usd": CAP / 1e6,
        "model": MODEL,
        "rate_card": RATE_CARD,
    }

    def report(live):
        write_json(path, live)
        (out / "summary.md").write_text(render(result, live_markdown(live)))
        summary = json.loads((out / "summary.json").read_text())
        summary["live"] = {
            key: value for key, value in live.items() if key not in {"rows", "dry_rows"}
        }
        write_json(out / "summary.json", summary)

    secret = os.getenv("OPENAI_API_KEY")
    if not secret:
        report({**identity, "status": "skipped", "reason": "OPENAI_API_KEY was unavailable."})
        return
    async with httpx.AsyncClient(timeout=30, trust_env=False) as verify:
        available = await verify.get(
            BASE_URL + "/models", headers={"Authorization": f"Bearer {secret}"}
        )
    if not available.is_success or MODEL not in {item["id"] for item in available.json()["data"]}:
        report(
            {
                **identity,
                "status": "skipped",
                "reason": "The exact priced provider model was unavailable.",
            }
        )
        return
    settings = replace(
        Settings.from_env(),
        model_base_url=BASE_URL,
        model_api_key=secret,
        model_name=MODEL,
        role_models={},
        model_streaming=False,
        model_proxy="",
        model_reasoning_effort="low",
        max_output_tokens=2048,
        local_retrieval_models=False,
    )
    calibration = json.loads(calibration_path.read_text()) if args.live == "resume" else None
    if calibration and any(calibration[key] != value for key, value in identity.items()):
        raise ValueError("The dataset, model or budget changed after dry run")
    transport = BudgetTransport(
        ledger=out / "live-usage.jsonl",
        cap_microdollars=CAP,
        completed_dry_run=calibration["dry_run"] if calibration else None,
    )
    async with httpx.AsyncClient(transport=transport, trust_env=False) as client:
        if calibration is None:
            transport.record(
                {
                    "event": "opening_budget",
                    "cap_microdollars": CAP,
                    "known_prior_usd": 0,
                    "unreconciled_holdback_usd": 0,
                }
            )
            records = await check_batch(settings, client, transport, loaded, dry, "dry")
            usage = transport.totals()
            calibration = {**identity, "dry_run": usage, "dry_rows": records}
            if (
                len(records) != len(dry)
                or any("error" in row for row in records)
                or not usage["cost_usd"]
                or transport.uncertain
            ):
                write_json(calibration_path, calibration)
                raise ValueError("Development dry run did not fully reconcile")
            unit_cost = usage["cost_usd"] / len(dry)
            estimated = usage["cost_usd"] + unit_cost * sum(
                unit_is_checkable(row) for row in impacted
            )
            count = len(impacted)
            if estimated > CAP / 1e6:
                count = int((CAP / 1e6 - usage["cost_usd"]) * 0.95 / unit_cost)
            selected = deterministic_selection(impacted, count)
            calibration.update(
                projected_affected_usd=estimated,
                projected_rebuild_usd=unit_cost * len(all_test),
                selected_ids=[row["id"] for row in selected],
            )
            write_json(calibration_path, calibration)
            return
        lookup = {row["id"]: row for row in impacted}
        selection = [lookup[key] for key in calibration["selected_ids"]]
        offset = len(transport.calls)
        transport.record({"event": "dev_calibration_resumed", "prior_calls": offset})
        records = await check_batch(settings, client, transport, loaded, selection, "final")
        report(
            {
                **calibration,
                "status": "measured",
                "eligible_units": len(impacted),
                "selected_units": len(selection),
                "rows": records,
                "classifications": Counter(row.get("status", "error") for row in records),
                "paid_test_usage": transport.totals(offset),
                "total_paid_usage": transport.totals(),
                "usage_uncertain": transport.uncertain,
                "budget_exhausted": transport.exhausted,
            }
        )
