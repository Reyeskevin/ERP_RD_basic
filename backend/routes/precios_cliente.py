from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from models.schemas import PrecioClienteCreate

from services.precio_cliente_service import (
    crear_precio_cliente,
    listar_precios_cliente
)

router = APIRouter()


@router.post("/precios-cliente")
def nuevo_precio(
    precio: PrecioClienteCreate,
    db: Session = Depends(get_db)
):
    return crear_precio_cliente(db, precio)


@router.get("/precios-cliente")
def obtener_precios(
    db: Session = Depends(get_db)
):
    return listar_precios_cliente(db)