import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

import events
from harness import scan_once

gateway = {
    "ip": "192.0.2.1",
    "mac": "02:00:00:00:00:01",
    "interface": "en0"
}

unknown = {
    "ip": "192.0.2.99",
    "mac": "02:00:00:00:00:99",
    "interface": "en0"
}

changed = {
    **gateway,
    "mac": "02:00:00:00:00:88"
}

baseline = {"gateway": gateway}
known_macs = {gateway["mac"]}

scenarios = [
    ("Normal", [gateway], 0),
    ("Unknown device", [gateway, unknown], 1),
    ("Duplicate", [gateway, unknown], 0),
    ("Multiple anomalies", [changed, unknown], 2),
    ("Recovery", [gateway], 0),
    ("Reappearance", [gateway, unknown], 1)
]

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "test.db"

    with patch.object(events, "DB_PATH", db), \
         patch("harness.scan_network") as scan, \
         patch("harness.save_devices"), \
         patch("harness.update_heartbeat"):

        events.init_events()

        previous = 0

        for name, devices, expected in scenarios:
            scan.return_value = devices

            scan_once(baseline, known_macs)

            with sqlite3.connect(db) as conn:
                total = conn.execute(
                    "SELECT COUNT(*) FROM security_events"
                ).fetchone()[0]

            actual = total - previous

            assert actual == expected, (
                f"{name}: expected={expected}, actual={actual}"
            )

            previous = total

            print(f"[PASS] {name}")

        assert previous == 4

print("[TEST] All persistent scan_once scenarios passed")
