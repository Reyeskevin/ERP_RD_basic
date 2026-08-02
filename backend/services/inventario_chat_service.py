from models.producto import Producto


def consultar_stock(db, producto):

    respuesta = {
        "producto": producto.nombre,
        "stock": producto.stock
    }

    if producto.stock <= producto.stock_minimo:
        respuesta["alerta"] = "Inventario crítico"

    return respuesta


def consultar_precio(producto):

    return {
        "producto": producto.nombre,
        "precio_ciudad": producto.precio_ciudad,
        "precio_fuera": producto.precio_fuera,
        "precio_especial": producto.precio_especial
    }


def productos_agotados(db):

    productos = (
        db.query(Producto)
        .filter(Producto.stock <= 0)
        .all()
    )

    return [
        {
            "producto": p.nombre
        }
        for p in productos
    ]
