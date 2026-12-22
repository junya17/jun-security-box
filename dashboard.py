
import sqlite3

from datetime import datetime
from fastapi.responses import FileResponse
from pathlib import Path
from contextlib import closing
from fastapi import FastAPI
from verify_devices import load_trusted_devices
from fastapi import HTTPException

app = FastAPI(
    title="JUN AI Security Box"
)

from config import DB_PATH


def get_connection():

    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    conn.row_factory = sqlite3.Row

    return conn


@app.get("/")
def home():

    return FileResponse(
        Path(__file__).resolve().parent
        / "static"
        / "index.html"
    )

@app.get("/events")
def get_events():

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT *
            FROM security_events
            ORDER BY id DESC
            LIMIT 50
        """).fetchall()

    return [dict(row) for row in rows]


@app.get("/stats")
def get_stats():

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT status, COUNT(*) AS count
            FROM security_events
            GROUP BY status
        """).fetchall()

    stats = {
        "pending": 0,
        "processing": 0,
        "completed": 0,
        "failed": 0
    }

    for row in rows:

        stats[row["status"]] = row["count"]

    stats["total"] = sum(stats.values())

    return stats


@app.get("/monitor")
def get_monitor():

    with closing(get_connection()) as conn:

        exists = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'monitor_status'
        """).fetchone()

        if exists is None:
            return {"status": "unknown"}

        row = conn.execute("""
            SELECT *
            FROM monitor_status
            WHERE id = 1
        """).fetchone()

    if row is None:
        return {"status": "unknown"}

    last = datetime.fromisoformat(
        row["last_heartbeat"]
    )

    age = (
        datetime.now().astimezone() - last
    ).total_seconds()

    return {
        "status": "online"
        if 0 <= age <= 15
        else "stale",

        "last_heartbeat": row["last_heartbeat"],
        "age_seconds": round(age, 1),
        "device_count": row["device_count"],
        "gateway_status": row["gateway_status"]
    }




@app.get("/devices")
def get_devices():

    try:

        known_macs = load_trusted_devices()

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Device trust verification failed"
        )

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT ip, mac, interface, timestamp
            FROM observations
            WHERE timestamp = (
                SELECT MAX(timestamp)
                FROM observations
            )
            ORDER BY ip
        """).fetchall()

    devices = []

    for row in rows:

        device = dict(row)

        registered = (
            device["mac"].lower() in known_macs
        )

        device["registered"] = registered

        device["device_status"] = (
            "registered" if registered
            else "unknown"
        )

        devices.append(device)

    return devices



@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with closing(get_connection()) as conn:
            for table in (
                "security_events",
                "observations",
                "monitor_status",
            ):
                conn.execute(
                    f"SELECT 1 FROM {table} LIMIT 1"
                ).fetchone()

    except sqlite3.Error:
        raise HTTPException(
            status_code=503,
            detail="Database not ready"
        )

    return {"status": "ready"}
