from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.database import get_db

from models.schemas import MovimientoCreate

from services.movimiento_service import (
    registrar_movimiento,
    listar_movimientos
)

router = APIRouter()


@router.post("/movimientos")
def crear_movimiento(
    movimiento: MovimientoCreate,
    db: Session = Depends(get_db)
):
    return registrar_movimiento(db, movimiento)


@router.get("/movimientos")
def obtener_movimientos(
    limite: Optional[int] = Query(None, ge=1),
    db: Session = Depends(get_db)
):
    return listar_movimientos(db, limite)