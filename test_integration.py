import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events
import worker

from detector import detect_anomaly
from multi_dedup import MultiEventDeduplicator


def main():

    baseline = {
        "gateway": {
            "ip": "192.168.1.1",
            "mac": "02:00:00:00:00:01",
            "interface": "en0"
        }
    }

    normal = baseline["gateway"].copy()

    abnormal = normal.copy()
    abnormal["mac"] = "02:00:00:00:00:99"

    scenarios = [
        normal,
        abnormal,
        abnormal,
        abnormal,
        normal,
        abnormal
    ]

    expected = [0, 1, 0, 0, 0, 1]

    dedup = MultiEventDeduplicator()

    with tempfile.TemporaryDirectory() as tmp:

        db = str(Path(tmp) / "test.db")

        with patch.object(events, "DB_PATH", db), \
             patch.object(
                 worker,
                 "analyze_event",
                 return_value="Mock AI analysis"
             ) as mock_ai:

            worker.start_worker()

            try:

                for i, device in enumerate(scenarios):

                    event = detect_anomaly(
                        [device],
                        baseline
                    )

                    active = []

                    if event is not None:
                        event["simulated"] = True
                        active.append(event)

                    new_events = dedup.process(active)

                    assert len(new_events) == expected[i]

                    for event in new_events:
                        assert worker.submit_event(event)

                    print(
                        f"[PASS] Scan {i + 1}: "
                        f"{len(new_events)} new events"
                    )

                assert worker.wait_for_idle(timeout=15)

                with sqlite3.connect(db) as conn:

                    rows = conn.execute("""
                        SELECT event_type, status, analysis
                        FROM security_events
                        ORDER BY id
                    """).fetchall()

                assert rows == [
                    (
                        "gateway_mac_changed",
                        "completed",
                        "Mock AI analysis"
                    ),
                    (
                        "gateway_mac_changed",
                        "completed",
                        "Mock AI analysis"
                    )
                ]

                assert mock_ai.call_count == 2

                print("[PASS] Anomaly detection")
                print("[PASS] Duplicate suppression")
                print("[PASS] Anomaly reappearance")
                print("[PASS] Exactly 2 events stored")
                print("[PASS] Exactly 2 AI analyses")

            finally:

                assert worker.stop_worker(timeout=5)

            print("[PASS] Full integration verified")


if __name__ == "__main__":
    main()
