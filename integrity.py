
import hashlib
import hmac
from pathlib import Path

BASELINE = Path("baseline.json")
HASH_FILE = Path("baseline.sha256")


def calculate_hash():
    data = BASELINE.read_bytes()
    return hashlib.sha256(data).hexdigest()


def register_hash():
    digest = calculate_hash()

    # 既存のハッシュの上書きを禁止
    with HASH_FILE.open("x") as f:
        f.write(digest + "\n")

    print("[INTEGRITY] Hash registered")
    print(digest)


def verify_baseline():
    try:
        expected = HASH_FILE.read_text().strip()
        current = calculate_hash()
    except OSError as error:
        print("[SECURITY] Verification failed:", error)
        return False

    if hmac.compare_digest(expected, current):
        print("[INTEGRITY] Baseline verified")
        return True

    print("[SECURITY] Baseline integrity violation!")
    return False


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["register"]:
        register_hash()
    else:
        sys.exit(0 if verify_baseline() else 1)

