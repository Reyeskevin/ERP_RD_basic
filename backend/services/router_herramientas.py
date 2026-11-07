import json

from models.cliente import Cliente
from models.producto import Producto
from models.pedido import Pedido

from services.pedido_chat_service import (
    procesar_pedido_chat,
    procesar_abono_chat
)
from services.lookup_chat_service import (
    buscar_cliente,
    buscar_productos,
    buscar_producto_individual
)
from services.producto_matcher import extraer_items, buscar_para_inventario
from services.memoria_service import ultimo_pedido_real
from services.inventario_chat_service import (
    consultar_stock,
    consultar_precio,
    resumen_stock,
    productos_agotados
)
from services.analitica_service import (
    inventario_critico,
    resumen_inventario,
    resumen_negocio,
    producto_mas_vendido,
    mejor_cliente,
    ultimos_pedidos,
    alertas_negocio,
    top_deudores,
    historial_compras_cliente,
    inteligencia_comercial
)
from services.abono_service import estado_cuenta_cliente
from services.cotizacion_service import crear_cotizacion
from services.descuento_service import descuento_recomendado
from services.precio_service import precio_para_zona
from services.seguimiento_service import seguimientos_pendientes
from services.planificador_service import plan_del_dia
from services.ollama_service import preguntar_ia
from services.remision_service import generar_remision_desde_pedido


def ejecutar_herramienta(
    intencion,
    db,
    texto,
    pregunta
):

    if intencion == "cotizacion":
        return procesar_cotizacion_chat(db, texto)

    if intencion == "pedido":
        return procesar_pedido_chat(db, pregunta)

    if intencion == "abono":
        return procesar_abono_chat(db, pregunta)

    return _handle_general(db, texto, pregunta)


def _handle_general(db, texto, pregunta):

    if "agotados" in texto or "sin stock" in texto:
        return productos_agotados(db)

    if "productos criticos" in texto or "inventario critico" in texto:
        return inventario_critico(db)

    if "precio de" in texto or "cuanto vale" in texto:

        producto = buscar_producto_individual(db, texto)

        if not producto:
            return {"error": "Producto no encontrado"}

        return consultar_precio(producto)

    if (
        "existencias" in texto
        or "stock" in texto
        or "cuantas hay" in texto
        or "cuanto queda" in texto
        or "cuantas quedan" in texto
        or "cuantas" in texto
        or "cuanto hay" in texto
        or "cuantos hay" in texto
        or "cuantos quedan" in texto
    ):

        productos = buscar_para_inventario(db, texto)

        if not productos:
            return {"error": "Producto no encontrado"}

        return _respuesta_stock(db, productos)

    if "inventario" in texto:

        productos = buscar_para_inventario(db, texto)

        if productos:
            return _respuesta_stock(db, productos)

        return resumen_inventario(db)

    if "factura" in texto or "remision" in texto or "remisión" in texto:

        pedido_id = _extraer_pedido_id(texto)

        if pedido_id is None and ("ultima" in texto or "última" in texto):

            pedido = ultimo_pedido_real(db)

            if not pedido:
                return {"error": "No existen pedidos"}

            pedido_id = pedido.id

        # Ya no se emiten facturas con IVA: todo pedido se documenta
        # con remision.
        if pedido_id is not None:
            return generar_remision_desde_pedido(db, pedido_id)

    if "seguimientos" in texto or "clientes por llamar" in texto:
        return seguimientos_pendientes(db)

    if (
        "deudor" in texto
        or "deuda" in texto
        or "debe" in texto
        or "cartera" in texto
    ):
        return consultar_deudores(db)

    if "saldo" in texto:

        cliente = buscar_cliente(db, texto)

        if not cliente:
            return {"error": "Cliente no encontrado"}

        return estado_cuenta_cliente(db, cliente.id)

    if (
        "que hago hoy" in texto
        or "qué hago hoy" in texto
        or "plan del dia" in texto
        or "plan del día" in texto
        or "prioridades" in texto
    ):
        return plan_del_dia_texto(db)

    if "informe ejecutivo" in texto or "analisis ejecutivo" in texto or "análisis ejecutivo" in texto:
        return informe_ejecutivo_ia(db)

    if "descuento" in texto or "rebaja" in texto:
        return negociar_descuento(db, texto)

    if "producto mas vendido" in texto or "producto más vendido" in texto:
        return producto_mas_vendido(db)

    if "mejor cliente" in texto:
        return mejor_cliente(db)

    if "ultimos pedidos" in texto or "ventas recientes" in texto:
        return ultimos_pedidos(db)

    if "ventas" in texto:
        return resumen_negocio(db)

    if "alerta" in texto or "riesgo" in texto:
        return alertas_negocio(db)

    if "pendiente" in texto or "sin pagar" in texto:
        return pedidos_pendientes(db)

    if (
        "analiza mi negocio" in texto
        or "como van las ventas" in texto
        or "como vamos" in texto
        or "como va el negocio" in texto
    ):
        return analizar_negocio(db)

    return preguntar_ia(pregunta)


def _respuesta_stock(db, productos):

    if len(productos) == 1:
        return consultar_stock(db, productos[0])

    return resumen_stock(productos)


def _extraer_pedido_id(texto):

    for palabra in texto.split():

        if palabra.isdigit():
            return int(palabra)

    return None


def consultar_deudores(db):

    deudores = top_deudores(db, limite=5)

    if not deudores:
        return {"mensaje": "No existen saldos pendientes"}

    return deudores


def pedidos_pendientes(db):

    pedidos = (
        db.query(Pedido)
        .filter(Pedido.estado.notin_(["PAGADO", "ANULADO"]))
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

    respuesta += f"\nTotal de tareas: {len(tareas)}"

    return respuesta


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

    return preguntar_ia(prompt)


def negociar_descuento(db, texto):

    cliente = buscar_cliente(db, texto)

    if not cliente:
        return {"error": "Cliente no encontrado"}

    productos = buscar_productos(db, texto)

    if not productos:
        return {"error": "No encontré productos en la solicitud"}

    item = productos[0]

    producto = (
        db.query(Producto)
        .filter(Producto.id == item["producto_id"])
        .first()
    )

    cantidad = item["cantidad"]

    historial = historial_compras_cliente(db, cliente.id)

    descuento = descuento_recomendado(historial, cantidad)

    precio_normal = precio_para_zona(producto, cliente.zona) * cantidad

    precio_final = precio_normal * (1 - descuento / 100)

    return {
        "cliente": cliente.nombre,
        "producto": producto.nombre,
        "cantidad": cantidad,
        "historial": historial,
        "descuento": descuento,
        "precio_normal": precio_normal,
        "precio_final": precio_final
    }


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


def procesar_cotizacion_chat(db, texto):

    clientes = db.query(Cliente).all()

    cliente = None

    for c in clientes:

        if c.nombre.lower() in texto.lower():
            cliente = c
            break

    if not cliente:
        return {"error": "Cliente no encontrado"}

    items = extraer_items(db, texto)

    if not items:
        return {"error": "Producto no encontrado"}

    item = items[0]

    return crear_cotizacion(
        db,
        cliente.id,
        item["producto"].id,
        item["cantidad"]
    )
