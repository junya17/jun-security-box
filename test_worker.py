
import time

from worker import (
    start_worker,
    submit_event,
    event_queue
)

start_worker()

event = {
    "type": "gateway_mac_changed",
    "severity": "high",
    "expected_mac": "02:00:00:00:00:01",
    "observed_mac": "02:00:00:00:00:99",
    "simulated": True
}

submit_event(event)

for i in range(10):
    print(f"[MAIN] Monitoring cycle {i + 1}")
    time.sleep(2)

event_queue.join()

print("[TEST] Completed")

