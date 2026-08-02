from datetime import datetime

from models.cotizacion import Cotizacion
from models.cliente import Cliente
from models.producto import Producto

from services.analitica_service import (
    historial_compras_cliente
)

from services.descuento_service import (
    descuento_recomendado
)

from services.precio_service import precio_para_zona


def crear_cotizacion(
    db,
    cliente_id,
    producto_id,
    cantidad
):

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        return {
            "error": "Cliente no encontrado"
        }

    producto = (
        db.query(Producto)
        .filter(Producto.id == producto_id)
        .first()
    )

    if not producto:
        return {
            "error": "Producto no encontrado"
        }

    historial = historial_compras_cliente(
        db,
        cliente.id
    )

    descuento = descuento_recomendado(
        historial,
        cantidad
    )

    precio_unitario = precio_para_zona(producto, cliente.zona)

    subtotal = precio_unitario * cantidad

    total = subtotal * (
        1 - descuento / 100
    )

    cotizacion = Cotizacion(
        cliente_id=cliente.id,
        producto_id=producto.id,
        cantidad=cantidad,
        precio_unitario=precio_unitario,
        descuento=descuento,
        total=total,
        fecha=str(datetime.now()),
        estado="PENDIENTE"
    )

    db.add(cotizacion)
    db.commit()
    db.refresh(cotizacion)

    return {
        "cotizacion": cotizacion.id,
        "cliente": cliente.nombre,
        "producto": producto.nombre,
        "cantidad": cantidad,
        "descuento": descuento,
        "total": total
    }