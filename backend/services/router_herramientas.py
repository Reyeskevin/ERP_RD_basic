from services.pedido_chat_service import procesar_pedido_chat
from services.inventario_chat_service import (
    consultar_stock,
    consultar_precio,
    productos_agotados
)

from services.ollama_service import preguntar_ia


def ejecutar_herramienta(
    intencion,
    db,
    texto,
    pregunta
):

    if intencion == "pedido":

        return procesar_pedido_chat(
            db,
            pregunta
        )

    return preguntar_ia(
        pregunta
    )