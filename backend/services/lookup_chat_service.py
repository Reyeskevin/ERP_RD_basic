from models.cliente import Cliente

from services.producto_matcher import (
    extraer_items,
    buscar_producto_individual as _buscar_producto_individual,
)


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

    items = extraer_items(db, texto)

    return [
        {
            "producto_id": item["producto"].id,
            "cantidad": item["cantidad"],
        }
        for item in items
    ]


def buscar_producto_individual(db, texto):

    return _buscar_producto_individual(db, texto)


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
