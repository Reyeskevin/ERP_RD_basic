from pydantic import BaseModel

class ProductoCreate(BaseModel):
    codigo: str
    nombre: str
    stock: int
    stock_minimo: int

class ProductoResponse(BaseModel):
    id: int
    codigo: str
    nombre: str
    stock: int
    stock_minimo: int

    class Config:
        from_attributes = True
    
class ClienteCreate(BaseModel):
    nombre: str
    telefono: str
    direccion: str


class ClienteResponse(BaseModel):
    id: int
    nombre: str
    telefono: str
    direccion: str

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

class PrecioClienteCreate(BaseModel):
    cliente_id: int
    producto_id: int
    precio: float

class ItemPedido(BaseModel):
    producto_id: int
    cantidad: int


class PedidoMultiCreate(BaseModel):
    cliente_id: int
    productos: list[ItemPedido]

