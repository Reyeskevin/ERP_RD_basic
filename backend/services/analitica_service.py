from services.ollama_service import preguntar_ia
from models.pedido import Pedido
from models.detalle_pedido import DetallePedido
from models.producto import Producto
from models.cliente import Cliente
from models.chat import Chat
from datetime import datetime, timedelta
from sqlalchemy import func
from models.abono import Abono

import requests

_CACHE_INTELIGENCIA = {"datos": None, "expira": datetime.min}
_INTELIGENCIA_TTL = timedelta(minutes=5)

def resumen_negocio(db):

    pedidos = (
        db.query(Pedido)
        .filter(Pedido.estado != "ANULADO")
        .all()
    )

    ventas_totales = sum(
        p.total
        for p in pedidos
    )

    cantidad_pedidos = len(pedidos)

    productos = db.query(Producto).all()

    inventario_total = sum(
        p.stock
        for p in productos
    )

    return {
        "ventas_totales": ventas_totales,
        "cantidad_pedidos": cantidad_pedidos,
        "productos_registrados": len(productos),
        "inventario_total": inventario_total
    }

def producto_mas_vendido(db):

    detalles = (
        db.query(DetallePedido)
        .join(
            Pedido,
            Pedido.id == DetallePedido.pedido_id
        )
        .filter(Pedido.estado != "ANULADO")
        .all()
    )

    ventas = {}

    for d in detalles:

        ventas[d.producto_id] = (
            ventas.get(
                d.producto_id,
                0
            )
            + d.cantidad
        )

    if not ventas:
        return {
            "mensaje": "Sin ventas"
        }

    producto_id = max(
        ventas,
        key=ventas.get
    )


    producto = (
        db.query(Producto)
        .filter(
            Producto.id == producto_id
        )
        .first()
    )

    return {
        "producto": producto.nombre,
        "unidades": ventas[producto_id]
    }
def mejor_cliente(db):

    pedidos = (
        db.query(Pedido)
        .filter(Pedido.estado != "ANULADO")
        .all()
    )

    compras = {}

    for pedido in pedidos:

        compras[pedido.cliente_id] = (
            compras.get(
                pedido.cliente_id,
                0
            )
            + pedido.total
        )

    if not compras:
        return {
            "mensaje": "Sin ventas"
        }

    cliente_id = max(
        compras,
        key=compras.get
    )

    cliente = (
        db.query(Cliente)
        .filter(
            Cliente.id == cliente_id
        )
        .first()
    )

    return {
        "cliente": cliente.nombre,
        "compras": compras[cliente_id]
    }
def inventario_critico(db):

    productos = db.query(Producto).all()

    return [
        {
            "codigo": producto.codigo,
            "producto": producto.nombre,
            "stock": producto.stock,
            "stock_minimo": producto.stock_minimo
        }
        for producto in productos
        if producto.stock <= producto.stock_minimo
    ]


def ventas_mes(db):
    inicio = datetime(datetime.now().year, datetime.now().month, 1)

    total = db.query(func.sum(Pedido.total))\
        .filter(Pedido.fecha >= inicio)\
        .filter(Pedido.estado != "ANULADO")\
        .scalar()

    return {"ventas_mes": total or 0}


def top_productos(db, limit=5):
    result = (
        db.query(
            Producto.nombre,
            func.sum(DetallePedido.cantidad).label("total_vendido")
        )
        .join(
            DetallePedido,
            Producto.id == DetallePedido.producto_id
        )
        .join(
            Pedido,
            Pedido.id == DetallePedido.pedido_id
        )
        .filter(Pedido.estado != "ANULADO")
        .group_by(
            Producto.id,
            Producto.nombre
        )
        .order_by(
            func.sum(DetallePedido.cantidad).desc()
        )
        .limit(limit)
        .all()
    )
    return [
        {"producto": r.nombre, "vendido": r.total_vendido}
        for r in result
    ]


def top_clientes(db, limit=5):

    pedidos = (
        db.query(Pedido)
        .filter(Pedido.estado != "ANULADO")
        .all()
    )

    compras = {}

    for pedido in pedidos:

        cliente = (
            db.query(Cliente)
            .filter(Cliente.id == pedido.cliente_id)
            .first()
        )

        if cliente:

            compras[cliente.nombre] = (
                compras.get(cliente.nombre, 0)
                + pedido.total
            )

    ranking = sorted(
        compras.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        {
            "cliente": nombre,
            "total": total
        }
        for nombre, total in ranking[:limit]
    ]

def dashboard_completo(db):

    return {
        "ventas_mes": ventas_mes(db),
        "top_productos": top_productos(db),
        "top_clientes": top_clientes(db),
        "inventario_critico": inventario_critico(db)
    }
def ultimos_pedidos(db, limite=10):

    pedidos = (
        db.query(Pedido)
        .order_by(Pedido.id.desc())
        .limit(limite)
        .all()
    )

    resultado = []

    for pedido in pedidos:

        cliente = (
            db.query(Cliente)
            .filter(
                Cliente.id == pedido.cliente_id
            )
            .first()
        )

        resultado.append({
            "pedido": pedido.id,
            "cliente_id": cliente.id if cliente else None,
            "cliente": cliente.nombre if cliente else "Sin cliente",
            "total": pedido.total,
            "estado": pedido.estado,
            "descuento": pedido.descuento or 0,
            "observaciones": pedido.observaciones or "",
            "numero_remision": pedido.numero_remision
})

    return resultado

def resumen_inventario(db):

    productos = db.query(Producto).count()

    unidades = (
        db.query(
            func.sum(Producto.stock)
        )
        .scalar()
    ) or 0

    criticos = (
        db.query(Producto)
        .filter(
            Producto.stock <=
            Producto.stock_minimo
        )
        .count()
    )

    return {
        "productos": productos,
        "unidades_totales": unidades,
        "productos_criticos": criticos
    }

def cartera_pendiente(db):

    pedidos = (
        db.query(Pedido)
        .filter(Pedido.estado.notin_(["PAGADO", "ANULADO"]))
        .all()
    )

    total_pedidos = sum(
        p.total
        for p in pedidos
    )

    total_abonos = (
        db.query(
            func.sum(Abono.valor)
        )
        .scalar()
    )

    total_abonos = (
        total_abonos or 0
    )

    return {
        "pendiente_cobro":
        total_pedidos - total_abonos,

        "facturas_pendientes":
        len(pedidos),

        "abonos":
        total_abonos
    }

def actividad_reciente(db, limite=15):

    eventos = (
        db.query(Chat)
        .order_by(Chat.id.desc())
        .limit(limite)
        .all()
    )

    resultado = []

    for e in eventos:

        resultado.append({
            "id": e.id,
            "pregunta": e.pregunta,
            "respuesta": e.respuesta,
            "cliente": e.ultimo_cliente,
            "pedido": e.ultimo_pedido
        })

    return resultado

from models.abono import Abono


def top_deudores(db, limite=10):

    clientes = db.query(Cliente).all()

    ranking = []

    for cliente in clientes:

        pedidos = (
            db.query(Pedido)
            .filter(
                Pedido.cliente_id == cliente.id,
                Pedido.estado != "ANULADO"
            )
            .all()
        )

        compras = sum(
            p.total
            for p in pedidos
        )

        abonos = (
            db.query(Abono)
            .filter(
                Abono.cliente_id == cliente.id
            )
            .all()
        )

        total_abonos = sum(
            a.valor
            for a in abonos
        )

        saldo = compras - total_abonos

        if saldo > 0:

            ranking.append({
                "cliente": cliente.nombre,
                "saldo": saldo
            })

    ranking.sort(
        key=lambda x: x["saldo"],
        reverse=True
    )

    return ranking[:limite]

def alertas_negocio(db):

    alertas = []

    # Inventario crítico

    productos = (
        db.query(Producto)
        .filter(
            Producto.stock <=
            Producto.stock_minimo
        )
        .all()
    )

    for p in productos:

        alertas.append(
            f"Inventario crítico: {p.nombre} ({p.stock})"
        )

    # Cartera

    clientes = db.query(Cliente).all()

    for cliente in clientes:

        pedidos = (
            db.query(Pedido)
            .filter(
                Pedido.cliente_id == cliente.id,
                Pedido.estado != "ANULADO"
            )
            .all()
        )

        compras = sum(
            p.total
            for p in pedidos
        )

        from models.abono import Abono

        abonos = (
            db.query(Abono)
            .filter(
                Abono.cliente_id == cliente.id
            )
            .all()
        )

        total_abonos = sum(
            a.valor
            for a in abonos
        )

        saldo = compras - total_abonos

        if saldo > 500000:

            alertas.append(
                f"{cliente.nombre} debe ${saldo:,.0f}"
            )

    return alertas

def prediccion_inventario(db):

    resultado = []

    productos = db.query(Producto).all()

    for producto in productos:

        vendidos = (
            db.query(
                func.sum(
                    DetallePedido.cantidad
                )
            )
            .filter(
                DetallePedido.producto_id ==
                producto.id
            )
            .scalar()
        ) or 0

        if vendidos <= 0:
            continue

        dias_estimados = round(
            producto.stock /
            (vendidos / 30),
            1
        )

        resultado.append({

            "producto":
            producto.nombre,

            "stock":
            producto.stock,

            "agotamiento":
            dias_estimados

        })

    return sorted(
        resultado,
        key=lambda x:
        x["agotamiento"]
    )[:10]

def historial_compras_cliente(
    db,
    cliente_id
):

    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.cliente_id == cliente_id,
            Pedido.estado != "ANULADO"
        )
        .all()
    )

    return sum(
        p.total
        for p in pedidos
    )

def resumen_ejecutivo(db):

    inventario = inventario_critico(db)

    cartera = cartera_pendiente(db)

    pedidos = ultimos_pedidos(db, 5)

    deudores = top_deudores(db)

    return {
        "inventario": inventario,
        "cartera": cartera,
        "ultimos_pedidos": pedidos,
        "top_deudores": deudores
    }

def inteligencia_comercial(db):

    ahora = datetime.now()

    if (
        _CACHE_INTELIGENCIA["datos"] is not None
        and ahora < _CACHE_INTELIGENCIA["expira"]
    ):
        return _CACHE_INTELIGENCIA["datos"]

    resumen = resumen_negocio(db)

    ventas = ventas_mes(db)

    deudores = top_deudores(db)

    alertas = alertas_negocio(db)

    texto = generar_resumen_ia(
        resumen,
        ventas,
        deudores,
        alertas
    )

    resultado = {

        "estado":"ESTABLE",

        "ventas":ventas,

        "deudores":deudores,

        "alertas":alertas,

        "resumen":texto
    }

    _CACHE_INTELIGENCIA["datos"] = resultado
    _CACHE_INTELIGENCIA["expira"] = ahora + _INTELIGENCIA_TTL

    return resultado

def generar_resumen_ia(
    resumen,
    ventas,
    deudores,
    alertas
):

    prompt=f"""
Eres un gerente comercial.

Analiza esta información.

Resumen:
{resumen}

Ventas:
{ventas}

Deudores:
{deudores}

Alertas:
{alertas}

Escribe:

Estado del negocio.

Tres prioridades.

Un resumen ejecutivo.

Máximo 180 palabras.
"""
    
    return preguntar_ia(prompt)
