"""Solution to lesson 2-4.

Provider-independent message format:
    {"role": "user", "text": "..."}
    {"role": "model", "text": "...", "calls": [ToolCall, ...], "original": <provider response>}
    {"role": "tool", "id": "...", "name": "...", "result": {...}}
"""
import os
import uuid
from typing import Callable

import ollama
from google import genai
from google.genai import types

from module2.model import Model, Response, ToolCall


class GeminiModel:
    def __init__(self, name: str, instructions: str | None = None):
        self.name, self.client, self.instructions = name, genai.Client(), instructions

    def _contents(self, messages: list[dict]) -> list:
        out, results = [], []
        for m in messages:
            if m["role"] != "tool" and results:
                out.append(types.Content(role="user", parts=results)); results = []
            if m["role"] == "user":
                out.append(types.Content(role="user", parts=[types.Part(text=m["text"])]))
            elif m["role"] == "model":
                out.append(m["original"])  # full content, with reasoning signatures
            else:
                results.append(types.Part(function_response=types.FunctionResponse(
                    id=m["id"], name=m["name"], response={"result": m["result"]})))
        if results:
            out.append(types.Content(role="user", parts=results))
        return out

    def respond(self, messages: list[dict], tools: list[Callable]) -> Response:
        config = types.GenerateContentConfig(
            system_instruction=self.instructions, tools=tools,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
        r = self.client.models.generate_content(model=self.name, contents=self._contents(messages), config=config)
        calls = [ToolCall(id=c.id or str(uuid.uuid4()), name=c.name, arguments=dict(c.args or {})) for c in (r.function_calls or [])]
        resp = Response(text=None if calls else r.text, calls=calls)
        resp.original = r.candidates[0].content  # type: ignore[attr-defined]
        return resp


class OllamaModel:
    def __init__(self, name: str, instructions: str | None = None):
        self.name, self.instructions = name, instructions

    def _messages(self, messages: list[dict]) -> list[dict]:
        out = [{"role": "system", "content": self.instructions}] if self.instructions else []
        for m in messages:
            if m["role"] == "user":
                out.append({"role": "user", "content": m["text"]})
            elif m["role"] == "model":
                out.append(m["original"])
            else:
                out.append({"role": "tool", "content": str(m["result"]), "tool_name": m["name"]})
        return out

    def respond(self, messages: list[dict], tools: list[Callable]) -> Response:
        r = ollama.chat(model=self.name, messages=self._messages(messages), tools=tools)
        calls = [ToolCall(id=str(uuid.uuid4()), name=t.function.name, arguments=dict(t.function.arguments or {}))
                 for t in (r.message.tool_calls or [])]
        resp = Response(text=None if calls else r.message.content, calls=calls)
        resp.original = r.message  # type: ignore[attr-defined]
        return resp


def create_model(instructions: str | None = None) -> Model:
    if os.getenv("PROVIDER", "gemini") == "ollama":
        return OllamaModel(os.getenv("LOCAL_MODEL", "gemma3"), instructions)
    return GeminiModel(os.getenv("CLOUD_MODEL", "gemini-3.6-flash"), instructions)


def run(model: Model, request: str, tools: dict[str, Callable], max_steps: int = 8) -> str:
    """The loop from lesson 2-2, but it only knows the Model interface."""
    messages: list[dict] = [{"role": "user", "text": request}]
    for _ in range(max_steps):
        r = model.respond(messages, list(tools.values()))
        if not r.calls:
            return r.text or ""
        messages.append({"role": "model", "calls": r.calls, "original": r.original})  # type: ignore[attr-defined]
        for call in r.calls:
            f = tools.get(call.name)
            try:
                res = f(**call.arguments) if f else {"error": "Tool not allowed"}
            except Exception as e:
                res = {"error": str(e)}
            messages.append({"role": "tool", "id": call.id, "name": call.name, "result": res})
    raise RuntimeError("Step limit reached: hand over to a person")


if __name__ == "__main__":
    import sys

    from dotenv import load_dotenv

    from module2.agent import INSTRUCTIONS
    from module2.tools import TOOLS

    load_dotenv()
    print(run(create_model(INSTRUCTIONS), " ".join(sys.argv[1:]) or "50 VAL-200 for RFC ABA010101AA1", TOOLS))
