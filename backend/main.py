from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import engine, Base, asegurar_columnas
from fastapi.staticfiles import StaticFiles

from config import REMISIONES_DIR, REPORTES_DIR

import models.producto
import models.cliente
import models.movimiento
import models.pedido
import models.detalle_pedido
import models.chat
import models.abono
from models.cotizacion import Cotizacion

from routes.productos import router as productos_router
from routes.clientes import router as clientes_router
from routes.movimientos import router as movimientos_router
from routes.pedidos import router as pedidos_router
from routes.remisiones import router as remisiones_router
from routes.reportes import router as reportes_router
from routes.analiticas import router as analiticas_router
from routes.agente import router as agente_router
from routes.abonos import router as abonos_router
from routes.cotizaciones import router as cotizacion_router
from routes.seguimientos import router as seguimiento_router
from routes.telegram import router as telegram_router

import models.seguimiento


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

REMISIONES_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/remisiones_pdf",
    StaticFiles(
        directory=str(REMISIONES_DIR)
    ),
    name="remisiones_pdf"
)

app.mount(
    "/reportes_excel",
    StaticFiles(
        directory=str(REPORTES_DIR)
    ),
    name="reportes_excel"
)

Base.metadata.create_all(bind=engine)
asegurar_columnas()

app.include_router(abonos_router)
app.include_router(cotizacion_router)
app.include_router(productos_router)
app.include_router(clientes_router)
app.include_router(movimientos_router)
app.include_router(pedidos_router)
app.include_router(remisiones_router)
app.include_router(reportes_router)
app.include_router(analiticas_router)
app.include_router(agente_router)
app.include_router(seguimiento_router)
app.include_router(telegram_router)


@app.get("/")
def inicio():
    return {
        "mensaje": "Sistema Comercial IA funcionando"
    }

