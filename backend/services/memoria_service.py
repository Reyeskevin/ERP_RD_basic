from models.chat import Chat
from models.pedido import Pedido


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
