
def detect_unknown_devices(devices, known_macs):

    events = []

    known_macs = {
        mac.lower()
        for mac in known_macs
    }

    for device in devices:

        mac = device["mac"].lower()

        if mac in known_macs:
            continue

        event = {
            "type": "unknown_device",
            "severity": "warning",
            "ip": device["ip"],
            "observed_mac": mac,
            "interface": device["interface"]
        }

        events.append(event)

    return events
