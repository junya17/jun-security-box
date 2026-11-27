
import sqlite3

from pathlib import Path
from datetime import datetime
from contextlib import closing


DB_PATH = Path(__file__).resolve().parent / "network.db"


def update_heartbeat(device_count, gateway_status):

    timestamp = datetime.now().astimezone().isoformat()

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS monitor_status (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                last_heartbeat TEXT NOT NULL,
                device_count INTEGER NOT NULL,
                gateway_status TEXT NOT NULL
            )
        """)

        conn.execute("""
            INSERT INTO monitor_status (
                id,
                last_heartbeat,
                device_count,
                gateway_status
            )
            VALUES (1, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                last_heartbeat = excluded.last_heartbeat,
                device_count = excluded.device_count,
                gateway_status = excluded.gateway_status
        """, (
            timestamp,
            device_count,
            gateway_status
        ))

        conn.commit()


if __name__ == "__main__":

    update_heartbeat(0, "test")

    print("[HEARTBEAT] Test status updated")

