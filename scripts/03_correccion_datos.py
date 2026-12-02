"""Corrección de los datos de Coureval.

Lee las 22 tablas de data/raw/ como texto, sin cambiarlas, y aplica solo las dos correcciones con criterio decidido en la
petición 07:

- R-001 · tipos: cada columna al tipo de su rol en el diccionario del origen. Las magnitudes, a número; las fechas, a
  fecha sin hora (date32, que llega al 9999-12-31), salvo sucesos_mantenimiento.fecha_inicio, que conserva la hora;
  los identificadores, los códigos y las claves se quedan como texto, con sus ceros a la izquierda.
- R-002 · código de ausencia: pedidos.id_suceso = 0 («no es un repuesto», diccionario de la organización) pasa a vacío.

No quita filas, no cambia importes ni textos, no rellena vacíos y no parte columnas. Valida antes de guardar, guarda una
tabla por fichero en data/processed/<tabla>_corregido.parquet, vuelve a leer lo guardado y lo compara celda a celda
con el CSV. Deja informes/correccion-datos.json y, generado de él, informes/correccion-datos.md.

Depende de: informes/calidad-datos.json (scripts/02_calidad_datos.py) y docs/fuentes/
diccionario-datos-origen.json (scripts/01_diccionario_datos.py). Comprueba que existen, que no pararon y que la huella
de cada tabla es la de su entrada antes de corregir nada.

Uso:
    python -W error scripts/03_correccion_datos.py
Sale con 0 si termina (OK o AVISO) y con 1 si para o una validación falla (el JSON queda con estado PARADO o ERROR).
"""

import datetime as dt
import hashlib
import json
import platform
import re
import sys
import time
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# =====================================================================================================================
# 0 · Configuración del caso
# =====================================================================================================================

# --- 0.1 · Rutas y fechas: todo desde la carpeta del caso, para que funcione lo lance quien lo lance ----------------
CASO = Path(__file__).resolve().parents[1]
RAW = CASO / "data" / "raw"
PROCESSED = CASO / "data" / "processed"
INFORMES = CASO / "informes"
RUTA_CALIDAD = INFORMES / "calidad-datos.json"
RUTA_DICCIONARIO = CASO / "docs" / "fuentes" / "diccionario-datos-origen.json"
RUTA_PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
RUTA_JSON = INFORMES / "correccion-datos.json"
RUTA_MD = INFORMES / "correccion-datos.md"
METODO = "correccion-datos"
VERSION_METODO = "20/11/2026"
FECHA_DATOS = "2026-10-31"  # fecha de referencia de las reglas de negocio §5

# --- 0.2 · Formatos demostrados en el origen (README y diccionario de la organización: punto decimal, aaaa-mm-dd) ---
PATRONES = {
    "entero": re.compile(r"-?\d+"),
    "decimal": re.compile(r"-?\d+(?:\.\d+)?"),
    "fecha": re.compile(r"\d{4}-\d{2}-\d{2}"),
    "fecha_hora": re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}"),
}
FORMATO_FECHA = {"fecha": "%Y-%m-%d", "fecha_hora": "%Y-%m-%d %H:%M:%S"}

# --- 0.3 · Patrones de dato personal directo en claro (correccion-datos, «Datos personales») -----------------------
PATRONES_PERSONALES = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "documento de identidad": re.compile(r"(?<![\w])(?:\d{8}|[XYZ]\d{7})[A-HJ-NP-TV-Z](?![\w])"),
    "teléfono": re.compile(r"(?<![\w.])(?:\+34 ?)?[679]\d{2} ?\d{3} ?\d{3}(?![\w.])"),
    "cuenta bancaria": re.compile(r"(?<![\w])ES\d{2} ?(?:\d{4} ?){5}(?![\w])"),
}

# =====================================================================================================================
# 1 · Decisiones del proyecto (petición 07, 27/11/2026)
# =====================================================================================================================
# Van aquí, separadas de la lógica, porque la petición no prevé un fichero de decisiones aparte entre sus salidas.

FUENTE_DECISIONES = "la petición de la persona responsable"
# El día en que se tomaron, el de la petición: el JSON no puede fecharlas con el día en que se ejecuta el script
FECHA_DECISIONES = "2026-11-27"

# --- 1.1 · R-001: el tipo que toca a cada rol del diccionario del origen --------------------------------------------
DESTINO_POR_ROL = {
    "identificador": "texto", "clave": "texto", "codigo": "texto",
    "categorica": "texto", "texto_libre": "texto",
    "magnitud": None,  # entero o decimal, según el tipo declarado
    "fecha": "fecha",
}
CON_HORA = {("sucesos_mantenimiento", "fecha_inicio")}

# --- 1.2 · R-002: los códigos de ausencia que pasan a vacío -----------------------------------------------------------
CODIGOS_DE_AUSENCIA = [
    {"tabla": "pedidos", "columna": "id_suceso", "codigo": "0", "significado": "no es un repuesto",
     "fuente": "data/raw/diccionario.md, tabla pedidos; corrección técnicamente inequívoca", "ficha": "R-002"},
]

# --- 1.3 · Los 35 problemas de calidad que se dejan sin cambios, con el motivo de la petición ---------------------------
MOTIVOS = {
    "estructura": "Describen la estructura; la transformación los tiene en cuenta.",
    "vacios": "Vacíos normales (reglas de negocio §5); no se rellenan.",
    "c10": "Los 50 años son la vida útil de los edificios industriales en las políticas, apartado 6.",
    "parecidos": "Se parecen sin ser el mismo hecho.",
    "c12": ("Las dos partidas de −9.032 € son la liquidación de las horas de enero y de febrero de 2026 de P1.03, que "
            "costaron 9.032 € cada mes."),
    "c13": "Son plazos de un mismo contrato, con meses de recepción distintos, o pedidos de obras distintas.",
    "c17": "La categoría del proveedor no la usa ninguna pregunta (P-01, cerrada el 27/11/2026).",
    "responsable": "Se revisan con su responsable (D10 y D3); no se corrigen.",
    "c20": ("Es una imputación errónea de D14, una máquina nueva cargada a reparaciones; la corrige su responsable, no "
            "el análisis. La clasifica la conciliación."),
    "conciliacion": "Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).",
    "c26": "El importe del fichero es el cobrado; 0,01 € no cambia ninguna respuesta.",
    "esperable": ("Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato "
                  "fuera de rango no es un error."),
    "c31": ("Ponerlos a cero dejaría los 7 repartos sumando 0,9999 o 1,0001, en contra de D5; pesan como mucho "
            "47,81 € en un mes. La decisión del 27/11/2026 (son el redondeo del reparto) sigue valiendo; la posible "
            "acción del diagnóstico, «ponerlos a cero», no se aplica."),
    "c34": "Las obras sin terminar no entran en el margen ni en las horas (reglas de negocio §7).",
}
SIN_CAMBIOS = {
    "C-01": "estructura", "C-02": "estructura", "C-16": "estructura",
    "C-03": "vacios", "C-04": "vacios", "C-05": "vacios", "C-06": "vacios", "C-07": "vacios", "C-08": "vacios",
    "C-09": "vacios",
    "C-10": "c10", "C-11": "parecidos", "C-14": "parecidos", "C-15": "parecidos", "C-12": "c12", "C-13": "c13",
    "C-17": "c17", "C-18": "responsable", "C-19": "responsable", "C-32": "responsable", "C-20": "c20",
    "C-21": "conciliacion", "C-22": "conciliacion", "C-23": "conciliacion", "C-24": "conciliacion",
    "C-25": "conciliacion", "C-33": "conciliacion", "C-26": "c26",
    "C-27": "esperable", "C-28": "esperable", "C-29": "esperable", "C-30": "esperable", "C-35": "esperable",
    "C-31": "c31", "C-34": "c34",
}

# --- 1.4 · Las 15 cuestiones de calidad que decide la petición, con la opción copiada tal cual ----------------------
_RC = "Hoy no las incumple ninguna fila y no cambian ninguna respuesta."
DECISIONES_USUARIO = [{"pendiente": f"RC-{i:02d}", "decision": "no aprobarla", "motivo": _RC} for i in range(1, 12)]
DECISIONES_USUARIO += [
    {"pendiente": "RC-12", "decision": "no aprobarla",
     "motivo": "Chocaría con D5: los 7 restos de redondeo son los que hacen sumar 1 a su reparto."},
    {"pendiente": "PQ-C-12", "decision": "dos apuntes reales: se quedan los dos", "motivo": MOTIVOS["c12"]},
    {"pendiente": "PQ-C-13", "decision": "pedidos distintos: se quedan todos", "motivo": MOTIVOS["c13"]},
    {"pendiente": "PQ-C-26", "decision": "el del fichero, que es el que se cobró", "motivo": MOTIVOS["c26"]},
]

# --- 1.5 · Teoría aplicada -----------------------------------------------------------
TEORIA = [
    "criterio antes de corregir: cada corrección responde a una regla escrita y se cuenta antes y después.",
    "convertir tipos: cada conversión con su formato explícito y sin errors=\"coerce\"; antes se censan los "
    "formatos y se cuentan los valores que no lo cumplen.",
    "reemplazar y recodificar: el código 0 pasa a vacío con un reemplazo cerrado de un solo valor.",
    "el cierre de la corrección: filas, vacíos por columna y sumas de las magnitudes, antes y después.",
]


# =====================================================================================================================
# 2 · Funciones
# =====================================================================================================================

# --- 2.1 · Lectura y huellas -------------------------------------------------------------------------------------------

def huella(ruta):
    """Devuelve la huella SHA-256 de un fichero."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def huellas_raw():
    """Huella de cada fichero de data/raw/, también los de sus subcarpetas, para comprobar que nada lo cambia."""
    return {str(p.relative_to(RAW)).replace("\\", "/"): huella(p) for p in sorted(RAW.rglob("*")) if p.is_file()}


def clave_raw(ruta):
    """La clave de un fichero de entrada en huellas_raw(): su ruta dentro de data/raw/, con la subcarpeta si la tiene.
    `ruta` es la que escriben los JSON de entrada, relativa a la carpeta del caso."""
    return (CASO / ruta).relative_to(RAW).as_posix()


def leer_tabla(ruta):
    """Lee un CSV del origen como texto, como dice data/raw/README.md: ningún vacío se convierte al leer."""
    return pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8")


# --- 2.2 · Tipos (R-001) -----------------------------------------------------------------------------------------------

def destino_de(tabla, columna, rol, tipo_declarado):
    """Tipo que toca a una columna por su rol: texto, entero, decimal, fecha o fecha_hora."""
    if rol == "magnitud":
        return "entero" if tipo_declarado == "entero" else "decimal"
    if rol == "fecha":
        return "fecha_hora" if (tabla, columna) in CON_HORA else "fecha"
    if rol not in DESTINO_POR_ROL:
        raise ValueError(f"{tabla}.{columna}: rol sin tipo decidido ({rol})")
    return DESTINO_POR_ROL[rol]


def _cumple(valor, destino):
    """Dice si un texto no vacío tiene el formato demostrado de su destino; una fecha tiene que existir."""
    if destino == "texto":
        return True
    if not PATRONES[destino].fullmatch(valor):
        return False
    if destino in FORMATO_FECHA:
        try:
            dt.datetime.strptime(valor, FORMATO_FECHA[destino])
        except ValueError:
            return False
    return True


def censar_formato(serie, destino):
    """Cuenta los vacíos, los valores con el formato demostrado y los demás, antes de convertir."""
    vacios = int((serie == "").sum())
    validos = int(sum(1 for v in serie if v != "" and _cumple(v, destino)))
    return {"vacios": vacios, "validos": validos, "otros": len(serie) - vacios - validos}


def convertir_columna(serie, destino):
    """Convierte una columna de texto a su destino; una celda vacía pasa a nulo; nada se convierte a la fuerza."""
    censo = censar_formato(serie, destino)
    if censo["otros"]:
        raise ValueError(f"{censo['otros']} valores sin el formato demostrado de {destino}")
    vacia = serie == ""
    if destino == "texto":
        return pd.Series(serie.mask(vacia), dtype="str", index=serie.index)
    if destino == "entero":
        return pd.Series([None if v == "" else int(v) for v in serie], dtype="Int64", index=serie.index)
    if destino == "decimal":
        return pd.Series([None if v == "" else float(v) for v in serie], dtype="float64", index=serie.index)
    if destino == "fecha":
        fechas = [None if v == "" else dt.datetime.strptime(v, FORMATO_FECHA["fecha"]).date() for v in serie]
        return pd.Series(pd.array(fechas, dtype=pd.ArrowDtype(pa.date32())), index=serie.index)
    momentos = [None if v == "" else dt.datetime.strptime(v, FORMATO_FECHA["fecha_hora"]) for v in serie]
    return pd.Series(momentos, dtype="datetime64[s]", index=serie.index)


# --- 2.3 · Código de ausencia (R-002) ------------------------------------------------------------------------------------

def codigo_a_nulo(serie, codigo):
    """Pasa a vacío las celdas cuyo valor es exactamente el código; devuelve la columna y cuántas cambiaron."""
    es_codigo = (serie == codigo).fillna(False).astype(bool)
    return serie.mask(es_codigo), int(es_codigo.sum())


# --- 2.4 · Comparaciones y sumas por dos vías -----------------------------------------------------------------------------

def canonica(valor):
    """Lleva un valor tipado a una forma comparable con el texto del CSV: None, texto, Decimal o fecha ISO."""
    if valor is None or (not isinstance(valor, (str, dt.date)) and pd.isna(valor)):
        return None
    if isinstance(valor, dt.datetime):
        return valor.strftime(FORMATO_FECHA["fecha_hora"])
    if isinstance(valor, dt.date):
        return valor.isoformat()
    if isinstance(valor, (int, np.integer)):
        return Decimal(int(valor))
    if isinstance(valor, (float, np.floating)):
        return Decimal(repr(float(valor)))
    return str(valor)


def celdas_distintas(texto, tipado):
    """Cuenta, por columna, las celdas en que la tabla tipada no dice lo mismo que el texto del CSV."""
    distintas = {}
    for col in texto.columns:
        numerica = pd.api.types.is_numeric_dtype(tipado[col])
        n = 0
        for t, v in zip(texto[col], tipado[col]):
            esperado = None if t == "" else (Decimal(t) if numerica else t)
            n += canonica(v) != esperado
        distintas[col] = int(n)
    return distintas


def suma_texto(serie):
    """Suma con Decimal los valores de una columna de texto del CSV, sin los vacíos."""
    return sum((Decimal(v) for v in serie if v != ""), Decimal(0))


def suma_tipada(serie):
    """Suma con Decimal los valores de una columna numérica ya tipada, sin los nulos."""
    return sum((canonica(v) for v in serie if canonica(v) is not None), Decimal(0))


# --- 2.5 · Datos personales ---------------------------------------------------------------------------------------------

def buscar_datos_personales(df):
    """Busca con patrones un dato personal directo en claro en cada columna; devuelve columna, patrón y filas."""
    hallados = []
    for col in df.columns:
        valores = [v for v in df[col] if isinstance(v, str) and v != ""]
        for nombre, patron in PATRONES_PERSONALES.items():
            filas = sum(1 for v in valores if patron.search(v))
            if filas:
                hallados.append({"columna": col, "patron": nombre, "filas": filas})
    return hallados


# --- 2.6 · Estados y formato ----------------------------------------------------------------------------------------------

def estado_de(condicion):
    """Escribe el resultado calculado de una comprobación."""
    return "pasa" if condicion else "no pasa"


def num(valor, decimales=0):
    """Escribe un número con el formato español: punto de miles y coma decimal."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def tipo_parquet(ruta):
    """Devuelve el tipo de cada columna tal como quedó escrito en el Parquet."""
    return {campo.name: str(campo.type) for campo in pq.read_schema(ruta)}


# =====================================================================================================================
# 3 · Entradas: diagnóstico de calidad, diccionario y huellas
# =====================================================================================================================

def comprobar_entradas(huellas):
    """Lee el JSON de calidad y el diccionario; devuelve los dos y la lista de motivos para parar."""
    motivos = []
    if not RUTA_CALIDAD.exists() or not RUTA_DICCIONARIO.exists():
        return None, None, ["falta informes/calidad-datos.json o el diccionario del origen"]
    calidad = json.loads(RUTA_CALIDAD.read_text(encoding="utf-8"))
    diccionario = json.loads(RUTA_DICCIONARIO.read_text(encoding="utf-8"))
    for nombre, doc in (("calidad", calidad), ("diccionario", diccionario)):
        if doc["resultado"]["estado"] in ("PARADO", "ERROR"):
            motivos.append(f"el JSON de {nombre} quedó en {doc['resultado']['estado']}")
        for e in doc["entradas"]:
            if huellas.get(clave_raw(e["ruta"])) != e["sha256"]:
                motivos.append(f"{e['ruta']}: la huella no es la que leyó {nombre}")
    return calidad, diccionario, motivos


def comprobar_decisiones(calidad):
    """Comprueba las decisiones del usuario contra los pendientes de calidad."""
    fallos = []
    pendientes = {p["id"]: p for p in calidad["pendientes"]}
    decididos = [d["pendiente"] for d in DECISIONES_USUARIO]
    for d in DECISIONES_USUARIO:
        if d["pendiente"] not in pendientes:
            fallos.append(f"{d['pendiente']} no es un pendiente de calidad")
        elif d["decision"] not in pendientes[d["pendiente"]]["opciones"]:
            fallos.append(f"{d['pendiente']}: la opción elegida no estaba entre las ofrecidas")
    fallos += [f"{p} queda sin respuesta" for p in pendientes if p not in decididos]
    fallos += [f"{p} lleva dos decisiones" for p in set(decididos) if decididos.count(p) > 1]
    problemas = [p["id"] for p in calidad["problemas"]]
    fallos += [f"{p} no tiene motivo en sin_cambios" for p in problemas if p not in SIN_CAMBIOS]
    fallos += [f"{p} no es un problema de calidad" for p in SIN_CAMBIOS if p not in problemas]
    return fallos


# =====================================================================================================================
# 4 · Corrección, validación y escritura
# =====================================================================================================================

def corregir_tabla(tabla, df, campos):
    """Aplica R-001 y R-002 a una tabla; devuelve la tabla tipada, sus correcciones y sus pendientes."""
    tipado, correcciones, pendientes, destinos = pd.DataFrame(index=df.index), [], [], {}
    for campo in campos:
        col = campo["columna"]
        destino = destino_de(tabla, col, campo["rol"], campo["tipo_declarado"])
        censo = censar_formato(df[col], destino)

        # Un valor sin el formato demostrado no se convierte a la fuerza: la columna queda como texto y va a pendientes
        if censo["otros"]:
            pendientes.append({
                "id": f"P-{tabla}.{col}", "tabla": tabla, "columna": col,
                "pregunta": (f"{censo['otros']} de {len(df)} valores no tienen el formato de {destino}; la columna se "
                             f"queda como texto. ¿Qué hacer con ellos?"),
                "opciones": ["dejarlos como texto y la columna sin convertir",
                             "convertirlos con la regla que diga la persona responsable"]})
            destino = "texto"
        tipado[col] = convertir_columna(df[col], destino)
        destinos[col] = destino
        if destino != "texto":
            correcciones.append({"tabla": tabla, "columna": col, "correccion": f"texto → {destino}",
                                 "criterio": "tecnicamente_inequivoca", "ficha": "R-001",
                                 "antes": censo["validos"], "despues": int(tipado[col].notna().sum()),
                                 "vacios_antes": censo["vacios"], "vacios_despues": int(tipado[col].isna().sum())})

    # R-002: los códigos de ausencia documentados de esta tabla
    for regla in (r for r in CODIGOS_DE_AUSENCIA if r["tabla"] == tabla):
        col = regla["columna"]
        vacios_antes = int(tipado[col].isna().sum())
        tipado[col], cambiadas = codigo_a_nulo(tipado[col], regla["codigo"])
        if cambiadas:
            correcciones.append({"tabla": tabla, "columna": col,
                                 "correccion": f"el código {regla['codigo']} («{regla['significado']}») pasa a vacío",
                                 "criterio": "regla_documentada", "ficha": regla["ficha"],
                                 "antes": cambiadas, "despues": int((tipado[col] == regla["codigo"]).sum()),
                                 "vacios_antes": vacios_antes, "vacios_despues": int(tipado[col].isna().sum()),
                                 "fuente": regla["fuente"]})
    return tipado, correcciones, pendientes, destinos


def validar_tabla(tabla, df, tipado, destinos):
    """Compara la tabla tipada con su CSV: filas, columnas, celdas cambiadas, vacíos y sumas de las magnitudes."""
    fallos = []
    if len(tipado) != len(df) or list(tipado.columns) != list(df.columns):
        fallos.append(f"{tabla}: cambian las filas o las columnas")
    esperadas = {r["columna"]: int((df[r["columna"]] == r["codigo"]).sum())
                 for r in CODIGOS_DE_AUSENCIA if r["tabla"] == tabla}
    distintas = celdas_distintas(df, tipado)
    for col, n in distintas.items():
        if n != esperadas.get(col, 0):
            fallos.append(f"{tabla}.{col}: {n} celdas distintas del CSV, se esperaban {esperadas.get(col, 0)}")
        if int(tipado[col].isna().sum()) != int((df[col] == "").sum()) + esperadas.get(col, 0):
            fallos.append(f"{tabla}.{col}: los vacíos no son los del CSV más los del código")
    sumas = []
    for col, destino in destinos.items():
        if destino in ("entero", "decimal"):
            antes, despues = suma_texto(df[col]), suma_tipada(tipado[col])
            sumas.append({"columna": f"{tabla}.{col}", "antes": antes, "despues": despues, "coincide": antes == despues})
            if antes != despues:
                fallos.append(f"{tabla}.{col}: la suma cambia de {antes} a {despues}")
    return fallos, distintas, sumas


def describir_salida(tabla, tipado, ruta, destinos):
    """Diccionario del dataset corregido de una tabla: tipo, nulos, distintos y regla aplicada por columna."""
    tipos = tipo_parquet(ruta)
    codigos = {r["columna"]: r["ficha"] for r in CODIGOS_DE_AUSENCIA if r["tabla"] == tabla}
    campos = []
    for col in tipado.columns:
        reglas = ["R-001"] + ([codigos[col]] if col in codigos else [])
        campos.append({"columna": col, "tipo": tipos[col], "nulos": int(tipado[col].isna().sum()),
                       "distintos": int(tipado[col].nunique(dropna=True)), "regla_aplicada": ", ".join(reglas),
                       "cambia_tipo": destinos[col] != "texto"})
    return campos


# =====================================================================================================================
# 5 · Informe para la persona, generado del JSON
# =====================================================================================================================

def informe_md(r):
    """Escribe el informe Markdown con los apartados de la plantilla del informe, solo con cifras del JSON."""
    L = ["# Informe de corrección de datos", ""]
    salidas = r["salidas"]
    filas = sum(s["filas"] for s in salidas)

    L += ["## Fuente", "",
          f"- Entrada: las {len(r['entradas'])} tablas CSV de data/raw/, leídas como texto ({num(filas)} filas).",
          f"- Diagnóstico usado: {r['contexto']['calidad']} ({r['contexto']['calidad_fecha']}), con estado "
          f"{r['contexto']['calidad_estado']}.",
          f"- Salida: una tabla por fichero en data/processed/, con el nombre <tabla>_corregido.parquet.",
          f"- Ejecución: {r['fecha_ejecucion']}, con Python {r['entorno']['python']}, pandas {r['entorno']['pandas']} "
          f"y pyarrow {r['entorno']['pyarrow']}.",
          f"- Fecha de los datos: {r['fecha_datos']}.", "", "Huellas SHA-256 de entrada y de salida:", ""]
    entradas = {Path(e["ruta"]).stem: e["sha256"] for e in r["entradas"]}
    L += [f"- {s['tabla']}: entrada {entradas[s['tabla']]}; salida {s['sha256']}." for s in salidas]

    L += ["", "## Correcciones aplicadas", ""]
    tipos = [c for c in r["correcciones"] if c["ficha"] == "R-001"]
    codigos = [c for c in r["correcciones"] if c["ficha"] != "R-001"]
    por_destino = {}
    for c in tipos:
        por_destino.setdefault(c["correccion"], []).append(c)
    L += [f"Cambian de tipo {len(tipos)} columnas (ficha R-001). Es una corrección técnicamente inequívoca: los CSV "
          f"llegan como texto con un formato demostrado. Ningún valor se convierte a la fuerza.", ""]
    for destino, lista in por_destino.items():
        L.append(f"- {destino}: {len(lista)} {'columna' if len(lista) == 1 else 'columnas'}, " + "; ".join(
            f"{c['tabla']}.{c['columna']} ({num(c['antes'])} → {num(c['despues'])} valores)" for c in lista) + ".")
    L += ["", "Los identificadores, los códigos y las claves se quedan como texto, con sus ceros a la izquierda. "
          "Las demás columnas de texto tampoco cambian. Una celda vacía del CSV queda como nulo de su tipo: el CSV no "
          "distingue entre vacío y nulo, así que no es un relleno ni un valor nuevo."]
    for c in codigos:
        L += ["", f"- {c['tabla']}.{c['columna']}: {c['correccion']} en {num(c['antes'])} pedidos (ficha "
              f"{c['ficha']}). Es una regla documentada en {c['fuente']}. Los vacíos de la columna pasan de "
              f"{num(c['vacios_antes'])} a {num(c['vacios_despues'])}."]

    L += ["", "## Decisiones del usuario", "",
          f"La petición cierra las {len(r['decisiones_usuario'])} cuestiones que dejó la calidad, cada una con una de "
          f"las opciones que ofreció:", ""]
    L += [f"- {d['pendiente']}: «{d['decision']}». {d['motivo']}" for d in r["decisiones_usuario"]]

    L += ["", "## Elementos mantenidos sin cambios", "",
          f"Los {len(r['sin_cambios'])} problemas de la calidad se quedan como están:", ""]
    L += [f"- {s['problema_calidad']}: {s['motivo']}" for s in r["sin_cambios"]]
    L += ["", "La fecha 9999-12-31 de centros_coste.valido_hasta es el fin abierto de un centro que sigue: se "
          "queda. Ningún otro cero pasa a vacío."]

    L += ["", "## Decisiones pendientes", ""]
    if r["pendientes"]:
        L += [f"- {p['tabla']}.{p['columna']}: {p['pregunta']} Opciones: " + "; ".join(p["opciones"]) + "."
              for p in r["pendientes"]]
    else:
        L += ["No hay decisiones pendientes."]

    v = r["validacion"]
    L += ["", "## Validación", "",
          f"- Filas: {num(v['filas_antes'])} antes y {num(v['filas_despues'])} después.",
          f"- Columnas: {num(v['columnas_antes'])} antes y {num(v['columnas_despues'])} después, con los mismos nombres.",
          f"- Celdas distintas del CSV en la tabla guardada: {num(v['celdas_distintas'])}, todas en "
          f"{', '.join(v['columnas_con_celdas_distintas']) or 'ninguna columna'}.",
          f"- Sumas de control: {v['sumas_que_coinciden']} de {len(r['sumas_control'])} magnitudes suman lo mismo al "
          f"céntimo, con Decimal sobre el CSV y sobre el Parquet leído.", ""]
    L += [f"- {s['columna']}: {num(s['antes'], 2)} antes; {num(s['despues'], 2)} después."
          for s in r["sumas_control"] if s["columna"] in v["sumas_destacadas"]]
    L += ["", f"- Completitud: {r['comprobaciones']['completitud']}. Consistencia: "
          f"{r['comprobaciones']['consistencia']}. Utilidad: {r['comprobaciones']['utilidad']}. Datos personales: "
          f"{r['comprobaciones']['datos_personales']}.",
          f"- Huella de data/raw/ igual al empezar y al terminar: {'sí' if r['huellas_iguales_al_final'] else 'no'}.",
          f"- Estado final: {r['resultado']['estado']}, riesgo {r['resultado']['riesgo']}.",
          f"- Dataset procesado: {len(salidas)} ficheros Parquet en data/processed/."]

    dp = r["datos_personales"]
    L += ["", "## Datos personales", "",
          "No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección. Las "
          "reglas del caso (apartado 9) dicen que no hay datos personales. Clientes, proveedores y comerciales "
          "llegan con código; los responsables de cada centro, por su cargo.", "",
          f"La búsqueda con patrones de correo, documento de identidad, teléfono y cuenta bancaria revisó "
          f"{dp['columnas_revisadas']} columnas de texto y encontró {len(dp['encontrados'])} con un dato personal en "
          f"claro. Esta corrección no usa ni deja ninguna columna de datos personales."]

    L += ["", "## Límites", "",
          "- La corrección mira cada tabla por separado. Una clave huérfana o repetida al otro lado de un cruce no se "
          "ve ni se corrige aquí.",
          "- Las decisiones de esta petición viven en el bloque de decisiones del script, separadas de la lógica, porque "
          "la petición no prevé un fichero de decisiones entre sus salidas."]
    return "\n".join(L) + "\n"


# =====================================================================================================================
# 6 · Ejecución
# =====================================================================================================================

def main():
    """Corrige las 22 tablas, valida, guarda y escribe el JSON y el informe."""
    reloj, tiempos = time.perf_counter(), {}
    inicio = huellas_raw()
    r = {"metodo": METODO, "version_metodo": VERSION_METODO, "script": "scripts/03_correccion_datos.py",
         "fecha_datos": FECHA_DATOS, "fecha_ejecucion": dt.datetime.now().isoformat(timespec="seconds"),
         "entradas": [], "resultado": {}, "pendientes": [],
         "entorno": {"python": platform.python_version(), "pandas": pd.__version__, "pyarrow": pa.__version__,
                     "ejecutable": Path(sys.executable).name}}
    fallos, parada = [], []

    # 6.1 · Entradas: sin diagnóstico válido, o con otra huella, no se corrige
    calidad, diccionario, parada = comprobar_entradas(inicio)
    if not parada:
        parada += comprobar_decisiones(calidad)
    if parada:
        return terminar(r, "PARADO", parada, inicio, tiempos, reloj)
    r["contexto"] = {"calidad": "informes/calidad-datos.json", "calidad_fecha": calidad["fecha_ejecucion"],
                     "calidad_estado": calidad["resultado"]["estado"],
                     "diccionario": "docs/fuentes/diccionario-datos-origen.json"}

    # 6.2 · Lectura de las 22 tablas, en el orden del diccionario
    t = time.perf_counter()
    tablas = {}
    for e in diccionario["entradas"]:
        nombre = Path(e["ruta"]).stem
        tablas[nombre] = leer_tabla(CASO / e["ruta"])
        r["entradas"].append({"ruta": e["ruta"], "sha256": inicio[clave_raw(e["ruta"])],
                              "filas": len(tablas[nombre]), "columnas": tablas[nombre].shape[1]})
    tiempos["lectura"] = round(time.perf_counter() - t, 2)

    # 6.3 · Datos personales: si aparece uno en claro, no se corrige nada
    encontrados, revisadas = [], 0
    campos = {t["tabla"]: t["campos"] for t in diccionario["tablas"]}
    for nombre, df in tablas.items():
        texto = [c["columna"] for c in campos[nombre] if destino_de(nombre, c["columna"], c["rol"],
                                                                   c["tipo_declarado"]) == "texto"]
        revisadas += len(texto)
        encontrados += [dict(h, tabla=nombre) for h in buscar_datos_personales(df[texto])]
    r["datos_personales"] = {"proteccion_existe": RUTA_PROTECCION.exists(), "columnas_revisadas": revisadas,
                             "encontrados": encontrados}
    if encontrados:
        return terminar(r, "PARADO", [f"dato personal en {h['tabla']}.{h['columna']} ({h['patron']}, "
                                      f"{h['filas']} filas)" for h in encontrados], inicio, tiempos, reloj)

    # 6.4 · Corrección y validación de cada tabla, antes de escribir nada
    t = time.perf_counter()
    corregidas, destinos, distintas, sumas = {}, {}, {}, []
    r["correcciones"] = []
    for nombre, df in tablas.items():
        tipado, corr, pend, destinos[nombre] = corregir_tabla(nombre, df, campos[nombre])
        f, dist, s = validar_tabla(nombre, df, tipado, destinos[nombre])
        fallos += f
        sumas += s
        distintas.update({f"{nombre}.{c}": n for c, n in dist.items() if n})
        corregidas[nombre] = tipado
        r["correcciones"] += corr
        r["pendientes"] += pend
    for i, c in enumerate(r["correcciones"], start=1):
        c.update({"id": f"K-{i:02d}", "problema_calidad": None})
    tiempos["correccion_y_validacion"] = round(time.perf_counter() - t, 2)
    if fallos:
        return terminar(r, "ERROR", fallos, inicio, tiempos, reloj)

    # 6.5 · Escritura y segunda vía: se vuelve a leer cada Parquet y se compara con su CSV
    t = time.perf_counter()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    r["salidas"], sumas_pq, distintas_pq = [], {}, {}
    for nombre, tipado in corregidas.items():
        ruta = PROCESSED / f"{nombre}_corregido.parquet"
        tipado.to_parquet(ruta, index=False, engine="pyarrow")
        leida = pd.read_parquet(ruta, engine="pyarrow")
        f, dist, s = validar_tabla(nombre, tablas[nombre], leida, destinos[nombre])
        fallos += [f"{x} (Parquet leído)" for x in f]
        distintas_pq.update({f"{nombre}.{c}": n for c, n in dist.items() if n})
        sumas_pq.update({x["columna"]: x["despues"] for x in s})
        r["salidas"].append({"tabla": nombre, "ruta": f"data/processed/{ruta.name}", "sha256": huella(ruta),
                             "filas": len(leida), "columnas": leida.shape[1],
                             "campos_salida": describir_salida(nombre, leida, ruta, destinos[nombre])})
    tiempos["escritura_y_relectura"] = round(time.perf_counter() - t, 2)

    # 6.6 · Sumas de control: antes, el CSV; después, el Parquet leído
    r["sumas_control"] = [{"columna": s["columna"], "antes": float(s["antes"]),
                           "despues": float(sumas_pq[s["columna"]]) if s["columna"] in sumas_pq else None,
                           "coincide": s["antes"] == sumas_pq.get(s["columna"])} for s in sumas]
    fallos += [f"{s['columna']}: la suma del Parquet no coincide" for s in r["sumas_control"] if not s["coincide"]]
    if distintas_pq != distintas:
        fallos.append("las celdas distintas del Parquet leído no son las de la tabla corregida")

    # 6.7 · Lo que no se cambia y lo que decide el usuario
    r["sin_cambios"] = [{"problema_calidad": p["id"], "motivo": MOTIVOS[SIN_CAMBIOS[p["id"]]]}
                        for p in calidad["problemas"]]
    r["decisiones_usuario"] = [dict(d, fecha=FECHA_DECISIONES, fuente=FUENTE_DECISIONES) for d in DECISIONES_USUARIO]
    r["nombres"] = [{"tabla": n, "antes": c, "despues": c, "ficha": "R-003"} for n, df in tablas.items()
                    for c in df.columns]
    r["va_a_modelo"] = False
    r["parametros"] = [
        {"nombre": "forma de los nombres de columna", "valor": "los del origen, sin cambios",
         "origen": "petición 07: mismos nombres; calidad-datos.json, nombres: ninguno cambia al normalizar"},
        {"nombre": "etiqueta del vacío en una categórica", "valor": "sin dato (no se usa: no se rellena ningún vacío)",
         "origen": "por defecto"},
        {"nombre": "marca de lo imputado", "valor": "<campo>_faltante (no se usa: no se imputa nada)",
         "origen": "por defecto"},
        {"nombre": "si los datos van a un modelo", "valor": "no van a un modelo; no se imputa aquí",
         "origen": "calidad-datos.json, no_aplicado: el caso no entrena ningún modelo"},
        {"nombre": "formato de la tabla corregida", "valor": "Parquet", "origen": "por defecto"},
    ]
    r["teoria_aplicada"] = TEORIA

    # 6.8 · Comprobaciones del dataset procesado, calculadas con lo ejecutado
    filas_antes = sum(e["filas"] for e in r["entradas"])
    filas_despues = sum(s["filas"] for s in r["salidas"])
    sumas_ok = all(s["coincide"] for s in r["sumas_control"])
    esperadas = {f"{x['tabla']}.{x['columna']}" for x in CODIGOS_DE_AUSENCIA}
    r["comprobaciones"] = {
        "completitud": estado_de(filas_antes == filas_despues),
        "consistencia": estado_de(not r["pendientes"] and set(distintas_pq) <= esperadas),
        "utilidad": estado_de(filas_antes == filas_despues and sumas_ok),
        "datos_personales": estado_de(not encontrados),
    }
    r["validacion"] = {
        "filas_antes": filas_antes, "filas_despues": filas_despues,
        "columnas_antes": sum(e["columnas"] for e in r["entradas"]),
        "columnas_despues": sum(s["columnas"] for s in r["salidas"]),
        "celdas_distintas": sum(distintas_pq.values()), "columnas_con_celdas_distintas": sorted(distintas_pq),
        "sumas_que_coinciden": sum(1 for s in r["sumas_control"] if s["coincide"]),
        "sumas_destacadas": [s["columna"] for s in r["sumas_control"]
                             if s["columna"].endswith((".importe", ".importe_pedido", ".importe_recibido",
                                                       ".dotacion", ".coste"))],
    }
    if fallos:
        return terminar(r, "ERROR", fallos, inicio, tiempos, reloj)
    return terminar(r, "AVISO" if r["pendientes"] else "OK", [], inicio, tiempos, reloj)


def terminar(r, estado, motivos, inicio, tiempos, reloj):
    """Comprueba la huella de data/raw/, cierra el resultado y escribe el JSON y el informe; devuelve el código."""
    r["huellas_iguales_al_final"] = huellas_raw() == inicio
    if not r["huellas_iguales_al_final"]:
        estado, motivos = "ERROR", motivos + ["la huella de data/raw/ cambió durante la ejecución"]
    n_corr = len(r.get("correcciones", []))
    resumen = {
        "OK": f"{len(r.get('salidas', []))} tablas corregidas sin perder filas: {n_corr} correcciones, ninguna suma "
              f"cambia; {len(r.get('sin_cambios', []))} problemas sin cambios y "
              f"{len(r.get('decisiones_usuario', []))} cuestiones decididas.",
        "AVISO": f"{len(r.get('salidas', []))} tablas corregidas con {len(r['pendientes'])} pendientes que decide la "
                 f"persona responsable.",
    }.get(estado, "La corrección no terminó: " + "; ".join(motivos[:5]))
    r["resultado"] = {"estado": estado, "riesgo": {"OK": "bajo", "AVISO": "medio"}.get(estado, "alto"),
                      "resumen": resumen,
                      "artefactos": ["informes/correccion-datos.json", "informes/correccion-datos.md"]
                      + [s["ruta"] for s in r.get("salidas", [])],
                      "siguiente": ("modelado-datos: el diseño del modelo de datos, que aprueba la persona responsable"
                                    if estado in ("OK", "AVISO") else "resolver los fallos antes de seguir"),
                      "fallos": motivos}
    tiempos["total"] = round(time.perf_counter() - reloj, 2)
    r["duracion_segundos"] = tiempos
    INFORMES.mkdir(parents=True, exist_ok=True)
    RUTA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
    if estado in ("OK", "AVISO"):
        RUTA_MD.write_text(informe_md(r), encoding="utf-8")
    else:
        RUTA_MD.write_text("# Informe de corrección de datos\n\nLa corrección no terminó (estado " + estado + "):\n\n"
                           + "\n".join(f"- {m}" for m in motivos) + "\n", encoding="utf-8")
    print(f"estado {estado}; {r['resultado']['resumen']}; tiempos {tiempos}")
    return 0 if estado in ("OK", "AVISO") else 1


if __name__ == "__main__":
    sys.exit(main())
