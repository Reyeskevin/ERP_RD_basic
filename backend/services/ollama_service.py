import requests

from config import OLLAMA_URL, OLLAMA_MODEL


def preguntar_ia(prompt):

    respuesta = requests.post(

        OLLAMA_URL,

        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    if respuesta.status_code != 200:

        return {
            "error": respuesta.text
        }

    datos = respuesta.json()

    return datos.get(
        "response",
        "Sin respuesta"
    )
