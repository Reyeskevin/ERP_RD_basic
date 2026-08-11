from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from database.database import get_db
from models.chat import Chat
from config import TELEGRAM_CHAT_IDS_PERMITIDOS
from services.agente_service import preguntar_agente
from services.telegram_service import enviar_mensaje, formatear_respuesta

router = APIRouter()


@router.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    db: Session = Depends(get_db)
):

    update = await request.json()

    mensaje = update.get("message")

    if not mensaje:
        return {"ok": True}

    chat_id = mensaje["chat"]["id"]
    texto = mensaje.get("text")

    if not texto:
        return {"ok": True}

    if (
        TELEGRAM_CHAT_IDS_PERMITIDOS
        and str(chat_id) not in TELEGRAM_CHAT_IDS_PERMITIDOS
    ):
        await run_in_threadpool(enviar_mensaje, chat_id, "No autorizado.")
        return {"ok": True}

    respuesta = await run_in_threadpool(preguntar_agente, texto, db)

    nuevo_chat = Chat(
        usuario=f"telegram:{chat_id}",
        pregunta=texto,
        respuesta=str(respuesta)
    )

    db.add(nuevo_chat)
    db.commit()

    await run_in_threadpool(
        enviar_mensaje, chat_id, formatear_respuesta(respuesta)
    )

    return {"ok": True}
