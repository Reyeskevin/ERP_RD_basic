def descuento_recomendado(
    compras_historicas,
    cantidad
):

    descuento = 0

    if cantidad >= 30:
        descuento += 5

    if cantidad >= 50:
        descuento += 3

    if compras_historicas >= 5000000:
        descuento += 2

    if descuento > 15:
        descuento = 15

    return descuento