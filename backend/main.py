from fastapi import FastAPI

from database.database import engine, Base

import models.producto
import models.cliente
import models.movimiento
import models.pedido
import models.detalle_pedido
import models.precio_cliente

from routes.productos import router as productos_router
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(productos_router)

@app.get("/")
def inicio():
    return {
        "mensaje": "Sistema Comercial IA funcionando"
    }
