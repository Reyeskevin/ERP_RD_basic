from datetime import datetime

from models.seguimiento import Seguimiento


def crear_seguimiento(
    db,
    cliente_id,
    tipo,
    observacion
):

    s = Seguimiento(
        cliente_id=cliente_id,
        fecha=str(datetime.now()),
        tipo=tipo,
        observacion=observacion
    )

    db.add(s)
    db.commit()

    return {
        "mensaje":"Seguimiento creado"
    }


def seguimientos_pendientes(db):

    return (
        db.query(Seguimiento)
        .filter(
            Seguimiento.estado=="PENDIENTE"
        )
        .all()
    )


def cerrar_seguimiento(db,id_seguimiento):

    s=(
        db.query(Seguimiento)
        .filter(Seguimiento.id==id_seguimiento)
        .first()
    )

    if s:

        s.estado="REALIZADO"

        db.commit()

    return {
        "mensaje":"Actualizado"
    }