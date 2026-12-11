import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

import events
import worker


def main():

    with tempfile.TemporaryDirectory() as tmp:

        db = str(Path(tmp) / "test.db")

        with patch.object(events, "DB_PATH", db):

            events.init_events()

            for i in range(1, 4):

                events.save_event({
                    "type": "recovery_test",
                    "severity": "warning",
                    "sequence": i,
                    "simulated": True
                })

            events.update_event(
                1, "completed", "Original analysis"
            )

            events.update_event(
                2, "processing"
            )

            print("[SYSTEM] Simulating restart...")

            with patch.object(
                worker,
                "analyze_event",
                side_effect=lambda event: (
                    f"Recovered {event['sequence']}"
                )
            ) as mock_ai:

                worker.start_worker()

                try:

                    assert worker.wait_for_idle(
                        timeout=15
                    ), "Recovery timeout"

                    with sqlite3.connect(db) as conn:

                        rows = conn.execute("""
                            SELECT id, status, analysis
                            FROM security_events
                            ORDER BY id
                        """).fetchall()

                    assert rows == [
                        (1, "completed", "Original analysis"),
                        (2, "completed", "Recovered 2"),
                        (3, "completed", "Recovered 3")
                    ], rows

                    assert mock_ai.call_count == 2

                    print("[PASS] Completed event preserved")
                    print("[PASS] Processing event recovered")
                    print("[PASS] Pending event completed")
                    print("[PASS] No unnecessary AI analysis")

                finally:

                    assert worker.stop_worker()

    print("[PASS] Recovery test completed")


if __name__ == "__main__":
    main()
