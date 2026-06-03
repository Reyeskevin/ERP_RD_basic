from sqlalchemy import Column, Integer, String, Float
from database.database import Base

class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)

    cliente_id = Column(Integer)

    fecha = Column(String)

    estado = Column(String)

    total = Column(Float)

