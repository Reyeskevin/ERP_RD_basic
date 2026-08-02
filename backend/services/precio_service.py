def precio_para_zona(producto, zona):
    if zona == "fuera":
        return producto.precio_fuera
    if zona == "especial":
        return producto.precio_especial
    return producto.precio_ciudad
