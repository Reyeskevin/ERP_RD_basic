"""
Migracion de datos: estandariza las referencias de color en Camiseta C/O,
Camiseta C/V, Buso C/O y Buso C/V al esquema xx01..xx14 acordado con el
negocio, corrige productos mal clasificados/duplicados y crea las
variantes de color que falten en cada categoria (copiando el precio de
otro producto de la misma categoria y talla).

Uso:
    python scripts/estandarizar_colores.py --db /ruta/inventario.db --dry-run
    python scripts/estandarizar_colores.py --db /ruta/inventario.db --apply
"""

import argparse
import collections
import re
import shutil
import sqlite3
import unicodedata
from datetime import datetime


CATEGORIAS = {
    "3": "Camiseta C/O",
    "4": "Camiseta C/V",
    "5": "Buso C/O",
    "6": "Buso C/V",
}

CAT_PATTERNS = {
    "3": r"camiseta\s*c/?o",
    "4": r"camiseta\s*c/?v",
    "5": r"buso\s*c/?o",
    "6": r"buso\s*c/?v",
}

TALLA_PATTERN = r"(xxl|xl|l|m|s|t\s*-\s*\d+|\d+/\d+|\d+)"

# numero canonico -> (nombre para mostrar, patrones regex que lo identifican)
COLORES_CANONICOS = [
    (1, "Ng", [r"^ng$"]),
    (2, "Bco", [r"^bc[ao]$"]),
    (3, "Gris Jaspe", [r"^gris jaspe$", r"^gris$"]),
    (4, "Azul Osc", [r"^azul osc$", r"^az-osc$"]),
    (5, "Gris Osc", [r"^gris osc$", r"^gris-osc$", r"^gris -osc$"]),
    (6, "Marfil", [r"^marfil$"]),
    (7, "Verde Menta", [r"^verde menta$", r"^v-menta$", r"^v\. menta$", r"^verde m$"]),
    (8, "Coral", [r"^coral$"]),
    (9, "Azul BB", [r"^azul bb$"]),
    (10, "Verde Jade", [r"^verde jade$"]),
    (11, "Azul Rey", [r"^azul rey$", r"^azul-rey$"]),
    (12, "Beige", [r"^beige$"]),
    (13, "Rojo", [r"^rojo$"]),
    (14, "Rosado", [r"^rosado$"]),
    # colores fuera de la lista oficial de 14: se numeran a partir del 15,
    # se preservan donde ya existen pero NO se crean variantes nuevas.
    (15, "Azul Petroleo", [r"^azul petroleo$", r"^petroleo$"]),
    (16, "Gris Claro", [r"^gris claro$"]),
]
COLORES_OFICIALES = {n for n, *_ in COLORES_CANONICOS if n <= 14}
NOMBRE_COLOR = {n: nom for n, nom, _ in COLORES_CANONICOS}

TALLA_ORDEN = ["6", "8", "10", "12", "S", "M", "L", "XL", "XXL"]


def normalizar(s):
    s = s.strip().lower()
    s = "".join(
        ch for ch in unicodedata.normalize("NFD", s)
        if unicodedata.category(ch) != "Mn"
    )
    s = re.sub(r"\s+", " ", s)
    return s


def detectar_color(prefijo, nombre):
    n = normalizar(nombre)
    n = re.sub(CAT_PATTERNS[prefijo], "", n, count=1).strip()
    n = re.sub(r"^" + TALLA_PATTERN + r"\s*", "", n).strip()
    n = re.sub(r"[\.\-]+$", "", n).strip()
    n = re.sub(r"\s+", " ", n)

    for numero, _nombre, patrones in COLORES_CANONICOS:
        for patron in patrones:
            if re.match(patron, n):
                return numero
    return None, n


def cargar_productos(conn):
    cur = conn.cursor()
    cur.execute(
        "select id, codigo, nombre, stock, stock_minimo, "
        "precio_ciudad, precio_fuera, precio_especial from productos"
    )
    return cur.fetchall()


def analizar(conn):
    productos = cargar_productos(conn)

    filas_por_prefijo = collections.defaultdict(list)
    sin_clasificar = []

    for pid, codigo, nombre, stock, stock_min, pc, pf, pe in productos:
        codigo_limpio = (codigo or "").strip()
        m = re.match(r"^(\d)\d{3}-(.+)$", codigo_limpio)
        if not m:
            continue
        prefijo, talla = m.group(1), m.group(2).strip()

        if prefijo not in CATEGORIAS:
            continue

        nombre_limpio = (nombre or "").strip()

        # caso especial conocido: producto de Camiseta C/V mal archivado
        # bajo el rango de codigos de Buso C/O (5010-L)
        prefijo_real = prefijo
        if prefijo == "5" and normalizar(nombre_limpio).startswith("camiseta c/v"):
            prefijo_real = "4"

        color = detectar_color(prefijo_real, nombre_limpio)
        if isinstance(color, tuple):
            sin_clasificar.append((pid, codigo_limpio, nombre_limpio))
            continue

        filas_por_prefijo[prefijo_real].append({
            "id": pid,
            "codigo": codigo_limpio,
            "nombre": nombre_limpio,
            "stock": stock or 0,
            "stock_minimo": stock_min or 0,
            "precio_ciudad": pc,
            "precio_fuera": pf,
            "precio_especial": pe,
            "talla": talla,
            "color": color,
        })

    return filas_por_prefijo, sin_clasificar


def talla_sort_key(talla):
    t = talla.upper()
    if t in TALLA_ORDEN:
        return (0, TALLA_ORDEN.index(t))
    return (1, t)


TALLAS_ADULTO = {"XS", "S", "M", "L", "XL", "XXL", "XXXL"}


def talla_estandar_por_categoria(filas):
    """Tallas de adulto (S/M/L/XL/XXL...) que aparecen en al menos un color
    de la categoria: son las que se usan para crear las referencias
    faltantes. Las tallas numericas (tallas de nino, ej. 6/8) se excluyen
    porque solo pertenecen a colores puntuales, no a la categoria completa."""

    return {
        f["talla"].upper()
        for f in filas
        if f["talla"].upper() in TALLAS_ADULTO
    }


def precio_representativo_por_talla(filas):
    por_talla = collections.defaultdict(list)
    for f in filas:
        por_talla[f["talla"]].append((f["precio_ciudad"], f["precio_fuera"], f["precio_especial"]))

    resultado = {}
    for talla, precios in por_talla.items():
        conteo = collections.Counter(precios)
        resultado[talla] = conteo.most_common(1)[0][0]
    return resultado


def construir_plan(filas_por_prefijo):
    """Devuelve:
    - grupos: dict (prefijo, color, talla) -> lista de filas originales (para merge)
    - creaciones: lista de nuevas referencias a crear (categoria, color, talla, precios)
    """

    grupos = collections.defaultdict(list)
    for prefijo, filas in filas_por_prefijo.items():
        for f in filas:
            grupos[(prefijo, f["color"], f["talla"])].append(f)

    creaciones = []
    for prefijo, filas in filas_por_prefijo.items():
        tallas_estandar = talla_estandar_por_categoria(filas)
        precios_por_talla = precio_representativo_por_talla(filas)
        colores_presentes = {f["color"] for f in filas}

        for numero in sorted(COLORES_OFICIALES):
            if numero in colores_presentes:
                continue
            for talla in tallas_estandar:
                if talla not in precios_por_talla:
                    continue
                clave = (prefijo, numero, talla)
                if clave in grupos:
                    continue
                pc, pf, pe = precios_por_talla[talla]
                creaciones.append({
                    "prefijo": prefijo,
                    "color": numero,
                    "talla": talla,
                    "precio_ciudad": pc,
                    "precio_fuera": pf,
                    "precio_especial": pe,
                })

    return grupos, creaciones


def nuevo_codigo(prefijo, color, talla):
    return f"{prefijo}0{color:02d}-{talla}"


def nuevo_nombre(prefijo, color, talla):
    return f"{CATEGORIAS[prefijo]} {talla} {NOMBRE_COLOR[color]}"


def imprimir_reporte(grupos, creaciones, sin_clasificar):
    print("=" * 70)
    print("RENOMBRAMIENTOS / FUSIONES")
    print("=" * 70)

    cambios = 0
    fusiones = 0
    for (prefijo, color, talla), filas in sorted(
        grupos.items(), key=lambda kv: (kv[0][0], kv[0][1], talla_sort_key(kv[0][2]))
    ):
        codigo_nuevo = nuevo_codigo(prefijo, color, talla)
        nombre_nuevo = nuevo_nombre(prefijo, color, talla)

        if len(filas) > 1:
            fusiones += 1
            stock_total = sum(f["stock"] for f in filas)
            print(f"[FUSION] -> {codigo_nuevo} ({nombre_nuevo}) stock={stock_total}")
            for f in filas:
                print(f"     junta: {f['codigo']:12} {f['nombre']!r} stock={f['stock']}")
        else:
            f = filas[0]
            if f["codigo"] != codigo_nuevo or f["nombre"] != nombre_nuevo:
                cambios += 1
                print(f"[RENOMBRA] {f['codigo']:12} {f['nombre']!r}  ->  {codigo_nuevo:12} {nombre_nuevo!r}")

    print()
    print("=" * 70)
    print("CREACIONES (referencias nuevas)")
    print("=" * 70)
    for c in sorted(creaciones, key=lambda c: (c["prefijo"], c["color"], talla_sort_key(c["talla"]))):
        codigo_nuevo = nuevo_codigo(c["prefijo"], c["color"], c["talla"])
        nombre_nuevo = nuevo_nombre(c["prefijo"], c["color"], c["talla"])
        print(
            f"[CREA] {codigo_nuevo:12} {nombre_nuevo!r}  "
            f"precios=({c['precio_ciudad']},{c['precio_fuera']},{c['precio_especial']}) stock=0"
        )

    print()
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"Grupos totales: {len(grupos)}  (fusiones: {fusiones}, renombrados: {cambios})")
    print(f"Referencias nuevas a crear: {len(creaciones)}")
    if sin_clasificar:
        print(f"SIN CLASIFICAR (no tocados, revisar a mano): {len(sin_clasificar)}")
        for pid, codigo, nombre in sin_clasificar:
            print(f"   id={pid} {codigo!r} {nombre!r}")


def aplicar(conn, grupos, creaciones):
    cur = conn.cursor()

    # fase 1: mover todo a codigos temporales unicos para evitar choques
    # con la restriccion UNIQUE de codigo durante el reordenamiento
    todos_los_ids = [f["id"] for filas in grupos.values() for f in filas]
    for pid in todos_los_ids:
        cur.execute(
            "update productos set codigo = ? where id = ?",
            (f"__TMP__{pid}", pid),
        )

    # fase 2: fusionar duplicados y fijar codigo/nombre/stock final
    for (prefijo, color, talla), filas in grupos.items():
        codigo_final = nuevo_codigo(prefijo, color, talla)
        nombre_final = nuevo_nombre(prefijo, color, talla)

        filas_ordenadas = sorted(filas, key=lambda f: (-f["stock"], f["id"]))
        sobreviviente = filas_ordenadas[0]
        stock_total = sum(f["stock"] for f in filas)

        for perdedor in filas_ordenadas[1:]:
            cur.execute(
                "update movimientos set producto_id = ? where producto_id = ?",
                (sobreviviente["id"], perdedor["id"]),
            )
            cur.execute(
                "update detalle_pedidos set producto_id = ? where producto_id = ?",
                (sobreviviente["id"], perdedor["id"]),
            )
            cur.execute("delete from productos where id = ?", (perdedor["id"],))

        cur.execute(
            "update productos set codigo = ?, nombre = ?, stock = ? where id = ?",
            (codigo_final, nombre_final, stock_total, sobreviviente["id"]),
        )

    # fase 3: crear referencias faltantes
    for c in creaciones:
        codigo_nuevo = nuevo_codigo(c["prefijo"], c["color"], c["talla"])
        nombre_nuevo = nuevo_nombre(c["prefijo"], c["color"], c["talla"])
        cur.execute(
            "insert into productos "
            "(codigo, nombre, stock, stock_minimo, precio_ciudad, precio_fuera, precio_especial) "
            "values (?, ?, 0, 0, ?, ?, ?)",
            (codigo_nuevo, nombre_nuevo, c["precio_ciudad"], c["precio_fuera"], c["precio_especial"]),
        )

    conn.commit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    if args.apply:
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        respaldo = f"{args.db}.backup_{marca}"
        shutil.copy2(args.db, respaldo)
        print(f"Backup creado en: {respaldo}")

    conn = sqlite3.connect(args.db)

    filas_por_prefijo, sin_clasificar = analizar(conn)
    grupos, creaciones = construir_plan(filas_por_prefijo)

    imprimir_reporte(grupos, creaciones, sin_clasificar)

    if args.apply:
        aplicar(conn, grupos, creaciones)
        print("\nCambios aplicados y guardados.")
    else:
        print("\n(Modo simulacro: no se modifico la base de datos. Usa --apply para ejecutar.)")

    conn.close()


if __name__ == "__main__":
    main()
