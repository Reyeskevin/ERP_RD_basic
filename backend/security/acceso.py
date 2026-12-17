"""Restricciones de acceso a la API.

El backend solo debe usarse desde este mismo equipo (panel en localhost).
La unica ruta que se puede alcanzar desde internet, a traves del tunel
ngrok, es el webhook de Telegram. ngrok siempre agrega la cabecera
X-Forwarded-For y envia su propio dominio como Host, asi que cualquier
peticion con esas marcas se trata como externa.
"""

from fastapi import Request
from fastapi.responses import JSONResponse

RUTAS_PUBLICAS = {("POST", "/telegram/webhook")}

HOSTS_LOCALES = {"localhost", "127.0.0.1", "[::1]", "::1"}

IPS_LOCALES = {"127.0.0.1", "::1"}

CABECERAS_PROXY = ("x-forwarded-for", "x-forwarded-host", "forwarded")


def _host_sin_puerto(host):
    host = (host or "").strip().lower()
    if host.startswith("["):
        return host.split("]")[0] + "]"
    return host.rsplit(":", 1)[0] if host.count(":") == 1 else host


def es_peticion_local(request: Request):
    cliente = request.client.host if request.client else ""
    if cliente not in IPS_LOCALES:
        return False
    if any(c in request.headers for c in CABECERAS_PROXY):
        return False
    return _host_sin_puerto(request.headers.get("host")) in HOSTS_LOCALES


async def restringir_acceso(request: Request, call_next):
    if (request.method, request.url.path) in RUTAS_PUBLICAS:
        return await call_next(request)

    if not es_peticion_local(request):
        return JSONResponse({"detail": "No autorizado"}, status_code=403)

    return await call_next(request)
