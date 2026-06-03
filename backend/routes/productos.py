from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from models.schemas import ProductoCreate
from services.producto_service import (
    crear_producto,
    listar_productos
)

router = APIRouter()

@router.post("/productos")
def nuevo_producto(
    producto: ProductoCreate,
    db: Session = Depends(get_db)
):
    return crear_producto(db, producto)

@router.get("/productos")
def obtener_productos(
    db: Session = Depends(get_db)
):
    return listar_productos(db)