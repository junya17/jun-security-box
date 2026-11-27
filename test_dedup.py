
from dedup import EventDeduplicator

dedup = EventDeduplicator()

event = {
    "type": "gateway_mac_changed",
    "severity": "high",
    "ip": "192.0.2.1",
    "expected_mac": "02:00:00:00:00:01",
    "observed_mac": "02:00:00:00:00:99",
    "simulated": True
}

for i in range(5):

    print(f"[SCAN {i + 1}]")

    if dedup.is_new(event):
        print("[NEW] Send to AI")
        dedup.mark_seen(event)
    else:
        print("[SKIP] Duplicate event")

print("\n[OK] Network recovered")
dedup.clear()

print("\n[SCAN 6]")

if dedup.is_new(event):
    print("[NEW] Send to AI")
    dedup.mark_seen(event)

