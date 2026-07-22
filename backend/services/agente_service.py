from datetime import datetime

import requests
import unicodedata
import re

from services.descuento_service import descuento_recomendado
from models.cliente import Cliente
from models.producto import Producto
from models.pedido import Pedido
from models.detalle_pedido import DetallePedido

from services.intenciones import detectar_intencion
from services.router_herramientas import ejecutar_herramienta
from services.analitica_service import (
    inteligencia_comercial,
    resumen_ejecutivo
)
from services.recomendaciones_service import generar_recomendaciones

from services.planificador_service import plan_del_dia

from services.seguimiento_service import seguimientos_pendientes

from services.router_ia import clasificar_intencion

from services.analitica_service import (
    historial_compras_cliente,
    producto_mas_vendido,
    mejor_cliente,
    resumen_negocio,
    inventario_critico,
    resumen_inventario,
    ultimos_pedidos,
    top_deudores 

)

from services.inventario_chat_service import (
    consultar_stock,
    consultar_precio,
    productos_agotados
)
from services.abono_service import (
    estado_cuenta_cliente
)

from services.analitica_service import (
    prediccion_inventario,
    alertas_negocio,
    inteligencia_comercial

)

from models.cliente import Cliente
from models.producto import Producto
from models.chat import Chat
from models.pedido import Pedido
from services.ollama_service import preguntar_ia

def limpiar_texto(texto):

    return ''.join(
        c for c in unicodedata.normalize(
            'NFD',
            texto.lower()
        )
        if unicodedata.category(c) != 'Mn'
    )
    

def preguntar_agente(pregunta, db):
    texto = limpiar_texto(pregunta)
    
    intencion = detectar_intencion(pregunta)

    intencion = clasificar_intencion(pregunta)

    print("INTENCIÓN:", intencion)
    intencion = detectar_intencion(texto)

    if intencion == "cotizacion":

        return procesar_cotizacion_chat(
            db,
            texto
        )
    if (
    "crear pedido" in texto
    or "nuevo pedido" in texto
        ):
        return procesar_pedido_chat(
            db,
            pregunta
        )
    memoria = ultima_memoria(db)
 
    saludos = [
    "hola",
    "buenas",
    "buen dia",
    "buen día",
    "buenos dias",
    "buenos días",
    "hey"
]

    if any(texto.startswith(s) for s in saludos):

        return resumen_ejecutivo(db)

    if (
        "ultimo pedido" in texto
        or
        "pedido reciente" in texto
        or
        "ese pedido" in texto
    ):
        
        pedido = ultimo_pedido_real(db)

        if not pedido:
            return {
                "error":
                "No existen pedidos"
            }

        return {
            "pedido_id": pedido.id,
            "cliente_id": pedido.cliente_id,
            "total": pedido.total,
            "estado": pedido.estado,
            "fecha": pedido.fecha
        }
    if "ultimo cliente" in texto:

        memoria = ultima_memoria(db)

        if memoria:

            return {
                "cliente":
                memoria.ultimo_cliente
            }

    if intencion == "INFORME":

        return informe_ejecutivo_ia(db)

    if (
    "seguimientos" in texto
    or
    "clientes por llamar" in texto
    ):

        return seguimientos_pendientes(db)

    if intencion == "DEUDORES":

        return top_deudores(db)

    if (
        "existencias" in texto
        or "stock" in texto
        or "cuantas hay" in texto
        or "cuanto queda" in texto
    ):

        producto = buscar_producto_individual(
            db,
            texto
        )

        if not producto:

            return {
                "error":
                "Producto no encontrado"
            }


        

        if producto.stock <= producto.stock_minimo:

            respuesta["alerta"] = (
                "Inventario crítico"
            )

            return respuesta
    
        return consultar_stock(
        db,
        producto
    )

    if (
    "que hago hoy" in texto
    or "qué hago hoy" in texto
    or "plan del dia" in texto
    or "plan del día" in texto
    or "prioridades" in texto
    ):

        return plan_del_dia_texto(db)

    if (
    "cotiza" in texto
    or "cotizacion" in texto
    or "cotización" in texto
    ):
        return procesar_cotizacion_chat(
            db,
            texto
        )

    if (
        "abono" in texto
        or "abonar" in texto
    ):
        return procesar_abono_chat(
            db,
            pregunta
        )

    if (
        "agotados" in texto
        or "sin stock" in texto
    ):
        return productos_agotados(db)
        
    if (
        "precio de" in texto
        or "cuanto vale" in texto
    ):

        producto = buscar_producto_individual(
            db,
            texto
        )

        if not producto:
            return {
                "error": "Producto no encontrado"
            }

        return consultar_precio(
            producto
        )

    if (
        "ultimo cliente" in texto
    ):
        memoria = ultima_memoria(db)

        if memoria:

            return {
                "cliente":
                memoria.ultimo_cliente
            }

        return {
            "error":
            "No existe historial"
        }

    if (
    "productos criticos" in texto
    or "inventario critico" in texto
    ):
        return inventario_critico(db)



    if "ultima factura" in texto:
            pedido = ultimo_pedido_real(db)

            if pedido:

                respuesta = requests.get(
                    f"http://127.0.0.1:8000/factura/{pedido.id}"
                )

                return respuesta.json()
    if "ultima remision" in texto or "última remisión" in texto:
            pedido = ultimo_pedido_real(db)

            if pedido:

                respuesta = requests.get(
                    f"http://127.0.0.1:8000/remision/{pedido.id}"
                )

                return respuesta.json()
    
    if (
    "alerta" in texto
    or "riesgo" in texto
):
        return alertas_negocio(db)


    if (
    "pendiente" in texto
    or "sin pagar" in texto
    ):
         return pedidos_pendientes(db)

    if (
        "producto más vendido" in texto
        or
        "producto mas vendido" in texto):
        return producto_mas_vendido(db)

    if "mejor cliente" in pregunta.lower():
        return mejor_cliente(db)

    texto = pregunta.lower()

    if (
        "stock" in texto
        or
        "existencias" in texto
        or
        "cuantas quedan" in texto
    ):
        return consultar_stock(db, texto)

    if (
    "inventario crítico" in texto
    or
    "inventario critico" in texto
):
        return inventario_critico(db)

    elif "inventario" in texto:
        return resumen_inventario(db)

    if "ventas" in pregunta.lower():
        return resumen_negocio(db)
        
    memoria = ultima_memoria(db)
    cliente = buscar_cliente(db, pregunta)

    if not cliente and memoria:
        cliente = (
            db.query(Cliente)
            .filter(
                Cliente.nombre ==
                memoria.ultimo_cliente
            )
            .first()
        )

    if (
    "ultima factura" in texto
    or
    "última factura" in texto
    ):
        pedido = ultimo_pedido_real(db)

        if pedido:

            respuesta = requests.get(
                f"http://127.0.0.1:8000/factura/{pedido.id}"
            )

            return respuesta.json()
        
    if (
    "ultima remision" in texto
    or
    "última remisión" in texto
    ):
        pedido = ultimo_pedido_real(db)

        if pedido:

            respuesta = requests.get(
                f"http://127.0.0.1:8000/remision/{pedido.id}"
            )

            return respuesta.json()

    if (
    "ultimos pedidos" in texto
    or
    "ventas recientes" in texto
    ):
        return ultimos_pedidos(db)

    if "remision" in texto or "remisión" in texto:

        palabras = texto.split()

        pedido_id = None

        for palabra in palabras:

            if palabra.isdigit():

                pedido_id = int(palabra)

                break

        if pedido_id:

            respuesta = requests.get(
                f"http://127.0.0.1:8000/remision/{pedido_id}"
            )

            return respuesta.json()


    if "factura" in texto:

        palabras = texto.split()

        pedido_id = None

        for palabra in palabras:

            if palabra.isdigit():

                pedido_id = int(palabra)

                break

        if pedido_id:

            respuesta = requests.get(
                f"http://127.0.0.1:8000/factura/{pedido_id}"
            )

            return respuesta.json()
        
    if (
    "descuento" in texto
    or
    "rebaja" in texto
    ):

        return negociar_descuento(
            db,
            pregunta
        )

    if "crear pedido" in texto:
        return procesar_pedido_chat(
            db,
            pregunta
    )
    if (
    "crear pedido" in texto
    or "vende" in texto
    or "vendele" in texto
    or "vender" in texto
    or "venta" in texto
    or "pedido para" in texto
    or "facturar" in texto
    or "despachar" in texto
    or "agrega" in texto
    or "otro pedido" in texto
    or "mas camisetas" in texto
    or "mas blusas" in texto
):
        return procesar_pedido_chat(
            db,
            pregunta
        )
    
    if (
    "deudor" in texto
    or "deuda" in texto
    or "debe" in texto
    or "cartera" in texto
):

         return consultar_deudores(db)

    if "saldo" in texto:

        clientes = db.query(Cliente).all()

    for cliente in clientes:

        if cliente.nombre.lower() in texto:

            return estado_cuenta_cliente(
                db,
                cliente.id
            )

    if ("analiza mi negocio" in texto
        or "como van las ventas" in texto
        or "como vamos" in texto
        or "como va el negocio"
    ):
        return analizar_negocio(db)
    
    return preguntar_ia(pregunta)

def buscar_cliente(db, texto):

    texto = texto.lower()

    clientes = db.query(Cliente).all()

    for cliente in clientes:

        nombre = cliente.nombre.lower()

        palabras = nombre.split()

    coincidencias = sum(
        1
        for palabra in palabras
        if palabra in texto
    )

    if coincidencias >= len(palabras) // 2:
        return cliente
    return None

import re


def buscar_productos(db, texto):
    SINONIMOS = {
        "camisetas": "camiseta",
        "blusas": "blusa tiras",
        "blusa": "blusa tiras"
    }
    for alias, real in SINONIMOS.items():
        texto = texto.replace(alias, real)
    productos_encontrados = []

    productos_db = db.query(Producto).all()

    texto = texto.lower()

    for producto in productos_db:

        nombre = producto.nombre.lower()

        patron = (
            rf"(\d+)\s+"
            rf"{re.escape(nombre)}s?"
        )

        coincidencias = re.findall(
            patron,
            texto
        )

        for cantidad in coincidencias:

            productos_encontrados.append({
                "producto_id": producto.id,
                "cantidad": int(cantidad)
            })
    print(productos_encontrados)
    return productos_encontrados


def analizar_negocio(db):

    ventas = resumen_negocio(db)
    producto = producto_mas_vendido(db)

    cliente = mejor_cliente(db)

    inventario = resumen_inventario(db)

    critico = inventario_critico(db)

    contexto = f"""
        Ventas Totales:
        {ventas}

        Producto Mas Vendido:
        {producto}

        Mejor Cliente:
        {cliente}

        Inventario:
        {inventario}

        Inventario Critico:
        {critico}
        """

    return preguntar_ia(f"""
    Analiza la siguiente información
    y entrega un resumen ejecutivo:

    {contexto}
    """)
def ultima_memoria(db):

    return (
        db.query(Chat)
        .filter(Chat.ultimo_pedido.isnot(None))
        .order_by(Chat.id.desc())
        .first()
    )

def guardar_memoria_pedido(
    db,
    pregunta,
    pedido_id,
    cliente,
    respuesta
):

    memoria = Chat(
        usuario="admin",
        pregunta=pregunta,
        respuesta=respuesta,
        ultimo_pedido=pedido_id,
        ultimo_cliente=cliente
    )

    db.add(memoria)
    db.commit()

def ultimo_pedido_real(db):

    return (
        db.query(Pedido)
        .order_by(Pedido.id.desc())
        .first()
    )

def consultar_stock(db, texto):

    texto = texto.lower()

    producto = (
        db.query(Producto)
        .filter(
            Producto.nombre.ilike("%camiseta%")
        )
        .first()
    )

    if producto:

        if producto.stock <= producto.stock_minimo:

            return {
                "producto": producto.nombre,
                "stock": producto.stock,
                "alerta": "Inventario crítico"
            }

        return {
            "producto": producto.nombre,
            "stock": producto.stock
        }

    return {
        "error": "Producto no encontrado"
    }

def ultimos_pedidos(db, limite=5):

    pedidos = (
        db.query(Pedido)
        .order_by(Pedido.id.desc())
        .limit(limite)
        .all()
    )

    return [
        {
            "pedido": p.id,
            "cliente": p.cliente_id,
            "total": p.total
        }
        for p in pedidos
    ]

def buscar_producto_individual(db, texto):

    texto = texto.lower()

    productos = db.query(Producto).all()

    for producto in productos:

        nombre = producto.nombre.lower()

        palabras = nombre.split()

        if any(
            palabra in texto
            for palabra in palabras
        ):
            return producto

    return None

def consultar_deudores(db):

    deudores = top_deudores(
        db,
        limite=5
    )

    if not deudores:

        return {
            "mensaje":
            "No existen saldos pendientes"
        }

    return deudores

def buscar_cliente_por_nombre(
    db,
    nombre
):

    return (
        db.query(Cliente)
        .filter(
            Cliente.nombre.ilike(
                f"%{nombre}%"
            )
        )
        .first()
    )

def pedidos_pendientes(db):

    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.estado != "PAGADO"
        )
        .all()
    )

    return [
        {
            "pedido": p.id,
            "estado": p.estado,
            "total": p.total
        }
        for p in pedidos
    ]

def procesar_pedido_chat(
    db,
    texto
):

    clientes = db.query(Cliente).all()

    cliente_encontrado = None

    for cliente in clientes:

        if cliente.nombre.lower() in texto.lower():

            cliente_encontrado = cliente
            break

    if not cliente_encontrado:

        return {
            "error":
            "Cliente no encontrado"
        }

    productos = db.query(Producto).all()

    items = []

    total = 0

    for producto in productos:

        patron = (
            rf"(\d+)\s+"
            rf"{re.escape(producto.nombre.lower())}"
        )

        match = re.search(
            patron,
            texto.lower()
        )

        if not match:
            continue

        cantidad = int(match.group(1))

        if cantidad > producto.stock:

            return {
                "error":
                f"No hay suficiente inventario de {producto.nombre}. "
                f"Disponibles: {producto.stock}"
            }

        subtotal = (
            cantidad *
            producto.precio
        )

        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal
        })

        total += subtotal

    if not items:

        return {
            "error":
            "No encontré productos"
        }

    pedido = Pedido(
        cliente_id=cliente_encontrado.id,
        fecha=str(datetime.now()),
        estado="CREADO",
        total=total
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    for item in items:

        detalle = DetallePedido(
            pedido_id=pedido.id,
            producto_id=item["producto"].id,
            cantidad=item["cantidad"],
            precio_unitario=item["producto"].precio
        )

        db.add(detalle)

        item["producto"].stock -= (
            item["cantidad"]
        )

    db.commit()
    guardar_memoria_pedido(

    db,

    texto,

    pedido.id,

    cliente_encontrado.nombre,

    "Pedido creado"
)

    return {

        "mensaje":
        "Pedido creado correctamente",

        "pedido": pedido.id,

        "cliente": cliente_encontrado.nombre,

        "productos":[
            {
                "producto":i["producto"].nombre,
                "cantidad":i["cantidad"],
                "subtotal":i["subtotal"]
            }
            for i in items
        ],

        "total":total
    }

def procesar_abono_chat(
    db,
    texto
):

    import re

    match = re.search(
        r"pedido\s+(\d+).*?(\d+)",
        texto.lower()
    )

    if not match:

        return {
            "error":
            "Debe indicar el pedido y el valor."
        }

    pedido_id = int(match.group(1))
    valor = float(match.group(2))

    from services.abono_service import registrar_abono

    return registrar_abono(
        db,
        pedido_id,
        valor
    )

def negociar_descuento(
    db,
    texto
):
    cliente = ...

    producto = ...

    cantidad = ...

    historial = historial_compras_cliente(
        db,
        cliente.id
    )

    descuento = descuento_recomendado(
        historial,
        cantidad
    )
    precio_normal = producto.precio * cantidad

    precio_final = (
        precio_normal *
        (1-descuento/100)
    )
    return {

    "cliente":cliente.nombre,

    "producto":producto.nombre,

    "cantidad":cantidad,

    "historial":historial,

    "descuento":descuento,

    "precio_normal":precio_normal,

    "precio_final":precio_final
}

def procesar_cotizacion_chat(db, texto):

    clientes = db.query(Cliente).all()

    cliente = None

    for c in clientes:

        if c.nombre.lower() in texto.lower():

            cliente = c
            break

    if not cliente:

        return {
            "error":"Cliente no encontrado"
        }

    productos = db.query(Producto).all()

    for producto in productos:

        patron = rf"(\d+)\s+{producto.nombre.lower()}"

        match = re.search(
            patron,
            texto.lower()
        )

        if match:

            cantidad = int(match.group(1))

            from services.cotizacion_service import crear_cotizacion

            return crear_cotizacion(
                db,
                cliente.id,
                producto.id,
                cantidad
            )

    return {
        "error":"Producto no encontrado"
    }

def saludo_inteligente(db):

    resumen = resumen_ejecutivo(db)
    recomendaciones = generar_recomendaciones(db)

    if recomendaciones:

        mensaje += "\n\nRecomendaciones:\n"

        for r in recomendaciones:

            mensaje += f"\n• {r['mensaje']}"
    mensaje = "Resumen del negocio:\n\n"

    mensaje += (
        f"• Cartera pendiente: "
        f"${resumen['cartera']['pendiente_cobro']:,.0f}\n"
    )

    mensaje += (
        f"• Facturas pendientes: "
        f"{resumen['cartera']['facturas_pendientes']}\n"
    )

    mensaje += (
        f"• Productos críticos: "
        f"{len(resumen['inventario'])}\n"
    )

    mensaje += (
        f"• Últimos pedidos registrados: "
        f"{len(resumen['ultimos_pedidos'])}\n"
    )

    if resumen["top_deudores"]:

        cliente = resumen["top_deudores"][0]

        mensaje += (
            f"• Mayor deudor: "
            f"{cliente['cliente']} "
            f"(${cliente['deuda']:,.0f})"
        )

    return mensaje

def plan_del_dia_texto(db):

    tareas = plan_del_dia(db)

    if not tareas:

        return "No existen tareas pendientes."

    respuesta = "Prioridades para hoy\n\n"

    for i, tarea in enumerate(tareas, start=1):

        respuesta += (
            f"{i}. "
            f"{tarea['titulo']} "
            f"({tarea['detalle']})\n"
        )

    respuesta += (
        f"\nTotal de tareas: {len(tareas)}"
    )

    return respuesta

import json

def informe_ejecutivo_ia(db):

    datos = inteligencia_comercial(db)

    prompt = f"""
        Eres el Director Comercial de una empresa.

        Analiza la siguiente información del negocio.

        Datos:

        {json.dumps(datos, indent=4, ensure_ascii=False)}

        Genera un informe ejecutivo corto.

        Incluye:

        1. Estado general del negocio.

        2. Riesgos importantes.

        3. Oportunidades.

        4. Tres recomendaciones concretas.

        No inventes información que no aparezca en los datos.
        Responde en español.
        """

    payload = {
        "prompt": prompt,
        "stream": False
    }

    return preguntar_ia(
        payload["prompt"]
    )
