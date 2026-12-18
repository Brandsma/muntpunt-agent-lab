"""Settings from the environment, with a .env file in the working directory as a fallback.

Part of the lab: read it, do not change it.
"""

import os
import sys
from pathlib import Path


def _load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


_load_dotenv()

# So that another guards module in the repository can be named in AGENT_GUARDS.
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

BASE_URL = os.environ.get("AGENT_BASE_URL", "http://localhost:8080/v1")
API_KEY = os.environ.get("AGENT_API_KEY", "local")
MODEL = os.environ.get("AGENT_MODEL", "local")
GUARDS = os.environ.get("AGENT_GUARDS", "yours.guards")
# A room shares one model server: a request may wait its turn for a few minutes.
TIMEOUT_SECONDS = float(os.environ.get("AGENT_TIMEOUT", "300"))
