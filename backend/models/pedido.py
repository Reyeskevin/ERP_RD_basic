from sqlalchemy import Column, Integer, String, Float
from database.database import Base

class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)

    cliente_id = Column(Integer)

    fecha = Column(String)

    estado = Column(String)

    total = Column(Float)

    # Datos de la remision: el descuento (en pesos) ya esta restado de
    # "total"; numero_remision es el consecutivo propio (desde 458).
    descuento = Column(Float, default=0)

    observaciones = Column(String)

    numero_remision = Column(Integer, unique=True)

    fecha_remision = Column(String)

