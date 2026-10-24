from sqlalchemy import Column, Integer, String
from database.database import Base

class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    telefono = Column(String)
    direccion = Column(String)
    ciudad = Column(String, default="")
    zona = Column(String, default="ciudad")  # "ciudad" (dentro de Bogota) o "fuera"
