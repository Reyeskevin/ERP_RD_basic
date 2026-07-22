import requests

from models.cliente import Cliente

from services.memoria_service import (
    guardar_memoria_pedido
)

from services.agente_service import (
    buscar_cliente,
    buscar_productos
)


