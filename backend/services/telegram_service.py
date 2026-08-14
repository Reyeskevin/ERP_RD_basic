import requests

from config import TELEGRAM_BOT_TOKEN


def _url(metodo):
    return f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/{metodo}"


def enviar_mensaje(chat_id, texto):

    try:
        respuesta = requests.post(
            _url("sendMessage"),
            json={
                "chat_id": chat_id,
                "text": texto[:4096]
            },
            timeout=10
        )
    except requests.exceptions.RequestException as error:
        print(f"[telegram] error de red enviando a {chat_id}: {error}")
        return

    if respuesta.status_code != 200:
        print(
            f"[telegram] fallo al enviar mensaje a {chat_id}: "
            f"{respuesta.status_code} {respuesta.text}"
        )


def formatear_respuesta(respuesta):

    if isinstance(respuesta, str):
        return respuesta

    if isinstance(respuesta, dict):

        if not respuesta:
            return "Sin resultados."

        return "\n".join(
            f"{clave}: {valor}"
            for clave, valor in respuesta.items()
        )

    if isinstance(respuesta, list):

        if not respuesta:
            return "Sin resultados."

        lineas = []

        for item in respuesta:

            if isinstance(item, dict):
                lineas.append(
                    " | ".join(
                        f"{clave}: {valor}"
                        for clave, valor in item.items()
                    )
                )
            else:
                lineas.append(str(item))

        return "\n".join(lineas)

    return str(respuesta)
