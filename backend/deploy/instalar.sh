#!/bin/bash
set -e

cd "$(dirname "$0")/.."

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

mkdir -p ~/.local/bin
if [ ! -f ~/.local/bin/ngrok ]; then
    curl -sSL -o /tmp/ngrok.tgz "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz"
    tar -xzf /tmp/ngrok.tgz -C ~/.local/bin
    rm /tmp/ngrok.tgz
fi

if [ ! -f .env.telegram ]; then
    cp deploy/.env.telegram.example .env.telegram
    echo "Edita backend/.env.telegram con tu TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_IDS_PERMITIDOS antes de continuar."
    exit 1
fi

chmod 600 .env.telegram

mkdir -p ~/.config/systemd/user
cp deploy/erp-backend.service ~/.config/systemd/user/
cp deploy/erp-ngrok.service ~/.config/systemd/user/

echo "Si aun no has guardado tu authtoken de ngrok en esta maquina, ejecuta primero:"
echo "  ~/.local/bin/ngrok config add-authtoken TU_AUTHTOKEN"
echo ""
echo "Luego activa los servicios:"
echo "  systemctl --user daemon-reload"
echo "  systemctl --user enable --now erp-backend erp-ngrok"
echo ""
echo "Y registra el webhook de Telegram con su token secreto:"
echo "  venv/bin/python deploy/registrar_webhook.py https://TU-DOMINIO.ngrok-free.dev"
