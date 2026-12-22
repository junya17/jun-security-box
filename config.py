import os
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent

DATA_DIR = Path(
    os.environ.get(
        "JUN_DATA_DIR",
        str(APP_DIR)
    )
).expanduser().resolve()

TRUST_DIR = Path(
    os.environ.get(
        "JUN_TRUST_DIR",
        str(APP_DIR)
    )
).expanduser().resolve()

DB_PATH = DATA_DIR / "network.db"

OLLAMA_URL = os.environ.get(
    "JUN_OLLAMA_URL",
    "http://127.0.0.1:11434/api/chat"
)

OLLAMA_MODEL = os.environ.get(
    "JUN_OLLAMA_MODEL",
    "qwen2.5:3b"
)
