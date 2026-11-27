
import json
from scanner import scan_network
from database import save_devices


def load_baseline():
    with open("baseline.json", "r") as f:
        return json.load(f)


def detect_anomaly(devices, baseline):
    gateway = baseline["gateway"]

    for device in devices:
        if (
            device["ip"] == gateway["ip"]
            and device["interface"] == gateway["interface"]
        ):
            if device["mac"] != gateway["mac"]:
                print("[ALERT] Gateway MAC changed!")

                return {
                    "type": "gateway_mac_changed",
                    "severity": "high",
                    "ip": gateway["ip"],
                    "expected_mac": gateway["mac"],
                    "observed_mac": device["mac"]
                }

            print("[OK] Gateway MAC matches baseline")
            return None

    print("[WARNING] Gateway not observed")

    return {
        "type": "gateway_not_observed",
        "severity": "warning",
        "ip": gateway["ip"]
    }


if __name__ == "__main__":
    baseline = load_baseline()
    devices = scan_network()

    save_devices(devices)
    event = detect_anomaly(devices, baseline)

    if event:
        print(json.dumps(event, indent=4))

