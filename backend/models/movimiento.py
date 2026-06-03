from sqlalchemy import Column, Integer, String
from database.database import Base

class Movimiento(Base):
    __tablename__ = "movimientos"

    id = Column(Integer, primary_key=True, index=True)

    producto_id = Column(Integer)

    tipo = Column(String)

    cantidad = Column(Integer)

    fecha = Column(String)
