
import queue
import threading

from analyst import analyze_event

from events import (
    init_events,
    save_event,
    update_event,
    recover_events
)

event_queue = queue.Queue(maxsize=20)


def ai_worker():
    print("[WORKER] AI worker started")

    while True:
        event_id, event = event_queue.get()

        try:
            update_event(event_id, "processing")

            print(f"[AI] Analyzing event #{event_id}")

            result = analyze_event(event)

            update_event(
                event_id,
                "completed",
                result
            )

            print("[AI RESULT]")
            print(result)

        except Exception as error:
            update_event(
                event_id,
                "failed",
                str(error)
            )

            print("[AI ERROR]", error)

        finally:
            event_queue.task_done()


def start_worker():
    init_events()

    recovered = recover_events()

    for event_id, event in recovered:
        event_queue.put_nowait((event_id, event))

        print(f"[RECOVERY] Event #{event_id} restored")

    print(f"[RECOVERY] {len(recovered)} events recovered")

    thread = threading.Thread(
        target=ai_worker,
        daemon=True
    )

    thread.start()
    return thread


def submit_event(event):
    event_id = save_event(event)

    try:
        event_queue.put_nowait((event_id, event))

        print(f"[QUEUE] Event #{event_id} submitted")

        return True

    except queue.Full:
        print("[WARNING] Queue full")
        print(f"[DATABASE] Event #{event_id} pending")

        return False

