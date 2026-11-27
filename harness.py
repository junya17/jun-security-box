
import hashlib
import hmac
import json
import time

from heartbeat import update_heartbeat
from worker import start_worker, submit_event
from dedup import EventDeduplicator
from pathlib import Path
from datetime import datetime

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)

from scanner import scan_network
from database import save_devices
from detector import detect_anomaly


TRUSTED_KEY_HASH = Path(__file__).with_name("trusted_key.sha256").read_text().strip()

INTERVAL = 5


def load_trusted_baseline():
    key_data = Path("public.pem").read_bytes()

    current_hash = hashlib.sha256(
        key_data
    ).hexdigest()

    if not hmac.compare_digest(
        current_hash, TRUSTED_KEY_HASH
    ):
        raise ValueError("Public key integrity violation")

    print("[TRUST] Public key verified")

    public_key = serialization.load_pem_public_key(
        key_data
    )

    if not isinstance(public_key, Ed25519PublicKey):
        raise ValueError("Unexpected key type")

    data = Path("baseline.json").read_bytes()
    signature = Path("baseline.sig").read_bytes()

    public_key.verify(signature, data)

    print("[TRUST] Baseline signature verified")

    return json.loads(data)



def main():

    print("[HARNESS] Security checks started")

    try:
        baseline = load_trusted_baseline()

    except Exception as error:
        print("[SECURITY] Verification failed")
        print("[HARNESS] Startup denied")
        print(type(error).__name__, error)
        raise SystemExit(1)

    print("[HARNESS] Startup authorized")

    dedup = EventDeduplicator()

    start_worker()

    print("[MONITOR] Started")
    print(f"[MONITOR] Interval: {INTERVAL}s")

    while True:

        now = datetime.now().strftime("%H:%M:%S")

        print(f"\n[{now}] Checking network...")

        devices = scan_network()

        save_devices(devices)

        event = detect_anomaly(devices, baseline)

        if event is None:
            gateway_status = "normal"

        elif event["type"] == "gateway_mac_changed":
            gateway_status = "alert"

        else:
            gateway_status = "unknown"

        update_heartbeat(
            len(devices),
            gateway_status
        )

        if event is None:

            dedup.clear()

        elif dedup.is_new(event):

            submit_event(event)

            dedup.mark_seen(event)

        else:

            print("[SKIP] Duplicate event")

        time.sleep(INTERVAL)

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\n[HARNESS] Stopped")

