from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models.chat import Chat
from database.database import get_db

from services.agente_service import (
    preguntar_agente
)

router = APIRouter()


@router.get("/agente")
def agente(
    pregunta: str,
    db: Session = Depends(get_db)
):

    respuesta = preguntar_agente(
        pregunta,
        db
    )

    nuevo_chat = Chat(
        usuario="admin",
        pregunta=pregunta,
        respuesta=str(respuesta)
    )

    db.add(nuevo_chat)
    db.commit()

    return {
        "pregunta": pregunta,
        "respuesta": respuesta
    }