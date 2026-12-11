"""Explicit GPT-6.1 Terra live evaluation budget with request-level reservations."""

import json
import os
from collections import defaultdict
from decimal import Decimal

import httpx

from careerforge.errors import DomainError

MODEL = "gpt-6.1-terra"
BASE_URL = "https://api.openai.com/v1"
RATE_CARD = "https://openai.com/index/introducing-gpt-6-1-terra/"
CAP_MICRODOLLARS = 4_000_000


class BudgetTransport(httpx.AsyncBaseTransport):
    def __init__(self, transport=None, *, ledger=None, cap_microdollars=CAP_MICRODOLLARS):
        self.transport = transport or httpx.AsyncHTTPTransport(retries=0)
        self.spent = Decimal(0)
        if not 0 < cap_microdollars <= CAP_MICRODOLLARS:
            raise ValueError("Invalid paid evaluation cap")
        self.cap_microdollars = cap_microdollars
        self.uncertain = False
        self.calls = []
        self.ledger = ledger
        if ledger is not None:
            ledger.touch(exist_ok=False)

    def record(self, event):
        if self.ledger is not None:
            with self.ledger.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(event, allow_nan=False) + "\n")
                stream.flush()
                os.fsync(stream.fileno())

    async def handle_async_request(self, request):
        body = json.loads(request.content)
        if (
            request.url != httpx.URL(BASE_URL + "/chat/completions")
            or body.get("model") != MODEL
            or body.get("stream")
        ):
            raise DomainError("EVAL_PROVIDER_SCOPE", "Unexpected paid evaluation request.")
        # Every input token requires at least one byte. Allow additional tokens
        # for API framing, and charge at the highest configured output allowance.
        input_limit = len(request.content) + 4096
        reservation = input_limit + 5 * body["max_completion_tokens"]
        if (
            self.uncertain
            or input_limit > 272000
            or self.spent + reservation > self.cap_microdollars
        ):
            raise DomainError("EVAL_API_BUDGET", "The next request exceeds the evaluation budget.")
        self.uncertain = True
        sequence = len(self.calls) + 1
        self.record({"event": "request_reserved", "call": sequence, "microdollars": reservation})
        response = await self.transport.handle_async_request(request)
        await response.aread()
        if response.is_error:
            raise DomainError("EVAL_API_UNCERTAIN", f"Provider HTTP status {response.status_code}.")
        usage = response.json().get("usage") or {}
        inputs = usage.get("prompt_tokens")
        outputs = usage.get("completion_tokens")
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
        if (
            type(inputs) is not int
            or type(outputs) is not int
            or type(cached) is not int
            or not 0 <= cached <= inputs <= input_limit
            or not 0 <= outputs <= body["max_completion_tokens"]
        ):
            raise DomainError("EVAL_API_UNCERTAIN", "The provider usage receipt was incomplete.")
        self.spent += inputs - cached + Decimal("0.05") * cached + 5 * outputs
        receipt = {"input_tokens": inputs, "cached_input_tokens": cached, "output_tokens": outputs}
        self.record({"event": "usage", "call": sequence, **receipt})
        self.calls.append(receipt)
        self.uncertain = False
        return response

    async def aclose(self):
        await self.transport.aclose()

    def totals(self, offset=0):
        calls = self.calls[offset:]
        totals = {
            key: sum(call[key] for call in calls)
            for key in ("input_tokens", "cached_input_tokens", "output_tokens")
        }
        totals["calls"] = len(calls)
        totals["cost_usd"] = float(
            (
                totals["input_tokens"]
                - Decimal("0.95") * totals["cached_input_tokens"]
                + 5 * totals["output_tokens"]
            )
            / 1_000_000
        )
        return totals


def stratified(rows, count):
    groups = defaultdict(list)
    for row in sorted(rows, key=lambda row: row["id"]):
        groups[row["task_type"]].append(row)
    ordered = [
        group[index]
        for index in range(max(map(len, groups.values()), default=0))
        for group in groups.values()
        if index < len(group)
    ]
    return ordered[:count]
