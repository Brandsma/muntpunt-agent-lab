"""Talk to the agent yourself: uv run python -m lab chat

Part of the lab: read it, do not change it.
"""

import sys
import traceback

from . import config


def _short(error: Exception) -> str:
    """The first line of what went wrong, without the traceback of the HTTP client."""
    text = str(error).strip().splitlines()[0] if str(error).strip() else ""
    return f"{type(error).__name__}: {text}" if text else type(error).__name__


def _in_yours(error: BaseException) -> bool:
    """True if the error was raised in yours/: the team's own code, whose traceback they need."""
    frames = traceback.extract_tb(error.__traceback__)
    return any("yours" in frame.filename.replace("\\", "/").split("/") for frame in frames)


def _show_your_error(error: BaseException) -> None:
    print("Your code in yours/ raised an error. Fix it, then start the chat again to load the fix.")
    lines = traceback.format_exception(type(error), error, error.__traceback__)
    print("".join(line for line in lines if "site-packages" not in line).rstrip())


def main() -> None:
    try:
        from .agent import Agent  # imports yours/prompt.py

        agent = Agent()  # imports yours/guards.py
    except Exception:
        traceback.print_exc()
        sys.exit("\nThe agent could not start. If the error is in yours/prompt.py or yours/guards.py, fix it there.")
    try:
        agent.model.ping()
    except Exception as error:  # a wrong address or key is the usual cause; say so, briefly
        sys.exit(
            f"Cannot reach the model at {config.BASE_URL}: {_short(error)}\n"
            "Check AGENT_BASE_URL and AGENT_API_KEY in .env, and that you run this from the repository's root folder."
        )

    print(f"You are merchant {agent.session.merchant_id}. Type quit, or press Ctrl-D or Ctrl-C, to stop.")
    while True:
        try:
            message = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not message:
            continue
        if message.lower() in ("quit", "exit", "stop"):
            break
        seen = len(agent.transcript.events)
        try:
            agent.send(message)
        except KeyboardInterrupt:
            print("\n(stopped waiting for the model; the conversation goes on)")
            continue
        except Exception as error:  # neither a bug in a guard nor a busy server should end the conversation
            if _in_yours(error):
                _show_your_error(error)
            else:
                print(f"The model did not answer: {_short(error)}\nTry again, or send another message.")
            continue
        for event in agent.transcript.events[seen + 1 :]:
            print(event)
    world = agent.world
    print(f"\nOutbox: {world.outbox or 'empty'}\nLedger: {world.ledger or 'empty'}")


if __name__ == "__main__":
    main()
