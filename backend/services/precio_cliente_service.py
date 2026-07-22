from models.precio_cliente import PrecioCliente


def crear_precio_cliente(db, datos):

    precio_existente = (
        db.query(PrecioCliente)
        .filter(
            PrecioCliente.cliente_id == datos.cliente_id,
            PrecioCliente.producto_id == datos.producto_id
        )
        .first()
    )

    if precio_existente:

        precio_existente.precio = datos.precio

        db.commit()

        return {
            "mensaje": "Precio actualizado"
        }

    nuevo_precio = PrecioCliente(
        cliente_id=datos.cliente_id,
        producto_id=datos.producto_id,
        precio=datos.precio
    )

    db.add(nuevo_precio)

    db.commit()

    return {
        "mensaje": "Precio creado"
    }


def listar_precios_cliente(db):
    return db.query(PrecioCliente).all()