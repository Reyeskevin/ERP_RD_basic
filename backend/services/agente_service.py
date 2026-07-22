import unicodedata

from services.intenciones import detectar_intencion
from services.router_herramientas import ejecutar_herramienta
from services.memoria_service import ultima_memoria, ultimo_pedido_real
from services.analitica_service import resumen_ejecutivo


def limpiar_texto(texto):

    return ''.join(
        c for c in unicodedata.normalize(
            'NFD',
            texto.lower()
        )
        if unicodedata.category(c) != 'Mn'
    )


def preguntar_agente(pregunta, db):

    texto = limpiar_texto(pregunta)

    saludos = [
        "hola",
        "buenas",
        "buen dia",
        "buen día",
        "buenos dias",
        "buenos días",
        "hey"
    ]

    if any(texto.startswith(s) for s in saludos):
        return resumen_ejecutivo(db)

    if (
        "ultimo pedido" in texto
        or "pedido reciente" in texto
        or "ese pedido" in texto
    ):

        pedido = ultimo_pedido_real(db)

        if not pedido:
            return {"error": "No existen pedidos"}

        return {
            "pedido_id": pedido.id,
            "cliente_id": pedido.cliente_id,
            "total": pedido.total,
            "estado": pedido.estado,
            "fecha": pedido.fecha
        }

    if "ultimo cliente" in texto:

        memoria = ultima_memoria(db)

        if memoria:
            return {"cliente": memoria.ultimo_cliente}

        return {"error": "No existe historial"}

    intencion = detectar_intencion(texto)

    return ejecutar_herramienta(intencion, db, texto, pregunta)
