from models.pedido import Pedido
from models.detalle_pedido import DetallePedido
from models.producto import Producto
from models.movimiento import Movimiento
from models.cliente import Cliente

from datetime import datetime

from services.precio_service import precio_para_zona


def crear_pedido(db, datos):

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == datos.cliente_id)
        .first()
    )

    if not cliente:
        return {"error": "Cliente no encontrado"}

    producto = (
        db.query(Producto)
        .filter(Producto.id == datos.producto_id)
        .first()
    )

    if not producto:
        return {"error": "Producto no encontrado"}

    if producto.stock < datos.cantidad:
        return {"error": "Stock insuficiente"}

    precio_unitario = precio_para_zona(producto, cliente.zona)

    if not precio_unitario:
        return {
        "error": "El producto no tiene precio configurado para esa zona"
    }

    total = precio_unitario * datos.cantidad

    pedido = Pedido(
        cliente_id=datos.cliente_id,
        fecha=str(datetime.now()),
        estado="CREADO",
        total=total
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    detalle = DetallePedido(
        pedido_id=pedido.id,
        producto_id=producto.id,
        cantidad=datos.cantidad,
        precio_unitario=precio_unitario
    )

    db.add(detalle)

    producto.stock -= datos.cantidad

    movimiento = Movimiento(
        producto_id=producto.id,
        tipo="salida",
        cantidad=datos.cantidad,
        fecha=str(datetime.now())
    )

    db.add(movimiento)

    db.commit()

    return {
    "pedido_id": pedido.id,
    "producto": producto.nombre,
    "cantidad": datos.cantidad,
    "precio_unitario": precio_unitario,
    "total": total,
    "stock_restante": producto.stock
}
def crear_pedido_multiple(db, datos):

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == datos.cliente_id)
        .first()
    )

    if not cliente:
        return {"error": "Cliente no encontrado"}

    pedido = Pedido(
        cliente_id=datos.cliente_id,
        fecha=str(datetime.now()),
        estado="CREADO",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    total_pedido = 0

    agregados = []
    omitidos = []

    for item in datos.productos:

        producto = (
            db.query(Producto)
            .filter(Producto.id == item.producto_id)
            .first()
        )

        if not producto:
            omitidos.append({
                "producto_id": item.producto_id,
                "motivo": "Producto no encontrado"
            })
            continue

        if producto.stock < item.cantidad:
            omitidos.append({
                "producto_id": item.producto_id,
                "producto": producto.nombre,
                "motivo": "Stock insuficiente"
            })
            continue

        precio_unitario = precio_para_zona(producto, cliente.zona)

        if not precio_unitario:
            omitidos.append({
                "producto_id": item.producto_id,
                "producto": producto.nombre,
                "motivo": "El producto no tiene precio configurado para esa zona"
            })
            continue

        subtotal = (
            precio_unitario *
            item.cantidad
        )

        detalle = DetallePedido(
            pedido_id=pedido.id,
            producto_id=producto.id,
            cantidad=item.cantidad,
            precio_unitario=precio_unitario
        )

        db.add(detalle)

        producto.stock -= item.cantidad

        movimiento = Movimiento(
            producto_id=producto.id,
            tipo="salida",
            cantidad=item.cantidad,
            fecha=str(datetime.now())
        )

        db.add(movimiento)

        total_pedido += subtotal

        agregados.append({
            "producto_id": item.producto_id,
            "producto": producto.nombre,
            "cantidad": item.cantidad
        })

    pedido.total = total_pedido

    db.commit()

    return {
        "pedido_id": pedido.id,
        "total": total_pedido,
        "productos": len(agregados),
        "agregados": agregados,
        "omitidos": omitidos
    }

def anular_pedido(db, pedido_id):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {"error": "Pedido no encontrado"}

    if pedido.estado == "ANULADO":
        return {"error": "El pedido ya está anulado"}

    detalles = (
        db.query(DetallePedido)
        .filter(DetallePedido.pedido_id == pedido.id)
        .all()
    )

    for detalle in detalles:

        producto = (
            db.query(Producto)
            .filter(Producto.id == detalle.producto_id)
            .first()
        )

        if producto:

            producto.stock += detalle.cantidad

            movimiento = Movimiento(
                producto_id=producto.id,
                tipo="entrada",
                cantidad=detalle.cantidad,
                fecha=str(datetime.now())
            )

            db.add(movimiento)

    pedido.estado = "ANULADO"

    db.commit()

    return {
        "mensaje": "Pedido anulado",
        "pedido_id": pedido.id
    }
