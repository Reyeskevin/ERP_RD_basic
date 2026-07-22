import re

from models.cliente import Cliente
from models.producto import Producto


def buscar_cliente(db, texto):

    texto = texto.lower()

    clientes = db.query(Cliente).all()

    for cliente in clientes:

        nombre = cliente.nombre.lower()

        palabras = nombre.split()

        coincidencias = sum(
            1
            for palabra in palabras
            if palabra in texto
        )

        if coincidencias >= len(palabras) // 2:
            return cliente

    return None


def buscar_productos(db, texto):
    SINONIMOS = {
        "camisetas": "camiseta",
        "blusas": "blusa tiras",
        "blusa": "blusa tiras"
    }
    for alias, real in SINONIMOS.items():
        texto = texto.replace(alias, real)
    productos_encontrados = []

    productos_db = db.query(Producto).all()

    texto = texto.lower()

    for producto in productos_db:

        nombre = producto.nombre.lower()

        patron = (
            rf"(\d+)\s+"
            rf"{re.escape(nombre)}s?"
        )

        coincidencias = re.findall(
            patron,
            texto
        )

        for cantidad in coincidencias:

            productos_encontrados.append({
                "producto_id": producto.id,
                "cantidad": int(cantidad)
            })

    return productos_encontrados


def buscar_producto_individual(db, texto):

    texto = texto.lower()

    productos = db.query(Producto).all()

    for producto in productos:

        nombre = producto.nombre.lower()

        palabras = nombre.split()

        if any(
            palabra in texto
            for palabra in palabras
        ):
            return producto

    return None


def buscar_cliente_por_nombre(
    db,
    nombre
):

    return (
        db.query(Cliente)
        .filter(
            Cliente.nombre.ilike(
                f"%{nombre}%"
            )
        )
        .first()
    )
