
import hashlib
import json


def fingerprint(event):

    identity = {
        "type": event["type"],
        "ip": event.get("ip"),
        "expected_mac": event.get("expected_mac"),
        "observed_mac": event.get("observed_mac"),
        "simulated": event.get("simulated", False)
    }

    data = json.dumps(
        identity,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        data.encode("utf-8")
    ).hexdigest()


class EventDeduplicator:

    def __init__(self):
        self.active = set()

    def is_new(self, event):
        return fingerprint(event) not in self.active

    def mark_seen(self, event):
        self.active.add(fingerprint(event))

    def clear(self):
        self.active.clear()

