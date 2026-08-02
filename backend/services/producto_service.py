from models.producto import Producto

def crear_producto(db, datos):
    producto = Producto(
        codigo=datos.codigo,
        nombre=datos.nombre,
        stock=datos.stock,
        stock_minimo=datos.stock_minimo,
        precio_ciudad=datos.precio_ciudad,
        precio_fuera=datos.precio_fuera,
        precio_especial=datos.precio_especial
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    return producto

def listar_productos(db):
    return db.query(Producto).all()

def actualizar_producto(db, producto_id, datos):

    producto = (
        db.query(Producto)
        .filter(Producto.id == producto_id)
        .first()
    )

    if not producto:
        return {"error": "Producto no encontrado"}

    producto.codigo = datos.codigo
    producto.nombre = datos.nombre
    producto.stock_minimo = datos.stock_minimo
    producto.precio_ciudad = datos.precio_ciudad
    producto.precio_fuera = datos.precio_fuera
    producto.precio_especial = datos.precio_especial

    db.commit()
    db.refresh(producto)

    return producto