
import sqlite3
from config import DB_PATH
from datetime import datetime
from scanner import scan_network


def save_devices(devices):
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT NOT NULL,
            mac TEXT NOT NULL,
            interface TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    timestamp = datetime.now().astimezone().isoformat()

    for device in devices:
        conn.execute("""
            INSERT INTO observations
            (ip, mac, interface, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            device["ip"],
            device["mac"],
            device["interface"],
            timestamp
        ))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    devices = scan_network()
    save_devices(devices)

    print(f"[DATABASE] {len(devices)} observations saved")

