from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from config import FACTURAS_DIR

from services.factura_service import generar_factura_desde_pedido

router = APIRouter()


@router.get("/factura/{pedido_id}")
def crear_factura(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    return generar_factura_desde_pedido(db, pedido_id)


@router.get("/facturas")
def listar_facturas():

    carpeta = FACTURAS_DIR

    archivos = []

    for archivo in sorted(
        carpeta.glob("*.pdf"),
        reverse=True
    ):

        archivos.append({
            "nombre": archivo.name
        })

    return archivos
