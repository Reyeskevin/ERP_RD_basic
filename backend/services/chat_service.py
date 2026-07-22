from models.chat import Chat


def guardar_contexto(
    db,
    usuario,
    pedido_id=None,
    cliente=None
):

    contexto = (
        db.query(Chat)
        .filter(Chat.usuario == usuario)
        .first()
    )

    if contexto:

        if pedido_id:
            contexto.ultimo_pedido = pedido_id

        if cliente:
            contexto.ultimo_cliente = cliente

    else:

        contexto = Chat(
            usuario=usuario,
            ultimo_pedido=pedido_id,
            ultimo_cliente=cliente
        )

        db.add(contexto)

    db.commit()


def obtener_contexto(
    db,
    usuario
):

    return (
        db.query(Chat)
        .filter(Chat.usuario == usuario)
        .first()
    )