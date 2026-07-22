from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from models.pedido import Pedido
from models.cliente import Cliente
from models.detalle_pedido import DetallePedido
from models.producto import Producto

from services.remision_service import (
    generar_remision_profesional
)

router = APIRouter()


@router.get("/remision/{pedido_id}")
def crear_remision(
    pedido_id: int,
    db: Session = Depends(get_db)
):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {"error": "Pedido no encontrado"}

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == pedido.cliente_id)
        .first()
    )

    detalles = (
        db.query(DetallePedido)
        .filter(
            DetallePedido.pedido_id == pedido.id
        )
        .all()
    )

    productos = []

    for detalle in detalles:

        producto = (
            db.query(Producto)
            .filter(
                Producto.id == detalle.producto_id
            )
            .first()
        )

        productos.append({
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "cantidad": detalle.cantidad,
            "precio": detalle.precio_unitario
        })

    numero = f"REM-{pedido.id:06d}"

    ruta = (
    "/home/usuario/Agente-Comercial/remisiones/"
    f"{numero}.pdf"
    )

    generar_remision_profesional(
        ruta=ruta,
        numero=numero,
        cliente=cliente.nombre,
        direccion=cliente.direccion,
        telefono=cliente.telefono,
        productos=productos,
        total=pedido.total
    )
    return {
        "mensaje": "Remision generada",
        "archivo": ruta
    }