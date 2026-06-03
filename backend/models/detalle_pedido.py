from sqlalchemy import Column, Integer, Float
from database.database import Base

class DetallePedido(Base):
    __tablename__ = "detalle_pedidos"

    id = Column(Integer, primary_key=True, index=True)

    pedido_id = Column(Integer)

    producto_id = Column(Integer)

    cantidad = Column(Integer)

    precio_unitario = Column(Float)
