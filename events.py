
import sqlite3
import json
from datetime import datetime

DB_PATH = "network.db"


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


if __name__ == "__main__":
    init_events()
    print("[DATABASE] Security events table ready")



def recover_events():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            UPDATE security_events
            SET status = 'pending'
            WHERE status = 'processing'
        """)

        rows = conn.execute("""
            SELECT id, event_data
            FROM security_events
            WHERE status = 'pending'
            ORDER BY id
            LIMIT 20
        """).fetchall()

    return [
        (event_id, json.loads(data))
        for event_id, data in rows
    ]

