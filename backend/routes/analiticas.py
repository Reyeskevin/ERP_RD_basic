from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from services.analitica_service import (
    resumen_negocio,
    producto_mas_vendido, 
    dashboard_completo,
    ultimos_pedidos,
    mejor_cliente,
    inventario_critico,
    cartera_pendiente
)

from services.analitica_service import (
    ventas_mes,
    top_productos,
    top_clientes,
    actividad_reciente, 
    top_deudores,
    alertas_negocio,
    inteligencia_comercial
)

router = APIRouter()


@router.get("/analiticas/resumen")
def obtener_resumen(
    db: Session = Depends(get_db)
):
    return resumen_negocio(db)

@router.get("/analiticas/producto-top")
def top_producto(
    db: Session = Depends(get_db)
):
    return producto_mas_vendido(db)

@router.get("/analiticas/mejor-cliente")
def obtener_mejor_cliente(
    db: Session = Depends(get_db)
):
    return mejor_cliente(db)

@router.get("/analiticas/inventario-critico")
def obtener_alertas(
    db: Session = Depends(get_db)
):
    return inventario_critico(db)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from services.analitica_service import (
    ventas_mes,
    top_productos,
    top_clientes,
    inventario_critico,
    resumen_inventario, 
    prediccion_inventario
)

from database.database import get_db

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/ventas-mes")
def ventas(db: Session = Depends(get_db)):
    return ventas_mes(db)


@router.get("/top-productos")
def productos(db: Session = Depends(get_db)):
    return top_productos(db)


@router.get("/top-clientes")
def clientes(db: Session = Depends(get_db)):
    return top_clientes(db)


@router.get("/inventario-critico")
def inventario(db: Session = Depends(get_db)):
    return inventario_critico(db)

@router.get("/dashboard")
def dashboard(db=Depends(get_db)):
    return dashboard_completo(db)

@router.get("/ultimos-pedidos")
def pedidos(
    db: Session = Depends(get_db)
):
    return ultimos_pedidos(db)

@router.get("/resumen-inventario")
def obtener_resumen_inventario(
    db: Session = Depends(get_db)
):
    return resumen_inventario(db)

@router.get("/cartera")
def cartera(
    db: Session = Depends(get_db)
):
    return cartera_pendiente(db)

@router.get("/timeline")
def timeline(
    db: Session = Depends(get_db)
):
    return actividad_reciente(db)

@router.get("/top-deudores")
def deudores(
    db: Session = Depends(get_db)
):
    return top_deudores(db)
@router.get("/alertas-negocio")
def alertas(
    db: Session = Depends(get_db)
):
    return alertas_negocio(db)

@router.get("/prediccion-inventario")
def prediccion(
    db: Session = Depends(get_db)
):
    return prediccion_inventario(db)

@router.get("/inteligencia")
def inteligencia(
    db: Session = Depends(get_db)
):
    return inteligencia_comercial(db)

