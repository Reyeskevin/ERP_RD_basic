from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

from config import LOGO_PATH, FACTURAS_DIR
from models.pedido import Pedido
from models.cliente import Cliente
from models.detalle_pedido import DetallePedido
from models.producto import Producto


def generar_factura_desde_pedido(db, pedido_id):

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {
            "error": "Pedido no encontrado"
        }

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

    ruta = str(FACTURAS_DIR / f"FAC-{pedido.id:06d}.pdf")

    subtotal = pedido.total
    iva = subtotal * 0.19
    total = subtotal + iva

    generar_factura_profesional(
        ruta=ruta,
        numero=f"FAC-{pedido.id:06d}",
        cliente=cliente.nombre,
        direccion=cliente.direccion,
        telefono=cliente.telefono,
        productos=productos,
        subtotal=subtotal,
        iva=iva,
        total=total
    )

    return {
        "mensaje": "Factura generada",
        "archivo": ruta
    }


def generar_factura_profesional(
    ruta,
    numero,
    cliente,
    direccion,
    telefono,
    productos,
    subtotal,
    iva,
    total
):

    pdf = canvas.Canvas(ruta)

    # =========================
    # MEDIDAS
    # =========================

    ancho = 595
    alto = 842

    # =========================
    # LOGO
    # =========================

    try:

        logo = ImageReader(str(LOGO_PATH))

        pdf.drawImage(
            logo,
            35,
            760,
            width=60,
            height=60,
            preserveAspectRatio=True
        )

    except:
        pass

    # =========================
    # EMPRESA
    # =========================

    pdf.setFont(
        "Helvetica-Bold",
        12
    )

    pdf.drawString(
        110,
        805,
        "RD BASIC"
    )

    pdf.setFont(
        "Helvetica",
        8
    )

    pdf.drawString(
        110,
        792,
        "NIT: 67001351-9"
    )

    pdf.drawString(
        110,
        780,
        "Calle 48L Sur #5D-12 Bogota"
    )

    pdf.drawString(
        110,
        768,
        "3213069560"
    )

    pdf.drawString(
        110,
        756,
        "rdbasic4@gmail.com"
    )

    # =========================
    # FACTURA
    # =========================

    pdf.setFont(
        "Helvetica-Bold",
        18
    )

    pdf.drawRightString(
        560,
        800,
        "FACTURA"
    )

    pdf.setFont(
        "Helvetica-Bold",
        12
    )

    pdf.drawRightString(
        560,
        780,
        numero
    )

    # =========================
    # CLIENTE
    # =========================

    pdf.rect(
        35,
        700,
        525,
        45
    )

    pdf.setFont(
        "Helvetica",
        8
    )

    pdf.drawString(
        45,
        728,
        f"Cliente: {cliente}"
    )

    pdf.drawString(
        250,
        728,
        f"Tel: {telefono}"
    )

    pdf.drawString(
        45,
        714,
        f"Direccion: {direccion}"
    )

    pdf.drawString(
        45,
        702,
        "Condicion de pago: Credito 30 dias"
    )

    # =========================
    # TABLA
    # =========================

    inicio_y = 660

    fila_altura = 16

    alto_tabla = 360

    pdf.setFillColor(
        colors.lightgrey
    )

    pdf.rect(
        35,
        inicio_y,
        525,
        20,
        fill=1
    )

    pdf.setFillColor(
        colors.black
    )

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawString(45, inicio_y + 6, "COD")
    pdf.drawString(100, inicio_y + 6, "PRODUCTO")
    pdf.drawString(350, inicio_y + 6, "CANT")
    pdf.drawString(430, inicio_y + 6, "VALOR")
    pdf.drawString(500, inicio_y + 6, "TOTAL")

    pdf.rect(
        35,
        inicio_y - alto_tabla,
        525,
        alto_tabla + 20
    )

    pdf.line(
        90,
        inicio_y - alto_tabla,
        90,
        inicio_y + 20
    )

    pdf.line(
        340,
        inicio_y - alto_tabla,
        340,
        inicio_y + 20
    )

    pdf.line(
        410,
        inicio_y - alto_tabla,
        410,
        inicio_y + 20
    )

    pdf.line(
        490,
        inicio_y - alto_tabla,
        490,
        inicio_y + 20
    )

    y = inicio_y - fila_altura

    pdf.setFont(
        "Helvetica",
        8
    )

    for item in productos:

        subtotal_item = (
            item["cantidad"] *
            item["precio"]
        )

        pdf.drawString(
            45,
            y,
            str(item["codigo"])
        )

        pdf.drawString(
            100,
            y,
            item["nombre"]
        )

        pdf.drawString(
            360,
            y,
            str(item["cantidad"])
        )

        pdf.drawString(
            420,
            y,
            f"${item['precio']:,.0f}"
        )

        pdf.drawString(
            500,
            y,
            f"${subtotal_item:,.0f}"
        )

        pdf.line(
            35,
            y - 5,
            560,
            y - 5
        )

        y -= fila_altura

    while y > (inicio_y - alto_tabla):

        pdf.line(
            35,
            y - 5,
            560,
            y - 5
        )

        y -= fila_altura

    cantidad_prendas = sum(
    item["cantidad"]
    for item in productos
)
    pdf.rect(
    35,
    150,
    215,
    35
)

    pdf.setFont(
    "Helvetica-Bold",
    8
)

    pdf.drawString(
    50,
    165,
    "Cantidad de prendas:"
)

    pdf.drawRightString(
    230,
    165,
    str(cantidad_prendas)
)

    # =========================
    # TOTALES
    # =========================

    pdf.rect(
    390,
    145,
    170,
    55
)

    pdf.setFont(
    "Helvetica-Bold",
    9
)

    pdf.drawRightString(
    545,
    185,
    f"SUBTOTAL: ${subtotal:,.0f}"
)

    pdf.drawRightString(
    545,
    168,
    f"IVA: ${iva:,.0f}"
)

    pdf.drawRightString(
        545,
        151,
        f"TOTAL: ${total:,.0f}"
    )

    # =========================
    # FIRMA
    # =========================

    pdf.rect(
        35,
        75,
        220,
        50
    )

    pdf.setFont(
        "Helvetica",
        8
    )

    pdf.drawString(
        45,
        108,
        "RECIBIDO CONFORME"
        )   

    pdf.line(
        55,
        92,
        235,
        92
        )

    pdf.drawString(
        55,
        80,
        "Firma y sello"
        )

    # =========================
    # PIE
    # =========================

    pdf.setFont(
        "Helvetica-Oblique",
        8
    )

    pdf.drawCentredString(
        297,
        50,
        "Todo lo que hagan, haganlo en nombre de Dios"
    )

    pdf.save()

    return ruta