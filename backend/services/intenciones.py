def detectar_intencion(texto):

    texto = texto.lower()

    if any(p in texto for p in [
        "cotiza",
        "cotizacion",
        "cotización"
    ]):
        return "cotizacion"

    if any(p in texto for p in [
        "abono",
        "abonar",
        "pago"
    ]):
        return "abono"

    if any(p in texto for p in [
        "comprar",
        "vende",
        "vendele",
        "vender",
        "venta",
        "pedido para",
        "despachar",
        "agrega",
        "otro pedido",
        "nuevo pedido",
        "crear pedido",
        "mas camisetas",
        "mas blusas"
    ]):
        return "pedido"

    if any(p in texto for p in [
        "factura",
        "facturar",
        "remision",
        "remisión"
    ]):
        return "factura"

    if any(p in texto for p in [
        "stock",
        "inventario",
        "existencias"
    ]):
        return "inventario"

    if any(p in texto for p in [
        "cliente",
        "clientes"
    ]):
        return "cliente"

    if any(p in texto for p in [
        "ventas",
        "estadisticas",
        "dashboard"
    ]):
        return "analytics"

    return "ia"
