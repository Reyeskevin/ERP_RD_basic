from datetime import datetime, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from sqlalchemy import func

from config import (
    LOGO_PATH,
    REMISION_DIAS_CREDITO,
    REMISION_NUMERO_INICIAL,
    REMISIONES_DIR,
)
from models.abono import Abono
from models.cliente import Cliente
from models.detalle_pedido import DetallePedido
from models.pedido import Pedido
from models.producto import Producto


EMPRESA = {
    "nombre": "RD BASIC",
    "nit": "NIT: 67001351-9",
    "direccion": "Calle 48L Sur #5D-12 Bogotá",
    "telefono": "3213069560",
    "correo": "rdbasic4@gmail.com",
}

CONDICIONES_PAGO = f"Crédito a {REMISION_DIAS_CREDITO} días"

# Texto fijo que va en el bloque de observaciones de toda remision.
# Cada renglon es una lista de (texto, negrilla).
NOTA_REMISION = [
    [("Después de 15 días de recibida la mercancía no se acepta ningún "
      "tipo de devoluciones.", False)],
    [("Para realizar el pago de su factura a los siguientes números:",
      False)],
    [("BANCOLOMBIA ahorros No. ", False),
     ("912-578-239-25", True),
     (" a nombre de Norbery Duque", False)],
    [("LLAVE BRE-B: ", False),
     ("@3213069560", True),
     (" a nombre de Jose Albeiro Reyes", False)],
]

# Ciudad por defecto cuando el cliente no la tiene registrada
CIUDAD_POR_ZONA = {
    "ciudad": "Bogotá",
}


# =====================================================================
# DATOS
# =====================================================================

def _siguiente_numero(db):

    ultimo = db.query(func.max(Pedido.numero_remision)).scalar()

    if ultimo is None:
        return REMISION_NUMERO_INICIAL

    return ultimo + 1


def nombre_archivo_remision(numero):
    return f"REM-{numero}.pdf"


def generar_remision_desde_pedido(
    db,
    pedido_id,
    descuento=None,
    observaciones=None,
    porcentaje=False
):
    """Genera (o regenera) la remision del pedido. El descuento (en
    pesos, o en % del subtotal si porcentaje=True) se resta del total del
    pedido; si no se envia se conserva el que ya tenga (0 por defecto)."""

    pedido = (
        db.query(Pedido)
        .filter(Pedido.id == pedido_id)
        .first()
    )

    if not pedido:
        return {"error": "Pedido no encontrado"}

    if pedido.estado == "ANULADO":
        return {"error": "El pedido está anulado"}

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

    productos_por_id = {
        p.id: p
        for p in db.query(Producto).filter(
            Producto.id.in_([d.producto_id for d in detalles])
        )
    }

    lineas = []

    for detalle in detalles:

        producto = productos_por_id.get(detalle.producto_id)

        lineas.append({
            "codigo": producto.codigo if producto else "",
            "nombre": producto.nombre if producto else "Producto eliminado",
            "cantidad": detalle.cantidad,
            "precio": detalle.precio_unitario,
            "total": detalle.cantidad * detalle.precio_unitario,
        })

    subtotal = sum(linea["total"] for linea in lineas)

    if descuento is None:
        descuento = pedido.descuento or 0
    elif porcentaje:
        if not 0 <= descuento <= 100:
            return {"error": "El porcentaje debe estar entre 0 y 100"}
        descuento = subtotal * descuento / 100

    descuento = round(float(descuento))

    if descuento < 0:
        return {"error": "El descuento no puede ser negativo"}

    if descuento > subtotal:
        return {"error": "El descuento supera el subtotal del pedido"}

    total = subtotal - descuento

    pedido.descuento = descuento
    pedido.total = total

    if observaciones is not None:
        pedido.observaciones = observaciones.strip()

    if pedido.numero_remision is None:
        pedido.numero_remision = _siguiente_numero(db)
        pedido.fecha_remision = datetime.now().strftime("%Y-%m-%d")

    # Si el descuento deja el pedido cubierto por los abonos, queda pagado
    total_abonos = (
        db.query(func.coalesce(func.sum(Abono.valor), 0))
        .filter(Abono.pedido_id == pedido.id)
        .scalar()
    )

    if total_abonos and total_abonos >= total and pedido.estado != "PAGADO":
        pedido.estado = "PAGADO"

    db.commit()

    fecha = datetime.strptime(pedido.fecha_remision, "%Y-%m-%d")

    archivo = nombre_archivo_remision(pedido.numero_remision)

    ruta = str(REMISIONES_DIR / archivo)

    dibujar_remision(
        ruta=ruta,
        numero=pedido.numero_remision,
        pedido_id=pedido.id,
        fecha=fecha,
        vencimiento=fecha + timedelta(days=REMISION_DIAS_CREDITO),
        cliente={
            "nombre": cliente.nombre if cliente else "",
            "direccion": cliente.direccion if cliente else "",
            "ciudad": (
                cliente.ciudad or CIUDAD_POR_ZONA.get(cliente.zona, "")
            ) if cliente else "",
            "telefono": cliente.telefono if cliente else "",
        },
        lineas=lineas,
        subtotal=subtotal,
        descuento=descuento,
        total=total,
        observaciones=pedido.observaciones or "",
    )

    return {
        "mensaje": f"Remisión {pedido.numero_remision} generada",
        "numero": pedido.numero_remision,
        "archivo": ruta,
        "nombre_archivo": archivo,
        "subtotal": subtotal,
        "descuento": descuento,
        "total": total,
    }


def listar_remisiones(db):

    filas = (
        db.query(Pedido, Cliente)
        .outerjoin(Cliente, Cliente.id == Pedido.cliente_id)
        .filter(Pedido.numero_remision.isnot(None))
        .order_by(Pedido.numero_remision.desc())
        .all()
    )

    abonado_por_pedido = dict(
        db.query(Abono.pedido_id, func.sum(Abono.valor))
        .group_by(Abono.pedido_id)
        .all()
    )

    def saldo(pedido):
        if pedido.estado in ("PAGADO", "ANULADO"):
            return 0
        return max(
            (pedido.total or 0) - (abonado_por_pedido.get(pedido.id) or 0), 0
        )

    return [
        {
            "numero": pedido.numero_remision,
            "pedido_id": pedido.id,
            "cliente_id": pedido.cliente_id,
            "cliente": cliente.nombre if cliente else "",
            "fecha": pedido.fecha_remision,
            "total": pedido.total,
            "estado": pedido.estado,
            "abonado": abonado_por_pedido.get(pedido.id) or 0,
            "saldo": saldo(pedido),
            "nombre_archivo": nombre_archivo_remision(pedido.numero_remision),
        }
        for pedido, cliente in filas
    ]


# =====================================================================
# PDF (tamaño carta)
# =====================================================================

ANCHO, ALTO = letter

MARGEN = 36
IZQ = MARGEN
DER = ANCHO - MARGEN

ALTO_FILA = 13

# Columnas de la tabla: (titulo, x inicial, x final, alineacion)
COLUMNAS = [
    ("REFERENCIA", IZQ, 112, "izq"),
    ("DESCRIPCIÓN", 112, 362, "izq"),
    ("CANTIDAD", 362, 420, "centro"),
    ("VR. UNITARIO", 420, 500, "der"),
    ("VR. TOTAL", 500, DER, "der"),
]

Y_TABLA = 622           # borde superior del encabezado de la tabla
ALTO_ENCABEZADO = 16
Y_FIN_TABLA_ULTIMA = 238  # en la ultima pagina va el bloque de totales
Y_FIN_TABLA_OTRAS = 70

FILAS_ULTIMA = int(
    (Y_TABLA - ALTO_ENCABEZADO - Y_FIN_TABLA_ULTIMA) / ALTO_FILA
)
FILAS_OTRAS = int(
    (Y_TABLA - ALTO_ENCABEZADO - Y_FIN_TABLA_OTRAS) / ALTO_FILA
)

GRIS = colors.HexColor("#E6E6E6")


def _pesos(valor):
    return f"${valor:,.0f}".replace(",", ".")


def _ajustar(texto, fuente, tamano, ancho):
    """Recorta el texto con '...' para que quepa en el ancho dado."""
    texto = " ".join(str(texto or "").split())
    if stringWidth(texto, fuente, tamano) <= ancho:
        return texto
    while texto and stringWidth(texto + "...", fuente, tamano) > ancho:
        texto = texto[:-1]
    return texto + "..."


def _paginar(lineas):

    paginas = []
    resto = list(lineas)

    while len(resto) > FILAS_ULTIMA:
        paginas.append(resto[:FILAS_OTRAS])
        resto = resto[FILAS_OTRAS:]

    paginas.append(resto)

    return paginas


def _encabezado(pdf, numero):

    try:
        logo = ImageReader(str(LOGO_PATH))
        pdf.drawImage(
            logo, IZQ, 702,
            width=60, height=60,
            preserveAspectRatio=True, mask="auto"
        )
    except Exception:
        pass

    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(106, 750, EMPRESA["nombre"])

    pdf.setFont("Helvetica", 8)
    y = 738
    for clave in ("nit", "direccion", "telefono", "correo"):
        pdf.drawString(106, y, EMPRESA[clave])
        y -= 10

    # Recuadro del numero
    pdf.setLineWidth(1)
    pdf.roundRect(392, 714, DER - 392, 46, 4)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(402, 742, "REMISIÓN NRO")
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawRightString(DER - 10, 721, str(numero))


def _celda(pdf, x, y, ancho, alto, titulo, valor, tamano_valor=9,
           negrilla=False):

    fuente = "Helvetica-Bold" if negrilla else "Helvetica"

    pdf.rect(x, y, ancho, alto)
    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawCentredString(x + ancho / 2, y + alto - 8, titulo)
    pdf.setFont(fuente, tamano_valor)
    pdf.drawCentredString(
        x + ancho / 2, y + 5,
        _ajustar(valor, fuente, tamano_valor, ancho - 6)
    )


def _datos_cliente(pdf, cliente, fecha, vencimiento, pedido_id):

    alto = 62
    y = 634

    # Bloque del cliente
    ancho_cliente = 336
    pdf.roundRect(IZQ, y, ancho_cliente, alto, 4)

    filas = [
        ("SEÑOR(ES):", cliente["nombre"]),
        ("DIRECCIÓN:", cliente["direccion"]),
        ("CIUDAD:", cliente["ciudad"]),
        ("TELÉFONO:", cliente["telefono"]),
    ]

    yy = y + alto - 13
    for etiqueta, valor in filas:
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawString(IZQ + 8, yy, etiqueta)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(
            IZQ + 70, yy,
            _ajustar(valor, "Helvetica", 8, ancho_cliente - 78)
        )
        yy -= 14

    # Cuadricula de fechas y condiciones
    x = IZQ + ancho_cliente + 8
    ancho = DER - x
    tercio = ancho / 3
    mitad = alto / 2

    formato = "%d / %m / %Y"
    _celda(pdf, x, y + mitad, tercio, mitad,
           "FECHA", fecha.strftime(formato))
    _celda(pdf, x + tercio, y + mitad, tercio, mitad,
           "FECHA VENCIMIENTO", vencimiento.strftime(formato))
    _celda(pdf, x + 2 * tercio, y + mitad, tercio, mitad,
           "PEDIDO Nº", str(pedido_id))
    _celda(pdf, x, y, ancho, mitad,
           "CONDICIONES DE PAGO", CONDICIONES_PAGO, tamano_valor=10,
           negrilla=True)


def _tabla(pdf, lineas, y_fin, continua):

    # Encabezado
    y_enc = Y_TABLA - ALTO_ENCABEZADO
    pdf.setFillColor(GRIS)
    pdf.rect(IZQ, y_enc, DER - IZQ, ALTO_ENCABEZADO, fill=1, stroke=0)
    pdf.setFillColor(colors.black)
    pdf.rect(IZQ, y_enc, DER - IZQ, ALTO_ENCABEZADO)

    pdf.setFont("Helvetica-Bold", 7.5)
    for titulo, x0, x1, _ in COLUMNAS:
        pdf.drawCentredString((x0 + x1) / 2, y_enc + 5, titulo)

    # Cuerpo: marco y separadores verticales, sin lineas horizontales
    pdf.rect(IZQ, y_fin, DER - IZQ, y_enc - y_fin)
    for _, x0, _, _ in COLUMNAS[1:]:
        pdf.line(x0, y_fin, x0, Y_TABLA)

    pdf.setFont("Helvetica", 8)
    y = y_enc - ALTO_FILA + 3

    for linea in lineas:

        valores = [
            linea["codigo"],
            linea["nombre"],
            str(linea["cantidad"]),
            _pesos(linea["precio"]),
            _pesos(linea["total"]),
        ]

        for valor, (_, x0, x1, alineacion) in zip(valores, COLUMNAS):
            texto = _ajustar(valor, "Helvetica", 8, x1 - x0 - 8)
            if alineacion == "izq":
                pdf.drawString(x0 + 4, y, texto)
            elif alineacion == "der":
                pdf.drawRightString(x1 - 4, y, texto)
            else:
                pdf.drawCentredString((x0 + x1) / 2, y, texto)

        y -= ALTO_FILA

    if continua:
        pdf.setFont("Helvetica-Oblique", 8)
        pdf.drawRightString(DER, y_fin - 12, "Continúa en la siguiente página")


def _cierre(pdf, unidades, subtotal, descuento, total, observaciones):

    # Observaciones
    y_obs = 150
    alto_obs = 80
    pdf.rect(IZQ, y_obs, DER - IZQ, alto_obs)
    pdf.setFont("Helvetica-Bold", 7.5)
    pdf.drawString(IZQ + 6, y_obs + alto_obs - 10, "OBSERVACIONES")

    ancho_texto = DER - IZQ - 12
    yy = y_obs + alto_obs - 21

    # Observaciones del pedido (hasta 2 renglones)
    pdf.setFont("Helvetica", 8)
    for renglon in simpleSplit(
        observaciones, "Helvetica", 8, ancho_texto
    )[:2]:
        pdf.drawString(IZQ + 6, yy, renglon)
        yy -= 9.5

    # Nota fija: devoluciones y medios de pago
    yy = y_obs + 6 + 9 * (len(NOTA_REMISION) - 1)
    for segmentos in NOTA_REMISION:
        x = IZQ + 6
        for texto, negrilla in segmentos:
            fuente = "Helvetica-Bold" if negrilla else "Helvetica"
            pdf.setFont(fuente, 7.5)
            pdf.drawString(x, yy, texto)
            x += stringWidth(texto, fuente, 7.5)
        yy -= 9

    # Franja de contacto
    y_franja = 132
    pdf.rect(IZQ, y_franja, DER - IZQ, 16)
    pdf.setFont("Helvetica-Bold", 8.5)
    pdf.drawCentredString(
        (IZQ + DER) / 2, y_franja + 5,
        "Si requiere mayor información comunicarse al celular "
        f"{EMPRESA['telefono']}"
    )

    # Totales (derecha)
    x_tot = 400
    alto_tot = 22
    y = y_franja - 6 - alto_tot
    filas_totales = [
        ("SUBTOTAL", _pesos(subtotal), False),
        ("DESCUENTO", _pesos(descuento), False),
        ("TOTAL", _pesos(total), True),
    ]
    for etiqueta, valor, resaltar in filas_totales:
        if resaltar:
            pdf.setFillColor(GRIS)
            pdf.rect(x_tot, y, DER - x_tot, alto_tot, fill=1, stroke=0)
            pdf.setFillColor(colors.black)
        pdf.rect(x_tot, y, 80, alto_tot)
        pdf.rect(x_tot + 80, y, DER - x_tot - 80, alto_tot)
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawString(x_tot + 6, y + 8, etiqueta)
        pdf.setFont("Helvetica-Bold" if resaltar else "Helvetica",
                    11 if resaltar else 10)
        pdf.drawRightString(DER - 6, y + 7, valor)
        y -= alto_tot

    pdf.setFont("Helvetica", 6.5)
    pdf.drawRightString(DER, y + alto_tot - 9, "Valores sin IVA")

    # Unidades y firmas (izquierda)
    x_fin = x_tot - 8
    y_uni = y_franja - 6 - alto_tot
    pdf.rect(IZQ, y_uni, x_fin - IZQ, alto_tot)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawRightString(x_fin - 70, y_uni + 7, "Total Unidades")
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawCentredString(x_fin - 30, y_uni + 7, str(unidades))

    y_firma = y_uni - 2 * alto_tot
    alto_firma = 2 * alto_tot
    corte = IZQ + 120
    pdf.rect(IZQ, y_firma, corte - IZQ, alto_firma)
    pdf.rect(corte, y_firma, x_fin - corte, alto_firma)
    pdf.setFont("Helvetica-Bold", 7.5)
    pdf.drawCentredString((IZQ + corte) / 2, y_firma + 6, "REVISADO")
    pdf.drawCentredString(
        (corte + x_fin) / 2, y_firma + 6,
        "RECIBIDO POR, FIRMA, C.C., SELLO Y FECHA"
    )


def _pie(pdf, pagina, total_paginas):

    pdf.setFont("Helvetica", 7)
    pdf.drawRightString(DER, 40, f"Página {pagina} de {total_paginas}")


def dibujar_remision(
    ruta,
    numero,
    pedido_id,
    fecha,
    vencimiento,
    cliente,
    lineas,
    subtotal,
    descuento,
    total,
    observaciones
):

    pdf = canvas.Canvas(ruta, pagesize=letter)
    pdf.setTitle(f"Remisión {numero}")

    paginas = _paginar(lineas)
    unidades = sum(linea["cantidad"] for linea in lineas)

    for indice, lineas_pagina in enumerate(paginas, start=1):

        ultima = indice == len(paginas)

        _encabezado(pdf, numero)
        _datos_cliente(pdf, cliente, fecha, vencimiento, pedido_id)
        _tabla(
            pdf,
            lineas_pagina,
            Y_FIN_TABLA_ULTIMA if ultima else Y_FIN_TABLA_OTRAS,
            continua=not ultima
        )

        if ultima:
            _cierre(pdf, unidades, subtotal, descuento, total, observaciones)

        _pie(pdf, indice, len(paginas))
        pdf.showPage()

    pdf.save()

    return ruta
