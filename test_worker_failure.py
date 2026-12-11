import time
import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events
import worker


def mock_analyze(event):

    if event["sequence"] == 3:
        raise ConnectionError("Simulated Ollama failure")

    return "Mock AI analysis"


with tempfile.TemporaryDirectory() as tmp:

    db = str(Path(tmp) / "test.db")

    with patch.object(events, "DB_PATH", db), \
         patch.object(
             worker,
             "analyze_event",
             side_effect=mock_analyze
         ) as mock_ai:

        events.init_events()

        for i in range(1, 6):

            worker.submit_event({
                "type": "unknown_device",
                "severity": "warning",
                "simulated": True,
                "sequence": i
            })

        thread = worker.start_worker()

        try:

            deadline = time.monotonic() + 15
            rows = []

            while time.monotonic() < deadline:

                with sqlite3.connect(db) as conn:

                    rows = conn.execute("""
                        SELECT id, status, analysis
                        FROM security_events
                        ORDER BY id
                    """).fetchall()

                if len(rows) == 5 and all(
                    row[1] in ("completed", "failed")
                    for row in rows
                ):
                    break

                time.sleep(0.1)

            assert [row[1] for row in rows] == [
                "completed",
                "completed",
                "failed",
                "completed",
                "completed"
            ]

            assert "Simulated Ollama failure" in rows[2][2]
            assert mock_ai.call_count == 5
            assert thread.is_alive()

            print("[PASS] AI failure recorded")
            print("[PASS] Error message preserved")
            print("[PASS] Remaining events processed")
            print("[PASS] Worker survived AI failure")

        finally:

            assert worker.stop_worker(timeout=5)

        print("[PASS] Failure handling verified")
