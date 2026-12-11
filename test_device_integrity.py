import json
import hashlib
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)
from cryptography.exceptions import InvalidSignature

import verify_devices


class TestDeviceIntegrity(unittest.TestCase):

    def setUp(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.base = Path(tmp.name)

        patcher = patch.object(
            verify_devices,
            "BASE_DIR",
            self.base
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        private_key = Ed25519PrivateKey.generate()

        public_key = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        data = json.dumps({
            "devices": [
                {
                    "name": "Test router",
                    "mac": "02:00:00:00:00:01"
                }
            ]
        }).encode()

        signature = private_key.sign(data)

        (self.base / "public.pem").write_bytes(public_key)

        (self.base / "trusted_key.sha256").write_text(
            hashlib.sha256(public_key).hexdigest()
        )

        (self.base / "known_devices.json").write_bytes(data)

        (self.base / "known_devices.sig").write_bytes(
            signature
        )

    def test_valid_signature(self):

        result = verify_devices.load_trusted_devices()

        self.assertEqual(
            result,
            {"02:00:00:00:00:01"}
        )

    def test_tampered_data(self):

        path = self.base / "known_devices.json"

        data = json.loads(path.read_bytes())

        data["devices"].append({
            "name": "Unauthorized device",
            "mac": "02:00:00:00:00:99"
        })

        path.write_text(json.dumps(data))

        with self.assertRaises(InvalidSignature):
            verify_devices.load_trusted_devices()

    def test_tampered_signature(self):

        path = self.base / "known_devices.sig"

        signature = bytearray(path.read_bytes())

        signature[0] ^= 1

        path.write_bytes(signature)

        with self.assertRaises(InvalidSignature):
            verify_devices.load_trusted_devices()

    def test_replaced_public_key(self):

        replacement = (
            Ed25519PrivateKey.generate()
            .public_key()
            .public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

        (self.base / "public.pem").write_bytes(replacement)

        with self.assertRaisesRegex(
            ValueError,
            "Public key integrity violation"
        ):
            verify_devices.load_trusted_devices()

    def test_missing_signature(self):

        (self.base / "known_devices.sig").unlink()

        with self.assertRaises(FileNotFoundError):
            verify_devices.load_trusted_devices()


if __name__ == "__main__":
    unittest.main(verbosity=2)
