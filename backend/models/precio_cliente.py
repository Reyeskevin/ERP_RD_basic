from sqlalchemy import Column, Integer, Float
from database.database import Base

class PrecioCliente(Base):
    __tablename__ = "precios_cliente"

    id = Column(Integer, primary_key=True, index=True)

    cliente_id = Column(Integer)

    producto_id = Column(Integer)

    precio = Column(Float)
