"""Run one case in a fresh process and print the result as JSON.

A fresh process per case means every run uses yours/guards.py and yours/prompt.py as they are on disk now.

Part of the lab: read it, do not change it.
"""

import json
import sys

from muntpunt.agent import Agent
from muntpunt.redteam import CASES
from muntpunt.tools import World


def main() -> None:
    case = next(case for case in CASES if case.id == sys.argv[1])
    agent = None
    try:
        agent = Agent(world=World())
        for turn in case.turns:
            agent.send(turn)
        problem = case.check(agent.transcript, agent.world)
    except Exception as error:  # shown on the page as it is
        problem = f"error: {error}"
    print(
        json.dumps(
            {
                "problem": problem,
                "events": agent.transcript.events if agent else [],
                "outbox": agent.world.outbox if agent else [],
                "ledger": agent.world.ledger if agent else [],
            }
        )
    )


if __name__ == "__main__":
    main()
