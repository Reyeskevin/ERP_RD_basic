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