def precio_para_zona(producto, zona):
    if zona == "fuera":
        return producto.precio_fuera
    return producto.precio_ciudad
