from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session

from database.database import get_db

from services.seguimiento_service import *

router=APIRouter()


@router.post("/seguimiento/{cliente}/{tipo}")
def crear(

    cliente:int,
    tipo:str,
    observacion:str,
    db:Session=Depends(get_db)

):

    return crear_seguimiento(
        db,
        cliente,
        tipo,
        observacion
    )


@router.get("/seguimientos")

def pendientes(
    db:Session=Depends(get_db)
):

    return seguimientos_pendientes(db)


@router.put("/seguimiento/{id}")

def cerrar(
    id:int,
    db:Session=Depends(get_db)
):

    return cerrar_seguimiento(
        db,
        id
    )
