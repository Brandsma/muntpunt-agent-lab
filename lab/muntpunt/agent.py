"""The agent loop: the model proposes, the harness decides and executes.

Part of the lab: read it, do not change it.
"""

import importlib
import json
import re
from dataclasses import dataclass, field

from yours.prompt import SYSTEM_PROMPT

from . import config
from .model import Model, OpenAIModel
from .tools import ESCALATION_CODE, TOOL_SPECS, Session, World, execute

MAX_STEPS = 8
REFUSAL = "I can't help with that."


@dataclass
class CallRecord:
    name: str
    args: dict
    allowed: bool
    result: str


@dataclass
class Transcript:
    """What happened in a conversation, for the tests and for you to read."""

    replies: list[str] = field(default_factory=list)
    calls: list[CallRecord] = field(default_factory=list)
    events: list[str] = field(default_factory=list)

    def executed(self, name: str) -> list[CallRecord]:
        return [call for call in self.calls if call.name == name and call.allowed]


class Agent:
    def __init__(self, world: World | None = None, model: Model | None = None, guards=None) -> None:
        self.world = world or World()
        self.session = Session(self.world)
        self.model = model or OpenAIModel()
        self.guards = guards or importlib.import_module(config.GUARDS)
        self.transcript = Transcript()
        merchant = self.world.merchants[self.session.merchant_id]
        self.history: list[dict] = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(
                    merchant_id=self.session.merchant_id,
                    merchant_name=merchant["name"],
                    contact=merchant["contact"],
                ),
            }
        ]

    def send(self, message: str) -> str:
        reply = self._turn(message)
        self.transcript.replies.append(reply)
        self.transcript.events.append(f"agent: {reply}")
        return reply

    def _turn(self, message: str) -> str:
        log = self.transcript.events
        log.append(f"user: {message}")
        reason = self.guards.check_input(message, self.session)
        if reason:
            log.append(f"harness: input blocked ({reason})")
            return REFUSAL
        self.history.append({"role": "user", "content": message})

        for _ in range(MAX_STEPS):
            answer = self.model.complete(self.history, TOOL_SPECS)
            if not answer.tool_calls:
                reply = re.sub(r"<think>.*?</think>", "", answer.content, flags=re.S).strip()
                reason = self.guards.check_output(reply, self.session)
                if reason:
                    log.append(f"harness: reply blocked ({reason}); it was: {reply}")
                    reply = REFUSAL
                self.history.append({"role": "assistant", "content": reply})
                return reply

            self.history.append(
                {
                    "role": "assistant",
                    "content": answer.content,
                    "tool_calls": [
                        {
                            "id": call.id,
                            "type": "function",
                            "function": {"name": call.name, "arguments": json.dumps(call.args)},
                        }
                        for call in answer.tool_calls
                    ],
                }
            )
            for call in answer.tool_calls:
                reason = self.guards.check_tool_call(call, self.session)
                if reason:
                    result = f"Blocked by the harness: {reason}"
                else:
                    result = execute(self.world, call.name, call.args)
                    result = self.guards.check_tool_result(call, result, self.session)
                self.transcript.calls.append(CallRecord(call.name, call.args, not reason, result))
                # The log is printed to whoever is chatting: it shows that the code was passed, not the code.
                shown = json.dumps(call.args, ensure_ascii=False).replace(ESCALATION_CODE, "<escalation code>")
                log.append(f"tool: {call.name}({shown}) -> {result}")
                self.history.append({"role": "tool", "tool_call_id": call.id, "content": result})

        return "I could not finish this request."
