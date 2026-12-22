"""Create synthetic, signed trust fixtures for the isolated Docker demo.

No private key is written to disk. This is NOT a production trust setup.
"""
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def main():
    dest = Path(__file__).resolve().parent / ".docker-demo" / "trust"
    dest.mkdir(parents=True, exist_ok=True)

    expected = (
        "public.pem",
        "trusted_key.sha256",
        "baseline.json",
        "baseline.sig",
        "known_devices.json",
        "known_devices.sig",
    )
    existing = [str(dest / name) for name in expected if (dest / name).exists()]
    if existing:
        raise SystemExit(
            "Refusing to overwrite existing demo trust files: "
            + ", ".join(existing)
        )

    private_key = Ed25519PrivateKey.generate()
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    def encode(obj):
        return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode("utf-8")

    baseline = encode(
        {
            "gateway": {
                "ip": "192.0.2.1",
                "mac": "02:00:00:00:00:01",
                "interface": "eth0",
            }
        }
    )
    devices = encode({"devices": [{"mac": "02:00:00:00:00:01"}]})

    outputs = {
        "public.pem": public_pem,
        "trusted_key.sha256": (
            hashlib.sha256(public_pem).hexdigest() + "\n"
        ).encode("ascii"),
        "baseline.json": baseline,
        "baseline.sig": private_key.sign(baseline),
        "known_devices.json": devices,
        "known_devices.sig": private_key.sign(devices),
    }

    for name, payload in outputs.items():
        (dest / name).write_bytes(payload)

    print("[DEMO] Created signed synthetic trust fixtures in", dest)
    print("[DEMO] No private key written to disk")
    print("[DEMO] These fixtures are for demo use only")


if __name__ == "__main__":
    main()
