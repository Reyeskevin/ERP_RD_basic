from models.cliente import Cliente
from models.pedido import Pedido


def crear_cliente(db, datos):

    cliente = Cliente(
        nombre=datos.nombre,
        telefono=datos.telefono,
        direccion=datos.direccion,
        ciudad=datos.ciudad,
        zona=datos.zona
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    return cliente


from models.pedido import Pedido

def listar_clientes(db):

    clientes = db.query(Cliente).all()

    resultado = []

    for cliente in clientes:

        pedidos = (
            db.query(Pedido)
            .filter(
                Pedido.cliente_id == cliente.id
            )
            .all()
        )

        pedidos_validos = [
            p for p in pedidos
            if p.estado != "ANULADO"
        ]

        total_compras = sum(
            p.total
            for p in pedidos_validos
        )

        saldo_pendiente = sum(
            p.total
            for p in pedidos_validos
            if p.estado != "PAGADO"
        )

        resultado.append({
            "id": cliente.id,
            "nombre": cliente.nombre,
            "telefono": cliente.telefono,
            "direccion": cliente.direccion,
            "ciudad": cliente.ciudad or "",
            "zona": cliente.zona,
            "pedidos": len(pedidos_validos),
            "compras": total_compras,
            "saldo": saldo_pendiente
        })

    return resultado

def historial_cliente(db, nombre_cliente):

    cliente = (
        db.query(Cliente)
        .filter(
            Cliente.nombre.ilike(f"%{nombre_cliente}%")
        )
        .first()
    )

    if not cliente:
        return {
            "error": "Cliente no encontrado"
        }

    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.cliente_id == cliente.id
        )
        .order_by(Pedido.id.desc())
        .all()
    )

    pedidos_validos = [
        p for p in pedidos
        if p.estado != "ANULADO"
    ]

    total_facturado = sum(
        p.total
        for p in pedidos_validos
    )

    ultima_compra = (
        pedidos[0].fecha
        if pedidos else None
    )

    historial = []

    for pedido in pedidos:

        historial.append({
            "pedido": pedido.id,
            "estado": pedido.estado,
            "total": pedido.total,
            "fecha": pedido.fecha
        })

    return {
        "cliente": cliente.nombre,
        "telefono": cliente.telefono,
        "direccion": cliente.direccion,
        "pedidos": len(pedidos_validos),
        "facturado": total_facturado,
        "ultima_compra": ultima_compra,
        "historial": historial
    }

def actualizar_cliente(db, cliente_id, datos):

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        return {
            "error": "Cliente no encontrado"
        }

    cliente.nombre = datos.nombre
    cliente.telefono = datos.telefono
    cliente.direccion = datos.direccion
    cliente.ciudad = datos.ciudad
    cliente.zona = datos.zona

    db.commit()
    db.refresh(cliente)

    return cliente


def eliminar_cliente(db, cliente_id):

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        return {
            "error": "Cliente no encontrado"
        }

    db.delete(cliente)
    db.commit()

    return {
        "mensaje": "Cliente eliminado"
    }

from models.pedido import Pedido
from models.abono import Abono
from models.cliente import Cliente


def estado_cuenta_cliente(
    db,
    cliente_id
):

    cliente = (
        db.query(Cliente)
        .filter(
            Cliente.id == cliente_id
        )
        .first()
    )

    if not cliente:

        return {
            "error": "Cliente no encontrado"
        }

    pedidos = (
        db.query(Pedido)
        .filter(
            Pedido.cliente_id == cliente_id
        )
        .all()
    )

    abonos = (
        db.query(Abono)
        .filter(
            Abono.cliente_id == cliente_id
        )
        .all()
    )

    pedidos_validos = [
        p for p in pedidos
        if p.estado != "ANULADO"
    ]

    total_compras = sum(
        p.total
        for p in pedidos_validos
    )

    total_abonos = sum(
        a.valor
        for a in abonos
    )

    saldo = (
        total_compras -
        total_abonos
    )

    return {
        "cliente": cliente.nombre,
        "telefono": cliente.telefono,
        "direccion": cliente.direccion,

        "total_compras":
        total_compras,

        "total_abonos":
        total_abonos,

        "saldo":
        saldo,

        "pedidos":
        len(pedidos_validos)
    }