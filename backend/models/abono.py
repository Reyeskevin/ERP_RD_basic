from sqlalchemy import Column, Integer, Float, String
from database.database import Base

class Abono(Base):

    __tablename__ = "abonos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    pedido_id = Column(Integer)

    cliente_id = Column(Integer)

    valor = Column(Float)

    fecha = Column(String)
    