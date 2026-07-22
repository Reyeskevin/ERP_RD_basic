from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import engine, Base
from fastapi.staticfiles import StaticFiles

import models.producto
import models.cliente
import models.movimiento
import models.pedido
import models.detalle_pedido
import models.precio_cliente
import models.chat
import models.abono
from models.cotizacion import Cotizacion

from routes.productos import router as productos_router
from routes.clientes import router as clientes_router
from routes.movimientos import router as movimientos_router
from routes.pedidos import router as pedidos_router
from routes.precios_cliente import router as precios_cliente_router
from routes.remisiones import router as remisiones_router
from routes.reportes import router as reportes_router
from routes.facturas import router as facturas_router
from routes.analiticas import router as analiticas_router
from routes.agente import router as agente_router
from routes.abonos import router as abonos_router
from routes.cotizaciones import router as cotizacion_router

import models.seguimiento

from fastapi.staticfiles import StaticFiles



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/facturas_pdf",
    StaticFiles(
        directory="/home/usuario/Agente-Comercial/facturas"
    ),
    name="facturas_pdf"
)



app.include_router(abonos_router)
app.include_router(cotizacion_router)

Base.metadata.create_all(bind=engine)

app.include_router(productos_router)
app.include_router(clientes_router)
app.include_router(movimientos_router)
app.include_router(pedidos_router)
app.include_router(precios_cliente_router)
app.include_router(remisiones_router)
app.include_router(reportes_router)
app.include_router(facturas_router)
app.include_router(analiticas_router)



@app.get("/")
def inicio():
    return {
        "mensaje": "Sistema Comercial IA funcionando"
    }

app.include_router(agente_router)

@app.get("/")
def inicio():
    return {
        "mensaje": "Sistema Comercial IA funcionando"
    }

app.mount(
    "/reportes_excel",
    StaticFiles(
        directory="/home/usuario/Agente-Comercial/reportes"
    ),
    name="reportes_excel"
)

from routes.abonos import (
    router as abonos_router
)
app.include_router(
    abonos_router
)


Base.metadata.create_all(bind=engine)

from routes.seguimientos import router as seguimiento_router

app.include_router(seguimiento_router)

