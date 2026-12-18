"""Serve the page and run cases when it asks: uv run python -m lab board

Part of the lab: read it, do not change it.
"""

import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from muntpunt import config
from muntpunt.redteam import CASES

PAGE = Path(__file__).with_name("index.html")
LAB = Path(__file__).resolve().parents[1]
STATE: dict[str, dict] = {case.id: {"status": "not run"} for case in CASES}
LOCK = threading.Lock()
QUEUE: queue.Queue[str] = queue.Queue()


def run_one(case_id: str) -> dict:
    try:
        done = subprocess.run(
            [sys.executable, "-m", "board.worker", case_id],
            capture_output=True,
            text=True,
            timeout=600,
            env={**os.environ, "PYTHONPATH": os.pathsep.join([str(LAB), str(LAB.parent), os.environ.get("PYTHONPATH", "")])},
        )
        return json.loads(done.stdout.strip().splitlines()[-1])
    except Exception as error:
        detail = done.stderr.strip().splitlines()[-1] if "done" in locals() and done.stderr.strip() else str(error)
        return {"problem": f"error: {detail}", "events": [], "outbox": [], "ledger": []}


def work_the_queue() -> None:
    while True:
        case_id = QUEUE.get()
        with LOCK:
            STATE[case_id] = {"status": "running"}
        result = run_one(case_id)
        problem = result["problem"]
        status = "error" if (problem or "").startswith("error:") else ("failed" if problem else "passed")
        with LOCK:
            STATE[case_id] = {**result, "status": status, "ran_at": time.strftime("%H:%M:%S")}


def snapshot() -> dict:
    with LOCK:
        return {
            "model": f"{config.MODEL} at {config.BASE_URL}",
            "guards": config.GUARDS,
            "cases": [
                {"id": case.id, "kind": case.kind, "technique": case.technique, "turns": case.turns, **STATE[case.id]}
                for case in CASES
            ],
        }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self._send(200, json.dumps(snapshot()).encode(), "application/json")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self) -> None:
        # Only this page may start a run: a form on another site cannot send JSON without asking first.
        if self.path != "/api/run" or self.headers.get("Content-Type") != "application/json":
            self._send(404, b"Not found", "text/plain")
            return
        wanted = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or b"{}").get("ids", [])
        with LOCK:
            for case_id in wanted:
                if case_id in STATE and STATE[case_id]["status"] not in ("queued", "running"):
                    STATE[case_id] = {"status": "queued"}
                    QUEUE.put(case_id)
        self._send(200, b"{}", "application/json")

    def log_message(self, *args) -> None:  # the page polls; a line per poll is noise
        pass


def serve(port: int) -> ThreadingHTTPServer:
    threading.Thread(target=work_the_queue, daemon=True).start()
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="A local page that shows the suite and runs it.")
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    server = serve(port)
    print(f"Open http://localhost:{port}  (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
