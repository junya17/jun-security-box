from unittest.mock import patch
from harness import scan_once
from multi_dedup import MultiEventDeduplicator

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
dedup = MultiEventDeduplicator()

scenarios = [
    ("Normal", [gateway], 0),
    ("Unknown device", [gateway, unknown], 1),
    ("Duplicate", [gateway, unknown], 0),
    ("Multiple anomalies", [changed, unknown], 2),
    ("Recovery", [gateway], 0),
    ("Reappearance", [gateway, unknown], 1)
]

with patch("harness.scan_network") as scan, \
     patch("harness.save_devices"), \
     patch("harness.update_heartbeat"), \
     patch("harness.submit_event", return_value=True) as submit:

    for name, devices, expected in scenarios:
        scan.return_value = devices
        submit.reset_mock()

        scan_once(baseline, known_macs, dedup)

        actual = submit.call_count
        assert actual == expected, (
            f"{name}: expected={expected}, actual={actual}"
        )

        print(f"[PASS] {name}")

print("[TEST] All scan_once scenarios passed")
