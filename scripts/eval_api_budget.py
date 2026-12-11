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
    def __init__(
        self,
        transport=None,
        *,
        ledger=None,
        cap_microdollars=CAP_MICRODOLLARS,
        completed_dry_run=None,
    ):
        self.transport = transport or httpx.AsyncHTTPTransport(retries=0)
        self.spent = Decimal(0)
        if not 0 < cap_microdollars <= CAP_MICRODOLLARS:
            raise ValueError("Invalid paid evaluation cap")
        self.cap_microdollars = cap_microdollars
        self.uncertain = False
        self.exhausted = False
        self.calls = []
        self.ledger = ledger
        if completed_dry_run is not None:
            if ledger is None:
                raise ValueError("A resumed evaluation requires the original journal")
            self.restore_dry_run(completed_dry_run)
        elif ledger is not None:
            ledger.touch(exist_ok=False)

    def restore_dry_run(self, dry_usage):
        events = [json.loads(line) for line in self.ledger.read_text().splitlines()]
        opening = events[0]
        if (
            opening.get("event") != "opening_budget"
            or opening.get("cap_microdollars") != self.cap_microdollars
            or opening.get("known_prior_usd") != 0
            or opening.get("unreconciled_holdback_usd") != 0
        ):
            raise ValueError("The original budget or reserves differ")
        reservation = None
        for event in events[1:]:
            kind = event["event"]
            ordinal = len(self.calls) + 1
            if kind == "request_reserved" and reservation is None and event["call"] == ordinal:
                reservation = event["microdollars"]
            elif kind == "usage" and reservation is not None and event["call"] == ordinal:
                keys = ("input_tokens", "cached_input_tokens", "output_tokens")
                receipt = {key: event[key] for key in keys}
                inputs, cached, outputs = receipt.values()
                charge = inputs - cached + Decimal("0.05") * cached + 5 * outputs
                if (
                    any(type(value) is not int for value in receipt.values())
                    or not 0 <= cached <= inputs
                    or outputs < 0
                    or charge > reservation
                    or self.spent + reservation > self.cap_microdollars
                ):
                    raise ValueError("Invalid provider usage or reservation in the journal")
                self.spent += charge
                self.calls.append(receipt)
                reservation = None
            elif kind != "question_settled" or event["phase"] != "dry" or reservation is not None:
                raise ValueError("The journal contains unexpected or held-out usage")
        if reservation is not None or self.totals() != dry_usage:
            raise ValueError("The dry-run usage cannot be reconciled with the original journal")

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
        if input_limit > 272000:
            raise DomainError("EVAL_API_BUDGET", "The request exceeds the model input bound.")
        if self.uncertain or self.exhausted or self.spent + reservation > self.cap_microdollars:
            self.exhausted = True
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
