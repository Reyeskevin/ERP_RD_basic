from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from models.pedido import Pedido
from models.cliente import Cliente
from models.detalle_pedido import DetallePedido
from models.producto import Producto

from services.factura_service import (
    generar_factura_profesional
)

router = APIRouter()


@router.get("/factura/{pedido_id}")
def crear_factura(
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

    ruta = (
        f"/home/usuario/Agente-Comercial/facturas/"
        f"FAC-{pedido.id:06d}.pdf"
    )

    subtotal = pedido.total
    iva = subtotal * 0.19
    total = subtotal + iva

    generar_factura_profesional(
        ruta=ruta,
        numero=f"FAC-{pedido.id:06d}",
        cliente=cliente.nombre,
        direccion=cliente.direccion,
        telefono=cliente.telefono,
        productos=productos,
        subtotal=subtotal,
        iva=iva,
        total=total
    )

    return {
        "mensaje": "Factura generada",
        "archivo": ruta
    }

from pathlib import Path


@router.get("/facturas")
def listar_facturas():

    carpeta = Path(
        "/home/usuario/Agente-Comercial/facturas"
    )

    archivos = []

    for archivo in sorted(
        carpeta.glob("*.pdf"),
        reverse=True
    ):

        archivos.append({
            "nombre": archivo.name
        })

    return archivos
