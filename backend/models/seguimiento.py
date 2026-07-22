# backend/models/seguimiento.py

from sqlalchemy import Column, Integer, String
from database.database import Base

class Seguimiento(Base):

    __tablename__ = "seguimientos"

    id = Column(Integer, primary_key=True)

    cliente_id = Column(Integer)

    fecha = Column(String)

    tipo = Column(String)

    observacion = Column(String)

    estado = Column(String, default="PENDIENTE")
    