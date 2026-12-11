
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

from verify_devices import load_trusted_devices


load_trusted_devices()

print("[TEST 1] Original data verified")

public_key = serialization.load_pem_public_key(
    Path("public.pem").read_bytes()
)

signature = Path("known_devices.sig").read_bytes()

data = json.loads(
    Path("known_devices.json").read_bytes()
)

data["devices"].append({
    "name": "Unauthorized device",
    "mac": "02:00:00:00:00:99"
})

tampered_data = json.dumps(data).encode()

try:

    public_key.verify(signature, tampered_data)

except InvalidSignature:

    print("[TEST 2] Tampering detected")
    print("[PASS] All tests passed")

else:

    raise AssertionError("Tampering was not detected")
