from datetime import datetime

from models.producto import Producto
from models.pedido import Pedido
from models.cliente import Cliente

from services.analitica_service import (
    cartera_pendiente,
    top_deudores
)


def generar_recomendaciones(db):

    recomendaciones = []

    productos = db.query(Producto).all()

    for p in productos:

        if p.stock <= p.stock_minimo:

            recomendaciones.append(
                {
                    "tipo":"inventario",
                    "prioridad":"alta",
                    "mensaje":
                    f"Reponer {p.nombre}. "
                    f"Stock actual: {p.stock}"
                }
            )

    cartera = cartera_pendiente(db)

    if cartera["pendiente_cobro"] > 0:

        recomendaciones.append(
            {
                "tipo":"cartera",
                "prioridad":"media",
                "mensaje":
                f"Existen ${cartera['pendiente_cobro']:,.0f} pendientes por cobrar."
            }
        )

    deudores = top_deudores(db)

    if deudores:

        recomendaciones.append(
            {
                "tipo":"cliente",
                "prioridad":"media",
                "mensaje":
                f"Contactar primero a {deudores[0]['cliente']}."
            }
        )

    return recomendaciones