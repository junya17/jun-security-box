import hashlib
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)

import harness


class TestBaselineIntegrity(unittest.TestCase):

    def setUp(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.base = Path(tmp.name)

        patcher = patch.object(
            harness, "BASE_DIR", self.base
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        key = Ed25519PrivateKey.generate()

        public = key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        self.baseline = {
            "gateway": {
                "ip": "192.168.1.1",
                "mac": "02:00:00:00:00:01",
                "interface": "en0"
            }
        }

        data = json.dumps(self.baseline).encode()

        (self.base / "public.pem").write_bytes(public)

        (self.base / "trusted_key.sha256").write_text(
            hashlib.sha256(public).hexdigest()
        )

        (self.base / "baseline.json").write_bytes(data)

        (self.base / "baseline.sig").write_bytes(
            key.sign(data)
        )

    def test_valid_baseline(self):

        self.assertEqual(
            harness.load_trusted_baseline(),
            self.baseline
        )

    def test_tampered_baseline(self):

        self.baseline["gateway"]["mac"] = (
            "02:00:00:00:00:99"
        )

        (self.base / "baseline.json").write_text(
            json.dumps(self.baseline)
        )

        with self.assertRaises(InvalidSignature):
            harness.load_trusted_baseline()

    def test_tampered_signature(self):

        path = self.base / "baseline.sig"

        signature = bytearray(path.read_bytes())
        signature[0] ^= 1

        path.write_bytes(signature)

        with self.assertRaises(InvalidSignature):
            harness.load_trusted_baseline()

    def test_invalid_key_hash(self):

        (self.base / "trusted_key.sha256").write_text(
            "0" * 64
        )

        with self.assertRaisesRegex(
            ValueError,
            "Public key integrity violation"
        ):
            harness.load_trusted_baseline()

    def test_missing_baseline(self):

        (self.base / "baseline.json").unlink()

        with self.assertRaises(FileNotFoundError):
            harness.load_trusted_baseline()


if __name__ == "__main__":
    unittest.main(verbosity=2)
