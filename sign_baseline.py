
from pathlib import Path
from cryptography.hazmat.primitives import serialization

private_key = serialization.load_pem_private_key(
    Path("private.pem").read_bytes(),
    password=None
)

data = Path("baseline.json").read_bytes()

signature = private_key.sign(data)

Path("baseline.sig").write_bytes(signature)

print("[SIGN] Baseline signed successfully")
print(f"[SIGN] Signature size: {len(signature)} bytes")

