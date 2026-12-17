import hmac

from fastapi import APIRouter, Request, BackgroundTasks, HTTPException

from database.database import SessionLocal
from models.chat import Chat
from config import TELEGRAM_CHAT_IDS_PERMITIDOS, TELEGRAM_WEBHOOK_SECRET
from services.agente_service import preguntar_agente
from services.telegram_service import enviar_mensaje, formatear_respuesta

router = APIRouter()

# updates ya procesados, para no repetir trabajo si Telegram reenvia
# el mismo update_id (ej. porque la respuesta anterior tardo demasiado)
_updates_procesados = set()


def _procesar_mensaje(chat_id, texto):

    # Sin lista configurada no se atiende a nadie.
    if str(chat_id) not in TELEGRAM_CHAT_IDS_PERMITIDOS:
        enviar_mensaje(chat_id, "No autorizado.")
        return

    db = SessionLocal()

    try:
        respuesta = preguntar_agente(texto, db)

        nuevo_chat = Chat(
            usuario=f"telegram:{chat_id}",
            pregunta=texto,
            respuesta=str(respuesta)
        )

        db.add(nuevo_chat)
        db.commit()

        enviar_mensaje(chat_id, formatear_respuesta(respuesta))

    finally:
        db.close()


@router.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):

    # Sin secreto configurado el webhook queda cerrado.
    secreto = request.headers.get("x-telegram-bot-api-secret-token", "")
    if not TELEGRAM_WEBHOOK_SECRET or not hmac.compare_digest(
        secreto, TELEGRAM_WEBHOOK_SECRET
    ):
        raise HTTPException(status_code=403, detail="No autorizado")

    update = await request.json()

    update_id = update.get("update_id")

    mensaje = update.get("message")

    if not mensaje:
        return {"ok": True}

    chat_id = mensaje["chat"]["id"]
    texto = mensaje.get("text")

    if not texto:
        return {"ok": True}

    if update_id in _updates_procesados:
        return {"ok": True}

    _updates_procesados.add(update_id)

    # Se responde a Telegram de inmediato; el procesamiento (que puede
    # tardar por la IA local) sigue en segundo plano para que Telegram
    # no reintente el mismo mensaje por demora en la respuesta.
    background_tasks.add_task(_procesar_mensaje, chat_id, texto)

    return {"ok": True}
