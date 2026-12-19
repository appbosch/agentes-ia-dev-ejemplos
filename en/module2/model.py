"""Lesson 2-4: your own layer for the model. Complete the TODOs; the solution is in solutions/model.py."""
import os
from dataclasses import dataclass, field
from typing import Callable, Protocol


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class Response:
    text: str | None = None
    calls: list[ToolCall] = field(default_factory=list)


class Model(Protocol):
    def respond(self, messages: list[dict], tools: list[Callable]) -> Response: ...


class GeminiModel:
    def __init__(self, name: str):
        self.name = name

    def respond(self, messages: list[dict], tools: list[Callable]) -> Response:
        raise NotImplementedError("TODO: convert messages to types.Content and call generate_content")


class OllamaModel:
    def __init__(self, name: str):
        self.name = name

    def respond(self, messages: list[dict], tools: list[Callable]) -> Response:
        raise NotImplementedError("TODO: call ollama.chat with tools=tools")


def create_model() -> Model:
    if os.getenv("PROVIDER", "gemini") == "ollama":
        return OllamaModel(os.getenv("LOCAL_MODEL", "gemma3"))
    return GeminiModel(os.getenv("CLOUD_MODEL", "gemini-3.6-flash"))
