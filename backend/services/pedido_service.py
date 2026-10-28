from models.pedido import Pedido
from models.detalle_pedido import DetallePedido
from models.producto import Producto
from models.movimiento import Movimiento
from models.cliente import Cliente
from models.abono import Abono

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


def _detalles_con_producto(db, pedido_id):

    detalles = (
        db.query(DetallePedido)
        .filter(DetallePedido.pedido_id == pedido_id)
        .all()
    )

    productos_por_id = {
        p.id: p
        for p in db.query(Producto).filter(
            Producto.id.in_([d.producto_id for d in detalles])
        )
    }

    return [(d, productos_por_id.get(d.producto_id)) for d in detalles]


def _devolver_stock(db, pedido_id):
    """Repone el stock de todas las lineas del pedido y las borra."""

    for detalle, producto in _detalles_con_producto(db, pedido_id):

        if producto:

            producto.stock += detalle.cantidad

            db.add(Movimiento(
                producto_id=producto.id,
                tipo="entrada",
                cantidad=detalle.cantidad,
                fecha=str(datetime.now())
            ))

        db.delete(detalle)


def listar_pedidos_pendientes(db):
    """Pedidos que aun no tienen remision (y no estan anulados)."""

    filas = (
        db.query(Pedido, Cliente)
        .outerjoin(Cliente, Cliente.id == Pedido.cliente_id)
        .filter(
            Pedido.numero_remision.is_(None),
            Pedido.estado != "ANULADO"
        )
        .order_by(Pedido.id.desc())
        .all()
    )

    return [
        {
            "pedido": pedido.id,
            "cliente_id": pedido.cliente_id,
            "cliente": cliente.nombre if cliente else "Sin cliente",
            "fecha": (pedido.fecha or "")[:10],
            "total": pedido.total,
            "estado": pedido.estado,
            "descuento": pedido.descuento or 0,
            "observaciones": pedido.observaciones or "",
        }
        for pedido, cliente in filas
    ]


def obtener_pedido(db, pedido_id):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {"error": "Pedido no encontrado"}

    return {
        "pedido": pedido.id,
        "cliente_id": pedido.cliente_id,
        "estado": pedido.estado,
        "numero_remision": pedido.numero_remision,
        "total": pedido.total,
        "productos": [
            {
                "producto_id": detalle.producto_id,
                "codigo": producto.codigo if producto else "",
                "nombre": producto.nombre if producto else "Producto eliminado",
                "cantidad": detalle.cantidad,
                "precio_unitario": detalle.precio_unitario,
            }
            for detalle, producto in _detalles_con_producto(db, pedido.id)
        ],
    }


def _pedido_editable(db, pedido_id):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return None, {"error": "Pedido no encontrado"}

    if pedido.numero_remision is not None:
        return None, {
            "error": f"El pedido ya tiene la remisión {pedido.numero_remision}"
        }

    if pedido.estado == "ANULADO":
        return None, {"error": "El pedido está anulado"}

    return pedido, None


def modificar_pedido(db, pedido_id, datos):
    """Reemplaza el cliente y las lineas de un pedido aun sin remision.
    Si algun producto no alcanza, no se cambia nada."""

    pedido, error = _pedido_editable(db, pedido_id)

    if error:
        return error

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == datos.cliente_id)
        .first()
    )

    if not cliente:
        return {"error": "Cliente no encontrado"}

    if not datos.productos:
        return {"error": "El pedido debe tener al menos un producto"}

    _devolver_stock(db, pedido.id)
    db.flush()

    total_pedido = 0
    problemas = []

    for item in datos.productos:

        producto = (
            db.query(Producto)
            .filter(Producto.id == item.producto_id)
            .first()
        )

        if not producto:
            problemas.append(f"producto #{item.producto_id}: no encontrado")
            continue

        if item.cantidad <= 0:
            problemas.append(f"{producto.nombre}: cantidad inválida")
            continue

        if producto.stock < item.cantidad:
            problemas.append(
                f"{producto.nombre}: stock insuficiente "
                f"(hay {producto.stock})"
            )
            continue

        precio_unitario = precio_para_zona(producto, cliente.zona)

        if not precio_unitario:
            problemas.append(
                f"{producto.nombre}: sin precio para la zona del cliente"
            )
            continue

        db.add(DetallePedido(
            pedido_id=pedido.id,
            producto_id=producto.id,
            cantidad=item.cantidad,
            precio_unitario=precio_unitario
        ))

        producto.stock -= item.cantidad

        db.add(Movimiento(
            producto_id=producto.id,
            tipo="salida",
            cantidad=item.cantidad,
            fecha=str(datetime.now())
        ))

        total_pedido += precio_unitario * item.cantidad

    if problemas:
        db.rollback()
        return {"error": "No se modificó el pedido:\n" + "\n".join(problemas)}

    pedido.cliente_id = cliente.id
    pedido.total = total_pedido

    db.commit()

    return {
        "mensaje": f"Pedido #{pedido.id} modificado",
        "pedido_id": pedido.id,
        "total": total_pedido
    }


def eliminar_pedido(db, pedido_id):
    """Borra un pedido aun sin remision y repone su stock."""

    pedido, error = _pedido_editable(db, pedido_id)

    if error:
        return error

    if db.query(Abono).filter(Abono.pedido_id == pedido.id).count():
        return {"error": "El pedido tiene abonos registrados"}

    _devolver_stock(db, pedido.id)

    db.delete(pedido)

    db.commit()

    return {
        "mensaje": f"Pedido #{pedido_id} eliminado",
        "pedido_id": pedido_id
    }
