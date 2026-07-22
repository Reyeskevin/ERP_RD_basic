import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen3:4b"


def clasificar_intencion(pregunta):

    prompt = f"""
Eres un clasificador.

Debes responder únicamente una palabra.

Opciones válidas:

PEDIDO
STOCK
PRECIO
ABONO
FACTURA
REMISION
INFORME
DEUDORES
ALERTAS
CLIENTE
DESCONOCIDO

Pregunta:

{pregunta}
"""

    respuesta = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    return respuesta.json()["response"].strip().upper()