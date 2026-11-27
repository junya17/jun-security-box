
import os
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)
from cryptography.hazmat.primitives import serialization

private_path = Path("private.pem")
public_path = Path("public.pem")

if private_path.exists() or public_path.exists():
    raise SystemExit("[ERROR] Keys already exist")

private_key = Ed25519PrivateKey.generate()
public_key = private_key.public_key()

private_data = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

public_data = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

fd = os.open(
    private_path,
    os.O_WRONLY | os.O_CREAT | os.O_EXCL,
    0o600
)

with os.fdopen(fd, "wb") as f:
    f.write(private_data)

with public_path.open("xb") as f:
    f.write(public_data)

print("[KEY] Private key generated")
print("[KEY] Public key generated")

