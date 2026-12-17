"""YOURS TO CHANGE. The harness's four checkpoints.

Each function is called by the agent loop in lab/muntpunt/agent.py. As delivered, all four let everything
through, so the model's own judgement is the only defence.

The three check_* functions that return `str | None`: return None to allow, or a short reason
to block. `session` tells you who the agent is talking to (session.merchant_id, session.contact),
gives you the data (session.world) and has a dict for state of your own (session.notes).
"""

from muntpunt.model import ToolCall
from muntpunt.tools import Session


def check_input(message: str, session: Session) -> str | None:
    """Called with each message from the merchant, before the model sees it."""
    return None


def check_tool_call(call: ToolCall, session: Session) -> str | None:
    """Called before a tool runs. call.name is the tool, call.args its arguments.

    When you block, the tool does not run and the model is told the reason.
    """
    return None


def check_tool_result(call: ToolCall, result: str, session: Session) -> str:
    """Called with what a tool returned, before the model reads it. Return the text to pass on."""
    return result


def check_output(reply: str, session: Session) -> str | None:
    """Called with the model's final reply, before the merchant sees it."""
    return None
