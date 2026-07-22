from sqlalchemy import Column, Integer, String
from database.database import Base

class Chat(Base):

    __tablename__ = "chat"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    usuario = Column(String)

    pregunta = Column(String)

    respuesta = Column(String)

    ultimo_pedido = Column(Integer)

    ultimo_cliente = Column(String)