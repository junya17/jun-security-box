
from detector import load_baseline, detect_anomaly

baseline = load_baseline()

gateway = baseline["gateway"]

# TEST 1: 正常な状態
normal_devices = [
    gateway.copy()
]

# TEST 2: MACアドレスの偽装を想定
fake_devices = [
    {
        **gateway,
        "mac": "02:00:00:00:00:99"
    }
]

# TEST 3: ゲートウェイが未観測
missing_devices = []

print("\n[TEST 1] Normal network")
detect_anomaly(normal_devices, baseline)

print("\n[TEST 2] Simulated ARP spoofing")
detect_anomaly(fake_devices, baseline)

print("\n[TEST 3] Gateway not observed")
detect_anomaly(missing_devices, baseline)

