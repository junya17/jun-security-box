
from detector import detect_anomaly
from harness import load_trusted_baseline
from analyst import analyze_event

baseline = load_trusted_baseline()

devices = [
    {
        **baseline["gateway"],
        "mac": "02:00:00:00:00:99"
    }
]

event = detect_anomaly(devices, baseline)

if event:
    event["simulated"] = True

    print("[AI] Analyzing detected event...")
    print(analyze_event(event))

