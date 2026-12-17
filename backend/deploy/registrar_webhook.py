"""Registra el webhook de Telegram con su token secreto.

Uso (desde backend/):
    venv/bin/python deploy/registrar_webhook.py https://TU-DOMINIO.ngrok-free.dev

Lee TELEGRAM_BOT_TOKEN y TELEGRAM_WEBHOOK_SECRET de .env.telegram. Si no
existe TELEGRAM_WEBHOOK_SECRET, lo genera y lo agrega al archivo.
"""

import os
import secrets
import sys
from pathlib import Path

import requests

ENV = Path(__file__).resolve().parent.parent / ".env.telegram"


def leer_env():
    valores = {}
    for linea in ENV.read_text().splitlines():
        if "=" in linea and not linea.lstrip().startswith("#"):
            k, v = linea.split("=", 1)
            valores[k.strip()] = v.strip()
    return valores


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)

    base = sys.argv[1].rstrip("/")
    valores = leer_env()

    secreto = valores.get("TELEGRAM_WEBHOOK_SECRET")
    if not secreto:
        secreto = secrets.token_urlsafe(48)
        with ENV.open("a") as f:
            f.write(f"\nTELEGRAM_WEBHOOK_SECRET={secreto}\n")
        print("Secreto nuevo guardado en .env.telegram")

    os.chmod(ENV, 0o600)

    respuesta = requests.post(
        f"https://api.telegram.org/bot{valores['TELEGRAM_BOT_TOKEN']}/setWebhook",
        json={
            "url": f"{base}/telegram/webhook",
            "secret_token": secreto,
            "allowed_updates": ["message"],
        },
        timeout=15,
    )
    print(respuesta.json().get("description", respuesta.text))


if __name__ == "__main__":
    main()
