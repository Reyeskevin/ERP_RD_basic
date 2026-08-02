from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from models.schemas import ProductoCreate, ProductoUpdate
from services.producto_service import (
    crear_producto,
    listar_productos,
    actualizar_producto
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

@router.put("/productos/{producto_id}")
def editar_producto(
    producto_id: int,
    producto: ProductoUpdate,
    db: Session = Depends(get_db)
):
    return actualizar_producto(db, producto_id, producto)