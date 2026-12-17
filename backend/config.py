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

# Interruptor temporal: con IA_HABILITADA=0 (por defecto) no se consulta a
# Ollama, para no cargar el equipo. Exportar IA_HABILITADA=1 para reactivarla.
IA_HABILITADA = os.environ.get("IA_HABILITADA", "0").strip().lower() in (
    "1", "true", "si", "sí", "on"
)

REMISIONES_DIR = BASE_DIR / "remisiones"

# Primer numero del consecutivo de remisiones.
REMISION_NUMERO_INICIAL = 459

REMISION_DIAS_CREDITO = 30

REPORTES_DIR = BASE_DIR / "reportes"
LOGO_PATH = BASE_DIR / "assets" / "logo_rd_basic.png"

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")

# Token que Telegram envia en la cabecera X-Telegram-Bot-Api-Secret-Token
# (se registra con deploy/registrar_webhook.py).
TELEGRAM_WEBHOOK_SECRET = os.environ.get("TELEGRAM_WEBHOOK_SECRET", "")

TELEGRAM_CHAT_IDS_PERMITIDOS = [
    chat_id.strip()
    for chat_id in os.environ.get("TELEGRAM_CHAT_IDS_PERMITIDOS", "").split(",")
    if chat_id.strip()
]
