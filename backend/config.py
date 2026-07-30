import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

OLLAMA_URL = os.environ.get(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)
OLLAMA_MODEL = os.environ.get(
    "OLLAMA_MODEL",
    "qwen3:4b"
)

FACTURAS_DIR = BASE_DIR / "facturas"
REMISIONES_DIR = BASE_DIR / "remisiones"
REPORTES_DIR = BASE_DIR / "reportes"
LOGO_PATH = BASE_DIR / "assets" / "logo_rd_basic.png"

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")

TELEGRAM_CHAT_IDS_PERMITIDOS = [
    chat_id.strip()
    for chat_id in os.environ.get("TELEGRAM_CHAT_IDS_PERMITIDOS", "").split(",")
    if chat_id.strip()
]
