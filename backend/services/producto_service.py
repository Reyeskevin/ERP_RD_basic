from models.producto import Producto

def crear_producto(db, datos):
    producto = Producto(
        codigo=datos.codigo,
        nombre=datos.nombre,
        stock=datos.stock,
        stock_minimo=datos.stock_minimo
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    return producto

def listar_productos(db):
    return db.query(Producto).all()