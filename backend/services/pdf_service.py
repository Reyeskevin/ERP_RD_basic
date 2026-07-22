from reportlab.pdfgen import canvas


def generar_remision_pdf(
    ruta,
    pedido_id,
    cliente,
    producto,
    cantidad,
    precio,
    total,
    fecha
):

    pdf = canvas.Canvas(ruta)

    pdf.setTitle(f"Remision_{pedido_id}")

    pdf.drawString(50, 800, f"REMISION #{pedido_id}")

    pdf.drawString(50, 760, f"Cliente: {cliente}")
    pdf.drawString(50, 740, f"Producto: {producto}")

    pdf.drawString(50, 720, f"Cantidad: {cantidad}")

    pdf.drawString(50, 700, f"Precio Unitario: ${precio}")

    pdf.drawString(50, 680, f"Total: ${total}")

    pdf.drawString(50, 660, f"Fecha: {fecha}")

    pdf.save()

    return ruta