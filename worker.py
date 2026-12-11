import threading
import sqlite3

from analyst import analyze_event

from events import (
    init_events,
    save_event,
    update_event,
    claim_next_event,
    reset_interrupted_events
)

POLL_INTERVAL = 1.0

_stop = threading.Event()
_lock = threading.Lock()
_thread = None


def ai_worker():

    print("[WORKER] AI worker started")

    while not _stop.is_set():

        try:

            item = claim_next_event()

            if item is None:
                _stop.wait(POLL_INTERVAL)
                continue

            event_id, event = item

            print(f"[AI] Analyzing event #{event_id}")

            try:

                result = analyze_event(event)

            except Exception as error:

                update_event(
                    event_id,
                    "failed",
                    str(error)
                )

                print("[AI ERROR]", error)

            else:

                update_event(
                    event_id,
                    "completed",
                    result
                )

                print("[AI RESULT]")
                print(result)

        except sqlite3.Error as error:

            print("[DATABASE ERROR]", error)

            _stop.wait(POLL_INTERVAL)

    print("[WORKER] AI worker stopped")


def start_worker():

    global _thread

    with _lock:

        if _thread is not None and _thread.is_alive():
            return _thread

        init_events()

        recovered = reset_interrupted_events()

        print(f"[RECOVERY] {recovered} events recovered")

        _stop.clear()

        _thread = threading.Thread(
            target=ai_worker,
            daemon=True
        )

        _thread.start()

        return _thread


def stop_worker(timeout=130):

    with _lock:

        _stop.set()

        if _thread is not None:

            _thread.join(timeout)

            return not _thread.is_alive()

        return True


def submit_event(event):

    event_id = save_event(event)

    print(f"[DATABASE] Event #{event_id} pending")

    return True


def wait_for_idle(timeout=300):

    import time
    from events import count_unfinished_events

    deadline = time.monotonic() + timeout

    while True:

        if count_unfinished_events() == 0:
            return True

        if time.monotonic() >= deadline:
            return False

        time.sleep(0.1)
