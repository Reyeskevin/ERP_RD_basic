from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from services.remision_service import generar_remision_desde_pedido

router = APIRouter()


@router.get("/remision/{pedido_id}")
def crear_remision(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    return generar_remision_desde_pedido(db, pedido_id)
