from services.analitica_service import (
    cartera_pendiente,
    inventario_critico,
    ultimos_pedidos,
    top_deudores
)


def plan_del_dia(db):

    tareas = []

    cartera = cartera_pendiente(db)

    if cartera["pendiente_cobro"] > 0:

        tareas.append({
            "prioridad": 1,
            "titulo": "Cobrar cartera",
            "detalle":
            f"Cobrar ${cartera['pendiente_cobro']:,.0f}"
        })

    inventario = inventario_critico(db)

    if inventario:

        for p in inventario:

            tareas.append({
                "prioridad": 2,
                "titulo": "Comprar inventario",
                "detalle":
                f"Reponer {p['producto']}"
            })

    deudores = top_deudores(db)

    if deudores:

        for cliente in deudores[:3]:

            tareas.append({
                "prioridad": 3,
                "titulo": "Llamar cliente",
                "detalle":
                cliente["cliente"]
            })

    pedidos = ultimos_pedidos(db)

    for pedido in pedidos:

        if pedido["estado"] == "ENTREGADO":

            tareas.append({
                "prioridad": 4,
                "titulo": "Facturar",
                "detalle":
                f"Pedido {pedido['pedido']}"
            })

    tareas.sort(
        key=lambda x: x["prioridad"]
    )

    return tareas