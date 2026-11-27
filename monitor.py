
import time
from datetime import datetime

from scanner import scan_network
from database import save_devices
from detector import load_baseline, detect_anomaly

INTERVAL = 5


def monitor():
    baseline = load_baseline()

    print("[MONITOR] Started")
    print(f"[MONITOR] Interval: {INTERVAL}s")

    while True:
        now = datetime.now().strftime("%H:%M:%S")

        print(f"\n[{now}] Checking network...")

        devices = scan_network()
        save_devices(devices)
        detect_anomaly(devices, baseline)

        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        monitor()
    except KeyboardInterrupt:
        print("\n[MONITOR] Stopped")

