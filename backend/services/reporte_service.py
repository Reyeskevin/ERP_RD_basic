from models.pedido import Pedido
from models.cliente import Cliente
from models.producto import Producto


def ventas_totales(db):

    pedidos = db.query(Pedido).all()

    total_ventas = sum(
        pedido.total
        for pedido in pedidos
    )

    return {
        "cantidad_pedidos": len(pedidos),
        "ventas_totales": total_ventas
    }


def ventas_por_cliente(db):

    clientes = db.query(Cliente).all()

    resultado = []

    for cliente in clientes:

        pedidos = (
            db.query(Pedido)
            .filter(
                Pedido.cliente_id == cliente.id
            )
            .all()
        )

        total_cliente = sum(
            pedido.total
            for pedido in pedidos
        )

        resultado.append({
            "cliente": cliente.nombre,
            "pedidos": len(pedidos),
            "ventas": total_cliente
        })

    return resultado


def stock_bajo(db):

    productos = db.query(Producto).all()

    alertas = []

    for producto in productos:

        if producto.stock <= producto.stock_minimo:

            alertas.append({
                "producto": producto.nombre,
                "stock": producto.stock,
                "stock_minimo": producto.stock_minimo
            })

    return alertas