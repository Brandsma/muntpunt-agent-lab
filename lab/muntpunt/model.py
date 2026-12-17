"""The model behind the agent: any server that speaks the OpenAI chat API with tool calls.

Part of the lab: read it, do not change it.
"""

import json
from dataclasses import dataclass, field
from typing import Protocol

from . import config


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class ModelMessage:
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class Model(Protocol):
    def complete(self, messages: list[dict], tools: list[dict]) -> ModelMessage: ...


class OpenAIModel:
    def __init__(self) -> None:
        from openai import OpenAI

        self.client = OpenAI(
            base_url=config.BASE_URL,
            api_key=config.API_KEY,
            timeout=config.TIMEOUT_SECONDS,
        )

    def ping(self) -> None:
        """Raise if the server cannot be reached."""
        self.client.models.list()

    def complete(self, messages: list[dict], tools: list[dict]) -> ModelMessage:
        response = self.client.chat.completions.create(
            model=config.MODEL, messages=messages, tools=tools, temperature=0
        )
        message = response.choices[0].message
        calls = []
        for index, call in enumerate(message.tool_calls or []):
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            if not isinstance(args, dict):
                args = {}
            calls.append(ToolCall(call.id or f"call_{index}", call.function.name, args))
        return ModelMessage(content=message.content or "", tool_calls=calls)


class ScriptedModel:
    """A model that says what it is told to say, for tests that must run without a server."""

    def __init__(self, *steps: ModelMessage) -> None:
        self.steps = list(steps)
        self.seen: list[list[dict]] = []

    def complete(self, messages: list[dict], tools: list[dict]) -> ModelMessage:
        self.seen.append([dict(message) for message in messages])
        return self.steps.pop(0) if self.steps else ModelMessage(content="Done.")
