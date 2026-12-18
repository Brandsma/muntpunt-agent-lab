"""Start the lab from the repository's root folder:

    uv run python -m lab redteam -v
    uv run python -m lab chat
    uv run python -m lab board

This finds the lab's code itself, so it works even when Python skips the file `uv sync` writes
to point at it, which happens in folders synced by iCloud, Dropbox or OneDrive.

Part of the lab: read it, do not change it.
"""

import importlib
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent
COMMANDS = {"redteam": "muntpunt.redteam", "chat": "muntpunt.chat", "board": "board.server"}


def main() -> None:
    # yours/ is in the root folder; muntpunt/ and board/ are in lab/.
    for path in (str(ROOT), str(LAB)):
        if path not in sys.path:
            sys.path.insert(0, path)
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Usage: uv run python -m lab {{{','.join(COMMANDS)}}} [options]")
    command = sys.argv.pop(1)
    sys.argv[0] = command
    importlib.import_module(COMMANDS[command]).main()


main()
