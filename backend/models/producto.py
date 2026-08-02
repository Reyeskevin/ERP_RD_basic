from sqlalchemy import Column, Float, Integer, String
from database.database import Base

class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True)
    nombre = Column(String)
    stock = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=0)
    precio_ciudad = Column(Float, default=0)
    precio_fuera = Column(Float, default=0)
    precio_especial = Column(Float, default=0)
