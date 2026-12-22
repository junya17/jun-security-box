FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    JUN_DATA_DIR=/data \
    JUN_TRUST_DIR=/trust

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends iproute2 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 --gid appuser appuser \
    && mkdir -p /data /trust \
    && chown appuser:appuser /data

COPY config.py scanner.py database.py \
     detector.py device_detector.py \
     dedup.py multi_dedup.py \
     events.py heartbeat.py integrity.py \
     analyst.py worker.py harness.py \
     verify_devices.py verify_baseline.py \
     dashboard.py test_scanner.py demo_monitor.py ./

COPY static/ ./static/

USER appuser

CMD ["python", "scanner.py"]
