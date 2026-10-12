from models.movimiento import Movimiento
from models.producto import Producto

from datetime import datetime


def registrar_movimiento(db, datos):

    producto = (
        db.query(Producto)
        .filter(Producto.id == datos.producto_id)
        .first()
    )

    if not producto:
        return {"error": "Producto no encontrado"}

    if datos.tipo == "entrada":
        producto.stock += datos.cantidad

    elif datos.tipo == "salida":

        if producto.stock < datos.cantidad:
            return {"error": "Stock insuficiente"}

        producto.stock -= datos.cantidad

    movimiento = Movimiento(
        producto_id=datos.producto_id,
        tipo=datos.tipo,
        cantidad=datos.cantidad,
        fecha=str(datetime.now())
    )

    db.add(movimiento)

    db.commit()

    return {
        "mensaje": "Movimiento registrado",
        "stock_actual": producto.stock
    }


def listar_movimientos(db, limite=None):
    consulta = db.query(Movimiento).order_by(Movimiento.id.desc())

    if limite:
        consulta = consulta.limit(limite)

    return consulta.all()