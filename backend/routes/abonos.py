from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from services.abono_service import (
    registrar_abono,
    obtener_abonos_cliente,
    estado_cuenta_cliente
)

router = APIRouter()


@router.post("/abonos/{pedido_id}/{valor}")
def crear_abono(
    pedido_id: int,
    valor: float,
    db: Session = Depends(get_db)
):
    return registrar_abono(
        db,
        pedido_id,
        valor
    )


@router.get("/abonos/cliente/{cliente_id}")
def historial_abonos(
    cliente_id: int,
    db: Session = Depends(get_db)
):
    return obtener_abonos_cliente(
        db,
        cliente_id
    )


@router.get("/abonos/estado-cuenta/{cliente_id}")
def estado_cuenta(
    cliente_id: int,
    db: Session = Depends(get_db)
):
    return estado_cuenta_cliente(
        db,
        cliente_id
    )