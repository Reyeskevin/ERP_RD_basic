"""
Migracion de datos: acorta las referencias de Sudadera al formato
"SU{linea}{color:02d}-{talla}":

    Sudadera lotto     10001-M  ->  SU1001-M
    Sudadera Perchado  20001-M  ->  SU2001-M

Ademas estandariza los colores de Sudadera Perchado al catalogo oficial
(Bca -> Bco, Gris -> Gris Jaspe, Rosada -> Rosado) y corrige el codigo
"20002", que no traia talla (es la talla M segun su nombre).

Los movimientos y detalles de pedido referencian el producto por id, asi
que no se tocan.

Uso:
    python scripts/recodificar_sudaderas.py --db /ruta/inventario.db
    python scripts/recodificar_sudaderas.py --db /ruta/inventario.db --apply
"""

import argparse
import re
import shutil
import sqlite3
from datetime import datetime


COLOR_NOMBRE = {
    1: "Ng", 2: "Bco", 3: "Gris Jaspe", 4: "Azul Osc", 5: "Gris Osc",
    6: "Marfil", 7: "Verde Menta", 8: "Coral", 9: "Azul BB",
    10: "Verde Jade", 11: "Azul Rey", 12: "Beige", 13: "Rojo",
    14: "Rosado", 15: "Azul Petroleo",
    17: "Azul Claro", 18: "Verde Militar", 19: "Azul Acero",
    20: "Palo Rosa",
}

# prefijo de linea en el codigo viejo -> (linea nueva, nombre de familia)
LINEAS = {
    "10": ("10", "Sudadera lotto"),
    "20": ("20", "Sudadera Perchado"),
}

TALLAS = ("XXL", "XL", "S", "M", "L")

# Codigo viejo: linea (10/20) + "0" + color de dos digitos [+ "-talla"]
PATRON_VIEJO = re.compile(r"^(10|20)0(\d{2})(?:-(.+))?$")


def talla_desde_nombre(nombre):
    for token in (nombre or "").split():
        if token.upper() in TALLAS:
            return token.upper()
    return ""


def planear(conn):
    cur = conn.cursor()
    cur.execute(
        "select id, codigo, nombre from productos "
        "where lower(nombre) like 'sudadera%'"
    )

    plan = []
    omitidos = []

    for pid, codigo, nombre in cur.fetchall():
        codigo_limpio = (codigo or "").strip()
        m = PATRON_VIEJO.match(codigo_limpio)
        if not m:
            omitidos.append((pid, codigo_limpio, nombre))
            continue

        linea, color_txt, talla = m.groups()
        color = int(color_txt)
        talla = (talla or talla_desde_nombre(nombre)).strip()

        if color not in COLOR_NOMBRE or not talla:
            omitidos.append((pid, codigo_limpio, nombre))
            continue

        linea_nueva, familia = LINEAS[linea]
        codigo_final = f"SU{linea_nueva}{color:02d}-{talla}"
        nombre_final = f"{familia} {talla} {COLOR_NOMBRE[color]}"

        plan.append((pid, codigo_limpio, nombre, codigo_final, nombre_final))

    return plan, omitidos


def imprimir_plan(plan, omitidos):
    print("=" * 70)
    print("RECODIFICACION DE SUDADERAS")
    print("=" * 70)
    for pid, cod, nom, cod2, nom2 in sorted(plan, key=lambda x: x[3]):
        print(f"- id={pid} [{cod}] {nom!r}  ->  [{cod2}] {nom2!r}")
    print()
    print(f"Productos a recodificar: {len(plan)}")

    if omitidos:
        print()
        print("AVISO: sudaderas que no siguen el formato viejo (sin cambios):")
        for pid, cod, nom in omitidos:
            print(f"- id={pid} [{cod}] {nom!r}")

    finales = [p[3] for p in plan]
    repetidos = {c for c in finales if finales.count(c) > 1}
    if repetidos:
        raise SystemExit(f"ERROR: codigos finales repetidos: {repetidos}")


def aplicar(conn, plan):
    cur = conn.cursor()

    # paso 1: codigos temporales para evitar choques con el indice unico
    for pid, *_ in plan:
        cur.execute(
            "update productos set codigo = ? where id = ?",
            (f"__TMP__{pid}", pid),
        )

    # paso 2: codigo y nombre finales
    for pid, _cod, _nom, cod_final, nom_final in plan:
        cur.execute(
            "update productos set codigo = ?, nombre = ? where id = ?",
            (cod_final, nom_final, pid),
        )

    conn.commit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)

    plan, omitidos = planear(conn)
    imprimir_plan(plan, omitidos)

    if args.apply:
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        respaldo = f"{args.db}.backup_{marca}_antes_recodificar_sudaderas"
        shutil.copy2(args.db, respaldo)
        print(f"\nBackup creado en: {respaldo}")
        aplicar(conn, plan)
        print("Recodificacion aplicada y guardada.")
    else:
        print("\n(Modo simulacro: usa --apply para ejecutar.)")

    conn.close()


if __name__ == "__main__":
    main()
