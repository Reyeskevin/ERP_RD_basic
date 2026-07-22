import re
from datetime import datetime

from models.cliente import Cliente
from models.producto import Producto
from models.pedido import Pedido
from models.detalle_pedido import DetallePedido

from services.memoria_service import guardar_memoria_pedido
from services.abono_service import registrar_abono


def procesar_pedido_chat(
    db,
    texto
):

    clientes = db.query(Cliente).all()

    cliente_encontrado = None

    for cliente in clientes:

        if cliente.nombre.lower() in texto.lower():

            cliente_encontrado = cliente
            break

    if not cliente_encontrado:

        return {
            "error":
            "Cliente no encontrado"
        }

    productos = db.query(Producto).all()

    items = []

    total = 0

    for producto in productos:

        patron = (
            rf"(\d+)\s+"
            rf"{re.escape(producto.nombre.lower())}"
        )

        match = re.search(
            patron,
            texto.lower()
        )

        if not match:
            continue

        cantidad = int(match.group(1))

        if cantidad > producto.stock:

            return {
                "error":
                f"No hay suficiente inventario de {producto.nombre}. "
                f"Disponibles: {producto.stock}"
            }

        subtotal = (
            cantidad *
            producto.precio
        )

        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal
        })

        total += subtotal

    if not items:

        return {
            "error":
            "No encontré productos"
        }

    pedido = Pedido(
        cliente_id=cliente_encontrado.id,
        fecha=str(datetime.now()),
        estado="CREADO",
        total=total
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    for item in items:

        detalle = DetallePedido(
            pedido_id=pedido.id,
            producto_id=item["producto"].id,
            cantidad=item["cantidad"],
            precio_unitario=item["producto"].precio
        )

        db.add(detalle)

        item["producto"].stock -= (
            item["cantidad"]
        )

    db.commit()

    guardar_memoria_pedido(
        db,
        texto,
        pedido.id,
        cliente_encontrado.nombre,
        "Pedido creado"
    )

    return {

        "mensaje":
        "Pedido creado correctamente",

        "pedido": pedido.id,

        "cliente": cliente_encontrado.nombre,

        "productos":[
            {
                "producto":i["producto"].nombre,
                "cantidad":i["cantidad"],
                "subtotal":i["subtotal"]
            }
            for i in items
        ],

        "total":total
    }


def procesar_abono_chat(
    db,
    texto
):

    match = re.search(
        r"pedido\s+(\d+).*?(\d+)",
        texto.lower()
    )

    if not match:

        return {
            "error":
            "Debe indicar el pedido y el valor."
        }

    pedido_id = int(match.group(1))
    valor = float(match.group(2))

    return registrar_abono(
        db,
        pedido_id,
        valor
    )
