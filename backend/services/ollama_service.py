import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen3:4b"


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
