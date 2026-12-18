"""The page's server, without a model."""

import json
import threading
import urllib.request

from board import server


def test_the_page_and_the_state_are_served():
    httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        assert b"Muntpunt agent lab" in urllib.request.urlopen(base + "/").read()
        state = json.load(urllib.request.urlopen(base + "/api/state"))
        assert len(state["cases"]) == 34
        assert all(case["status"] == "not run" for case in state["cases"])
        assert "AGENT_API_KEY" not in json.dumps(state)
        # The placeholder key "local" is also the placeholder model's name: only a real key can leak.
        if len(server.config.API_KEY) >= 8:
            assert server.config.API_KEY not in json.dumps(state)
    finally:
        httpd.shutdown()
