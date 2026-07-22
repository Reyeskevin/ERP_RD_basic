from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

from config import LOGO_PATH, REMISIONES_DIR
from models.pedido import Pedido
from models.cliente import Cliente
from models.detalle_pedido import DetallePedido
from models.producto import Producto


def generar_remision_desde_pedido(db, pedido_id):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {"error": "Pedido no encontrado"}

    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == pedido.cliente_id)
        .first()
    )

    detalles = (
        db.query(DetallePedido)
        .filter(DetallePedido.pedido_id == pedido.id)
        .all()
    )

    productos = []

    for detalle in detalles:

        producto = (
            db.query(Producto)
            .filter(Producto.id == detalle.producto_id)
            .first()
        )

        productos.append({
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "cantidad": detalle.cantidad,
            "precio": detalle.precio_unitario
        })

    numero = f"REM-{pedido.id:06d}"

    ruta = str(REMISIONES_DIR / f"{numero}.pdf")

    generar_remision_profesional(
        ruta=ruta,
        numero=numero,
        cliente=cliente.nombre,
        direccion=cliente.direccion,
        telefono=cliente.telefono,
        productos=productos,
        total=pedido.total
    )

    return {
        "mensaje": "Remision generada",
        "archivo": ruta
    }


def generar_remision_profesional(
    ruta,
    numero,
    cliente,
    direccion,
    telefono,
    productos,
    total
):

    pdf = canvas.Canvas(ruta)

    # ==================================
    # TAMAÑO CARTA
    # ==================================

    ancho = 595
    alto = 842

    # ==================================
    # LOGO
    # ==================================

    try:

        logo = ImageReader(str(LOGO_PATH))

        pdf.drawImage(
            logo,
            30,
            755,
            width=55,
            height=55,
            preserveAspectRatio=True,
            mask="auto"
        )

    except:
        pass

    # ==================================
    # EMPRESA
    # ==================================

    pdf.setFont(
        "Helvetica-Bold",
        14
    )

    pdf.drawString(
        95,
        805,
        "RD BASIC"
    )

    pdf.setFont(
        "Helvetica",
        8
    )

    pdf.drawString(
        95,
        790,
        "NIT: 67001351-9"
    )

    pdf.drawString(
        95,
        777,
        "Calle 48L Sur #5D-12 Bogotá"
    )

    pdf.drawString(
        95,
        764,
        "3213069560"
    )

    pdf.drawString(
        95,
        751,
        "rdbasic4@gmail.com"
    )

    # ==================================
    # TITULO
    # ==================================

    pdf.setFont(
        "Helvetica-Bold",
        18
    )

    pdf.drawRightString(
        550,
        805,
        "REMISION"
    )

    pdf.setFont(
        "Helvetica-Bold",
        12
    )

    pdf.drawRightString(
        550,
        780,
        numero
    )

    # ==================================
    # DATOS CLIENTE
    # ==================================

    pdf.rect(
        30,
        690,
        525,
        45
    )

    pdf.setFont(
        "Helvetica",
        7
    )

    pdf.drawString(
        40,
        722,
        f"Cliente: {cliente}"
    )

    pdf.drawString(
        240,
        722,
        f"Tel: {telefono}"
    )

    pdf.drawString(
        40,
        710,
        f"Direccion: {direccion}"
    )

    pdf.drawString(
        40,
        698,
        "Condicion de pago: Credito 30 dias"
    )

    # ==================================
    # TABLA PRODUCTOS
    # ==================================

    tabla_x = 30
    tabla_y = 360

    ancho_tabla = 525
    alto_tabla = 320

    columnas = [
        60,   # COD
        220,  # PRODUCTO
        80,   # CANT
        80,   # VALOR
        85    # TOTAL
    ]

    pdf.rect(
        tabla_x,
        tabla_y,
        ancho_tabla,
        alto_tabla
    )

    # ==================================
    # ENCABEZADO TABLA
    # ==================================

    pdf.setFillColor(
        colors.lightgrey
    )

    pdf.rect(
        tabla_x,
        tabla_y + alto_tabla - 25,
        ancho_tabla,
        25,
        fill=1
    )

    pdf.setFillColor(
        colors.black
    )

    # ==================================
    # LINEAS VERTICALES
    # ==================================

    x = tabla_x

    for ancho_columna in columnas[:-1]:

        x += ancho_columna

        pdf.line(
            x,
            tabla_y,
            x,
            tabla_y + alto_tabla
        )

    # ==================================
    # FILAS
    # ==================================

    fila_altura = 16

    y = tabla_y+25


    while y <= tabla_y + alto_tabla:

        pdf.line(
            tabla_x,
            y,
            tabla_x + ancho_tabla,
            y
        )

        y += fila_altura

    # ==================================
    # TITULOS
    # ==================================

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawCentredString(
        tabla_x + 30,
        tabla_y + alto_tabla - 17,
        "COD"
    )

    pdf.drawCentredString(
        tabla_x + 170,
        tabla_y + alto_tabla - 17,
        "PRODUCTO"
    )

    pdf.drawCentredString(
        tabla_x + 320,
        tabla_y + alto_tabla - 17,
        "CANT"
    )

    pdf.drawCentredString(
        tabla_x + 400,
        tabla_y + alto_tabla - 17,
        "VALOR"
    )

    pdf.drawCentredString(
        tabla_x + 485,
        tabla_y + alto_tabla - 17,
        "TOTAL"
    )

    # ==================================
    # PRODUCTOS
    # ==================================

    pdf.setFont(
        "Helvetica",
        8
    )

    y_producto = tabla_y + alto_tabla - 35

    for item in productos:

        subtotal = (
            item["cantidad"] *
            item["precio"]
        )

        pdf.drawCentredString(
            tabla_x + 30,
            y_producto,
            str(item["codigo"])
        )

        pdf.drawString(
            tabla_x + 70,
            y_producto,
            item["nombre"]
        )

        pdf.drawCentredString(
            tabla_x + 320,
            y_producto,
            str(item["cantidad"])
        )

        pdf.drawRightString(
            tabla_x + 400,
            y_producto,
            f"${item['precio']:,.0f}"
        )

        pdf.drawRightString(
            tabla_x + 500,
            y_producto,
            f"${subtotal:,.0f}"
        )

        y_producto -= 30

    # ==================================
    # CANTIDAD PRENDAS
    # ==================================

    cantidad_prendas = sum(
        item["cantidad"]
        for item in productos
    )

    pdf.rect(
        30,
        190,
        200,
        35
    )

    pdf.setFont(
        "Helvetica-Bold",
        10
    )

    pdf.drawString(
        45,
        200,
        "Cantidad de prendas:"
    )

    pdf.drawRightString(
        200,
        200,
        str(cantidad_prendas)
    )

    # ==================================
    # TOTAL
    # ==================================

    pdf.rect(
        390,
        195,
        165,
        40
    )

    pdf.setFont(
        "Helvetica-Bold",
        16
    )

    pdf.drawString(
        410,
        210,
        "TOTAL:"
    )

    pdf.drawRightString(
        540,
        210,
        f"${total:,.0f}"
    )


# ==================================
# RECIBIDO CONFORME
# ==================================

    pdf.rect(
        30,
        120,
        220,
        50
    )

    pdf.setFont(
        "Helvetica",
        8
    )

    pdf.drawString(
        40,
        155,
        "RECIBIDO CONFORME"
    )

    pdf.line(
        45,
        135,
        230,
        135
    )

    pdf.drawString(
        45,
        125,
        "Firma y sello"
    )

    # ==================================
    # PIE
    # ==================================

    pdf.setFont(
        "Helvetica-Oblique",
        12
    )

    pdf.drawCentredString(
        297,
        70,
        "Todo lo que hagan, háganlo en nombre de Dios"
    )

    pdf.save()

    return ruta