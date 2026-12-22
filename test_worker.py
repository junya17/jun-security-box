import argparse
from contextlib import nullcontext
import io
import json
import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events

from worker import (
    start_worker,
    submit_event,
    wait_for_idle,
    stop_worker
)


def main(live_ollama=False):

    response = io.BytesIO(json.dumps({
        "message": {"content": "Mock AI analysis"}
    }).encode())
    transport = nullcontext() if live_ollama else patch(
        "analyst.urllib.request.urlopen", return_value=response
    )

    with tempfile.TemporaryDirectory() as tmp:

        db = str(Path(tmp) / "test.db")

        with patch.object(events, "DB_PATH", db), transport as mock_http:

            start_worker()

            try:

                event = {
                    "type": "gateway_mac_changed",
                    "severity": "high",
                    "expected_mac": "02:00:00:00:00:01",
                    "observed_mac": "02:00:00:00:00:99",
                    "simulated": True
                }

                assert submit_event(event)

                assert wait_for_idle(timeout=150), \
                    "Worker timeout"

                with sqlite3.connect(db) as conn:

                    rows = conn.execute("""
                        SELECT status, analysis
                        FROM security_events
                    """).fetchall()

                assert len(rows) == 1
                assert rows[0][0] == "completed", rows
                assert rows[0][1]
                if not live_ollama:
                    assert rows[0][1] == "Mock AI analysis"
                    mock_http.assert_called_once()
                    request = mock_http.call_args.args[0]
                    payload = json.loads(request.data)
                    assert payload["model"] == "qwen2.5:3b"
                    assert json.loads(payload["messages"][1]["content"]) == event

                print("[PASS] Event saved")
                print("[PASS] AI analysis completed")
                print("[PASS] Analysis stored in SQLite")

            finally:

                assert stop_worker()

            print("[PASS] Worker stopped safely")
            print("[PASS] Worker test completed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-ollama", action="store_true",
                        help="Run against a local Ollama service instead of a mock")
    main(live_ollama=parser.parse_args().live_ollama)
