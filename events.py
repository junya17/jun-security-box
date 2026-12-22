
import sqlite3
import json
from datetime import datetime

from config import DB_PATH


def now():
    return datetime.now().astimezone().isoformat()


def init_events():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS security_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                event_data TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                analysis TEXT
            )
        """)


def save_event(event):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            INSERT INTO security_events (
                timestamp,
                event_type,
                severity,
                event_data
            )
            VALUES (?, ?, ?, ?)
        """, (
            now(),
            event["type"],
            event["severity"],
            json.dumps(event)
        ))

        return cursor.lastrowid


def update_event(event_id, status, analysis=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            UPDATE security_events
            SET status = ?, analysis = ?
            WHERE id = ?
        """, (
            status,
            analysis,
            event_id
        ))






def claim_next_event():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute("""
            SELECT id, event_data
            FROM security_events
            WHERE status = 'pending'
            ORDER BY id
            LIMIT 1
        """).fetchone()

        if row is None:
            return None

        event_id, data = row

        event = json.loads(data)

        conn.execute("""
            UPDATE security_events
            SET status = 'processing'
            WHERE id = ?
        """, (event_id,))

        return event_id, event


def reset_interrupted_events():

    with sqlite3.connect(DB_PATH) as conn:

        cursor = conn.execute("""
            UPDATE security_events
            SET status = 'pending',
                analysis = NULL
            WHERE status = 'processing'
        """)

        return cursor.rowcount


def count_unfinished_events():

    with sqlite3.connect(DB_PATH) as conn:

        row = conn.execute("""
            SELECT COUNT(*)
            FROM security_events
            WHERE status IN ('pending', 'processing')
        """).fetchone()

        return row[0]


if __name__ == "__main__":
    init_events()
    print("[DATABASE] Security events table ready")


def sync_active_events(events):
    """Persist active incidents and enqueue new events atomically."""
    from contextlib import closing
    from multi_dedup import fingerprint

    current = {
        fingerprint(event): event
        for event in events
    }

    new_ids = []

    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS active_events (
                    fingerprint TEXT PRIMARY KEY,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL
                )
            """)

            previous = {
                row[0]
                for row in conn.execute(
                    "SELECT fingerprint FROM active_events"
                )
            }

            timestamp = now()

            for key, event in current.items():
                if key not in previous:
                    cursor = conn.execute("""
                        INSERT INTO security_events (
                            timestamp,
                            event_type,
                            severity,
                            event_data
                        )
                        VALUES (?, ?, ?, ?)
                    """, (
                        timestamp,
                        event["type"],
                        event["severity"],
                        json.dumps(event)
                    ))

                    new_ids.append(cursor.lastrowid)

                conn.execute("""
                    INSERT INTO active_events (
                        fingerprint,
                        first_seen,
                        last_seen
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(fingerprint)
                    DO UPDATE SET
                        last_seen = excluded.last_seen
                """, (key, timestamp, timestamp))

            conn.executemany(
                "DELETE FROM active_events WHERE fingerprint = ?",
                [(key,) for key in previous - set(current)]
            )

    return new_ids
