from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from database.database import get_db

from services.cotizacion_service import (
    crear_cotizacion
)

router = APIRouter()


@router.post(
    "/cotizacion/{cliente_id}/{producto_id}/{cantidad}"
)
def cotizar(
    cliente_id: int,
    producto_id: int,
    cantidad: int,
    db: Session = Depends(get_db)
):

    return crear_cotizacion(
        db,
        cliente_id,
        producto_id,
        cantidad
    )
