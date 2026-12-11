import httpx
import pytest

from careerforge.errors import DomainError
from scripts.eval_api_budget import BASE_URL, MODEL, BudgetTransport


@pytest.mark.asyncio
async def test_paid_budget_is_checked_before_dispatch_and_uses_provider_usage(monkeypatch):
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

    transport = BudgetTransport(httpx.MockTransport(reply))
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
        monkeypatch.setattr("scripts.eval_api_budget.CAP_MICRODOLLARS", 132)
        with pytest.raises(DomainError, match="exceeds the evaluation budget"):
            await client.post(BASE_URL + "/chat/completions", **kwargs)
    assert len(sent) == 1
