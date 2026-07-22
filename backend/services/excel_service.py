from openpyxl import Workbook


def generar_reporte_excel(ruta):

    wb = Workbook()

    ws = wb.active
    ws.title = "Resumen"

    ws.append(
        [
            "Cliente",
            "Producto",
            "Cantidad",
            "Total"
        ]
    )

    ws.append(
        [
            "Demo",
            "Producto Demo",
            10,
            50000
        ]
    )

    wb.save(ruta)

    return ruta