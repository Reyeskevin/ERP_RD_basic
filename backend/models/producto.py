from sqlalchemy import Column, Integer, String
from database.database import Base

class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String, unique=True)
    nombre = Column(String)
    stock = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=0)
