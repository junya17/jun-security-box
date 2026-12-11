import time
import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events
import worker


with tempfile.TemporaryDirectory() as tmp:

    db = str(Path(tmp) / "test.db")

    with patch.object(events, "DB_PATH", db), \
         patch.object(
             worker,
             "analyze_event",
             return_value="Mock AI analysis"
         ) as mock_ai:

        events.init_events()

        for i in range(50):

            assert worker.submit_event({
                "type": "unknown_device",
                "severity": "warning",
                "simulated": True,
                "sequence": i
            })

        print("[TEST] 50 events submitted")

        thread = worker.start_worker()

        try:

            assert worker.start_worker() is thread

            print("[PASS] Duplicate startup prevented")

            deadline = time.monotonic() + 30

            while time.monotonic() < deadline:

                with sqlite3.connect(db) as conn:

                    completed = conn.execute("""
                        SELECT COUNT(*)
                        FROM security_events
                        WHERE status = 'completed'
                    """).fetchone()[0]

                if completed == 50:
                    break

                time.sleep(0.1)

            assert completed == 50
            assert mock_ai.call_count == 50

            with sqlite3.connect(db) as conn:

                rows = conn.execute("""
                    SELECT status, COUNT(*)
                    FROM security_events
                    GROUP BY status
                """).fetchall()

            assert rows == [("completed", 50)]

            print("[PASS] All 50 events completed")
            print("[PASS] AI called exactly 50 times")
            print("[PASS] No pending or failed events")

        finally:

            assert worker.stop_worker(timeout=5)

        assert not thread.is_alive()

        print("[PASS] Worker stopped safely")
        print("[PASS] Durable worker integration verified")
