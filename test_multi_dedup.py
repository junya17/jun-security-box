
from multi_dedup import MultiEventDeduplicator


dedup = MultiEventDeduplicator()


def make_event(mac, ip):

    return {
        "type": "unknown_device",
        "severity": "warning",
        "ip": ip,
        "observed_mac": mac,
        "interface": "en0",
        "simulated": True
    }


a = make_event(
    "02:00:00:00:00:01",
    "192.0.2.10"
)

b = make_event(
    "02:00:00:00:00:02",
    "192.0.2.20"
)


scenarios = [
    ([a], [a]),
    ([a], []),
    ([a, b], [b]),
    ([b], []),
    ([a, b], [a]),
    ([], []),
    ([a, a], [a])
]


for i, (events, expected) in enumerate(
    scenarios, start=1
):

    result = dedup.process(events)

    assert result == expected

    print(
        f"[TEST {i}] "
        f"Observed: {len(events)} | "
        f"New: {len(result)} | PASS"
    )


print("[PASS] All tests passed")
