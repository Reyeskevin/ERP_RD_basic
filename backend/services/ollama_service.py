import requests

from config import OLLAMA_URL, OLLAMA_MODEL


def preguntar_ia(prompt):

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
