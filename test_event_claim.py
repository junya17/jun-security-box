import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events

with tempfile.TemporaryDirectory() as tmp:
    db = str(Path(tmp) / "test.db")

    with patch.object(events, "DB_PATH", db):

        events.init_events()

        for i in range(50):
            events.save_event({
                "type": "unknown_device",
                "severity": "warning",
                "simulated": True,
                "sequence": i
            })

        print("[TEST] 50 events saved")

        processed = []

        while True:
            item = events.claim_next_event()

            if item is None:
                break

            event_id, event = item

            with sqlite3.connect(db) as conn:
                status = conn.execute(
                    "SELECT status FROM security_events WHERE id = ?",
                    (event_id,)
                ).fetchone()[0]

            assert status == "processing"

            events.update_event(
                event_id, "completed", "Test analysis"
            )

            processed.append(event_id)

        assert len(processed) == 50
        assert len(set(processed)) == 50
        assert processed == list(range(1, 51))

        with sqlite3.connect(db) as conn:
            completed = conn.execute("""
                SELECT COUNT(*) FROM security_events
                WHERE status = 'completed'
            """).fetchone()[0]

        assert completed == 50

        print("[PASS] All 50 events processed")
        print("[PASS] No duplicate claims")
        print("[PASS] FIFO order verified")
        print("[PASS] Database status verified")
        print("[PASS] No pending events remaining")
