import json

import httpx
import pytest

from careerforge.errors import DomainError
from scripts.eval_api_budget import BASE_URL, MODEL, BudgetTransport


@pytest.mark.asyncio
async def test_paid_budget_is_checked_before_dispatch_and_uses_provider_usage(tmp_path):
    sent = []

    def reply(request):
        sent.append(request)
        return httpx.Response(
            200,
            json={
                "usage": {
                    "prompt_tokens": 100,
                    "completion_tokens": 10,
                    "prompt_tokens_details": {"cached_tokens": 20},
                },
            },
        )

    ledger = tmp_path / "usage.jsonl"
    reservation = len(b'{"model":"gpt-6.1-terra","max_completion_tokens":10}') + 4096 + 50
    transport = BudgetTransport(
        httpx.MockTransport(reply), ledger=ledger, cap_microdollars=reservation
    )
    async with httpx.AsyncClient(transport=transport) as client:
        kwargs = {"json": {"model": MODEL, "max_completion_tokens": 10}}
        await client.post(BASE_URL + "/chat/completions", **kwargs)
        assert transport.totals() == {
            "input_tokens": 100,
            "cached_input_tokens": 20,
            "output_tokens": 10,
            "calls": 1,
            "cost_usd": 0.000131,
        }
        with pytest.raises(DomainError, match="exceeds the evaluation budget"):
            await client.post(BASE_URL + "/chat/completions", **kwargs)
        assert transport.exhausted
        with pytest.raises(DomainError, match="exceeds the evaluation budget"):
            await client.post(
                BASE_URL + "/chat/completions",
                json={"model": MODEL, "max_completion_tokens": 1},
            )
    assert len(sent) == 1
    events = [json.loads(line) for line in ledger.read_text().splitlines()]
    assert [event["event"] for event in events] == ["request_reserved", "usage"]
    assert events[1]["output_tokens"] == 10


def test_resume_debits_prior_dry_usage_and_rejects_uncertain_or_held_out_work(tmp_path):
    ledger = tmp_path / "usage.jsonl"
    events = [
        {
            "event": "opening_budget",
            "cap_microdollars": 3_000_000,
            "known_prior_usd": 0,
            "unreconciled_holdback_usd": 0,
        },
        {"event": "request_reserved", "call": 1, "microdollars": 5_000},
        {
            "event": "usage",
            "call": 1,
            "input_tokens": 100,
            "cached_input_tokens": 20,
            "output_tokens": 10,
        },
        {"event": "question_settled", "phase": "dry", "question": {"id": "dev"}},
    ]
    receipt = {
        "input_tokens": 100,
        "cached_input_tokens": 20,
        "output_tokens": 10,
        "calls": 1,
        "cost_usd": 0.000131,
    }

    def restore(current):
        ledger.write_text("\n".join(json.dumps(event) for event in current) + "\n")
        return BudgetTransport(ledger=ledger, cap_microdollars=3_000_000, completed_dry_run=receipt)

    assert restore(events).spent == 131
    with pytest.raises(ValueError, match="cannot be reconciled"):
        restore([*events, {"event": "request_reserved", "call": 2, "microdollars": 5_000}])
    with pytest.raises(ValueError, match="unexpected or held-out"):
        restore(
            [*events, {"event": "question_settled", "phase": "final", "question": {"id": "test"}}]
        )
