from models.producto import Producto
from services.producto_matcher import _base_codigo, _talla_codigo


ORDEN_TALLAS = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]


def _orden_talla(producto):
    talla = _talla_codigo(producto.codigo)
    if talla in ORDEN_TALLAS:
        return (0, ORDEN_TALLAS.index(talla), "")
    numero = talla.split("/", 1)[0]
    if numero.isdigit():
        return (1, int(numero), "")
    return (2, 0, talla)


def _nombre_sin_talla(producto):
    talla = _talla_codigo(producto.codigo)
    nombre = f" {producto.nombre.strip()} "
    if talla:
        nombre = nombre.replace(f" {talla} ", " ", 1)
    return " ".join(nombre.split())


def resumen_stock(productos):
    """Stock de varios productos agrupado por referencia, con el detalle
    por talla. Se devuelve como texto listo para Telegram/chat."""

    grupos = {}

    for producto in productos:
        grupos.setdefault(_base_codigo(producto.codigo), []).append(producto)

    total = sum(p.stock for p in productos)

    lineas = [f"Total: {total} unidades ({len(productos)} productos)"]

    for base, items in sorted(grupos.items()):

        items.sort(key=_orden_talla)

        detalle = " · ".join(
            f"{_talla_codigo(p.codigo) or p.nombre} {p.stock}"
            + (" ⚠" if p.stock <= p.stock_minimo else "")
            for p in items
        )

        lineas.append(
            f"{base.upper()} {_nombre_sin_talla(items[0])}: "
            f"{sum(p.stock for p in items)} ({detalle})"
        )

    return "\n".join(lineas)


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
