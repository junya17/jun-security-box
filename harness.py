import hashlib
import hmac
import json
import signal
import threading

from verify_devices import load_trusted_devices
from device_detector import detect_unknown_devices
from multi_dedup import MultiEventDeduplicator
from heartbeat import update_heartbeat
from worker import start_worker, stop_worker, submit_event
from pathlib import Path
from datetime import datetime

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)

from scanner import scan_network
from database import save_devices
from detector import detect_anomaly


from config import TRUST_DIR as BASE_DIR

INTERVAL = 5

_shutdown = threading.Event()


def request_shutdown(signum, frame):
    _shutdown.set()


def load_trusted_baseline():
    trusted_key_hash = (
        BASE_DIR / "trusted_key.sha256"
    ).read_text().strip()

    key_data = (BASE_DIR / "public.pem").read_bytes()

    current_hash = hashlib.sha256(
        key_data
    ).hexdigest()

    if not hmac.compare_digest(
        current_hash, trusted_key_hash
    ):
        raise ValueError("Public key integrity violation")

    print("[TRUST] Public key verified")

    public_key = serialization.load_pem_public_key(
        key_data
    )

    if not isinstance(public_key, Ed25519PublicKey):
        raise ValueError("Unexpected key type")

    data = (BASE_DIR / "baseline.json").read_bytes()
    signature = (BASE_DIR / "baseline.sig").read_bytes()

    public_key.verify(signature, data)

    print("[TRUST] Baseline signature verified")

    return json.loads(data)




def scan_once(baseline, known_macs, dedup):

    now = datetime.now().strftime("%H:%M:%S")

    print(f"\n[{now}] Checking network...")

    devices = scan_network()

    save_devices(devices)

    events = []

    # Gateway detection

    gateway_event = detect_anomaly(
        devices, baseline
    )

    if gateway_event is None:

        gateway_status = "normal"

    elif gateway_event["type"] == "gateway_mac_changed":

        gateway_status = "alert"
        events.append(gateway_event)

    else:

        gateway_status = "unknown"
        events.append(gateway_event)

    # Unknown device detection

    unknown_events = detect_unknown_devices(
        devices,
        known_macs
    )

    events.extend(unknown_events)

    print(
        "[DEVICES] Unknown:",
        len(unknown_events)
    )

    # Heartbeat

    update_heartbeat(
        len(devices),
        gateway_status
    )

    # Event deduplication

    previous_active = dedup.active.copy()

    new_events = dedup.process(events)

    try:

        for event in new_events:

            print("[NEW EVENT]", event["type"])

            submit_event(event)

    except Exception:

        dedup.active = previous_active

        raise

    print(
        "[EVENTS] Active:", len(events),
        "| New:", len(new_events)
    )



def main():
    _shutdown.clear()
    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)


    print("[HARNESS] Security checks started")

    try:

        baseline = load_trusted_baseline()

        known_macs = load_trusted_devices()

        print("[TRUST] Known devices verified")

        print("[TRUST] Registered devices:", len(known_macs))

    except Exception as error:

        print("[SECURITY] Verification failed")
        print("[HARNESS] Startup denied")
        print(type(error).__name__, error)

        raise SystemExit(1)

    print("[HARNESS] Startup authorized")

    dedup = MultiEventDeduplicator()

    start_worker()

    print("[MONITOR] Started")
    print(f"[MONITOR] Interval: {INTERVAL}s")

    try:
        while not _shutdown.is_set():
            scan_once(baseline, known_macs, dedup)
            _shutdown.wait(INTERVAL)

    finally:
        print("[HARNESS] Stopping worker...")

        if stop_worker(timeout=130):
            print("[HARNESS] Worker stopped safely")
        else:
            print("[WARNING] Worker shutdown timed out")
            raise SystemExit(1)


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print("\n[HARNESS] Stopped")

