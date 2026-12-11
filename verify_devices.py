
import hashlib
import hmac
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)

BASE_DIR = Path(__file__).resolve().parent


def load_trusted_devices():

    key_data = (BASE_DIR / "public.pem").read_bytes()

    trusted_hash = (
        BASE_DIR / "trusted_key.sha256"
    ).read_text().strip()

    current_hash = hashlib.sha256(
        key_data
    ).hexdigest()

    if not hmac.compare_digest(
        current_hash, trusted_hash
    ):
        raise ValueError("Public key integrity violation")

    public_key = serialization.load_pem_public_key(
        key_data
    )

    if not isinstance(public_key, Ed25519PublicKey):
        raise ValueError("Unexpected key type")

    data = (
        BASE_DIR / "known_devices.json"
    ).read_bytes()

    signature = (
        BASE_DIR / "known_devices.sig"
    ).read_bytes()

    public_key.verify(signature, data)

    devices = json.loads(data)

    return {
        device["mac"].lower()
        for device in devices["devices"]
    }


if __name__ == "__main__":

    try:

        known_macs = load_trusted_devices()

        print("[TRUST] Public key verified")
        print("[TRUST] Known devices signature verified")
        print("[OK] Registered devices:", len(known_macs))

    except Exception as error:

        print("[SECURITY] Verification failed")
        print(type(error).__name__, error)

        raise SystemExit(1)
