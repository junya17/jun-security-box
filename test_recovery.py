
from worker import start_worker, event_queue

print("[SYSTEM] Restarting...")

start_worker()

event_queue.join()

print("[TEST] Recovery completed")

