
from device_detector import detect_unknown_devices


known_macs = {
    "02:00:00:00:00:01"
}

devices = [
    {
        "ip": "192.0.2.1",
        "mac": "02:00:00:00:00:01",
        "interface": "en0"
    },
    {
        "ip": "192.0.2.99",
        "mac": "02:00:00:00:00:99",
        "interface": "en0"
    }
]

events = detect_unknown_devices(
    devices,
    known_macs
)

assert len(events) == 1

assert events[0]["observed_mac"] == \
    "02:00:00:00:00:99"

assert detect_unknown_devices(
    devices[:1], known_macs
) == []

assert detect_unknown_devices(
    [], known_macs
) == []

for event in events:
    print("[DETECTED]", event)

print("[PASS] All tests passed")
