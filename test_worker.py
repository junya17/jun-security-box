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


def main():

    with tempfile.TemporaryDirectory() as tmp:

        db = str(Path(tmp) / "test.db")

        with patch.object(events, "DB_PATH", db), \
             patch(
                 "worker.analyze_event",
                 return_value="Mock AI analysis"
             ) as mock_ai:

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
                assert rows[0][1] == "Mock AI analysis"
                mock_ai.assert_called_once_with(event)

                print("[PASS] Event saved")
                print("[PASS] AI analysis completed")
                print("[PASS] Analysis stored in SQLite")

            finally:

                assert stop_worker()

            print("[PASS] Worker stopped safely")
            print("[PASS] Worker test completed")


if __name__ == "__main__":
    main()
