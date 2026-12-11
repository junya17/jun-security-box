import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events


with tempfile.TemporaryDirectory() as tmp:

    db = str(Path(tmp) / "test.db")

    with patch.object(events, "DB_PATH", db):

        events.init_events()

        for i in range(10):

            events.save_event({
                "type": "unknown_device",
                "severity": "warning",
                "simulated": True,
                "sequence": i
            })

        # Complete first 3 events
        for i in range(3):

            event_id, event = events.claim_next_event()

            events.update_event(
                event_id,
                "completed",
                "Original analysis"
            )

        # Simulate interrupted processing
        for i in range(3):

            events.claim_next_event()

        print("[TEST] Simulated crash")

        recovered = events.reset_interrupted_events()

        assert recovered == 3

        print("[PASS] 3 interrupted events recovered")

        # Process remaining events
        processed = []

        while True:

            item = events.claim_next_event()

            if item is None:
                break

            event_id, event = item

            events.update_event(
                event_id,
                "completed",
                "Recovered analysis"
            )

            processed.append(event_id)

        assert processed == list(range(4, 11))

        with sqlite3.connect(db) as conn:

            rows = conn.execute("""
                SELECT id, status, analysis
                FROM security_events
                ORDER BY id
            """).fetchall()

        assert len(rows) == 10

        assert all(
            row[1] == "completed"
            for row in rows
        )

        assert all(
            row[2] == "Original analysis"
            for row in rows[:3]
        )

        assert events.reset_interrupted_events() == 0

        print("[PASS] Original results preserved")
        print("[PASS] No duplicate completed events")
        print("[PASS] All 10 events completed")
        print("[PASS] Recovery is idempotent")
        print("[PASS] Crash recovery verified")
