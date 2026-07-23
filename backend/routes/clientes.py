from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db

from models.schemas import ClienteCreate

from services.cliente_service import (
    crear_cliente,
    listar_clientes,
    historial_cliente,
    eliminar_cliente,
    estado_cuenta_cliente,
    actualizar_cliente

)

router = APIRouter()


@router.post("/clientes")
def nuevo_cliente(
    cliente: ClienteCreate,
    db: Session = Depends(get_db)
):
    return crear_cliente(db, cliente)


@router.get("/clientes")
def obtener_clientes(
    db: Session = Depends(get_db)
):
    return listar_clientes(db)

@router.get("/clientes/historial/{nombre}")
def obtener_historial_cliente(
    nombre: str,
    db: Session = Depends(get_db)
):
    return historial_cliente(
        db,
        nombre
    )


@router.put("/clientes/{cliente_id}")
def editar_cliente(
    cliente_id: int,
    cliente: ClienteCreate,
    db: Session = Depends(get_db)
):
    return actualizar_cliente(
        db,
        cliente_id,
        cliente
    )


@router.delete("/clientes/{cliente_id}")
def borrar_cliente(
    cliente_id: int,
    db: Session = Depends(get_db)
):
    return eliminar_cliente(
        db,
        cliente_id
    )

@router.get(
    "/clientes/estado/{cliente_id}"
)
def obtener_estado_cuenta(
    cliente_id: int,
    db: Session = Depends(get_db)
):

    return estado_cuenta_cliente(
        db,
        cliente_id
    )