import time
import tempfile
import sqlite3
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import events


def consume():

    claimed = []

    while True:

        item = events.claim_next_event()

        if item is None:
            break

        event_id, event = item

        time.sleep(0.02)

        events.update_event(
            event_id,
            "completed",
            "Test analysis"
        )

        claimed.append(event_id)

    return claimed


with tempfile.TemporaryDirectory() as tmp:

    db = str(Path(tmp) / "test.db")

    with patch.object(events, "DB_PATH", db):

        events.init_events()

        for i in range(100):

            events.save_event({
                "type": "unknown_device",
                "severity": "warning",
                "simulated": True,
                "sequence": i
            })

        print("[TEST] 100 events saved")

        with ThreadPoolExecutor(max_workers=4) as pool:

            futures = [
                pool.submit(consume)
                for _ in range(4)
            ]

            results = [
                future.result()
                for future in futures
            ]

        all_ids = []

        for i, result in enumerate(results, 1):

            print(f"[WORKER {i}] {len(result)} events")

            all_ids.extend(result)

        assert len(all_ids) == 100
        assert len(set(all_ids)) == 100
        assert set(all_ids) == set(range(1, 101))

        with sqlite3.connect(db) as conn:

            completed = conn.execute("""
                SELECT COUNT(*)
                FROM security_events
                WHERE status = 'completed'
            """).fetchone()[0]

        assert completed == 100

        print("[PASS] All 100 events processed")
        print("[PASS] No duplicate claims")
        print("[PASS] Concurrent access verified")
