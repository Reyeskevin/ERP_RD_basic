from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from models.schemas import (
    PedidoCreate,
    PedidoMultiCreate
)

from services.pedido_service import (
    crear_pedido,
    crear_pedido_multiple,
    anular_pedido,
    listar_pedidos_pendientes,
    obtener_pedido,
    modificar_pedido,
    eliminar_pedido
)

router = APIRouter()


@router.post("/pedidos")
def nuevo_pedido(
    pedido: PedidoCreate,
    db: Session = Depends(get_db)
):
    return crear_pedido(db, pedido)

@router.get("/pedidos/pendientes")
def pedidos_pendientes(db: Session = Depends(get_db)):
    return listar_pedidos_pendientes(db)

@router.get("/pedidos/{pedido_id}")
def ver_pedido(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    return obtener_pedido(db, pedido_id)

@router.put("/pedidos/{pedido_id}")
def editar_pedido(
    pedido_id: int,
    pedido: PedidoMultiCreate,
    db: Session = Depends(get_db)
):
    return modificar_pedido(db, pedido_id, pedido)

@router.delete("/pedidos/{pedido_id}")
def borrar_pedido(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    return eliminar_pedido(db, pedido_id)

@router.post("/pedidos-multiples")
def nuevo_pedido_multiple(
    pedido: PedidoMultiCreate,
    db: Session = Depends(get_db)
):
    return crear_pedido_multiple(db, pedido)

from models.pedido import Pedido


@router.put("/pedidos/{pedido_id}/facturar")
def facturar_pedido(
    pedido_id: int,
    db: Session = Depends(get_db)
):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {
            "error": "Pedido no encontrado"
        }

    pedido.estado = "FACTURADO"

    db.commit()

    return {
        "mensaje": "Pedido facturado",
        "pedido_id": pedido.id
    }
@router.put("/pedidos/{pedido_id}/entregar")
def entregar_pedido(
    pedido_id: int,
    db: Session = Depends(get_db)
):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {
            "error": "Pedido no encontrado"
        }

    pedido.estado = "ENTREGADO"

    db.commit()

    return {
        "mensaje": "Pedido entregado",
        "pedido_id": pedido.id
    }

@router.put("/pedidos/{pedido_id}/pagar")
def pagar_pedido(
    pedido_id: int,
    db: Session = Depends(get_db)
):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {
            "error": "Pedido no encontrado"
        }

    pedido.estado = "PAGADO"

    db.commit()

    return {
        "mensaje": "Pedido pagado",
        "pedido_id": pedido.id
    }

@router.put("/pedidos/{pedido_id}/anular")
def anular_pedido_endpoint(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    return anular_pedido(db, pedido_id)
