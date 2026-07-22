from models.producto import Producto


def consultar_stock(db, texto):

    texto = texto.lower()

    productos = db.query(Producto).all()

    for producto in productos:

        if producto.nombre.lower() in texto:

            respuesta = {
                "producto": producto.nombre,
                "stock": producto.stock
            }

            if producto.stock <= producto.stock_minimo:
                respuesta["alerta"] = "Inventario crítico"

            return respuesta

    return {
        "error": "Producto no encontrado"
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

