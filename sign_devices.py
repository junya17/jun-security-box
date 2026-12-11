
from pathlib import Path
from cryptography.hazmat.primitives import serialization


private_key = serialization.load_pem_private_key(
    Path("private.pem").read_bytes(),
    password=None
)

data = Path("known_devices.json").read_bytes()

signature = private_key.sign(data)

Path("known_devices.sig").write_bytes(signature)

print("[SIGN] Known devices signed")
print(f"[SIGN] Signature size: {len(signature)} bytes")
