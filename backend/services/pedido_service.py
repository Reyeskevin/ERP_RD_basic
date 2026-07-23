from models.pedido import Pedido
from models.detalle_pedido import DetallePedido
from models.producto import Producto
from models.movimiento import Movimiento

from datetime import datetime

from models.precio_cliente import PrecioCliente

def crear_pedido(db, datos):

    producto = (
        db.query(Producto)
        .filter(Producto.id == datos.producto_id)
        .first()
    )

    if not producto:
        return {"error": "Producto no encontrado"}

    if producto.stock < datos.cantidad:
        return {"error": "Stock insuficiente"}

    precio_cliente = (
    db.query(PrecioCliente)
    .filter(
        PrecioCliente.cliente_id == datos.cliente_id,
        PrecioCliente.producto_id == datos.producto_id
    )
    .first()
)

    if not precio_cliente:
        return {
        "error": "No existe precio configurado para este cliente"
    }

    precio_unitario = precio_cliente.precio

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

    from models.precio_cliente import PrecioCliente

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

        precio_cliente = (
            db.query(PrecioCliente)
            .filter(
                PrecioCliente.cliente_id == datos.cliente_id,
                PrecioCliente.producto_id == producto.id
            )
            .first()
        )

        if not precio_cliente:
            omitidos.append({
                "producto_id": item.producto_id,
                "producto": producto.nombre,
                "motivo": "Sin precio configurado para este cliente"
            })
            continue

        subtotal = (
            precio_cliente.precio *
            item.cantidad
        )

        detalle = DetallePedido(
            pedido_id=pedido.id,
            producto_id=producto.id,
            cantidad=item.cantidad,
            precio_unitario=precio_cliente.precio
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