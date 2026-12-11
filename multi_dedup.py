
import hashlib
import json


def fingerprint(event):

    identity = {
        "type": event["type"],
        "ip": event.get("ip"),
        "interface": event.get("interface"),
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


class MultiEventDeduplicator:

    def __init__(self):

        self.active = set()

    def process(self, events):

        current = set()

        new_events = []

        for event in events:

            event_id = fingerprint(event)

            if (
                event_id not in self.active
                and event_id not in current
            ):

                new_events.append(event)

            current.add(event_id)

        self.active = current

        return new_events
