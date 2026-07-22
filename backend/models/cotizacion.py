from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Float
from sqlalchemy import String

from database.database import Base


class Cotizacion(Base):

    __tablename__ = "cotizaciones"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    cliente_id = Column(Integer)

    producto_id = Column(Integer)

    cantidad = Column(Integer)

    precio_unitario = Column(Float)

    descuento = Column(Float)

    total = Column(Float)

    fecha = Column(String)

    estado = Column(String)
    