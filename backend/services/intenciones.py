def detectar_intencion(texto):

    texto = texto.lower()

    if any(p in texto for p in [
        "cotiza",
        "cotizacion",
        "cotización"
    ]):
        return "cotizacion"

    if any(p in texto for p in [
        "pedido",
        "comprar",
        "vende"
    ]):
        return "pedido"

    if any(p in texto for p in [
        "factura",
        "facturar"
    ]):
        return "factura"

    if any(p in texto for p in [
        "stock",
        "inventario",
        "existencias"
    ]):
        return "inventario"

    if any(p in texto for p in [
        "abono",
        "pago"
    ]):
        return "abono"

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
