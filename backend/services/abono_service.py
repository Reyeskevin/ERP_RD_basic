from datetime import datetime

from models.abono import Abono
from models.pedido import Pedido


def registrar_abono(
    db,
    pedido_id,
    valor
):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {
            "error": "Pedido no encontrado"
        }

    abono = Abono(
        pedido_id=pedido.id,
        cliente_id=pedido.cliente_id,
        valor=valor,
        fecha=str(datetime.now())
    )

    db.add(abono)

    total_abonos = valor

    anteriores = (
        db.query(Abono)
        .filter(
            Abono.pedido_id == pedido.id
        )
        .all()
    )

    total_abonos += sum(
        a.valor
        for a in anteriores
    )

    if total_abonos >= pedido.total:

        pedido.estado = "PAGADO"

    db.commit()

    return {
        "mensaje": "Abono registrado"
    }

from models.cliente import Cliente


def obtener_abonos_cliente(
    db,
    cliente_id
):

    abonos = (
        db.query(Abono)
        .filter(
            Abono.cliente_id == cliente_id
        )
        .order_by(
            Abono.id.desc()
        )
        .all()
    )

    return [
        {
            "id": a.id,
            "pedido_id": a.pedido_id,
            "valor": a.valor,
            "fecha": a.fecha
        }
        for a in abonos
    ]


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

    total_compras = sum(
        p.total
        for p in pedidos
        if p.estado != "ANULADO"
    )

    abonos = (
        db.query(Abono)
        .filter(
            Abono.cliente_id == cliente_id
        )
        .all()
    )

    total_abonos = sum(
        a.valor
        for a in abonos
    )

    return {
        "cliente": cliente.nombre,
        "compras": total_compras,
        "abonos": total_abonos,
        "saldo": total_compras - total_abonos
    }