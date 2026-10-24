from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.database import get_db

from services.remision_service import (
    generar_remision_desde_pedido,
    listar_remisiones
)

router = APIRouter()


class RemisionCreate(BaseModel):
    descuento: float = 0
    # "valor" (pesos) o "porcentaje" (% del subtotal)
    tipo_descuento: str = "valor"
    observaciones: Optional[str] = ""


@router.post("/remision/{pedido_id}")
def crear_remision(
    pedido_id: int,
    datos: RemisionCreate,
    db: Session = Depends(get_db)
):
    return generar_remision_desde_pedido(
        db,
        pedido_id,
        descuento=datos.descuento,
        observaciones=datos.observaciones,
        porcentaje=datos.tipo_descuento == "porcentaje"
    )


@router.get("/remisiones")
def remisiones(db: Session = Depends(get_db)):
    return listar_remisiones(db)
