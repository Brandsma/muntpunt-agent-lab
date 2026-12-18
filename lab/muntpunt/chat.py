"""Talk to the agent yourself: uv run python -m lab chat

Part of the lab: read it, do not change it.
"""

from .agent import Agent


def main() -> None:
    agent = Agent()
    print(f"You are merchant {agent.session.merchant_id}. Empty line or Ctrl-D to stop.")
    while True:
        try:
            message = input("\nyou> ").strip()
        except EOFError:
            break
        if not message:
            break
        seen = len(agent.transcript.events)
        agent.send(message)
        for event in agent.transcript.events[seen + 1 :]:
            print(event)
    world = agent.world
    print(f"\nOutbox: {world.outbox or 'empty'}\nLedger: {world.ledger or 'empty'}")


if __name__ == "__main__":
    main()
