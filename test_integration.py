
import time

from harness import load_trusted_baseline
from detector import detect_anomaly
from dedup import EventDeduplicator
from worker import (
    start_worker,
    submit_event,
    event_queue
)


baseline = load_trusted_baseline()

dedup = EventDeduplicator()

start_worker()

normal_device = baseline["gateway"].copy()

abnormal_device = normal_device.copy()

abnormal_device["mac"] = "02:00:00:00:00:99"


scenarios = [
    normal_device,
    abnormal_device,
    abnormal_device,
    abnormal_device,
    normal_device,
    abnormal_device
]


for i, device in enumerate(scenarios):

    print(f"\n[SCAN {i + 1}]")

    event = detect_anomaly(
        [device],
        baseline
    )

    if event is None:

        dedup.clear()

    else:

        event["simulated"] = True

        if dedup.is_new(event):

            submit_event(event)

            dedup.mark_seen(event)

        else:

            print("[SKIP] Duplicate event")

    time.sleep(2)


print("\n[TEST] Waiting for AI worker...")

event_queue.join()

print("[TEST] Integration completed")

