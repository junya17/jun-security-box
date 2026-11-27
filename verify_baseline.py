
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature


def verify_baseline():
    try:
        public_key = serialization.load_pem_public_key(
            Path("public.pem").read_bytes()
        )

        data = Path("baseline.json").read_bytes()
        signature = Path("baseline.sig").read_bytes()

        public_key.verify(signature, data)

        print("[SECURITY] Signature verified")
        return True

    except InvalidSignature:
        print("[ALERT] Invalid signature!")
        return False

    except (OSError, ValueError, TypeError) as error:
        print("[ERROR]", error)
        return False


if __name__ == "__main__":
    import sys

    sys.exit(0 if verify_baseline() else 1)

