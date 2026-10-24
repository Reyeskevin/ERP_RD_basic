from typing import Optional

from pydantic import BaseModel

class ProductoCreate(BaseModel):
    codigo: str
    nombre: str
    stock: int
    stock_minimo: int
    precio_ciudad: float = 0
    precio_fuera: float = 0
    precio_especial: float = 0

class ProductoUpdate(BaseModel):
    codigo: str
    nombre: str
    stock_minimo: int
    precio_ciudad: float = 0
    precio_fuera: float = 0
    precio_especial: float = 0

class ProductoResponse(BaseModel):
    id: int
    codigo: str
    nombre: str
    stock: int
    stock_minimo: int
    precio_ciudad: float
    precio_fuera: float
    precio_especial: float

    class Config:
        from_attributes = True

class ClienteCreate(BaseModel):
    nombre: str
    telefono: str
    direccion: str
    ciudad: str = ""
    zona: str = "ciudad"


class ClienteResponse(BaseModel):
    id: int
    nombre: str
    telefono: str
    direccion: str
    ciudad: Optional[str] = ""
    zona: str

    class Config:
        from_attributes = True

class MovimientoCreate(BaseModel):
    producto_id: int
    tipo: str
    cantidad: int

class PedidoCreate(BaseModel):
    cliente_id: int
    producto_id: int
    cantidad: int

class ItemPedido(BaseModel):
    producto_id: int
    cantidad: int


class PedidoMultiCreate(BaseModel):
    cliente_id: int
    productos: list[ItemPedido]

