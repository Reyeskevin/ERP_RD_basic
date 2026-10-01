import requests

from config import OLLAMA_URL, OLLAMA_MODEL, IA_HABILITADA

MENSAJE_IA_DESHABILITADA = (
    "La IA está deshabilitada temporalmente para mejorar el rendimiento."
)


def preguntar_ia(prompt):

    if not IA_HABILITADA:
        return MENSAJE_IA_DESHABILITADA

    try:
        respuesta = requests.post(

            OLLAMA_URL,

            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },

            timeout=90
        )
    except requests.exceptions.RequestException as error:
        return {
            "error": f"IA no disponible: {error}"
        }

    if respuesta.status_code != 200:

        return {
            "error": respuesta.text
        }

    datos = respuesta.json()

    return datos.get(
        "response",
        "Sin respuesta"
    )
