"""Translate the existing stateless tool conversation to OpenAI Responses."""

import json

from ..contracts import ModelOutput, ToolCall


def request_body(chat):
    items = []
    for msg in chat["messages"]:
        role = msg["role"]
        if role == "tool":
            items.append(
                {
                    "type": "function_call_output",
                    "call_id": msg["tool_call_id"],
                    "output": msg["content"],
                }
            )
            continue
        if msg.get("content"):
            items.append({"role": role, "content": msg["content"]})
        for call in msg.get("tool_calls", []):
            items.append({"type": "function_call", "call_id": call["id"], **call["function"]})
    body = {
        "model": chat["model"],
        "input": items,
        "max_output_tokens": chat["max_completion_tokens"],
        "store": False,
        "tools": [
            {"type": "function", "strict": False, **tool["function"]} for tool in chat["tools"]
        ],
    }
    if effort := chat.get("reasoning_effort"):
        body["reasoning"] = {"effort": effort}
    if chat.get("stream"):
        body["stream"] = True
    if fmt := chat.get("response_format"):
        body["text"] = {"format": {"type": fmt["type"], **fmt.get("json_schema", {})}}
    return body


def parse_response(raw, structured):
    if raw["status"] != "completed":
        raise ValueError("incomplete Responses result")
    texts, calls = [], []
    for item in raw["output"]:
        if item["type"] == "function_call":
            calls.append(
                ToolCall(
                    id=item["call_id"], name=item["name"], arguments=json.loads(item["arguments"])
                )
            )
        elif item["type"] == "message":
            texts.extend(part["text"] for part in item["content"] if part["type"] == "output_text")
    if not texts and not calls:
        raise ValueError("empty Responses result")
    text = "".join(texts)
    usage = raw.get("usage") or {}
    return ModelOutput(
        text=text,
        structured=json.loads(text) if structured else None,
        tool_calls=calls,
        finish_reason="tool_calls" if calls else "stop",
        provider_response_id=raw["id"],
        usage={
            key: usage[src]
            for key, src in (
                ("prompt_tokens", "input_tokens"),
                ("completion_tokens", "output_tokens"),
                ("total_tokens", "total_tokens"),
            )
            if type(usage.get(src)) is int and usage[src] >= 0
        },
    )


async def collect_stream(response):
    """Accept only a terminal completed snapshot. Never dispatch a partial tool call."""
    snapshot = None
    size = 0
    data = []

    def consume():
        nonlocal snapshot
        payload = "\n".join(data)
        data.clear()
        if payload == "[DONE]" and snapshot is not None:
            return
        event = json.loads(payload)
        if snapshot is not None or event["type"] in {
            "error",
            "response.failed",
            "response.incomplete",
        }:
            raise ValueError("invalid Responses stream")
        if event["type"] == "response.completed":
            snapshot = event["response"]

    async for line in response.aiter_lines():
        size += len(line.encode("utf-8")) + 1
        if size > 4_000_000:
            raise ValueError("oversized Responses stream")
        if line.startswith("data:"):
            data.append(line[5:].lstrip(" "))
        elif not line and data:
            consume()
    if data:
        consume()
    if snapshot is None:
        raise ValueError("missing completed Responses event")
    return snapshot
