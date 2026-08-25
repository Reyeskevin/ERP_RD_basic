from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from config import REPORTES_DIR

from services.reporte_service import (
    ventas_totales,
    ventas_por_cliente,
    stock_bajo
)

from models.producto import Producto
from services.excel_service import (
    generar_reporte_excel
)


router = APIRouter()


@router.get("/reportes/ventas")
def reporte_ventas(
    db: Session = Depends(get_db)
):
    return ventas_totales(db)


@router.get("/reportes/clientes")
def reporte_clientes(
    db: Session = Depends(get_db)
):
    return ventas_por_cliente(db)


@router.get("/reportes/stock-bajo")
def reporte_stock(
    db: Session = Depends(get_db)
):
    return stock_bajo(db)



@router.get("/reportes/excel")
def reporte_excel(
    db: Session = Depends(get_db)
):

    ruta = str(REPORTES_DIR / "reporte_comercial.xlsx")

    generar_reporte_excel(ruta, db)

    return {
        "archivo": ruta,
        "mensaje": "Excel generado"
    }

