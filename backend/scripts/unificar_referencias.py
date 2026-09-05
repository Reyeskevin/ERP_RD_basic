"""
Migracion de datos: unifica referencias duplicadas encontradas en el
reporte de inventario, corrige el color "Gris Jaspe" (antes separado de
"Gris Claro") y extiende el esquema de codigo por color (xx01..xx14,
mas extensiones no oficiales) a Sudadera, Atletica y Bicicletero Escolar,
que hasta ahora usaban numeracion libre.

Uso:
    python scripts/unificar_referencias.py --db /ruta/inventario.db --dry-run
    python scripts/unificar_referencias.py --db /ruta/inventario.db --apply
"""

import argparse
import shutil
import sqlite3
from datetime import datetime


# ---------------------------------------------------------------------
# Fase 1: fusiones de duplicados reales (mismo producto, dos filas)
# perdedor -> se elimina, sus movimientos pasan al ganador.
# ---------------------------------------------------------------------
FUSIONES = [
    {
        "descripcion": "10001-M: 'Pantalon lotto M Ng' era un error, "
                       "se unifica en 'Sudadera lotto M Ng'",
        "ganador_id": 267,
        "perdedor_id": 237,
        "codigo_final": "10001-M",
        "nombre_final": None,  # conserva el nombre del ganador
    },
    {
        "descripcion": "10006-L: 'Sudaddera' (typo) duplicaba "
                       "'Sudadera lotto L palorosa'",
        "ganador_id": 268,
        "perdedor_id": 248,
        "codigo_final": "10006-L",
        "nombre_final": None,
    },
    {
        "descripcion": "Buso C/O S: 'Gris Claro' (5016-S, stock real) "
                       "duplicaba 'Gris Jaspe' (5003-S, stock 0)",
        "ganador_id": 177,
        "perdedor_id": 312,
        "codigo_final": "5003-S",
        "nombre_final": "Buso C/O S Gris Jaspe",
    },
    {
        "descripcion": "Bicicletero escolar 6/8: 'Azul' generico (2008) "
                       "duplicaba 'Azul Osc' (2003-6/8)",
        "ganador_id": 32,
        "perdedor_id": 120,
        "codigo_final": None,  # se recodifica en fase 3
        "nombre_final": None,
    },
]

# ---------------------------------------------------------------------
# Fase 2: renombrar/recodificar los "Gris Claro" sueltos que no
# duplicaban nada (tallas donde "Gris Jaspe" no existia) para que
# pasen a integrar la familia oficial de "Gris Jaspe" (color 03).
# ---------------------------------------------------------------------
RECODIFICACIONES_GRIS = [
    {
        "id": 192,
        "codigo_final": "4003-S",
        "nombre_final": "Camiseta C/V S Gris Jaspe",
    },
    {
        "id": 227,
        "codigo_final": "6003-XXL",
        "nombre_final": "Buso C/V XXL Gris Jaspe",
    },
]

# ---------------------------------------------------------------------
# Fase 3: aplicar el esquema de codigo por color a Sudadera, Atletica
# y Bicicletero Escolar. Cada entrada mapea el prefijo de codigo actual
# (categoria+color) a la nueva categoria+color canonicos.
# Formato de codigo: "{categoria}0{color:02d}-{talla}"
# ---------------------------------------------------------------------
COLOR_NOMBRE = {
    1: "Ng", 2: "Bco", 3: "Gris Jaspe", 4: "Azul Osc", 5: "Gris Osc",
    6: "Marfil", 7: "Verde Menta", 8: "Coral", 9: "Azul BB",
    10: "Verde Jade", 11: "Azul Rey", 12: "Beige", 13: "Rojo",
    14: "Rosado", 15: "Azul Petroleo",
    17: "Azul Claro", 18: "Verde Militar", 19: "Azul Acero",
    20: "Palo Rosa",
}

# (prefijo_categoria_actual, marca_o_nombre_categoria) -> usado para
# reconstruir el nombre final "{marca} {talla} {color}"
FAMILIAS = {
    "10": "Sudadera lotto",
    "7": "Atletica",
    "2": "Bicicletero escolar",
}

# prefijo_actual_completo (categoria+color viejo) -> (categoria, color_nuevo)
REMAPEO_COLOR = {
    # Sudadera (categoria "10")
    "10001": ("10", 1),   # Ng -> sin cambio
    "10002": ("10", 2),   # Bco -> sin cambio
    "10003": ("10", 4),   # Azul -> Azul Osc
    "10004": ("10", 3),   # Gris -> Gris Jaspe
    "10005": ("10", 7),   # Verde -> Verde Menta
    "10006": ("10", 20),  # Palorosa -> Palo Rosa (color nuevo)
    # Atletica (categoria "7")
    "7004": ("7", 1),    # Ng -> sin cambio de color, pero de codigo
    "7007": ("7", 2),    # Bca -> Bco
    "7006": ("7", 5),    # Gris osc. -> Gris Osc
    "7005": ("7", 6),    # Marfil -> sin cambio de color
    "7002": ("7", 8),    # coral -> Coral
    "7003": ("7", 14),   # rosada -> Rosado
    "7001": ("7", 19),   # Azul Acero -> color nuevo
    # Bicicletero escolar (categoria "2")
    "2001": ("2", 1),   # Ng -> sin cambio
    "2002": ("2", 2),   # Bco -> sin cambio
    "2003": ("2", 4),   # Azul Osc -> sin cambio de color
    "2004": ("2", 5),   # gris -> Gris Osc
    "2005": ("2", 17),  # Azul claro -> color nuevo
    "2006": ("2", 18),  # Verde militar -> color nuevo
    "2007": ("2", 13),  # Rojo -> sin cambio de color
}


def conectar(db_path):
    return sqlite3.connect(db_path)


def cargar_producto(conn, pid):
    cur = conn.cursor()
    cur.execute(
        "select id, codigo, nombre, stock from productos where id = ?",
        (pid,),
    )
    return cur.fetchone()


def talla_de(codigo):
    if "-" not in codigo:
        return ""
    return codigo.split("-", 1)[1].strip()


def prefijo_categoria_color(codigo):
    """'10004-M' -> '10004' (categoria+color, sin talla)."""
    return codigo.strip().split("-", 1)[0]


def planear(conn):
    plan = {"fusiones": [], "recod_gris": [], "recod_formato": [],
            "sin_datos": []}

    for f in FUSIONES:
        ganador = cargar_producto(conn, f["ganador_id"])
        perdedor = cargar_producto(conn, f["perdedor_id"])
        if not ganador or not perdedor:
            plan["sin_datos"].append(f)
            continue
        plan["fusiones"].append((f, ganador, perdedor))

    for r in RECODIFICACIONES_GRIS:
        p = cargar_producto(conn, r["id"])
        if p:
            plan["recod_gris"].append((r, p))

    cur = conn.cursor()
    cur.execute("select id, codigo, nombre, stock from productos")
    todos = cur.fetchall()

    ids_ya_procesados = {f["perdedor_id"] for f in FUSIONES}

    for pid, codigo, nombre, stock in todos:
        if pid in ids_ya_procesados:
            continue
        codigo_limpio = (codigo or "").strip()
        prefijo = prefijo_categoria_color(codigo_limpio)
        if prefijo not in REMAPEO_COLOR:
            continue
        categoria, color_nuevo = REMAPEO_COLOR[prefijo]
        talla = talla_de(codigo_limpio)
        codigo_final = f"{categoria}0{color_nuevo:02d}-{talla}"
        marca = FAMILIAS[categoria]
        nombre_final = f"{marca} {talla} {COLOR_NOMBRE[color_nuevo]}"
        if codigo_limpio == codigo_final and nombre.strip() == nombre_final:
            continue
        plan["recod_formato"].append(
            (pid, codigo_limpio, nombre, codigo_final, nombre_final)
        )

    return plan


def imprimir_plan(plan):
    print("=" * 70)
    print("FASE 1: FUSIONES DE DUPLICADOS")
    print("=" * 70)
    for f, ganador, perdedor in plan["fusiones"]:
        g_id, g_cod, g_nom, g_stock = ganador
        p_id, p_cod, p_nom, p_stock = perdedor
        print(f"- {f['descripcion']}")
        print(f"    gana:  id={g_id} [{g_cod}] {g_nom!r} stock={g_stock}")
        print(f"    pierde: id={p_id} [{p_cod}] {p_nom!r} stock={p_stock}")
        codigo_final = f["codigo_final"] or g_cod.strip()
        nombre_final = f["nombre_final"] or g_nom
        print(f"    -> queda id={g_id} [{codigo_final}] {nombre_final!r} "
              f"stock={g_stock + p_stock}")
        print()

    print("=" * 70)
    print("FASE 2: RENOMBRAR 'GRIS CLARO' SUELTOS A 'GRIS JASPE'")
    print("=" * 70)
    for r, p in plan["recod_gris"]:
        pid, cod, nom, stock = p
        print(f"- id={pid} [{cod}] {nom!r} -> [{r['codigo_final']}] "
              f"{r['nombre_final']!r}")
    print()

    print("=" * 70)
    print("FASE 3: APLICAR FORMATO DE COLOR (Sudadera / Atletica / "
          "Bicicletero escolar)")
    print("=" * 70)
    for pid, cod_actual, nom_actual, cod_final, nom_final in sorted(
        plan["recod_formato"], key=lambda x: x[3]
    ):
        print(f"- id={pid} [{cod_actual}] {nom_actual!r}  ->  "
              f"[{cod_final}] {nom_final!r}")
    print()

    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"Fusiones: {len(plan['fusiones'])}")
    print(f"Recodificaciones Gris Claro->Gris Jaspe: {len(plan['recod_gris'])}")
    print(f"Recodificaciones formato de color: {len(plan['recod_formato'])}")
    if plan["sin_datos"]:
        print(f"AVISO: {len(plan['sin_datos'])} fusiones no se pudieron "
              f"planear (ids no encontrados)")


def aplicar(conn, plan):
    cur = conn.cursor()

    # --- Fase 1: fusiones ---
    for f, ganador, perdedor in plan["fusiones"]:
        g_id, g_cod, g_nom, g_stock = ganador
        p_id, p_cod, p_nom, p_stock = perdedor

        cur.execute(
            "update movimientos set producto_id = ? where producto_id = ?",
            (g_id, p_id),
        )
        cur.execute(
            "update detalle_pedidos set producto_id = ? where producto_id = ?",
            (g_id, p_id),
        )
        cur.execute("delete from productos where id = ?", (p_id,))

        codigo_final = f["codigo_final"] or g_cod.strip()
        nombre_final = f["nombre_final"] or g_nom
        stock_final = g_stock + p_stock

        # codigo temporal por si el codigo_final choca con el propio
        # codigo actual del ganador (mismo valor, distinto espaciado)
        cur.execute(
            "update productos set codigo = ? where id = ?",
            (f"__TMP__{g_id}", g_id),
        )
        cur.execute(
            "update productos set codigo = ?, nombre = ?, stock = ? "
            "where id = ?",
            (codigo_final, nombre_final, stock_final, g_id),
        )

    # --- Fase 2: recodificar Gris Claro sueltos ---
    for r, p in plan["recod_gris"]:
        pid = p[0]
        cur.execute(
            "update productos set codigo = ? where id = ?",
            (f"__TMP__{pid}", pid),
        )
        cur.execute(
            "update productos set codigo = ?, nombre = ? where id = ?",
            (r["codigo_final"], r["nombre_final"], pid),
        )

    # --- Fase 3: aplicar formato de color ---
    # paso 1: mover todo a codigos temporales para evitar choques
    for pid, *_ in plan["recod_formato"]:
        cur.execute(
            "update productos set codigo = ? where id = ?",
            (f"__TMP__{pid}", pid),
        )
    # paso 2: fijar codigo y nombre final
    for pid, _cod_actual, _nom_actual, cod_final, nom_final in plan[
        "recod_formato"
    ]:
        cur.execute(
            "update productos set codigo = ?, nombre = ? where id = ?",
            (cod_final, nom_final, pid),
        )

    conn.commit()


def limpiar_espacios(conn, dry_run):
    cur = conn.cursor()
    cur.execute("select id, codigo, nombre from productos")
    filas = cur.fetchall()

    cambios = []
    for pid, codigo, nombre in filas:
        codigo_limpio = (codigo or "").strip()
        nombre_limpio = " ".join((nombre or "").split())
        if codigo_limpio != codigo or nombre_limpio != nombre:
            cambios.append((pid, codigo, nombre, codigo_limpio, nombre_limpio))

    print("=" * 70)
    print("FASE 4: LIMPIEZA DE ESPACIOS (codigo/nombre)")
    print("=" * 70)
    for pid, cod, nom, cod2, nom2 in cambios:
        print(f"- id={pid} [{cod!r}] {nom!r}  ->  [{cod2!r}] {nom2!r}")
    print(f"Total filas a limpiar: {len(cambios)}")

    if not dry_run:
        for pid, _cod, _nom, cod2, nom2 in cambios:
            cur.execute(
                "update productos set codigo = ?, nombre = ? where id = ?",
                (cod2, nom2, pid),
            )
        conn.commit()

    return cambios


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    if args.apply:
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        respaldo = f"{args.db}.backup_{marca}_antes_unificar_referencias"
        shutil.copy2(args.db, respaldo)
        print(f"Backup creado en: {respaldo}")

    conn = conectar(args.db)

    plan = planear(conn)
    imprimir_plan(plan)

    if args.apply:
        aplicar(conn, plan)
        print("\nFases 1-3 aplicadas y guardadas.")
    else:
        print("\n(Modo simulacro: no se modifico la base de datos.)")

    limpiar_espacios(conn, dry_run=not args.apply)

    if not args.apply:
        print("\n(Modo simulacro: usa --apply para ejecutar todo.)")

    conn.close()


if __name__ == "__main__":
    main()
