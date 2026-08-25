import re
import unicodedata

from models.producto import Producto


UMBRAL_COINCIDENCIA = 0.7

# Si el texto menciona alguna de estas palabras, el producto candidato
# debe compartir la misma categoria: evita que "camiseta blanca talla S"
# (que no existe) termine emparejando por error con un buso blanco S
# solo porque las demas palabras coinciden.
PALABRAS_CATEGORIA = {
    "camiseta",
    "buso",
    "trio",
    "sudadera",
    "bicicletero",
    "biker",
    "atletica",
}

# Igual que con la categoria: si el texto menciona una talla explicita,
# el producto candidato debe tener exactamente esa talla. Evita ofrecer
# una talla distinta a la pedida cuando la talla exacta no existe.
TALLAS_TEXTO = {"xs", "s", "m", "l", "xl", "xxl", "xxxl"}

# Palabras (ya normalizadas/traducidas por SINONIMOS) que identifican un
# color. Si el texto menciona un color, el producto candidato debe
# compartir esa palabra: evita ofrecer "Ng" cuando se pidio "Bco" solo
# porque el resto del nombre coincidia.
PALABRAS_COLOR = {
    "ng", "bco", "gris", "jaspe", "azul", "osc", "marfil", "verde",
    "menta", "coral", "bb", "jade", "rey", "beige", "rojo", "rosado",
    "claro", "petroleo",
}

# "co" (cuello redondo, C/O) y "cv" (cuello en V, C/V) son prendas
# distintas: si el texto especifica el tipo de cuello, el candidato debe
# coincidir exactamente para no ofrecer una V donde se pidio una redonda.
TIPOS_CUELLO = {"co", "cv"}

# Frases en lenguaje natural -> como aparecen realmente en el nombre del
# producto. Se aplican de la mas larga a la mas corta para no romper una
# frase compuesta reemplazando primero una de sus partes.
SINONIMOS = {
    "camisetas": "camiseta",
    "camisas": "camiseta",
    "camisa": "camiseta",
    "blusas": "blusa tiras",
    "blusa": "blusa tiras",
    "trios": "trio",
    "buzos": "buso",
    "buzo": "buso",
    "busos": "buso",
    "sudaderas": "sudadera",
    "bicicleteros": "bicicletero",
    "bikers": "biker",

    "cuello redondo": "co",
    "cuello en v": "cv",
    "cuello v": "cv",

    "negro": "ng",
    "negros": "ng",
    "negra": "ng",
    "negras": "ng",
    "blanco": "bco",
    "blancos": "bco",
    "blanca": "bco",
    "blancas": "bco",
    "jaspe": "gris jaspe",
    "azul oscuro": "azul osc",
    "azul oscura": "azul osc",
    "gris oscuro": "gris osc",
    "gris oscura": "gris osc",
    "menta": "verde menta",
    "jade": "verde jade",
    "azul rey": "azul rey",
    "bebe": "bb",
    "beba": "bb",
    "rosados": "rosado",
    "rosadas": "rosado",
    "rosada": "rosado",
    "rojos": "rojo",
    "rojas": "rojo",
    "roja": "rojo",
}

SINONIMOS_ORDENADOS = sorted(
    SINONIMOS.items(),
    key=lambda par: len(par[0]),
    reverse=True,
)


def normalizar(texto):

    texto = (texto or "").lower()

    texto = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )

    # "C/O" y "C/V" deben quedar como un solo token (co/cv): de lo
    # contrario el "/" se pierde al tokenizar y quedan como letras
    # sueltas "c", "o", "v" que no distinguen cuello redondo de cuello V.
    texto = re.sub(r"\bc\s*/\s*o\b", "co", texto)
    texto = re.sub(r"\bc\s*/\s*v\b", "cv", texto)

    for frase, reemplazo in SINONIMOS_ORDENADOS:
        texto = texto.replace(frase, reemplazo)

    return re.sub(r"\s+", " ", texto).strip()


def tokenizar(texto):
    return re.findall(r"[a-z0-9]+", texto)


def _codigo_compacto(codigo):
    return re.sub(r"[\s-]+", "", (codigo or "").lower())


def buscar_por_codigo(productos, texto_normalizado):

    compacto = re.sub(r"[\s-]+", "", texto_normalizado)

    if not compacto:
        return None

    for producto in productos:

        codigo_compacto = _codigo_compacto(producto.codigo)

        if codigo_compacto and codigo_compacto in compacto:
            return producto

    return None


def _interseccion_compatible(tokens_producto, tokens_texto, universo):

    valores_texto = tokens_texto & universo

    if not valores_texto:
        return True

    valores_producto = set(tokens_producto) & universo

    return bool(valores_producto & valores_texto)


def _puntuar(tokens_producto, tokens_texto):

    if not tokens_producto:
        return 0.0

    if not _interseccion_compatible(tokens_producto, tokens_texto, PALABRAS_CATEGORIA):
        return 0.0

    if not _interseccion_compatible(tokens_producto, tokens_texto, TALLAS_TEXTO):
        return 0.0

    if not _interseccion_compatible(tokens_producto, tokens_texto, PALABRAS_COLOR):
        return 0.0

    if not _interseccion_compatible(tokens_producto, tokens_texto, TIPOS_CUELLO):
        return 0.0

    coincidencias = sum(
        1
        for token in tokens_producto
        if token in tokens_texto
    )

    return coincidencias / len(tokens_producto)


def mejor_producto(productos, texto, umbral=UMBRAL_COINCIDENCIA):
    """Encuentra el producto cuyo nombre coincide mejor con el texto dado.

    Requiere que un porcentaje alto (umbral) de las palabras del nombre
    del producto aparezcan como palabras completas en el texto, en
    cualquier orden. Esto evita que una sola palabra corta y generica
    (una talla, una preposicion) haga coincidir el producto equivocado.
    """

    texto_normalizado = normalizar(texto)

    por_codigo = buscar_por_codigo(productos, texto_normalizado)

    if por_codigo:
        return por_codigo, 1.0

    tokens_texto = set(tokenizar(texto_normalizado))

    mejor = None
    mejor_score = 0.0

    for producto in productos:

        tokens_producto = tokenizar(normalizar(producto.nombre))

        score = _puntuar(tokens_producto, tokens_texto)

        if score > mejor_score or (
            score == mejor_score
            and mejor is not None
            and len(tokens_producto) > len(tokenizar(normalizar(mejor.nombre)))
        ):
            mejor_score = score
            mejor = producto

    if mejor_score >= umbral:
        return mejor, mejor_score

    return None, 0.0


def buscar_producto_individual(db, texto):

    productos = db.query(Producto).all()

    producto, _score = mejor_producto(productos, texto)

    return producto


def extraer_items(db, texto):
    """Busca menciones de "<cantidad> <producto>" en el texto, sin exigir
    que el nombre del producto aparezca literal: cada numero encontrado
    se asocia con las palabras que le siguen hasta el proximo numero (o
    el final del texto), y ese fragmento se compara contra el catalogo."""

    productos = db.query(Producto).all()

    texto_normalizado = normalizar(texto)

    numeros = list(re.finditer(r"\d+", texto_normalizado))

    items = []

    for indice, coincidencia in enumerate(numeros):

        cantidad = int(coincidencia.group())

        inicio = coincidencia.end()
        fin = (
            numeros[indice + 1].start()
            if indice + 1 < len(numeros)
            else len(texto_normalizado)
        )

        fragmento = texto_normalizado[inicio:fin]

        producto, score = mejor_producto(productos, fragmento)

        if producto and score >= UMBRAL_COINCIDENCIA:
            items.append({
                "producto": producto,
                "cantidad": cantidad,
            })

    return items
