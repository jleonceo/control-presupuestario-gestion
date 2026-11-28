"""Banco de informes: comprueba un HTML contra las reglas de salida que se pueden medir sin navegador.

Reglas: `../reglas_de_salida.md`.

Uso:  python comprobar_informe.py <informe.html>

Sale con:
  0  comprobado y limpio en las 22 comprobaciones;
  1  hay algún incumplimiento (cada uno sale en una línea que empieza por [ID]);
  2  no se ha podido leer: no existe, está vacío, no es texto, no tiene etiquetas o el banco ha
     fallado por dentro. Sale con el aviso [NO-LEIDO]. Un 2 nunca quiere decir «limpio».

Las 22 comprobaciones, con su id:
  E1        sin modo oscuro; fondo de html, body y :root blanco; ningún fondo de los tres grises oscuros
  E2-E3     todo color del HTML y de los SVG está en la lista permitida (paleta, neutros y blanco)
  E3-texto  el texto solo va en #0b0b0b o #52514e (CSS `color` o `fill` de un texto del SVG); los demás
            colores permitidos no llegan a 4,5:1. Un color que no está permitido lo señala E2-E3
  E4        toda familia de letra empieza por "Segoe UI", acaba en sans-serif y ninguna tiene remate
  E5        todo tamaño de letra está en 13, 15, 16, 20, 28 o 36 px
  E5-svg    todo <svg> lleva ancho y alto en px o sin unidades, nunca en pt
  E4-E5-svg todo <svg> tiene al menos un <text>: si no, la letra va convertida en dibujo
  E6        ninguna esquina pasa de 4 px y no hay sombras
  E7        sin animaciones, transiciones ni @keyframes
  E8        sin degradados, efecto cristal, rayas de color a un lado de un bloque ni emojis
  G7        sin PNG ni JPG, ni como fichero ni metidos en el HTML
  S1        hay un panel (<nav> con algún botón o enlace) y al menos una página (<section>)
  S3        el alto estimado de cada página no pasa de 650 px (1366 × 768 con el navegador abierto);
            la estimación suma bloques con las medidas de estilo.css, y la captura sigue mandando
  C2        ninguna página tiene más de cuatro cifras clave
  T1        ningún título de página (<h1>) lleva dos puntos (la coma vale desde el 07/10: el título dice la
            conclusión)
  T2        ninguna página pasa de 150 palabras de texto
  D3        ninguna cifra del texto (con punto de miles o coma decimal) está además en una cifra clave, una
            tabla o un gráfico de la misma página: cada cifra, una vez (desde el 07/10; sustituye a la T3 de
            antes, que obligaba a repetirla)
  G2        todo gráfico va en un bloque `grafico` con un subtítulo `g-subtitulo` que dice «Fuente:»
  F1        detrás de cada tabla, el primer texto empieza por «Fuente:»; ni esa fuente ni la de un gráfico
            nombran un fichero (desde el 07/10: el fichero de cada cifra va en el anexo)
  TB2       toda celda numérica de una tabla va a la derecha, con punto de miles (salvo años) y con los
            mismos decimales en toda la columna. Una columna de identificadores (cabecera «Cliente», «Id»,
            «Código», «Referencia») no lleva cifras: va como texto
  G3        los colores de la paleta que usa un gráfico son los primeros de la paleta, en su orden
  RED       no carga nada de internet

Contrato con `informe.py`, del que dependen S1, S3, C2, T2, D3 y G2: una página es un <section>; una
cifra clave, un elemento con la clase `cifra-clave`; el texto de una página, lo que va en <p> y <li>
fuera de gráficos, tablas, panel y cifras clave; un gráfico, un bloque `grafico` con `g-titulo` y
`g-subtitulo` (el `g-titulo` puede faltar en una página de resultado), y dos lado a lado, un bloque `fila`; el
rótulo de un apartado, un <h2> hijo directo de la página, y una tabla con su gráfico al lado, un bloque `lado` con
los dos dentro (desde el 10/11, informe por resultados). Un informe hecho de otra forma puede tener cifras
clave que C2 no ve: por eso esas comprobaciones solo garantizan algo en informes montados con
`informe.py`. `informe.py` hace la misma cuenta de alto al montar, con las mismas medidas (ALTO), y
las dos tienen que dar lo mismo: así las piezas funcionan copiadas a un caso sin el banco.

Lo que no mide (queda para la captura de pantalla y la lectura de una persona) son los criterios de aceptación del informe.
"""
import math
import os
import re
import sys
from html.parser import HTMLParser

PALETA = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
NEUTROS = ["#ffffff", "#0b0b0b", "#52514e", "#898781", "#e1e0d9"]
PERMITIDOS = set(PALETA) | set(NEUTROS)
COLORES_TEXTO = {"#0b0b0b", "#52514e"}
TAMANOS = {13, 15, 16, 20, 28, 36}
FONDOS_OSCUROS = {"#0b0b0b", "#52514e", "#898781"}
NO_LEIDO = "[NO-LEIDO]"
LINEAS_POR_COMPROBACION = 10

REGLA = {
    "E1": "E1", "E2-E3": "E2 y E3", "E3-texto": "E3", "E4": "E4", "E5": "E5", "E5-svg": "E5",
    "E4-E5-svg": "E4 y E5", "E6": "E6", "E7": "E7", "E8": "E8", "G7": "G7", "S1": "S1", "S3": "S3",
    "C2": "C2", "T1": "T1", "T2": "T2", "D3": "D3", "G2": "G2", "F1": "F1", "TB2": "TB2", "G3": "G3",
    "RED": "sin internet",
}

# S3: alto que se ve de una página en una pantalla de 1366 × 768 con el navegador abierto, y lo que ocupa cada
# bloque con estilo.css, medido el 04/10 en Edge a 1366 × 650 sobre el informe de ejemplo: la estimación quedó entre
# 5 y 45 px por encima de la medida en las ocho páginas. «arriba» lleva 12 px de holgura sobre los 24 del margen.
# Es una estimación: la medida de verdad es la captura a 1366 × 650.
ALTO_UTIL = 650
# Plantilla del 04/10 (ONS, GOV.UK y Observable). Cada bloque cuenta su margen de arriba, su contenido y su margen de
# abajo; entre dos bloques seguidos queda el mayor de los dos márgenes, como hace el navegador, y el de abajo del último
# no se ve. Son las mismas medidas y la misma cuenta que en informe.py, y las dos tienen que dar lo mismo.
# El rótulo de un apartado (<h2>) va a 20 px: 26 de línea, 20 encima y 8 debajo (informe por resultados, 10/11).
ALTO = {"h2": 26, "h2_arriba": 20, "h2_abajo": 8, "arriba": 24, "h1": 35, "h1_abajo": 12, "cifras": 73, "cifras_arriba": 15, "cifras_abajo": 30,
        "linea_cifra": 19.5, "letra_cifra": 6.8, "ancho_cifras": 1024, "hueco_cifras": 32, "linea_texto": 22.5,
        "parrafo": 12, "caracteres_linea": 85, "caracteres_pregunta": 80, "linea_g_titulo": 26, "letra_g_titulo": 10.5,
        "g_titulo_abajo": 4, "linea_g_sub": 24, "letra_g_sub": 9.2, "g_sub_abajo": 16, "fuente_arriba": 8,
        "linea_fuente": 19.5, "letra_fuente": 7.3, "bloque": 30, "ancho_columna_fila": 500, "fila_tabla": 32,
        "fila_tabla_texto": 34.5, "linea_celda": 19.5, "linea_celda_texto": 22.5, "letra_celda": 6.6,
        "letra_celda_texto": 7.4, "letra_tabla": 6.6, "letra_tabla_texto": 7.6, "relleno_celda": 16,
        "ancho_pagina": 1024, "hueco_lado": 32, "ancho_otro": 640, "letra_texto": 7.6}
# Las cifras clave van en cuatro casillas iguales, haya las que haya
CASILLAS_CIFRAS = 4
# Ancho de la columna derecha de un bloque lado a lado: en la variable --ancho-otro, o en el estilo de antes del 04/10
ANCHO_LADO = re.compile(r"--ancho-otro:\s*([\d.]+)px|minmax\(0,\s*1fr\)\s+([\d.]+)px")


def _lineas(caracteres, por_linea):
    return max(1, math.ceil(caracteres / por_linea)) if por_linea else 1


def alto_cifras(cifras):
    """Contenido de la fila de cifras clave: [(caracteres de la etiqueta, del contexto)]. Es la cuenta de informe.py."""
    if not cifras:
        return 0
    por_linea = ((ALTO["ancho_cifras"] - ALTO["hueco_cifras"] * (CASILLAS_CIFRAS - 1)) / CASILLAS_CIFRAS
                 / ALTO["letra_cifra"])
    lineas = max(_lineas(et, por_linea) + _lineas(ctx, por_linea) for et, ctx in cifras)
    return ALTO["cifras"] + (lineas - 2) * ALTO["linea_cifra"]


def alto_grafico(alto_svg, titulo, subtitulo, fuente, ancho):
    """Contenido de un bloque de gráfico de `ancho` px: título, subtítulo, dibujo y fuente. Es la cuenta de informe.py."""
    # Un gráfico sin título (página de resultado) no ocupa esa línea
    alto = (_lineas(titulo, ancho / ALTO["letra_g_titulo"]) * ALTO["linea_g_titulo"] + ALTO["g_titulo_abajo"]
            if titulo else 0)
    if subtitulo:
        alto += _lineas(subtitulo, ancho / ALTO["letra_g_sub"]) * ALTO["linea_g_sub"] + ALTO["g_sub_abajo"]
    alto += alto_svg
    if fuente:
        alto += ALTO["fuente_arriba"] + _lineas(fuente, ancho / ALTO["letra_fuente"]) * ALTO["linea_fuente"]
    return alto


def alto_fila(graficos, subtitulo, fuente):
    """Contenido de una fila de dos gráficos, con el subtítulo y la fuente comunes. Es la cuenta de informe.py."""
    alto = (_lineas(subtitulo, ALTO["ancho_pagina"] / ALTO["letra_g_sub"]) * ALTO["linea_g_sub"] + ALTO["g_sub_abajo"]
            if subtitulo else 0)
    alto += max(alto_grafico(a, t, st, f, ALTO["ancho_columna_fila"]) for a, t, st, f in graficos)
    if fuente:
        alto += ALTO["fuente_arriba"] + _lineas(fuente, ALTO["ancho_pagina"] / ALTO["letra_fuente"]) * ALTO["linea_fuente"]
    return alto


def alto_tabla(filas, fuente, disponible, texto=False):
    """Contenido de una tabla con su fuente, en un sitio de `disponible` px; las celdas que no caben se parten. Es la
    cuenta de informe.py."""
    fila, linea, letra = ((ALTO["fila_tabla_texto"], ALTO["linea_celda_texto"], ALTO["letra_celda_texto"]) if texto
                          else (ALTO["fila_tabla"], ALTO["linea_celda"], ALTO["letra_celda"]))
    letra_ancho = ALTO["letra_tabla_texto" if texto else "letra_tabla"]
    naturales = [max(f[c] for f in filas) * letra_ancho + ALTO["relleno_celda"] for c in range(len(filas[0]))]
    anchos = naturales if sum(naturales) <= disponible else [disponible * n / sum(naturales) for n in naturales]
    alto = 0
    for f in filas:
        lineas = max(_lineas(n * letra, a - ALTO["relleno_celda"]) for n, a in zip(f, anchos))
        alto += fila + (lineas - 1) * linea
    return alto + ALTO["fuente_arriba"] + _lineas(fuente, disponible / ALTO["letra_fuente"]) * ALTO["linea_fuente"]


def alto_texto(parrafos, por_linea):
    """Contenido de una columna de párrafos. Es la cuenta de informe.py."""
    return sum(_lineas(c, por_linea) * ALTO["linea_texto"] + ALTO["parrafo"] for c in parrafos)


def alto_columna(piezas, ancho):
    """Contenido de una columna de texto de `ancho` px: [("h2" o "p", caracteres)], en su orden. El primer rótulo no
    deja hueco encima y entre dos piezas queda el mayor margen. Es la cuenta de informe.py."""
    alto, abajo = 0, 0
    for i, (clase, caracteres) in enumerate(piezas):
        if clase == "h2":
            alto += ((max(abajo, ALTO["h2_arriba"]) if i else 0)
                     + _lineas(caracteres, ancho / ALTO["letra_g_titulo"]) * ALTO["h2"])
            abajo = ALTO["h2_abajo"]
        else:
            alto += abajo + _lineas(caracteres, ancho / ALTO["letra_texto"]) * ALTO["linea_texto"]
            abajo = ALTO["parrafo"]
    return alto + abajo


def apilar(bloques):
    """Alto de una página: [(margen de arriba, contenido, margen de abajo)]. Es la cuenta de informe.py."""
    alto = ALTO["arriba"]
    for i, (arriba, contenido, _) in enumerate(bloques):
        alto += contenido + (max(bloques[i - 1][2], arriba) if i else arriba)
    return round(alto)


# TB2: columna de identificadores, por su cabecera; «Clientes» (un recuento) no lo es
IDENTIFICADOR = re.compile(r"^(cliente|id|identificador|c[óo]digo|referencia|n\.?º de cliente)(\s|$)", re.I)
# Nombre de un fichero de datos o de código en una fuente (F1, desde el 07/10)
FICHERO = re.compile(r"[\w./-]+\.(?:csv|json|parquet|xlsx|py)\b", re.I)
CIFRA_EN_TEXTO = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+")

VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
          "track", "wbr", "param"}
ATRIBUTOS_COLOR = {"fill", "stroke", "stop-color", "color", "flood-color", "lighting-color", "bgcolor"}
PROPIEDADES_COLOR = {
    "color", "background", "background-color", "border", "border-color", "outline", "outline-color",
    "fill", "stroke", "stop-color", "flood-color", "lighting-color", "text-decoration",
    "text-decoration-color", "column-rule", "column-rule-color", "caret-color", "accent-color",
    "scrollbar-color", "box-shadow", "text-shadow",
}
LADOS = ["left", "right", "top", "bottom", "inline-start", "inline-end", "block-start", "block-end"]
for _l in LADOS:
    PROPIEDADES_COLOR |= {"border-" + _l, "border-" + _l + "-color"}

NOMBRES_COLOR = set("""aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue
blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan
darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen
darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey
darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite
forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink
indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral
lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen
lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta
maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue
mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite
navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise
palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown
royalblue saddlebrown salmon seagreen seashell sienna silver skyblue slateblue slategray slategrey snow
springgreen steelblue tan teal thistle tomato turquoise violet wheat whitesmoke yellow yellowgreen
canvastext graytext highlight highlighttext linktext buttontext""".split())

SERIFAS = {"georgia", "times", "times new roman", "cambria", "garamond", "palatino", "palatino linotype",
           "book antiqua", "baskerville", "didot", "bodoni", "merriweather", "playfair display", "lora",
           "constantia", "century schoolbook", "minion pro", "charter", "iowan old style"}

EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]")
DEGRADADO = re.compile(r"(repeating-)?(linear|radial|conic)-gradient", re.I)
HEX = re.compile(r"#([0-9a-fA-F]{3,8})\b")
FUNC_COLOR = re.compile(r"\b(rgba?|hsla?)\(([^)]*)\)", re.I)
URL = re.compile(r"url\(([^)]*)\)", re.I)
EXTERNO = re.compile(r"^\s*['\"]?\s*(https?:)?//", re.I)
NUMERO = re.compile(
    r"^[−–+\-]?\s*[€$]?\s*(\d{1,3}(?:[.   ]\d{3})+|\d+)(,\d+)?\s*(%|€|pp|x|×)?$"
)


# --------------------------------------------------------------------------------------------
# CSS
# --------------------------------------------------------------------------------------------

def partir(texto, separador):
    """Parte por `separador` respetando paréntesis y comillas (un data: lleva ';' dentro)."""
    partes, actual, nivel, comilla = [], [], 0, None
    for c in texto:
        if comilla:
            actual.append(c)
            if c == comilla:
                comilla = None
            continue
        if c in "\"'":
            comilla = c
        elif c == "(":
            nivel += 1
        elif c == ")":
            nivel = max(0, nivel - 1)
        elif c == separador and nivel == 0:
            partes.append("".join(actual))
            actual = []
            continue
        actual.append(c)
    partes.append("".join(actual))
    return partes


def declaraciones(texto):
    """'a: b; c: d' -> [(prop, valor)] con la propiedad en minúsculas y sin !important."""
    salida = []
    for trozo in partir(texto, ";"):
        if ":" not in trozo:
            continue
        prop, valor = trozo.split(":", 1)
        prop = prop.strip().lower()
        valor = re.sub(r"!\s*important", "", valor, flags=re.I).strip()
        if prop:
            salida.append((prop, valor))
    return salida


def reglas_css(css):
    """Recorre las llaves. Devuelve [(selector, [(prop, valor)], contextos, posición)]."""
    css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), css, flags=re.S)
    salida, pila, inicio = [], [], 0
    comilla = None
    for i, c in enumerate(css):
        if comilla:
            if c == comilla:
                comilla = None
            continue
        if c in "\"'":
            comilla = c
        elif c == "{":
            preludio = css[inicio:i].strip()
            pila.append({"preludio": preludio, "abre": i + 1, "hijas": False})
            if len(pila) > 1:
                pila[-2]["hijas"] = True
            inicio = i + 1
        elif c == "}":
            if not pila:
                inicio = i + 1
                continue
            nodo = pila.pop()
            if not nodo["hijas"]:
                cuerpo = css[nodo["abre"]:i]
                # declaraciones sueltas antes de un '}' de regla: el cuerpo entero
                contextos = [n["preludio"] for n in pila]
                salida.append((nodo["preludio"], declaraciones(cuerpo), contextos, nodo["abre"]))
            inicio = i + 1
        elif c == ";" and (not pila or pila[-1]["hijas"]):
            inicio = i + 1  # fin de una sentencia suelta (@import, @charset)
    return salida


def es_oscuro(selector, contextos):
    texto = " ".join(contextos + [selector]).lower().replace(" ", "")
    return ("prefers-color-scheme:dark" in texto) or ("data-theme=\"dark\"" in texto) \
        or ("data-theme='dark'" in texto) or ("data-theme=dark" in texto)


def normalizar_hex(h):
    h = h.lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    if len(h) == 8:
        return "#" + h[:6] if h[6:] == "ff" else "#" + h + " (con transparencia)"
    if len(h) == 6:
        return "#" + h
    return None


def colores(valor, nombres=True):
    """Colores de un valor CSS, normalizados a #rrggbb. Lo que no se reconoce sale tal cual."""
    sin_url = URL.sub(" ", valor)
    salida = []
    for m in HEX.finditer(sin_url):
        n = normalizar_hex(m.group(1))
        if n:
            salida.append(n)
    for m in FUNC_COLOR.finditer(sin_url):
        tipo, args = m.group(1).lower(), m.group(2)
        nums = re.findall(r"[-\d.]+%?", args)
        if tipo.startswith("rgb") and len(nums) >= 3:
            try:
                rgb = [round(float(x[:-1]) * 2.55) if x.endswith("%") else round(float(x)) for x in nums[:3]]
                alfa = 1.0
                if len(nums) > 3:
                    alfa = float(nums[3][:-1]) / 100 if nums[3].endswith("%") else float(nums[3])
                h = "#" + "".join("%02x" % max(0, min(255, v)) for v in rgb)
                salida.append(h if alfa >= 1 else h + " (con transparencia)")
            except ValueError:
                salida.append(m.group(0))
        else:
            salida.append(m.group(0))
    if nombres:
        limpio = FUNC_COLOR.sub(" ", sin_url)
        for palabra in re.findall(r"[a-zA-Z][a-zA-Z-]*", limpio):
            p = palabra.lower()
            if p == "white":
                salida.append("#ffffff")
            elif p in NOMBRES_COLOR:
                salida.append(p)
    return salida


def familias(valor):
    return [f.strip().strip("\"'").strip().lower() for f in partir(valor, ",") if f.strip()]


ATAJO_LETRA = re.compile(
    r"(?P<tam>[\d.]+(?:px|pt|em|rem|%|ex|ch|vw|vh)?|xx-small|x-small|small|medium|large|x-large|xx-large|"
    r"smaller|larger)(?:\s*/\s*\S+)?\s+(?P<fam>[^\s].*)$", re.I)


def partir_atajo_letra(valor):
    """'bold 16px/1.5 "Segoe UI", sans-serif' -> ('16px', '"Segoe UI", sans-serif')."""
    v = valor.strip()
    if v.lower() in ("inherit", "initial", "unset", "revert", "caption", "icon", "menu",
                     "message-box", "small-caption", "status-bar"):
        return None, None
    m = ATAJO_LETRA.search(v)
    if not m:
        return None, None
    return m.group("tam"), m.group("fam")


# --------------------------------------------------------------------------------------------
# Lectura del HTML
# --------------------------------------------------------------------------------------------

class Lector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila = []
        self.css = []          # (texto, línea, índice de svg o None)
        self.decl = []         # dict: prop, valor, linea, origen, svg, selector, oscuro, contextos
        self.svgs = []         # dict: linea, ancho, alto, textos
        self.textos_svg = []   # (línea, relleno efectivo, svg)
        self.secciones = []    # dict: linea, cifras, palabras, parrafos, cifras_texto, cifras_fuente
        self.navs = []         # dict: linea, enlaces
        self.celdas = []       # dict: linea, clases, estilo, align, texto, tabla, columna
        self.titulos = []      # (línea, texto de un <h1>)
        self.graficos = []     # dict: linea, seccion, fila, subtitulo, altos
        self.tablas = []       # dict: linea, seccion, filas, columna, lado, celdas (caracteres por fila), fuente
        self.lados = []        # dict: seccion, ancho, parrafos
        self.filas = []        # dict: seccion, subtitulo, fuente (comunes a los dos gráficos de una fila)
        self.hallazgos_directos = []  # (id, línea, mensaje)
        self.svg_actual = None
        self.fuente_pendiente = None  # línea de una tabla que espera su «Fuente:»
        self.fuentes_tabla = []       # (línea, texto de la fuente de una tabla), para F1
        self.etiquetas = 0

    # -- utilidades de la pila
    def _dentro(self, *tags):
        return any(n["tag"] in tags for n in self.pila)

    def _ultimo(self, tag):
        for n in reversed(self.pila):
            if n["tag"] == tag:
                return n
        return None

    def _ultimo_con(self, clave):
        for n in reversed(self.pila):
            if clave in n:
                return n
        return None

    def _cerrar_implicitas(self, tag):
        cierres = {"p": {"p"}, "li": {"li", "p"}, "td": {"td", "th", "p"}, "th": {"td", "th", "p"},
                   "tr": {"td", "th", "tr"}}
        if tag in cierres:
            while self.pila and self.pila[-1]["tag"] in cierres[tag]:
                self._sacar()

    def _sacar(self):
        nodo = self.pila.pop()
        if nodo["tag"] == "svg" and nodo.get("svg_raiz"):
            self.svg_actual = None
        if nodo["tag"] == "h1":
            self.titulos.append((nodo["linea"], nodo.get("texto", "")))
        if nodo["tag"] == "table":
            self.fuente_pendiente = nodo["linea"]
        if nodo["tag"] == "section" and self.fuente_pendiente is not None:
            self._sin_fuente()
        return nodo

    def _sin_fuente(self):
        self.hallazgos_directos.append(("F1", self.fuente_pendiente, "la tabla no lleva «Fuente:» debajo"))
        self.fuente_pendiente = None

    def close(self):
        super().close()
        if self.fuente_pendiente is not None:
            self._sin_fuente()

    def handle_starttag(self, tag, attrs):
        self.etiquetas += 1
        linea = self.getpos()[0]
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        clases = set(a.get("class", "").split())
        self._cerrar_implicitas(tag)

        nodo = {"tag": tag, "clases": clases, "linea": linea}
        en_svg = self._dentro("svg") or tag == "svg"

        # SVG raíz
        if tag == "svg" and not self._dentro("svg"):
            self.svgs.append({"linea": linea, "ancho": a.get("width"), "alto": a.get("height"), "textos": 0})
            self.svg_actual = len(self.svgs) - 1
            nodo["svg_raiz"] = True

        # estilo en línea
        if "style" in a:
            for prop, valor in declaraciones(a["style"]):
                self.decl.append({"prop": prop, "valor": valor, "linea": linea, "origen": "en línea",
                                  "svg": self.svg_actual, "en_svg": en_svg, "selector": "<%s>" % tag,
                                  "oscuro": False, "contextos": []})

        # atributos de presentación
        for attr in ATRIBUTOS_COLOR | {"font-family", "font-size"}:
            if attr in a and (attr != "color" or en_svg):
                self.decl.append({"prop": attr, "valor": a[attr], "linea": linea, "origen": "atributo",
                                  "svg": self.svg_actual, "en_svg": en_svg, "selector": "<%s>" % tag,
                                  "oscuro": False, "contextos": []})

        # relleno efectivo en el SVG (se hereda)
        if en_svg:
            propio = a.get("fill")
            for prop, valor in declaraciones(a.get("style", "")):
                if prop == "fill":
                    propio = valor
            padre = next((n.get("relleno") for n in reversed(self.pila) if "relleno" in n), None)
            nodo["relleno"] = propio if propio is not None else padre
            if tag in ("text", "tspan"):
                self.textos_svg.append((linea, nodo["relleno"], self.svg_actual))
                if tag == "text" and self.svg_actual is not None:
                    self.svgs[self.svg_actual]["textos"] += 1

        # E6: esquinas en el SVG
        if tag == "rect":
            for attr in ("rx", "ry"):
                if attr in a:
                    try:
                        if float(re.sub(r"[a-z%]+$", "", a[attr].strip())) > 4:
                            self.hallazgos_directos.append(("E6", linea, "esquina de %s en un <rect> del SVG" % a[attr]))
                    except ValueError:
                        pass

        # E7 y E8 por etiqueta
        if tag in ("animate", "animatetransform", "animatemotion", "set") and en_svg:
            self.hallazgos_directos.append(("E7", linea, "animación <%s> en un SVG" % tag))
        if tag in ("lineargradient", "radialgradient"):
            self.hallazgos_directos.append(("E8", linea, "degradado <%s> en un SVG" % tag))

        # E1: color-scheme en meta y fondo con bgcolor
        if tag == "meta" and a.get("name", "").lower() == "color-scheme" and "dark" in a.get("content", "").lower():
            self.hallazgos_directos.append(("E1", linea, "<meta name=\"color-scheme\"> pide modo oscuro"))

        # G7 y RED por atributos de recurso
        for attr in ("src", "href", "xlink:href", "srcset", "data", "poster"):
            if attr not in a:
                continue
            valor = a[attr]
            if tag in ("img", "source", "image", "input", "video") and re.search(r"\.(png|jpe?g)(\?|#|\s|,|$)", valor, re.I) \
                    and not valor.strip().lower().startswith("data:"):
                self.hallazgos_directos.append(("G7", linea, "imagen %s en <%s>" % (valor[:60], tag)))
            carga = tag in ("script", "img", "iframe", "source", "audio", "video", "embed", "object",
                            "track", "input", "image", "use", "link", "frame")
            if carga and EXTERNO.match(valor):
                self.hallazgos_directos.append(("RED", linea, "<%s> carga %s" % (tag, valor[:80])))

        # estructura
        seccion = self._ultimo("section")
        if tag == "section":
            self.secciones.append({"linea": linea, "cifras": 0, "palabras": 0, "parrafos": [],
                                   "cifras_texto": [], "cifras_fuente": set(), "cifras_textos": [], "bloques": []})
            nodo["seccion"] = len(self.secciones) - 1
        # Los bloques de la página, en su orden, para la cuenta de alto (S3)
        directo = seccion is not None and self.pila and self.pila[-1] is seccion
        if ("fila-bloque" in clases or ("fila" in clases and not self._ultimo_con("fila_bloque"))) and seccion is not None:
            self.filas.append({"seccion": seccion["seccion"], "subtitulo": "", "fuente": ""})
            nodo["fila_bloque"] = len(self.filas) - 1
        if "lado" in clases and seccion is not None:
            m = ANCHO_LADO.search(a.get("style", ""))
            self.lados.append({"seccion": seccion["seccion"],
                               "ancho": float(m.group(1) or m.group(2)) if m else 0.0, "parrafos": [],
                               "piezas": []})
            nodo["lado"] = len(self.lados) - 1
        if directo:
            bloques = self.secciones[seccion["seccion"]]["bloques"]
            bloque = None
            if tag == "h1":
                bloque = {"clase": "h1"}
            elif tag == "h2":
                # El rótulo de un apartado: sus caracteres se cuentan como los de un párrafo
                bloque = {"clase": "h2", "caracteres": 0}
                nodo["bloque_texto"] = bloque
            elif tag == "p":
                bloque = {"clase": "pregunta" if "pregunta" in clases else "parrafo", "caracteres": 0}
                nodo["bloque_texto"] = bloque
            elif "cifras" in clases:
                bloque = {"clase": "cifras"}
            elif "fila_bloque" in nodo:
                bloque = {"clase": "fila", "fila": nodo["fila_bloque"]}
            elif "grafico" in clases:
                bloque = {"clase": "grafico", "grafico": len(self.graficos)}
            elif tag == "table":
                bloque = {"clase": "tabla", "tabla": len(self.tablas)}
            elif "lado" in nodo:
                bloque = {"clase": "lado", "lado": nodo["lado"]}
            if bloque:
                bloques.append(bloque)
        if "fila" in clases:
            nodo["fila"] = linea
        lado = self._ultimo_con("lado") if "lado" not in clases else None
        if "fuente" in clases and self.tablas and seccion is not None \
                and self.tablas[-1]["seccion"] == seccion["seccion"]:
            nodo["fuente_tabla"] = len(self.tablas) - 1
        if "grafico" in clases:
            fila = self._ultimo_con("fila")
            fila_bloque = self._ultimo_con("fila_bloque")
            self.graficos.append({"linea": linea, "seccion": seccion["seccion"] if seccion else None,
                                  "fila": fila["fila"] if fila else None, "subtitulo": "", "titulo": "", "altos": [],
                                  "fuente": "", "lado": lado["lado"] if lado else None,
                                  "fila_bloque": fila_bloque["fila_bloque"] if fila_bloque else None})
            nodo["grafico"] = len(self.graficos) - 1
        if tag == "svg" and nodo.get("svg_raiz"):
            grafico = self._ultimo_con("grafico")
            if grafico is not None:
                try:
                    alto = float(re.sub(r"px$", "", a.get("height", "").strip()))
                except ValueError:
                    alto = 0.0
                self.graficos[grafico["grafico"]]["altos"].append(alto)
            elif seccion is not None:
                self.hallazgos_directos.append(("G2", linea, "gráfico fuera de un bloque «grafico» con su título y su "
                                                             "subtítulo"))
        if tag == "table":
            self.tablas.append({"linea": linea, "seccion": seccion["seccion"] if seccion else None, "filas": 0,
                                "columna": -1, "lado": lado["lado"] if lado else None, "celdas": [],
                                "fuente": 0, "texto": "texto" in clases})
            nodo["tabla"] = len(self.tablas) - 1
        tabla = self._ultimo("table")
        if tag == "tr" and tabla is not None:
            self.tablas[tabla["tabla"]]["filas"] += 1
            self.tablas[tabla["tabla"]]["columna"] = -1
            self.tablas[tabla["tabla"]]["celdas"].append([])
        if tag in ("td", "th") and tabla is not None:
            self.tablas[tabla["tabla"]]["columna"] += 1
            if self.tablas[tabla["tabla"]]["celdas"]:
                self.tablas[tabla["tabla"]]["celdas"][-1].append("")
                nodo["texto_celda"] = tabla["tabla"]
        if tag == "th" and tabla is not None:
            t = self.tablas[tabla["tabla"]]
            t.setdefault("cabeceras", {})[t["columna"]] = ""
            nodo["cabecera"] = (tabla["tabla"], t["columna"])
        if tag in ("p", "li") and seccion is not None and not self._dentro("svg", "table", "nav") \
                and not any("cifra-clave" in n["clases"] or "grafico" in n["clases"] for n in self.pila):
            if lado is not None:
                self.lados[lado["lado"]]["parrafos"].append(0)
                self.lados[lado["lado"]]["piezas"].append(["p", 0])
                nodo["parrafo_lado"] = lado["lado"]
            else:
                self.secciones[seccion["seccion"]]["parrafos"].append(0)
                nodo["parrafo"] = seccion["seccion"]
        # El rótulo de un apartado dentro de la columna de texto de un bloque lado a lado
        if tag == "h2" and lado is not None and seccion is not None:
            self.lados[lado["lado"]]["piezas"].append(["h2", 0])
            nodo["parrafo_lado"] = lado["lado"]
        if tag == "nav":
            self.navs.append({"linea": linea, "enlaces": 0})
            nodo["nav"] = len(self.navs) - 1
        if tag in ("a", "button"):
            n = self._ultimo("nav")
            if n is not None:
                self.navs[n["nav"]]["enlaces"] += 1
        if "cifra-clave" in clases:
            s = self._ultimo("section")
            if s is not None:
                self.secciones[s["seccion"]]["cifras"] += 1
                self.secciones[s["seccion"]]["cifras_textos"].append(["", ""])
                nodo["cifra"] = s["seccion"]
        if tag == "td":
            self.celdas.append({"linea": linea, "clases": clases, "estilo": a.get("style", ""),
                                "align": a.get("align", ""), "texto": "",
                                "tabla": tabla["tabla"] if tabla else None,
                                "columna": self.tablas[tabla["tabla"]]["columna"] if tabla else None})
            nodo["celda"] = len(self.celdas) - 1
        if tag == "body" and a.get("bgcolor") and colores(a["bgcolor"]) != ["#ffffff"]:
            self.hallazgos_directos.append(("E1", linea, "fondo de <body> %s" % a["bgcolor"]))
        if tag == "style":
            nodo["css_linea"] = linea

        if tag not in VACIOS:
            self.pila.append(nodo)

    def handle_endtag(self, tag):
        if not any(n["tag"] == tag for n in self.pila):
            return
        while self.pila:
            if self._sacar()["tag"] == tag:
                break

    def handle_data(self, data):
        linea = self.getpos()[0]
        if self.pila and self.pila[-1]["tag"] == "style":
            texto = data.replace("<![CDATA[", "").replace("]]>", "")
            self.css.append((texto, linea, self.svg_actual))
            return
        if self._dentro("script", "style"):
            return
        if self.fuente_pendiente is not None and data.strip():
            if data.strip().startswith("Fuente:"):
                self.fuentes_tabla.append((linea, data))
                self.fuente_pendiente = None
            else:
                self._sin_fuente()
        if EMOJI.search(data):
            self.hallazgos_directos.append(("E8", linea, "emoji %r en el texto" % EMOJI.findall(data)[0]))
        celda = next((n for n in reversed(self.pila) if n["tag"] in ("td", "th")), None)
        if celda is not None and "celda" in celda:
            self.celdas[celda["celda"]]["texto"] += data
        if celda is not None and "cabecera" in celda:
            t, col = celda["cabecera"]
            self.tablas[t]["cabeceras"][col] += data
        h1 = self._ultimo("h1")
        if h1 is not None:
            h1["texto"] = h1.get("texto", "") + data
        grafico = self._ultimo_con("grafico")
        if grafico is not None and any("g-subtitulo" in n["clases"] for n in self.pila):
            self.graficos[grafico["grafico"]]["subtitulo"] += data
        if grafico is not None and any("g-fuente" in n["clases"] for n in self.pila):
            self.graficos[grafico["grafico"]]["fuente"] += data
        fila_bloque = self._ultimo_con("fila_bloque")
        if grafico is None and fila_bloque is not None:
            for clase, campo in (("g-subtitulo", "subtitulo"), ("g-fuente", "fuente")):
                if any(clase in n["clases"] for n in self.pila):
                    self.filas[fila_bloque["fila_bloque"]][campo] += data
        bloque_texto = self._ultimo_con("bloque_texto")
        if bloque_texto is not None:
            bloque_texto["bloque_texto"]["caracteres"] += len(" ".join(data.split()))
        if grafico is not None and any("g-titulo" in n["clases"] for n in self.pila):
            self.graficos[grafico["grafico"]]["titulo"] += data
        cifra = self._ultimo_con("cifra")
        if cifra is not None:
            for i, clase in enumerate(("etiqueta", "contexto")):
                if any(clase in n["clases"] for n in self.pila):
                    self.secciones[cifra["cifra"]]["cifras_textos"][-1][i] += data
        parrafo = self._ultimo_con("parrafo")
        if parrafo is not None:
            self.secciones[parrafo["parrafo"]]["parrafos"][-1] += len(" ".join(data.split()))
        parrafo_lado = self._ultimo_con("parrafo_lado")
        if parrafo_lado is not None:
            if parrafo_lado["tag"] != "h2":
                self.lados[parrafo_lado["parrafo_lado"]]["parrafos"][-1] += len(" ".join(data.split()))
            self.lados[parrafo_lado["parrafo_lado"]]["piezas"][-1][1] += len(" ".join(data.split()))
        fuente_tabla = self._ultimo_con("fuente_tabla")
        if fuente_tabla is not None:
            self.tablas[fuente_tabla["fuente_tabla"]]["fuente"] += len(" ".join(data.split()))
        texto_celda = self._ultimo_con("texto_celda")
        if texto_celda is not None:
            self.tablas[texto_celda["texto_celda"]]["celdas"][-1][-1] += data
        s = self._ultimo("section")
        if s is None:
            return
        seccion = self.secciones[s["seccion"]]
        if self._dentro("p", "li") and not self._dentro("svg", "table", "nav") \
                and not any("cifra-clave" in n["clases"] for n in self.pila):
            seccion["palabras"] += len(re.findall(r"[^\W_]+(?:[.,'’][^\W_]+)*", data))
            seccion["cifras_texto"] += [(linea, c) for c in CIFRA_EN_TEXTO.findall(data)]
        elif self._dentro("td", "th", "text", "tspan") or any("cifra-clave" in n["clases"] for n in self.pila):
            seccion["cifras_fuente"].update(CIFRA_EN_TEXTO.findall(data))


# --------------------------------------------------------------------------------------------
# Comprobaciones
# --------------------------------------------------------------------------------------------

def comprobar(texto):
    lector = Lector()
    lector.feed(texto)
    lector.close()
    if lector.etiquetas == 0:
        return None

    hallazgos = list(lector.hallazgos_directos)

    def h(id_, linea, msg):
        hallazgos.append((id_, linea, msg))

    # declaraciones de las hojas de estilos
    for css, linea0, svg in lector.css:
        if re.search(r"@(-webkit-)?keyframes", css, re.I):
            h("E7", linea0, "@keyframes en la hoja de estilos")
        if re.search(r"prefers-color-scheme\s*:\s*dark", css, re.I):
            h("E1", linea0 + css[:re.search(r"prefers-color-scheme\s*:\s*dark", css, re.I).start()].count("\n"),
              "modo oscuro (prefers-color-scheme: dark)")
        for m in re.finditer(r"@import\s+(url\()?\s*['\"]?([^'\")\s;]+)", css, re.I):
            if EXTERNO.match(m.group(2)):
                h("RED", linea0 + css[:m.start()].count("\n"), "@import de %s" % m.group(2)[:80])
        for selector, decls, contextos, pos in reglas_css(css):
            if selector.startswith("@keyframes") or any(c.lower().startswith(("@keyframes", "@-webkit-keyframes")) for c in contextos):
                continue
            linea = linea0 + css[:pos].count("\n")
            for prop, valor in decls:
                lector.decl.append({"prop": prop, "valor": valor, "linea": linea, "origen": "hoja",
                                    "svg": svg, "en_svg": svg is not None, "selector": selector,
                                    "oscuro": es_oscuro(selector, contextos), "contextos": contextos})

    # variables de CSS (las del modo oscuro no cuentan para resolver)
    variables = {}
    for d in lector.decl:
        if d["prop"].startswith("--") and not d["oscuro"]:
            variables[d["prop"]] = d["valor"]

    def resolver(valor, prof=0):
        if prof > 8 or "var(" not in valor:
            return valor

        def sustituir(m):
            nombre, _, defecto = m.group(1).partition(",")
            return variables.get(nombre.strip(), defecto.strip())
        return resolver(re.sub(r"var\(\s*(--[\w-]+\s*(?:,[^()]*)?)\)", sustituir, valor), prof + 1)

    usos_paleta = {}  # svg -> set de colores de la paleta

    for d in lector.decl:
        prop, crudo, linea, sel = d["prop"], d["valor"], d["linea"], d["selector"]
        valor = resolver(crudo)
        donde = "en %s" % sel if sel else ""
        es_var = prop.startswith("--")
        bajo = valor.lower()

        # E2-E3: colores (el valor crudo; las variables se miran en su propia declaración)
        if es_var:
            lista = colores(crudo, nombres=crudo.strip().lower() in NOMBRES_COLOR | {"white"})
        elif prop in PROPIEDADES_COLOR or prop.startswith("border") or d["origen"] == "atributo":
            lista = colores(crudo, nombres=True)
        else:
            lista = colores(crudo, nombres=False)
        for c in lista:
            if c not in PERMITIDOS:
                h("E2-E3", linea, "color %s fuera de la lista permitida (%s %s)" % (c, prop, donde))

        if d["svg"] is not None:
            for c in colores(valor):
                if c in PALETA:
                    usos_paleta.setdefault(d["svg"], set()).add(c)

        # E3-texto: un color permitido que no es de texto
        if prop == "color" and d["origen"] != "atributo":
            for c in colores(valor):
                if c in PERMITIDOS and c not in COLORES_TEXTO:
                    h("E3-texto", linea, "texto en %s, que no es color de texto (%s)" % (c, donde))

        # E1
        if prop in ("background", "background-color"):
            fondo = colores(valor)
            partes = [p.strip().lower() for p in partir(sel, ",")]
            if not d["oscuro"] and any(p in ("html", "body", ":root") for p in partes):
                for c in fondo:
                    if c != "#ffffff":
                        h("E1", linea, "fondo %s en %s: tiene que ser blanco" % (c, sel))
            for c in fondo:
                if c in FONDOS_OSCUROS:
                    h("E1", linea, "fondo oscuro %s %s" % (c, donde))
        if prop == "color-scheme" and "dark" in bajo:
            h("E1", linea, "color-scheme pide modo oscuro %s" % donde)

        # E4 y E5
        tam, fam = None, None
        if prop == "font-family":
            fam = valor
        elif prop == "font-size":
            tam = valor
        elif prop == "font":
            tam, fam = partir_atajo_letra(valor)
        if fam and fam.strip().lower() not in ("inherit", "initial", "unset", "revert"):
            lista_f = familias(fam)
            if not lista_f or lista_f[0] != "segoe ui":
                h("E4", linea, "la letra empieza por %r y no por \"Segoe UI\" %s" % (lista_f[0] if lista_f else "", donde))
            if lista_f and lista_f[-1] != "sans-serif":
                h("E4", linea, "la letra no acaba en sans-serif: sin Segoe UI saldría otra %s" % donde)
            for f in lista_f:
                if f != "sans-serif" and ("serif" in f or f in SERIFAS):
                    h("E4", linea, "letra con remate %r %s" % (f, donde))
        if tam and tam.strip().lower() not in ("inherit", "initial", "unset", "revert"):
            m = re.fullmatch(r"\s*([\d.]+)\s*(px)?\s*", tam)
            ok = False
            if m and (m.group(2) or d["en_svg"]):
                try:
                    ok = float(m.group(1)) in TAMANOS
                except ValueError:
                    ok = False
            if not ok:
                h("E5", linea, "tamaño de letra %s (permitidos: 13, 15, 16, 20, 28 y 36 px) %s" % (tam.strip(), donde))

        # E6
        if "radius" in prop and prop.startswith("border"):
            for num, unidad in re.findall(r"(-?[\d.]+)(px|%|em|rem|pt|vw|vh|ch|ex)?", valor):
                try:
                    n = float(num)
                except ValueError:
                    continue
                if (unidad in ("px", "") and n > 4) or (unidad not in ("px", "") and n > 0):
                    h("E6", linea, "esquina de %s%s %s" % (num, unidad, donde))
        if prop in ("box-shadow", "text-shadow") and bajo.strip() not in ("none", ""):
            h("E6", linea, "sombra (%s) %s" % (prop, donde))
        if prop == "filter" and "drop-shadow" in bajo:
            h("E6", linea, "sombra (filter: drop-shadow) %s" % donde)

        # E7
        if (prop.startswith("animation") or prop.startswith("transition")) and bajo.strip() not in ("none", ""):
            h("E7", linea, "%s: %s %s" % (prop, valor.strip()[:40], donde))

        # E8
        if DEGRADADO.search(valor):
            h("E8", linea, "degradado %s" % donde)
        if prop in ("backdrop-filter", "-webkit-backdrop-filter") and bajo.strip() != "none":
            h("E8", linea, "efecto cristal (backdrop-filter) %s" % donde)
        for lado in LADOS:
            if prop in ("border-" + lado, "border-" + lado + "-width", "border-" + lado + "-color"):
                if bajo.strip() in ("none", "0", "0px", "hidden"):
                    continue
                ancho = None
                if prop.endswith("-color"):
                    ancho = 0
                else:
                    mm = re.search(r"([\d.]+)px", valor)
                    if mm:
                        ancho = float(mm.group(1))
                    elif "thick" in bajo:
                        ancho = 5
                    elif "thin" in bajo:
                        ancho = 1
                    else:
                        ancho = 3  # 'medium', y el valor por defecto de CSS si no se da
                cols = colores(valor)
                if ancho >= 3 or any(c in PALETA for c in cols):
                    h("E8", linea, "raya a un lado del bloque (%s: %s) %s" % (prop, valor.strip()[:40], donde))

        # G7 y RED en url()
        for m in URL.finditer(valor):
            dentro = m.group(1).strip().strip("\"'")
            if re.match(r"data:image/(png|jpe?g)", dentro, re.I) or re.search(r"\.(png|jpe?g)(\?|#|$)", dentro, re.I):
                h("G7", linea, "imagen en url() %s" % donde)
            if EXTERNO.match(dentro):
                h("RED", linea, "url() de internet %s" % dentro[:80])

    # G7: imágenes metidas en el HTML
    for m in re.finditer(r"data:image/(png|jpe?g)", texto, re.I):
        h("G7", texto[:m.start()].count("\n") + 1, "imagen %s metida en el HTML" % m.group(1).upper())

    # E3-texto en el SVG
    for linea, relleno, _svg in lector.textos_svg:
        for c in colores(resolver(relleno or "")):
            if c in PERMITIDOS and c not in COLORES_TEXTO:
                h("E3-texto", linea, "texto del SVG en %s, que no es color de texto" % c)

    # E5-svg y E4-E5-svg
    for i, s in enumerate(lector.svgs):
        for nombre, valor in (("ancho", s["ancho"]), ("alto", s["alto"])):
            if valor is None or not re.fullmatch(r"\s*[\d.]+\s*(px)?\s*", valor):
                h("E5-svg", s["linea"], "SVG con %s %s: tiene que ir en px o sin unidades" %
                  (nombre, "sin poner" if valor is None else repr(valor)))
        if s["textos"] == 0:
            h("E4-E5-svg", s["linea"], "SVG sin ningún <text>: la letra va convertida en dibujo y no se puede medir")

    # G3
    for svg, usados in usos_paleta.items():
        esperados = set(PALETA[:len(usados)])
        if usados != esperados:
            orden = [c for c in PALETA if c in usados]
            h("G3", lector.svgs[svg]["linea"],
              "el gráfico usa %s; con %d color(es) tienen que ser %s" % (orden, len(usados), PALETA[:len(usados)]))

    # S1
    if not any(n["enlaces"] > 0 for n in lector.navs):
        h("S1", 1, "no hay panel: falta un <nav> con botones o enlaces a las páginas")
    if not lector.secciones:
        h("S1", 1, "no hay páginas: falta al menos un <section>")

    # C2, T2 y D3
    for s in lector.secciones:
        if s["cifras"] > 4:
            h("C2", s["linea"], "la página tiene %d cifras clave (como mucho 4)" % s["cifras"])
        if s["palabras"] > 150:
            h("T2", s["linea"], "la página tiene %d palabras de texto (como mucho 150)" % s["palabras"])
        for linea, cifra in s["cifras_texto"]:
            if cifra in s["cifras_fuente"]:
                h("D3", linea, "la cifra %s del texto ya está en una cifra clave, tabla o gráfico de la página: "
                  "cada cifra, una vez" % cifra)

    # T1
    for linea, titulo in lector.titulos:
        if ":" in titulo:
            h("T1", linea, "título de página con dos puntos: %r" % " ".join(titulo.split())[:60])

    # G2
    for g in lector.graficos:
        comun = lector.filas[g["fila_bloque"]]["fuente"] if g["fila_bloque"] is not None else ""
        if g["altos"] and not any("Fuente:" in t for t in (g["subtitulo"], g["fuente"], comun)):
            h("G2", g["linea"], "el gráfico no dice «Fuente:» ni en el subtítulo ni en su línea de fuente")
        for t in (g["subtitulo"], g["fuente"], comun):
            if FICHERO.search(t):
                h("F1", g["linea"], "el pie del gráfico nombra un fichero (%s): va en el anexo"
                  % FICHERO.search(t).group(0))
                break

    # F1 · la fuente de una tabla no nombra un fichero
    for linea, texto in lector.fuentes_tabla:
        if FICHERO.search(texto):
            h("F1", linea, "la fuente de la tabla nombra un fichero (%s): va en el anexo" % FICHERO.search(texto).group(0))

    # S3
    for linea, alto in alto_por_pagina(lector):
        if alto > ALTO_UTIL:
            h("S3", linea, "la página mide unos %d px de alto y caben %d (1366 × 768 con el navegador abierto)"
              % (alto, ALTO_UTIL))

    # TB2
    reglas_alineado = []
    for orden, d in enumerate(lector.decl):
        if d["prop"] == "text-align" and d["origen"] == "hoja" and not d["oscuro"]:
            for parte in partir(d["selector"], ","):
                ultimo = re.split(r"[\s>+~]+", parte.strip())[-1]
                if not ultimo or re.search(r"[:\[#]", ultimo):
                    continue
                etiqueta = re.match(r"^[a-zA-Z*]*", ultimo).group(0).lower()
                clases = set(re.findall(r"\.([\w-]+)", ultimo))
                if etiqueta not in ("", "td", "*") or (not etiqueta and not clases):
                    continue
                especificidad = (len(clases), 1 if etiqueta == "td" else 0, orden)
                reglas_alineado.append((especificidad, clases, d["valor"].strip().lower()))
    columnas = {}
    for c in lector.celdas:
        contenido = " ".join(c["texto"].split())
        if not contenido or not NUMERO.match(contenido):
            continue
        # Un identificador no es una cifra: va como texto y sin punto de miles («Cliente», no «Clientes»)
        cabecera = lector.tablas[c["tabla"]].get("cabeceras", {}).get(c["columna"], "") if c["tabla"] is not None else ""
        if IDENTIFICADOR.match(" ".join(cabecera.split())):
            continue
        alineado = None
        for prop, valor in declaraciones(c["estilo"]):
            if prop == "text-align":
                alineado = valor.lower()
        if alineado is None and c["align"]:
            alineado = c["align"].lower()
        if alineado is None:
            validas = [r for r in reglas_alineado if r[1] <= c["clases"]]
            if validas:
                alineado = max(validas)[2]
        if alineado not in ("right", "end"):
            h("TB2", c["linea"], "celda numérica %r alineada %s" % (contenido[:20], alineado or "a la izquierda (sin regla)"))
        entera, decimales = NUMERO.match(contenido).group(1, 2)
        if entera.isdigit() and len(entera) >= 4 and not (decimales is None and 1900 <= int(entera) <= 2099):
            h("TB2", c["linea"], "celda numérica %r sin punto de miles" % contenido[:20])
        if c["tabla"] is not None:
            columnas.setdefault((c["tabla"], c["columna"]), []).append((c["linea"], len(decimales or ",") - 1))
    for (tabla, columna), lista in columnas.items():
        if len({d for _, d in lista}) > 1:
            h("TB2", lista[0][0], "la columna %d de la tabla lleva cifras con distintos decimales (%s)"
              % (columna + 1, ", ".join(str(d) for d in sorted({d for _, d in lista}))))

    return hallazgos


def alto_por_pagina(lector_o_texto):
    """Alto estimado de cada página en px: [(línea del <section>, alto)]. Acepta el HTML o un Lector ya leído.

    Recorre los bloques de cada página en su orden (título, pregunta, cifras clave, párrafos, gráficos, filas, tablas y
    bloques lado a lado), cada uno con sus márgenes, con las medidas de estilo.css (ALTO); entre dos bloques queda el
    mayor de los dos márgenes. Es la misma cuenta que Pagina.alto() de informe.py.
    """
    lector = lector_o_texto
    if isinstance(lector_o_texto, str):
        lector = Lector()
        lector.feed(lector_o_texto)
        lector.close()
    junta = lambda t: len(" ".join(t.split()))
    caracteres = lambda t: [[junta(c) for c in fila] for fila in t["celdas"] if fila]
    datos = lambda g, ancho: alto_grafico(max(g["altos"]), junta(g["titulo"]), junta(g["subtitulo"]),
                                          junta(g["fuente"]), ancho)
    salida = []
    for i, s in enumerate(lector.secciones):
        pila = []
        for b in s["bloques"]:
            if b["clase"] == "h1":
                pila.append((0, ALTO["h1"], ALTO["h1_abajo"]))
            elif b["clase"] == "h2":
                pila.append((ALTO["h2_arriba"], _lineas(b["caracteres"], ALTO["ancho_pagina"] / ALTO["letra_g_titulo"])
                             * ALTO["h2"], ALTO["h2_abajo"]))
            elif b["clase"] in ("pregunta", "parrafo"):
                por = ALTO["caracteres_pregunta" if b["clase"] == "pregunta" else "caracteres_linea"]
                pila.append((0, _lineas(b["caracteres"], por) * ALTO["linea_texto"], ALTO["parrafo"]))
            elif b["clase"] == "cifras":
                pila.append((ALTO["cifras_arriba"], alto_cifras([(junta(et), junta(ctx))
                                                                 for et, ctx in s["cifras_textos"]]),
                             ALTO["cifras_abajo"]))
            elif b["clase"] == "grafico":
                g = lector.graficos[b["grafico"]]
                if g["altos"]:
                    pila.append((ALTO["bloque"], datos(g, ALTO["ancho_pagina"]), ALTO["bloque"]))
            elif b["clase"] == "fila":
                f = lector.filas[b["fila"]]
                graficos = [(max(g["altos"]), junta(g["titulo"]), junta(g["subtitulo"]), junta(g["fuente"]))
                            for g in lector.graficos if g["fila_bloque"] == b["fila"] and g["altos"]]
                if graficos:
                    pila.append((ALTO["bloque"], alto_fila(graficos, junta(f["subtitulo"]), junta(f["fuente"])),
                                 ALTO["bloque"]))
            elif b["clase"] == "tabla":
                t = lector.tablas[b["tabla"]]
                if caracteres(t):
                    pila.append((ALTO["bloque"], alto_tabla(caracteres(t), t["fuente"], ALTO["ancho_pagina"],
                                                            t["texto"]), ALTO["bloque"]))
            elif b["clase"] == "lado":
                lado = lector.lados[b["lado"]]
                tablas = [t for t in lector.tablas if t["lado"] == b["lado"] and caracteres(t)]
                graficos = [g for g in lector.graficos if g["lado"] == b["lado"] and g["altos"]]
                if tablas and graficos:
                    # Una tabla con su gráfico al lado: la tabla, en lo que deja el gráfico, y el gráfico, a su ancho
                    izquierda = alto_tabla(caracteres(tablas[0]), tablas[0]["fuente"],
                                           ALTO["ancho_pagina"] - ALTO["hueco_lado"] - lado["ancho"], tablas[0]["texto"])
                    pila.append((ALTO["bloque"], max(izquierda, datos(graficos[0], lado["ancho"])), ALTO["bloque"]))
                    continue
                if tablas:
                    derecha = alto_tabla(caracteres(tablas[0]), tablas[0]["fuente"], lado["ancho"], tablas[0]["texto"])
                elif graficos:
                    derecha = datos(graficos[0], lado["ancho"])
                else:
                    derecha = 0
                izquierda = alto_columna(lado["piezas"], ALTO["ancho_pagina"] - ALTO["hueco_lado"] - lado["ancho"])
                pila.append((ALTO["bloque"], max(izquierda, derecha), ALTO["bloque"]))
        salida.append((s["linea"], apilar(pila)))
    return salida


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print("%s uso: python comprobar_informe.py <informe.html>" % NO_LEIDO)
        sys.exit(2)
    ruta = sys.argv[1]
    try:
        with open(ruta, "rb") as f:
            crudo = f.read()
        texto = crudo.decode("utf-8-sig")
    except FileNotFoundError:
        print("%s no existe: %s" % (NO_LEIDO, ruta))
        sys.exit(2)
    except UnicodeDecodeError:
        print("%s no es texto UTF-8: %s" % (NO_LEIDO, ruta))
        sys.exit(2)
    except OSError as e:
        print("%s no se puede abrir: %s (%s)" % (NO_LEIDO, ruta, e))
        sys.exit(2)
    if not texto.strip() or "\x00" in texto:
        print("%s está vacío o no es texto: %s" % (NO_LEIDO, ruta))
        sys.exit(2)
    try:
        hallazgos = comprobar(texto)
    except Exception as e:  # un fallo del banco nunca puede salir como «limpio»
        print("%s el banco ha fallado por dentro: %s: %s" % (NO_LEIDO, type(e).__name__, e))
        sys.exit(2)
    if hallazgos is None:
        print("%s no tiene ninguna etiqueta HTML: %s" % (NO_LEIDO, ruta))
        sys.exit(2)

    print("Banco de informes · %s" % ruta)
    agrupados = {}
    for id_, linea, msg in hallazgos:
        clave = (id_, msg)
        if clave not in agrupados:
            agrupados[clave] = [linea, 0]
        agrupados[clave][1] += 1
    # Diez líneas por comprobación como mucho; el resto se cuenta, para que la salida se pueda leer entera.
    impresas = {}
    for (id_, msg), (linea, veces) in sorted(agrupados.items(), key=lambda x: (list(REGLA).index(x[0][0]), x[1][0])):
        impresas[id_] = impresas.get(id_, 0) + 1
        if impresas[id_] > LINEAS_POR_COMPROBACION:
            continue
        extra = " (y %d vez/veces más)" % (veces - 1) if veces > 1 else ""
        print("[%s] regla %s · línea %d · %s%s" % (id_, REGLA[id_], linea, msg, extra))
    for id_, n in impresas.items():
        if n > LINEAS_POR_COMPROBACION:
            print("[%s] regla %s · y %d sitio(s) más con el mismo incumplimiento" % (id_, REGLA[id_], n - LINEAS_POR_COMPROBACION))
    ids = sorted({x[0] for x in hallazgos}, key=list(REGLA).index)
    if hallazgos:
        print("\nRESULTADO: %d incumplimiento(s) en %d de las %d comprobaciones: %s"
              % (len(hallazgos), len(ids), len(REGLA), ", ".join(ids)))
        sys.exit(1)
    print("RESULTADO: limpio en las %d comprobaciones que se miden sin navegador." % len(REGLA))
    sys.exit(0)


if __name__ == "__main__":
    main()
