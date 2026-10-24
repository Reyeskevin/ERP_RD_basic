import re

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from services.producto_service import listar_productos


# Orden y rangos de codigo que definen cada categoria del reporte.
# El primer numero de "codigo" (antes del guion de la talla) cae dentro
# de uno de estos rangos para asignar la categoria del producto.
CATEGORIAS = [
    ("Trios Tiras", 1000, 1999),
    ("Camiseta C/O", 3000, 3999),
    ("Camiseta C/V", 4000, 4999),
    ("Buso C/O", 5000, 5999),
    ("Buso C/V", 6000, 6999),
    ("Bicicletero Escolar", 2000, 2999),
    ("Atletica", 7000, 7999),
    ("Bicicletero Licra", 8000, 8999),
    ("Biker Licra", 9000, 9999),
    ("Sudadera", 10000, 10999),
]

# Categorias cuyo codigo empieza por un prefijo de letras
# (ej. "SU1001-M" Sudadera lotto, "SU2001-M" Sudadera Perchado).
CATEGORIAS_POR_PREFIJO = {
    "SU": "Sudadera",
}

CATEGORIA_OTROS = "Otros"

ENCABEZADOS = [
    "Código",
    "Nombre",
    "Talla",
    "Stock",
    "Stock Mínimo",
    "Precio Ciudad",
    "Precio Fuera",
    "Precio Especial",
]


def _categoria_de(codigo):

    codigo = (codigo or "").strip()

    prefijo = re.match(r"^([A-Za-z]+)", codigo)

    if prefijo:
        return CATEGORIAS_POR_PREFIJO.get(
            prefijo.group(1).upper(),
            CATEGORIA_OTROS
        )

    match = re.match(r"^(\d+)", codigo)

    if not match:
        return CATEGORIA_OTROS

    numero = int(match.group(1))

    for nombre, inicio, fin in CATEGORIAS:
        if inicio <= numero <= fin:
            return nombre

    return CATEGORIA_OTROS


def _titulo_hoja(nombre_categoria):

    titulo = re.sub(r"[\\/*?:\[\]]", "-", nombre_categoria)

    return titulo[:31]


def _talla_de(codigo):

    codigo = (codigo or "").strip()

    if "-" in codigo:
        return codigo.split("-", 1)[1].strip()

    return ""


def _agrupar_por_categoria(productos):

    grupos = {nombre: [] for nombre, _, _ in CATEGORIAS}
    grupos[CATEGORIA_OTROS] = []

    for producto in productos:
        grupos[_categoria_de(producto.codigo)].append(producto)

    return grupos


def _escribir_hoja(ws, productos):

    ws.append(ENCABEZADOS)

    for celda in ws[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(
            start_color="1976D2",
            end_color="1976D2",
            fill_type="solid",
        )

    productos_ordenados = sorted(
        productos,
        key=lambda p: (p.codigo or "").strip(),
    )

    for producto in productos_ordenados:
        ws.append([
            producto.codigo,
            producto.nombre,
            _talla_de(producto.codigo),
            producto.stock,
            producto.stock_minimo,
            producto.precio_ciudad,
            producto.precio_fuera,
            producto.precio_especial,
        ])

    for columna, encabezado in enumerate(ENCABEZADOS, start=1):
        ancho = max(len(encabezado), 12)
        ws.column_dimensions[get_column_letter(columna)].width = ancho + 4


def generar_reporte_excel(ruta, db):

    productos = listar_productos(db)

    grupos = _agrupar_por_categoria(productos)

    wb = Workbook()

    ws_resumen = wb.active
    ws_resumen.title = "Resumen"

    ws_resumen.append(["Categoría", "Referencias", "Stock Total"])

    for celda in ws_resumen[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(
            start_color="1976D2",
            end_color="1976D2",
            fill_type="solid",
        )

    orden_categorias = [nombre for nombre, _, _ in CATEGORIAS] + [CATEGORIA_OTROS]

    for nombre_categoria in orden_categorias:

        productos_categoria = grupos[nombre_categoria]

        if not productos_categoria:
            continue

        ws_resumen.append([
            nombre_categoria,
            len(productos_categoria),
            sum(p.stock or 0 for p in productos_categoria),
        ])

        hoja = wb.create_sheet(title=_titulo_hoja(nombre_categoria))
        _escribir_hoja(hoja, productos_categoria)

    for columna, ancho in enumerate([24, 14, 14], start=1):
        ws_resumen.column_dimensions[get_column_letter(columna)].width = ancho

    wb.save(ruta)

    return ruta
