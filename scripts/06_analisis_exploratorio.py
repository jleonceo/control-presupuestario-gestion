"""Análisis exploratorio de real_presupuesto_mes de Coureval.

Describe la tabla de real y presupuesto por centro, cuenta y mes (reglas de transformación §4) en cuatro bloques:

- el reparto del real entre la planta y la división solar, por centro, por cuenta y el Pareto de las combinaciones;
- el ritmo de los meses: la serie de la planta y el peso de cada mes del año de 2023 a 2025;
- las desviaciones que pasan el umbral de D1, por mes y por combinación, y la pareja agosto-septiembre de MANT 622;
- las toneladas reales frente a las presupuestadas, con una sola fila por centro y mes.

Toda comparación entre presupuesto y real lleva su F (favorable) o su D (desfavorable), por su efecto en el resultado, y
cada recuento sale partido en F y D (reglas de negocio §6, «Favorable o desfavorable, siempre», versión 1.11).

Población: las filas de los meses cerrados (D8). De noviembre y diciembre de 2026 solo da su recuento y su presupuesto.
Mide las filas de «Lo esperable» (reglas de negocio §7) que se pueden medir con esta tabla y lleva a alertas la zona gris.

No calcula ninguna de las once preguntas del caso: ni el presupuesto de 2027, ni el cierre previsto, ni el disponible,
ni el presupuesto flexible, ni las partes de actividad, precio y cantidad, ni el reparto, ni el coste por tonelada.
No modifica ninguna tabla: lee data/processed/ y deja informes/analisis-exploratorio__real_presupuesto_mes.json y,
generado de ese mismo diccionario, el .html.

Depende de: data/processed/real_presupuesto_mes.parquet, dim_centro_coste.parquet y dim_cuenta.parquet, que deja
scripts/05_transformacion_datos.py, y calendario.parquet, que deja scripts/04_modelado_datos.py. El script comprueba
que informes/transformacion-datos.json está en OK o AVISO y que la huella de real_presupuesto_mes es la de sus salidas.

Uso:
    python -W error scripts/06_analisis_exploratorio.py
Sale con 0 si termina en OK o AVISO y con 1 si para (PARADO) o falla (ERROR).
"""

import datetime as dt
import hashlib
import html
import json
import math
import platform
import re
import sys
import time
import traceback
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import pyarrow

# =====================================================================================================================
# 0 · Configuración
# =====================================================================================================================

# --- 0.1 · Rutas: todo desde la carpeta del caso --------------------------------------------------------------------
CASO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CASO / "assets"))
import graficos as g  # noqa: E402  (pieza común de assets/, sin copiarla)

PROCESSED = CASO / "data" / "processed"
INFORMES = CASO / "informes"
RUTA_ENTRADA = PROCESSED / "real_presupuesto_mes.parquet"
RUTAS_EXTRA = {"dim_centro_coste": PROCESSED / "dim_centro_coste.parquet",
               "dim_cuenta": PROCESSED / "dim_cuenta.parquet",
               "calendario": PROCESSED / "calendario.parquet"}
RUTA_TRANSFORMACION = INFORMES / "transformacion-datos.json"
RUTA_CALIDAD = INFORMES / "calidad-datos.json"
RUTA_CORRECCION = INFORMES / "correccion-datos.json"
RUTA_REGLAS = CASO / "docs" / "negocio" / "reglas-negocio.md"
RUTA_PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
RUTA_CSS = CASO / "assets" / "estilo.css"
RUTA_JSON = INFORMES / "analisis-exploratorio__real_presupuesto_mes.json"
RUTA_HTML = INFORMES / "analisis-exploratorio__real_presupuesto_mes.html"
METODO = "analisis-exploratorio"
VERSION_METODO = "24/11/2026"
SCRIPT = "scripts/06_analisis_exploratorio.py"
TABLA = "real_presupuesto_mes"

# --- 0.2 · Fechas y población (reglas de negocio §5; D8) -----------------------------------------------------------------------
FECHA_DATOS = "2026-10-31"
ULTIMO_MES_CERRADO = pd.Timestamp("2026-10-01")   # D8: octubre de 2026 o anterior
CLASE_SOLAR = "division_solar"                      # reglas de negocio §3: no entra en la planta
MES_AGOSTO = 8                                      # reglas de negocio §2: la parada de la planta
ANIOS_PESO = (2023, 2024, 2025)                     # petición y D7: el peso de cada mes, de 2023 a 2025

# --- 0.3 · Umbral de D1 (reglas de negocio §7) --------------------------------------------------------------------------------
UMBRAL_PCT = 5          # mayor que el 5 % del presupuesto
UMBRAL_EUR = 5000       # y mayor que 5.000 €, a la vez, sin signo

# --- 0.4 · Parámetros de descripción, fijados antes de calcular (método, preámbulo) ------------------------
ABC_A, ABC_B = 80, 95             # comprobación 2: A hasta el 80 %, B hasta el 95 %
VENTANA_MOVIL = 12                # comprobación 11: un año de meses, hacia atrás
MESES_REPETIDA = 24               # ficha §1.1: combinaciones que pasan el umbral en 24 meses o más
SENAL_MEDIA_MEDIANA = 0.25        # comprobación 17: media lejos de la mediana si difiere más del 25 % de ella
SENAL_ORDENES = 1000              # comprobación 17: mínimo y máximo de órdenes distintos si el cociente pasa de 1.000
REPETIDA_30 = 2                   # «Lo esperable»: más de ±30 % repetidas, dos meses o más
MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
                "noviembre", "diciembre"]

# --- 0.5 · «Lo esperable» (reglas de negocio §7): las filas que se miden con esta tabla ----------------------------------------
ESPERABLE = {
    "gasto": {"fila": "gasto mensual de los centros de la planta", "planta": (1.25e6, 1.67e6),
              "centro": (0.03e6, 0.45e6), "criterio_propio": True,
              "fuente": "criterio propio: de 15 a 20 millones al año del briefing, entre 12 meses y ocho centros"},
    "clases": {"fila": "peso de cada clase de cuenta en el gasto de la planta", "criterio_propio": True,
               "rangos": {"personal": (25, 35), "energía": (10, 25), "aprovisionamientos": (10, 25),
                          "reparaciones": (8, 20), "transportes": (3, 10), "seguros": (1, 4), "amortización": (8, 20)},
               "clase_maxima": 40, "seguros_maximo": 5, "personal_minimo": 15,
               "fuente": "criterio propio: unas 100 personas con un coste de 40.000 a 50.000 € cada una"},
    "toneladas": {"fila": "toneladas tratadas al mes", "rango": (90000, 110000), "sospecha": (80000, 120000),
                  "criterio_propio": False, "fuente": "sector, apartado 1: unas 3.300 t al día"},
    "desviacion": {"fila": "desviación mensual de un centro y una cuenta", "rango": (-10, 10), "sospecha": 30,
                   "criterio_propio": True, "fuente": "criterio propio"},
    "umbral": {"fila": "desviaciones que pasan del umbral en un mes", "maximo": 10, "sospecha": 30,
               "criterio_propio": True, "fuente": "criterio propio"},
    "ejecucion": {"fila": "ejecución del presupuesto", "rango": (95, 105), "sospecha": (85, 115),
                  "criterio_propio": True, "fuente": "criterio propio"},
}
# Clases de cuenta de «Lo esperable», con las cuentas que las reglas nombran: personal y su Seguridad Social (§5),
# la energía de los suministros (D4), aprovisionamientos (D4: la 602 y la 607, trabajos realizados por otras empresas,
# como el subgrupo 60 del Plan General Contable; reglas 1.17, CP-005), reparaciones (D4), transportes (D4), seguros
# (§5) y amortización (§5). Una cuenta que no está aquí no tiene clase en las reglas.
CLASES_CUENTA = {"personal": ["640", "642"], "energía": ["628"], "aprovisionamientos": ["602", "607"],
                 "reparaciones": ["622"], "transportes": ["624"], "seguros": ["625"], "amortización": ["681"]}
FILAS_NO_MEDIDAS = {
    "ley de cabeza": "no está en esta tabla",
    "recuperación": "no está en esta tabla",
    "ley del concentrado": "no está en esta tabla",
    "energía por tonelada tratada": "los kWh no están en esta tabla",
    "energía por tonelada tratada, en euros": "se calcula con el coste por tonelada, que es la pregunta 6",
    "coste por tonelada de un centro principal, antes del reparto": "es la pregunta 6",
    "coste por tonelada de la planta, después del reparto": "es la pregunta 6",
    "disponible a la fecha de referencia": "es la pregunta 4; el comprometido no está en esta tabla",
    "comprometido sobre el presupuesto": "el comprometido no está en esta tabla",
    "comprometido en pedidos de más de seis meses": "el comprometido no está en esta tabla",
    "previsión a terminación frente a lo aprobado": "es la pregunta 7",
    "valor actual neto de una inversión": "es la pregunta 8",
    "tasa interna de rentabilidad": "es la pregunta 8",
    "plazo de recuperación": "es la pregunta 8",
    "potencia de una obra solar": "las obras no están en esta tabla",
    "precio por kilovatio de una obra": "las obras no están en esta tabla",
    "horas de montaje de una obra": "las obras no están en esta tabla",
    "horas de más sobre las presupuestadas": "las obras no están en esta tabla",
    "margen directo de una obra sobre su importe": "es la pregunta 11",
    "amortización sobre el gasto total": "es un indicador de la ficha; lo calcula indicadores-y-analisis",
    "diferencia entre la amortización contable y la fiscal": "es la pregunta 10",
    "horas de parada de un equipo al mes": "las paradas no están en esta tabla",
}

# --- 0.6 · Columnas: los cinco grupos de la petición ---------------------------------------------------------------------
CLAVES = ["centro_coste", "cuenta", "mes"]
ATRIBUTOS_CENTRO = ["clase_centro", "medida_actividad"]
ATRIBUTOS_CUENTA = ["naturaleza", "comportamiento", "flexibiliza"]
IMPORTES = ["presupuesto", "real"]
ESTADO = ["mes_cerrado"]
ACTIVIDAD = ["toneladas_reales", "toneladas_presupuestadas"]
COLUMNAS = CLAVES + ATRIBUTOS_CENTRO + ATRIBUTOS_CUENTA + IMPORTES + ESTADO + ACTIVIDAD

# --- 0.7 · Parámetros del método, con su valor y su origen ----------------------------------------
PARAMETROS_SKILL = [
    {"nombre": "numérica discreta", "valor": "entera y con como mucho min(20, 5 % de las filas) valores distintos",
     "origen": "por defecto"},
    {"nombre": "filas mínimas para comparar una categoría frente al objetivo", "valor": 30,
     "origen": "por defecto; no se usa: el caso no tiene objetivo (ficha §1.3)"},
    {"nombre": "alta cardinalidad", "valor": "más de 50 valores distintos", "origen": "por defecto"},
    {"nombre": "las más frecuentes en alta cardinalidad", "valor": 10, "origen": "por defecto"},
    {"nombre": "texto muy corto", "valor": "menos de 3 caracteres", "origen": "por defecto; no hay texto libre"},
    {"nombre": "diagrama de caja", "valor": "solo si aporta y nunca con más de 1.000 filas",
     "origen": "por defecto; no se dibuja ninguno"},
    {"nombre": "parte con que se cruza el objetivo", "valor": "entrenamiento",
     "origen": "por defecto; no se usa: el caso no tiene objetivo"},
]
PARAMETROS_CASO = [
    {"nombre": "umbral de desviación", "valor": f"sin signo, mayor que el {UMBRAL_PCT} % del presupuesto y mayor que "
                                               f"{UMBRAL_EUR} € a la vez; sin presupuesto o con cero no entra",
     "origen": "reglas de negocio §7, D1 y D10"},
    {"nombre": "meses cerrados", "valor": "de enero de 2023 a octubre de 2026", "origen": "reglas de negocio §7, D8"},
    {"nombre": "años del peso de cada mes", "valor": list(ANIOS_PESO), "origen": "briefing; reglas D7"},
    {"nombre": "clases ABC", "valor": f"A hasta el {ABC_A} % acumulado, B hasta el {ABC_B} %, C el resto; empates "
                                      f"por identificador", "origen": "comprobación 2"},
    {"nombre": "media móvil", "valor": f"{VENTANA_MOVIL} meses hacia atrás", "origen": "comprobación 11, fijado aquí"},
    {"nombre": "combinación que se repite", "valor": f"pasa el umbral en {MESES_REPETIDA} meses o más",
     "origen": "ficha §1.1"},
    {"nombre": "bajada de agosto", "valor": "el real o las toneladas de agosto por debajo de la media de los demás "
                                            "meses cerrados del mismo año y centro",
     "origen": "fijado aquí para medir «un agosto sin bajada» de Lo esperable"},
    {"nombre": "desviación de más de ±30 % repetida", "valor": f"{REPETIDA_30} meses o más en la misma combinación",
     "origen": "fijado aquí para medir «repetidas» de Lo esperable"},
    {"nombre": "señal media lejos de la mediana", "valor": f"diferencia mayor que el {SENAL_MEDIA_MEDIANA:.0%} de la "
                                                           f"mediana".replace("%", " %"),
     "origen": "comprobación 17, fijado aquí"},
    {"nombre": "señal de órdenes de magnitud distintos", "valor": f"máximo entre mínimo mayor que {SENAL_ORDENES}",
     "origen": "comprobación 17, fijado aquí"},
]


class Parada(Exception):
    """El script para a propósito por una de sus reglas; el JSON queda en PARADO con el motivo."""


# =====================================================================================================================
# 1 · Utilidades
# =====================================================================================================================

def huella(ruta):
    """SHA-256 del fichero."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def etiqueta_mes(ts):
    """«2024-03» para la clave de un mes."""
    return f"{ts.year:04d}-{ts.month:02d}"


def mes_corto(clave):
    """«mar 24» a partir de «2024-03», para los ejes."""
    anio, mes = clave.split("-")
    return f"{MESES_ES[int(mes) - 1]} {anio[2:]}"


def mes_largo(clave):
    """«marzo de 2024» a partir de «2024-03», para el texto."""
    anio, mes = clave.split("-")
    return f"{MESES_LARGOS[int(mes) - 1]} de {anio}"


def centimos(serie):
    """Importes a céntimos enteros, para comparar umbrales sin errores de coma flotante; el vacío queda vacío."""
    return (serie * 100).round().astype("Int64")


def limpiar(x):
    """Convierte numpy y pandas a tipos de JSON; NaN e infinito pasan a None."""
    if isinstance(x, dict):
        return {str(k): limpiar(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [limpiar(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not math.isfinite(float(x)) else float(x)
    if x is pd.NA or x is None:
        return None
    if isinstance(x, pd.Timestamp):
        return x.isoformat()
    return x


def pct(parte, total):
    """Parte entre total por cien; None si el total es cero o vacío."""
    if total is None or total == 0 or (isinstance(total, float) and math.isnan(total)):
        return None
    return float(parte) / float(total) * 100


def palabra(desviacion):
    """Favorable si el gasto queda por debajo del presupuesto y desfavorable si queda por encima (reglas de negocio §6)."""
    if desviacion is None or (isinstance(desviacion, float) and math.isnan(desviacion)):
        return None
    if desviacion < 0:
        return "favorable"
    if desviacion > 0:
        return "desfavorable"
    return "sin desviación"


def palabra_ejecucion(ejecucion_pct):
    """Ejecución de un gasto: por encima del 100 % es desfavorable y por debajo, favorable (reglas de negocio §6, su cuadro)."""
    if ejecucion_pct is None or (isinstance(ejecucion_pct, float) and math.isnan(ejecucion_pct)):
        return None
    return palabra(ejecucion_pct - 100)


def palabra_toneladas(reales, presupuestadas):
    """Toneladas reales frente a presupuestadas: por debajo es desfavorable y por encima, favorable (reglas de negocio §6)."""
    if any(x is None or (isinstance(x, float) and math.isnan(x)) for x in (reales, presupuestadas)):
        return None
    return palabra(presupuestadas - reales)


def letra(palabra_):
    """«F» o «D» para una tabla; «sin desviación» se escribe entero y sin palabra queda vacío (reglas de negocio §6)."""
    return {"favorable": "F", "desfavorable": "D"}.get(palabra_, palabra_ or "")


def diferencia(real, presupuesto):
    """Real − presupuesto en céntimos enteros, pasada a euros: así una diferencia de cero da cero, sin coma flotante."""
    if any(x is None or (isinstance(x, float) and math.isnan(x)) for x in (real, presupuesto)):
        return None
    return (round(real * 100) - round(presupuesto * 100)) / 100


def partido(favorables, desfavorables):
    """Un recuento partido en una frase: «201 favorables y 96 desfavorables» (reglas de negocio §6)."""
    def una(n, nombre):
        """«ninguna favorable», «1 favorable» o «4 favorables»."""
        return f"ninguna {nombre}" if n == 0 else f"{n} {nombre}" + ("" if n == 1 else "s")
    return f"{una(favorables, 'favorable')} y {una(desfavorables, 'desfavorable')}"


def grupo(df):
    """«planta» o «division_solar» de cada fila, por su clase de centro (reglas de negocio §3 y §4)."""
    return np.where(df["clase_centro"] == CLASE_SOLAR, "division_solar", "planta")


# =====================================================================================================================
# 2 · Lectura y población
# =====================================================================================================================

def cargar(ruta):
    """Lee la tabla y comprueba que trae las trece columnas de las reglas de transformación §4."""
    df = pd.read_parquet(ruta)
    faltan = [c for c in COLUMNAS if c not in df.columns]
    if faltan:
        raise Parada(f"faltan columnas en {Path(ruta).name}: {faltan}")
    df["mes"] = pd.to_datetime(df["mes"]).astype("datetime64[us]")
    return df


def separar_poblacion(df):
    """Separa las filas de los meses cerrados de las de noviembre y diciembre de 2026 (D8).

    Para si `mes_cerrado` contradice D8, si un mes sin cerrar trae real o si un mes cerrado no lo trae (reglas de negocio §5).
    """
    debe = df["mes"] <= ULTIMO_MES_CERRADO
    if (df["mes_cerrado"].astype(bool) != debe).any():
        raise Parada(f"mes_cerrado contradice D8 en {int((df['mes_cerrado'].astype(bool) != debe).sum())} filas")
    cerr = df.loc[debe].copy()
    sin = df.loc[~debe].copy()
    if sin["real"].notna().any():
        raise Parada(f"{int(sin['real'].notna().sum())} filas de meses sin cerrar traen real (reglas de negocio §5)")
    if cerr["real"].isna().any():
        raise Parada(f"{int(cerr['real'].isna().sum())} filas de meses cerrados no traen real (reglas de negocio §5)")
    return cerr, sin


def resumen_sin_cerrar(sin):
    """Lo único que se da de los meses sin cerrar: su recuento y su presupuesto, en total y por grupo."""
    g_ = grupo(sin)
    return {"filas": int(len(sin)), "presupuesto": float(sin["presupuesto"].sum()),
            "meses": sorted({etiqueta_mes(m) for m in sin["mes"]}),
            "por_grupo": {k: {"filas": int((g_ == k).sum()), "presupuesto": float(sin.loc[g_ == k, "presupuesto"].sum())}
                          for k in ("planta", "division_solar")}}


def comprobar_calendario(cerr, sin, calendario):
    """Comprueba que el estado de cada mes de la tabla es el del Calendario (D8); para si no."""
    cal = calendario.groupby("inicio_mes")["mes_cerrado"].agg(["min", "max"])
    if (cal["min"] != cal["max"]).any():
        raise Parada("el Calendario tiene días del mismo mes con distinto mes_cerrado")
    estado = {etiqueta_mes(pd.Timestamp(m)): bool(v) for m, v in cal["min"].items()}
    distintos = [k for k in {etiqueta_mes(m) for m in cerr["mes"]} if estado.get(k) is not True]
    distintos += [k for k in {etiqueta_mes(m) for m in sin["mes"]} if estado.get(k) is not False]
    if distintos:
        raise Parada(f"meses con un estado distinto del Calendario: {sorted(distintos)}")
    return {"meses_comprobados": len(estado), "distintos": 0}


# =====================================================================================================================
# 3 · Tipificación y estadísticos
# =====================================================================================================================

def tipificar(df):
    """Tipo de cada columna por su papel (comprobación 13 para las numéricas)."""
    limite = min(20, int(0.05 * len(df)))
    tipos = []
    for c in COLUMNAS:
        if c in ("centro_coste", "cuenta"):
            t, grupo_, nivel = "identificador", "claves", "fila"
        elif c == "mes":
            t, grupo_, nivel = "fecha", "claves", "fila"
        elif c in ATRIBUTOS_CENTRO:
            t, grupo_, nivel = "categorica", "atributos", "centro"
        elif c in ("naturaleza", "comportamiento"):
            t, grupo_, nivel = "categorica", "atributos", "cuenta"
        elif c == "flexibiliza":
            t, grupo_, nivel = "booleana", "atributos", "cuenta"
        elif c == "mes_cerrado":
            t, grupo_, nivel = "booleana", "estado del mes", "fila"
        else:
            v = df[c].dropna()
            entera = bool(len(v)) and bool((v == v.round()).all())
            t = "discreta" if entera and v.nunique() <= limite else "continua"
            grupo_ = "importes" if c in IMPORTES else "actividad"
            nivel = "fila" if c in IMPORTES else "centro y mes"
        tipos.append({"columna": c, "tipo": t, "grupo": grupo_, "nivel": nivel,
                      "unidad": "euros" if c in IMPORTES else ("toneladas" if c in ACTIVIDAD else None),
                      "distintos": int(df[c].nunique(dropna=True)), "vacios": int(df[c].isna().sum())})
    return {"limite_discreta": limite, "columnas": tipos}


def estadisticos(serie):
    """Estadísticos de una magnitud con las cuatro señales de la comprobación 17."""
    v = serie.dropna().astype(float)
    if v.empty:
        return {"n": 0}
    q = v.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
    media, mediana = float(v.mean()), float(q[0.5])
    minimo, maximo = float(v.min()), float(v.max())
    senales = {
        "media_lejos_de_la_mediana": bool(mediana != 0 and abs(media - mediana) > SENAL_MEDIA_MEDIANA * abs(mediana)),
        "cuartiles_iguales": bool(q[0.25] == q[0.5] == q[0.75]),
        "ordenes_distintos": bool(minimo > 0 and maximo / minimo > SENAL_ORDENES),
        "binaria": bool(v.nunique() <= 2),
    }
    return {"n": int(len(v)), "vacios": int(serie.isna().sum()), "media": media, "mediana": mediana,
            "desviacion": float(v.std()), "minimo": minimo, "p05": float(q[0.05]), "p25": float(q[0.25]),
            "p75": float(q[0.75]), "p95": float(q[0.95]), "maximo": maximo, "ceros": int((v == 0).sum()),
            "senales": senales}


def numericas(cerr):
    """Estadísticos de los importes por fila (planta y división solar aparte) y de las toneladas por centro y mes."""
    g_ = grupo(cerr)
    salida = {}
    for c in IMPORTES:
        for k in ("planta", "division_solar"):
            salida[f"{c}|{k}"] = estadisticos(cerr.loc[g_ == k, c])
    tcm = toneladas_centro_mes(cerr.loc[g_ == "planta"])
    principal = tcm.loc[tcm["clase_centro"] == "principal"]
    for medida in sorted(principal["medida_actividad"].dropna().unique()):
        salida[f"toneladas_reales|{medida}"] = estadisticos(
            principal.loc[principal["medida_actividad"] == medida, "toneladas_reales"])
    return salida


def categoricas(cerr):
    """Frecuencias de los atributos por entidad distinta (centro o cuenta) y el real que reúne cada categoría."""
    total = float(cerr["real"].sum())
    salida = {}
    for c, entidad in [("clase_centro", "centro_coste"), ("medida_actividad", "centro_coste"),
                       ("naturaleza", "cuenta"), ("comportamiento", "cuenta"), ("flexibiliza", "cuenta")]:
        ent = cerr[[entidad, c]].drop_duplicates()
        if ent[entidad].duplicated().any():
            raise Parada(f"{c} no es un atributo de {entidad}: cambia dentro de la misma entidad")
        valores = ent[c].astype("object").where(ent[c].notna(), None)
        cuenta_ = valores.value_counts(dropna=False)
        real = cerr.groupby(cerr[c].astype("object").where(cerr[c].notna(), "(vacío)"), dropna=False)["real"].sum()
        filas = []
        for valor, n in cuenta_.items():
            clave = "(vacío)" if valor is None else valor
            filas.append({"valor": str(clave), "entidades": int(n), "pct_entidades": pct(n, len(ent)),
                          "real": float(real.get(clave, 0.0)), "pct_real": pct(real.get(clave, 0.0), total)})
        filas.sort(key=lambda f: (-f["real"], f["valor"]))
        salida[c] = {"entidad": entidad, "entidades": int(len(ent)), "cardinalidad": int(len(cuenta_)),
                     "dominante": filas[0]["valor"] if filas else None, "categorias": filas}
    return salida


# =====================================================================================================================
# 4 · Bloque 1 · El reparto
# =====================================================================================================================

def reparto(cerr):
    """Real y presupuesto de la planta y de la división solar; el real por centro, por cuenta y por combinación."""
    d = cerr.assign(grupo=grupo(cerr))
    total = float(d["real"].sum())
    por_grupo = {k: {"real": float(d.loc[d["grupo"] == k, "real"].sum()),
                     "presupuesto": float(d.loc[d["grupo"] == k, "presupuesto"].sum())} for k in ("planta", "division_solar")}
    for k, v in por_grupo.items():
        v["pct_real_total"] = pct(v["real"], total)
    centros = []
    for (cc, gr, cl), s in d.groupby(["centro_coste", "grupo", "clase_centro"])[["real", "presupuesto"]].sum().iterrows():
        centros.append({"centro": cc, "grupo": gr, "clase_centro": cl, "real": float(s["real"]),
                        "presupuesto": float(s["presupuesto"]), "pct_real_total": pct(s["real"], total),
                        "pct_real_grupo": pct(s["real"], por_grupo[gr]["real"])})
    centros.sort(key=lambda x: (x["grupo"] != "planta", -x["real"], x["centro"]))
    cuentas = {}
    for k in ("planta", "division_solar"):
        s = d.loc[d["grupo"] == k].groupby("cuenta")["real"].sum()
        cuentas[k] = sorted([{"cuenta": c, "real": float(v), "pct_real_grupo": pct(v, por_grupo[k]["real"])}
                             for c, v in s.items()], key=lambda x: (-x["real"], x["cuenta"]))
    combos = d.groupby(["centro_coste", "cuenta", "grupo"])[["real", "presupuesto"]].sum().reset_index()
    combinaciones = sorted([{"combinacion": f"{r.centro_coste}|{r.cuenta}", "centro": r.centro_coste,
                             "cuenta": r.cuenta, "grupo": r.grupo, "real": float(r.real),
                             "presupuesto": float(r.presupuesto), "pct_real_total": pct(r.real, total)}
                            for r in combos.itertuples()], key=lambda x: (-x["real"], x["combinacion"]))
    return {"real_total": total, "presupuesto_total": float(d["presupuesto"].sum()), "por_grupo": por_grupo,
            "por_centro": centros, "por_cuenta": cuentas, "por_combinacion": combinaciones,
            "centros": int(d["centro_coste"].nunique()), "combinaciones": int(len(combos))}


def pareto(valores):
    """Pareto y ABC de un diccionario elemento → magnitud (comprobación 2).

    Ordena de mayor a menor con los empates por identificador; A hasta el 80 % acumulado, B hasta el 95 %,
    C el resto. Con negativos no hay curva: se da la altura del pico y lo que restan.
    """
    elementos = sorted(valores.items(), key=lambda kv: (-kv[1], kv[0]))
    total = float(sum(v for _, v in elementos))
    negativos = [(k, v) for k, v in elementos if v < 0]
    salida = {"elementos_total": len(elementos), "total": total, "negativos": len(negativos),
              "resta_negativos": float(sum(v for _, v in negativos)), "curva": not negativos and total > 0}
    if not salida["curva"]:
        positivos = float(sum(v for _, v in elementos if v > 0))
        salida.update({"pico_pct": pct(positivos, total), "elementos": [{"id": k, "valor": v} for k, v in elementos]})
        return salida
    acumulado, filas = 0.0, []
    for i, (k, v) in enumerate(elementos, start=1):
        acumulado += v
        a = acumulado / total * 100
        clase = "A" if a <= ABC_A + 1e-9 else ("B" if a <= ABC_B + 1e-9 else "C")
        filas.append({"id": k, "valor": float(v), "pct": v / total * 100, "acumulado_pct": a, "clase": clase,
                      "posicion": i})
    hasta_80 = sum(1 for f in filas if f["clase"] == "A")
    llegar_80 = next(f["posicion"] for f in filas if f["acumulado_pct"] >= ABC_A - 1e-9)
    clases = {c: {"elementos": sum(1 for f in filas if f["clase"] == c),
                  "pct_total": sum(f["pct"] for f in filas if f["clase"] == c)} for c in ("A", "B", "C")}
    salida.update({"elementos": filas, "elementos_hasta_80": hasta_80,
                   "pct_elementos_hasta_80": hasta_80 / len(filas) * 100,
                   "elementos_para_llegar_al_80": llegar_80,
                   "pct_elementos_para_llegar_al_80": llegar_80 / len(filas) * 100, "clases": clases})
    return salida


# =====================================================================================================================
# 5 · Bloque 2 · El ritmo
# =====================================================================================================================

def ajuste(y):
    """Tendencia lineal sobre el número de mes y, si todos los valores son positivos, exponencial; con su R²."""
    x = np.arange(len(y), dtype=float)
    y = np.asarray(y, dtype=float)

    def r2(obs, pred):
        """R² de un ajuste."""
        sst = float(((obs - obs.mean()) ** 2).sum())
        return None if sst == 0 else 1 - float(((obs - pred) ** 2).sum()) / sst

    b, a = np.polyfit(x, y, 1)
    lineal = {"pendiente_por_mes": float(b), "inicio": float(a), "r2": r2(y, a + b * x)}
    exponencial = None
    if (y > 0).all():
        be, ae = np.polyfit(x, np.log(y), 1)
        exponencial = {"crecimiento_mensual_pct": (math.exp(be) - 1) * 100, "r2": r2(y, np.exp(ae + be * x))}
    return {"lineal": lineal, "exponencial": exponencial}


def serie_mensual(cerr, ambito):
    """Serie mensual del real y del presupuesto de la planta o de la división solar (comprobaciones 1 y 11)."""
    d = cerr.loc[grupo(cerr) == ambito]
    s = d.groupby("mes")[["real", "presupuesto"]].sum().sort_index()
    meses = [etiqueta_mes(m) for m in s.index]
    real = [float(v) for v in s["real"]]
    pres = [float(v) for v in s["presupuesto"]]
    movil = pd.Series(real).rolling(VENTANA_MOVIL).mean()
    interanual = []
    por_clave = dict(zip(meses, real))
    for k, v in zip(meses, real):
        anterior = por_clave.get(f"{int(k[:4]) - 1}{k[4:]}")
        interanual.append(None if anterior in (None, 0) else (v / anterior - 1) * 100)
    anual = {}
    for k, v, p in zip(meses, real, pres):
        a = anual.setdefault(k[:4], {"meses": 0, "real": 0.0, "presupuesto": 0.0})
        a["meses"] += 1
        a["real"] += v
        a["presupuesto"] += p
    completos = sorted(a_ for a_, v in anual.items() if v["meses"] == 12)
    cagr = None
    if len(completos) >= 3 and anual[completos[0]]["real"] > 0:
        n = int(completos[-1]) - int(completos[0])
        cagr = {"desde": completos[0], "hasta": completos[-1], "anios": n,
                "pct": ((anual[completos[-1]]["real"] / anual[completos[0]]["real"]) ** (1 / n) - 1) * 100}
    i_min, i_max = int(np.argmin(real)), int(np.argmax(real))
    return {"meses": meses, "real": real, "presupuesto": pres,
            "media_movil": [None if pd.isna(v) else float(v) for v in movil], "interanual_pct": interanual,
            "anual": anual, "anios_completos": completos, "cagr": cagr, "tendencia": ajuste(real),
            "minimo": {"mes": meses[i_min], "real": real[i_min]}, "maximo": {"mes": meses[i_max], "real": real[i_max]}}


def pesos_mensuales(cerr, claves, columna, ambito="planta"):
    """Peso de cada mes del año en `columna` de 2023 a 2025: la suma del mes en los tres años entre la de los tres.

    Sin claves, el peso de `ambito` (planta o división solar); con claves, el de cada centro o combinación. Para si a
    alguno de los tres años le falta un mes cerrado. Un total de cero o sin valores deja el peso vacío.
    """
    d = cerr.loc[cerr["mes"].dt.year.isin(ANIOS_PESO)]
    meses_por_anio = d.groupby(d["mes"].dt.year)["mes"].nunique()
    if sorted(meses_por_anio.index) != list(ANIOS_PESO) or (meses_por_anio != 12).any():
        raise Parada(f"el peso mensual necesita los doce meses de {ANIOS_PESO}: {meses_por_anio.to_dict()}")
    if not claves:
        d = d.loc[grupo(d) == ambito].assign(_clave=ambito)
    else:
        d = d.assign(_clave=d[claves].astype(str).agg("|".join, axis=1))
    salida = {}
    for clave, sub in d.groupby("_clave"):
        por_mes = sub.groupby(sub["mes"].dt.month)[columna].sum(min_count=1)
        total = float(sub[columna].sum())
        if sub[columna].notna().sum() == 0 or total == 0:
            salida[clave] = None
            continue
        salida[clave] = {str(m): float(por_mes.get(m, 0.0) if pd.notna(por_mes.get(m, np.nan)) else 0.0) / total * 100
                         for m in range(1, 13)}
    return salida


def resumen_agosto(pesos):
    """Peso de agosto frente a la media de los otros once meses."""
    if pesos is None:
        return None
    otros = [v for k, v in pesos.items() if int(k) != MES_AGOSTO]
    return {"agosto": pesos[str(MES_AGOSTO)], "media_otros_once": sum(otros) / len(otros)}


# =====================================================================================================================
# 6 · Bloque 3 · Las desviaciones
# =====================================================================================================================

def desviaciones(df):
    """Filas con presupuesto distinto de cero, con su desviación, su porcentaje, su palabra y si pasan D1.

    El umbral se compara en céntimos enteros: |real − presupuesto| × 100 > 5 × presupuesto y |real − presupuesto| >
    5.000 €, las dos estrictas. Para si hay un presupuesto negativo: D1 no dice qué es su 5 %.
    """
    if (df["presupuesto"] < 0).any():
        raise Parada("hay presupuestos negativos: D1 no dice cómo se mide su umbral")
    d = df.loc[df["presupuesto"].notna() & (df["presupuesto"] != 0)].copy()
    pc, rc = centimos(d["presupuesto"]), centimos(d["real"])
    dc = (rc - pc).abs()
    d["desviacion"] = (rc - pc).astype("float64") / 100
    d["desviacion_pct"] = d["desviacion"] / d["presupuesto"] * 100
    d["pasa"] = ((dc * 100 > UMBRAL_PCT * pc) & (dc > UMBRAL_EUR * 100)).astype(bool)
    d["palabra"] = [palabra(x) for x in d["desviacion"]]
    return d


def umbral(cerr):
    """Filas que pasan el umbral de D1: en total, por grupo, por mes y por combinación; las de D10 aparte."""
    d = desviaciones(cerr)
    d["grupo"] = grupo(d)
    d["clave_mes"] = [etiqueta_mes(m) for m in d["mes"]]
    d["combinacion"] = d["centro_coste"] + "|" + d["cuenta"]

    def cuenta_(sub):
        """Pasan, partidas en favorables y desfavorables (reglas de negocio §6), filas con presupuesto y su porcentaje."""
        return {"pasan": int(sub["pasa"].sum()),
                "favorables": int((sub["pasa"] & (sub["desviacion"] < 0)).sum()),
                "desfavorables": int((sub["pasa"] & (sub["desviacion"] > 0)).sum()),
                "filas_con_presupuesto": int(len(sub)), "pct": pct(int(sub["pasa"].sum()), len(sub))}

    por_mes = []
    for clave in sorted({etiqueta_mes(m) for m in cerr["mes"]}):
        sub = d.loc[d["clave_mes"] == clave]
        por_mes.append({"mes": clave, **cuenta_(sub),
                        "por_grupo": {k: cuenta_(sub.loc[sub["grupo"] == k]) for k in ("planta", "division_solar")}})
    todas = sorted(set(cerr["centro_coste"] + "|" + cerr["cuenta"]))
    por_combo = []
    for c in todas:
        sub = d.loc[d["combinacion"] == c]
        por_combo.append({"combinacion": c, "centro": c.split("|")[0], "cuenta": c.split("|")[1],
                          "meses_con_presupuesto": int(len(sub)), "meses_que_pasa": int(sub["pasa"].sum()),
                          "favorables": int((sub["pasa"] & (sub["desviacion"] < 0)).sum()),
                          "desfavorables": int((sub["pasa"] & (sub["desviacion"] > 0)).sum())})
    por_combo.sort(key=lambda x: (-x["meses_que_pasa"], x["combinacion"]))
    sinp = cerr.loc[cerr["presupuesto"].isna() | (cerr["presupuesto"] == 0)]
    sin_combo = sinp.groupby(["centro_coste", "cuenta"]).agg(filas=("real", "size"), real=("real", "sum")).reset_index()
    repetidas = [x["combinacion"] for x in por_combo if x["meses_que_pasa"] >= MESES_REPETIDA]
    resto = d.loc[~d["combinacion"].isin(repetidas)]
    pcts = [x["pct"] for x in por_mes if x["pct"] is not None]
    return {"total": cuenta_(d), "por_grupo": {k: cuenta_(d.loc[d["grupo"] == k]) for k in ("planta", "division_solar")},
            "por_mes": por_mes, "por_combinacion": por_combo,
            "filas_que_pasan": sorted(d.loc[d["pasa"], "combinacion"] + "|" + d.loc[d["pasa"], "clave_mes"]),
            "favorables_que_pasan": int((d["pasa"] & (d["desviacion"] < 0)).sum()),
            "desfavorables_que_pasan": int((d["pasa"] & (d["desviacion"] > 0)).sum()),
            "pct_mes_minimo": min(pcts) if pcts else None, "pct_mes_maximo": max(pcts) if pcts else None,
            "meses_por_encima_del_10": sum(1 for p in pcts if p > ESPERABLE["umbral"]["maximo"]),
            "meses": len(por_mes),
            "repetidas": repetidas, "sin_las_repetidas": cuenta_(resto),
            "sin_presupuesto": {"filas": int(len(sinp)), "real": float(sinp["real"].sum()),
                                "sin_fila": int(sinp["presupuesto"].isna().sum()),
                                "con_cero": int((sinp["presupuesto"] == 0).sum()),
                                "por_combinacion": [{"combinacion": f"{r.centro_coste}|{r.cuenta}", "filas": int(r.filas),
                                                     "real": float(r.real)} for r in sin_combo.itertuples()]}}


def pareja_ago_sep(cerr, centro, cuenta):
    """Desviación de agosto y de septiembre de un centro y una cuenta, cada año con los dos meses cerrados."""
    d = cerr.loc[(cerr["centro_coste"] == centro) & (cerr["cuenta"] == cuenta)]
    salida = []
    for anio in sorted(d["mes"].dt.year.unique()):
        fila = {"anio": int(anio)}
        for nombre, m in (("agosto", MES_AGOSTO), ("septiembre", MES_AGOSTO + 1)):
            sub = d.loc[(d["mes"].dt.year == anio) & (d["mes"].dt.month == m)]
            if sub.empty:
                fila = None
                break
            r, p = float(sub["real"].iloc[0]), sub["presupuesto"].iloc[0]
            desv = None if pd.isna(p) else float(centimos(sub["real"]).iloc[0] - centimos(sub["presupuesto"]).iloc[0]) / 100
            fila[nombre] = desv
            fila[f"{nombre}_palabra"] = palabra(desv)
            fila[f"{nombre}_real"] = r
            fila[f"{nombre}_presupuesto"] = None if pd.isna(p) else float(p)
        if fila is not None:
            salida.append(fila)
    return salida


# =====================================================================================================================
# 7 · Bloque 4 · Las toneladas
# =====================================================================================================================

def toneladas_centro_mes(df):
    """Una fila por centro y mes con sus toneladas: son un nivel, no se suman entre cuentas (reglas de transformación §4).

    Para si dos cuentas del mismo centro y mes traen toneladas distintas.
    """
    columnas = ["centro_coste", "mes", "toneladas_reales", "toneladas_presupuestadas"]
    extra = [c for c in ("clase_centro", "medida_actividad") if c in df.columns]
    d = df[columnas + extra].drop_duplicates()
    repetidos = d.duplicated(["centro_coste", "mes"], keep=False)
    if repetidos.any():
        raise Parada(f"toneladas distintas entre cuentas del mismo centro y mes en {int(repetidos.sum())} filas")
    return d.sort_values(["centro_coste", "mes"]).reset_index(drop=True)


def toneladas_ratio(df):
    """Suma de las toneladas reales entre la de las presupuestadas, por centro, una vez por centro y mes."""
    tcm = toneladas_centro_mes(df)
    salida = {}
    for c, sub in tcm.groupby("centro_coste"):
        if sub["toneladas_presupuestadas"].notna().sum() == 0:
            continue
        r, p = float(sub["toneladas_reales"].sum()), float(sub["toneladas_presupuestadas"].sum())
        salida[c] = {"toneladas_reales": r, "toneladas_presupuestadas": p, "real_sobre_presupuesto_pct": pct(r, p),
                     "palabra": palabra_toneladas(r, p),
                     "meses": int(len(sub)), "meses_sin_toneladas_reales": int(sub["toneladas_reales"].isna().sum()),
                     "medida": sub["medida_actividad"].iloc[0] if "medida_actividad" in sub else None}
    return salida


def toneladas(cerr):
    """Bloque 4: las toneladas por centro y mes, su cociente y la serie de cada centro principal."""
    planta = cerr.loc[grupo(cerr) == "planta"]
    tcm = toneladas_centro_mes(planta)
    ratio = toneladas_ratio(planta)
    series = {}
    for c, sub in tcm.loc[tcm["clase_centro"] == "principal"].groupby("centro_coste"):
        series[c] = {"medida": sub["medida_actividad"].iloc[0], "meses": [etiqueta_mes(m) for m in sub["mes"]],
                     "reales": [float(v) for v in sub["toneladas_reales"]],
                     "presupuestadas": [float(v) for v in sub["toneladas_presupuestadas"]]}
    # Los auxiliares se miden con las toneladas de trituración (D4): se comprueba que son las mismas
    aux = tcm.loc[tcm["clase_centro"] == "auxiliar"]
    trit = tcm.loc[tcm["clase_centro"] == "principal"].set_index(["centro_coste", "mes"])["toneladas_reales"]
    principales_tratadas = tcm.loc[(tcm["clase_centro"] == "principal") &
                                   (tcm["medida_actividad"] == "toneladas_tratadas"), "centro_coste"].unique()
    iguales_a = []
    for c in principales_tratadas:
        ref = trit.xs(c, level="centro_coste")
        if len(aux) and all(sub.set_index("mes")["toneladas_reales"].equals(ref) for _, sub in aux.groupby("centro_coste")):
            iguales_a.append(c)
    solar = cerr.loc[grupo(cerr) == "division_solar", ACTIVIDAD]
    # El agosto más bajo de cada centro principal frente a la mediana de sus otros agostos (anomalía concentrada)
    agostos = {}
    for c, s in series.items():
        valores = {m[:4]: v for m, v in zip(s["meses"], s["reales"]) if int(m[5:]) == MES_AGOSTO}
        bajo = min(valores, key=valores.get)
        otros = [v for a, v in valores.items() if a != bajo]
        agostos[c] = {"por_anio": valores, "anio_mas_bajo": bajo, "mas_bajo": valores[bajo],
                      "mediana_de_los_otros": float(np.median(otros)) if otros else None,
                      "pct_de_la_mediana": pct(valores[bajo], float(np.median(otros))) if otros else None}
    return {"filas_centro_mes": int(len(tcm)), "por_centro": ratio, "series": series, "agostos": agostos,
            "auxiliares_con_las_toneladas_de": iguales_a,
            "division_solar_con_toneladas": int(solar.notna().any(axis=1).sum())}


# =====================================================================================================================
# 8 · Lo esperable (comprobación 18)
# =====================================================================================================================

def bajada_agosto(valores):
    """Años y centros en que agosto no queda por debajo de la media de los demás meses cerrados del mismo año."""
    sin_bajada = []
    for (centro, anio), sub in valores.groupby(["centro_coste", valores["mes"].dt.year]):
        ago = sub.loc[sub["mes"].dt.month == MES_AGOSTO, "valor"]
        otros = sub.loc[sub["mes"].dt.month != MES_AGOSTO, "valor"]
        if len(ago) and len(otros) and not float(ago.iloc[0]) < float(otros.mean()):
            sin_bajada.append(f"{centro} {anio}")
    return sin_bajada


def ejecucion(cerr):
    """Real entre presupuesto de los meses cerrados de cada año, de la planta y de cada centro de la planta (reglas de negocio §6)."""
    d = cerr.loc[grupo(cerr) == "planta"]
    anios = sorted(d["mes"].dt.year.unique())
    planta = {str(a): pct(d.loc[d["mes"].dt.year == a, "real"].sum(), d.loc[d["mes"].dt.year == a, "presupuesto"].sum())
              for a in anios}
    centros = {}
    for (c, a), sub in d.groupby(["centro_coste", d["mes"].dt.year]):
        centros.setdefault(c, {})[str(a)] = pct(sub["real"].sum(), sub["presupuesto"].sum())
    # Cada ejecución con su palabra: por encima del 100 % es desfavorable (reglas de negocio §6)
    return {"planta": planta, "por_centro": centros,
            "palabra_planta": {a: palabra_ejecucion(v) for a, v in planta.items()},
            "palabra_por_centro": {c: {a: palabra_ejecucion(v) for a, v in x.items()} for c, x in centros.items()},
            "meses_2026": int(d.loc[d["mes"].dt.year == anios[-1], "mes"].nunique())}


def lo_esperable(cerr, rep, ser, um, ton, eje):
    """Mide las seis filas de «Lo esperable» que se pueden medir con esta tabla; lo que cae fuera es zona gris."""
    filas, zona_gris = [], []
    planta = cerr.loc[grupo(cerr) == "planta"]

    # --- Gasto mensual de los centros de la planta --------------------------------------------------------------------
    e = ESPERABLE["gasto"]
    bajo, alto = e["planta"]
    fuera_planta = [(m, v) for m, v in zip(ser["meses"], ser["real"]) if not bajo <= v <= alto]
    cm = planta.groupby(["centro_coste", "mes"])["real"].sum().reset_index()
    cb, ca = e["centro"]
    fuera_centro = cm.loc[(cm["real"] < cb) | (cm["real"] > ca)]
    total_mes = cm.groupby("mes")["real"].transform("sum")
    mas_de_la_mitad = int((cm["real"] > 0.5 * total_mes).sum())
    tratan = sorted(planta.loc[(planta["clase_centro"] == "principal") &
                               (planta["medida_actividad"] == "toneladas_tratadas"), "centro_coste"].unique())
    sin_bajada = bajada_agosto(cm.loc[cm["centro_coste"].isin(tratan)].rename(columns={"real": "valor"}))
    medida = {"meses": len(ser["meses"]), "meses_fuera": len(fuera_planta),
              "meses_por_debajo": sum(1 for _, v in fuera_planta if v < bajo),
              "meses_por_encima": sum(1 for _, v in fuera_planta if v > alto),
              "minimo": ser["minimo"], "maximo": ser["maximo"],
              "centro_mes": int(len(cm)), "centro_mes_fuera": int(len(fuera_centro)),
              "centro_mes_fuera_por_centro": {c: int(n) for c, n in fuera_centro["centro_coste"].value_counts().sort_index().items()},
              "centro_mes_minimo": float(cm["real"].min()), "centro_mes_maximo": float(cm["real"].max()),
              "centro_mes_con_cero": int((cm["real"] == 0).sum()), "centro_mas_de_la_mitad": mas_de_la_mitad,
              "centros_que_tratan_mineral": tratan, "agostos_sin_bajada": sin_bajada}
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": not fuera_planta and fuera_centro.empty and not sin_bajada and mas_de_la_mitad == 0})
    if fuera_planta:
        zona_gris.append({"fila": e["fila"], "cifra": f"{len(fuera_planta)} de {len(ser['meses'])} meses de la planta "
                          f"fuera de 1,25 a 1,67 millones de €", "detalle": medida})
    if not fuera_centro.empty:
        zona_gris.append({"fila": e["fila"] + " (por centro)", "cifra": f"{len(fuera_centro)} de {len(cm)} meses de "
                          f"un centro fuera de 0,03 a 0,45 millones de €", "detalle": medida["centro_mes_fuera_por_centro"]})

    # --- Peso de cada clase de cuenta ----------------------------------------------------------------------------------
    e = ESPERABLE["clases"]
    total = float(planta["real"].sum())
    por_cuenta = planta.groupby("cuenta")["real"].sum()
    clase_de = {c: k for k, cs in CLASES_CUENTA.items() for c in cs}
    sin_clase = sorted(c for c in por_cuenta.index if c not in clase_de)
    pesos = {k: pct(sum(por_cuenta.get(c, 0.0) for c in cs), total) for k, cs in CLASES_CUENTA.items()}
    # Lectura alternativa: cada cuenta sin clase, en la clase cuya cuenta comparte su subgrupo del plan contable
    alternativa = dict(pesos)
    destino = {}
    for c in sin_clase:
        k = next((clase_de[o] for o in clase_de if o[:2] == c[:2]), None)
        destino[c] = k
        if k is not None:
            alternativa[k] = (alternativa[k] or 0) + pct(por_cuenta[c], total)
    clases_medidas = []
    for k, (b, a) in e["rangos"].items():
        dentro = pesos[k] is not None and b <= pesos[k] <= a
        dentro_alt = alternativa[k] is not None and b <= alternativa[k] <= a
        clases_medidas.append({"clase": k, "cuentas": CLASES_CUENTA[k], "pct": pesos[k], "rango": [b, a],
                               "dentro": dentro, "pct_con_las_sin_clase": alternativa[k],
                               "dentro_con_las_sin_clase": dentro_alt, "depende_de_las_sin_clase": dentro != dentro_alt})
    medida = {"base": "real de la planta en los meses cerrados", "total": total, "clases": clases_medidas,
              "cuentas_sin_clase": [{"cuenta": c, "pct": pct(por_cuenta[c], total), "clase_por_subgrupo": destino[c]}
                                    for c in sin_clase],
              "clase_por_encima_del_40": [x["clase"] for x in clases_medidas if (x["pct"] or 0) > e["clase_maxima"]],
              "seguros_por_encima_del_5": bool((pesos["seguros"] or 0) > e["seguros_maximo"]),
              "personal_por_debajo_del_15": bool((pesos["personal"] or 0) < e["personal_minimo"])}
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": all(x["dentro"] for x in clases_medidas) and not sin_clase})
    for x in clases_medidas:
        if not x["dentro"] or x["depende_de_las_sin_clase"]:
            zona_gris.append({"fila": f"{e['fila']} ({x['clase']})",
                              "cifra": f"{g.numero(x['pct'], 1, ' %')} frente a {x['rango'][0]} a {x['rango'][1]} %"
                              + (f"; con las cuentas sin clase, {g.numero(x['pct_con_las_sin_clase'], 1, ' %')}"
                                 if x["depende_de_las_sin_clase"] else ""), "detalle": x})

    # --- Toneladas tratadas al mes -------------------------------------------------------------------------------------
    e = ESPERABLE["toneladas"]
    b, a = e["rango"]
    sb, sa = e["sospecha"]
    por_centro = {}
    tcm_val = []
    for c in tratan:
        s = ton["series"][c]
        normales = [(m, v) for m, v in zip(s["meses"], s["reales"]) if int(m[5:]) != MES_AGOSTO]
        fuera = [m for m, v in normales if not b <= v <= a]
        sospecha = [m for m, v in normales if not sb <= v <= sa]
        por_centro[c] = {"meses_normales": len(normales), "fuera_del_rango": len(fuera), "fuera_de_la_sospecha": len(sospecha),
                         "minimo_normal": min(v for _, v in normales), "maximo_normal": max(v for _, v in normales)}
        tcm_val += [{"centro_coste": c, "mes": pd.Timestamp(m + "-01"), "valor": v} for m, v in zip(s["meses"], s["reales"])]
    sin_bajada_t = bajada_agosto(pd.DataFrame(tcm_val)) if tcm_val else []
    medida = {"centros": por_centro, "agostos_sin_bajada": sin_bajada_t}
    dentro = all(v["fuera_del_rango"] == 0 for v in por_centro.values()) and not sin_bajada_t
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": dentro})
    for c, v in por_centro.items():
        if v["fuera_del_rango"]:
            zona_gris.append({"fila": f"{e['fila']} ({c})", "cifra": f"{v['fuera_del_rango']} de {v['meses_normales']} "
                              f"meses normales fuera de 90.000 a 110.000 t", "detalle": v})

    # --- Desviación mensual de un centro y una cuenta -------------------------------------------------------------------
    e = ESPERABLE["desviacion"]
    d = desviaciones(cerr)
    b, a = e["rango"]
    fuera = d.loc[(d["desviacion_pct"] < b) | (d["desviacion_pct"] > a)]
    mas30 = d.loc[d["desviacion_pct"].abs() > e["sospecha"]]
    rep30 = mas30.groupby(["centro_coste", "cuenta"]).size()
    rep30 = rep30[rep30 >= REPETIDA_30]
    parte = {r["combinacion"]: r["pct_real_total"] for r in rep["por_combinacion"]}
    dp = d.loc[grupo(d) == "planta"]
    sumas = dp.groupby(["mes", "centro_coste"])[["real", "presupuesto"]].sum()
    cent = sumas["real"] - sumas["presupuesto"]
    todos_pos = [etiqueta_mes(m) for m, s in cent.groupby(level=0) if (s > 0).all()]
    # Lo que cae fuera, partido: por encima del rango es gasto de más (D) y por debajo, de menos (F) (reglas de negocio §6)
    medida = {"filas": int(len(d)), "dentro": int(len(d) - len(fuera)), "fuera": int(len(fuera)),
              "fuera_favorables": int((fuera["desviacion"] < 0).sum()),
              "fuera_desfavorables": int((fuera["desviacion"] > 0).sum()),
              "pct_fuera": pct(len(fuera), len(d)), "mas_de_30": int(len(mas30)),
              "mas_de_30_favorables": int((mas30["desviacion"] < 0).sum()),
              "mas_de_30_desfavorables": int((mas30["desviacion"] > 0).sum()),
              "menos_100": int((d["desviacion_pct"] <= -100).sum()),
              "combinaciones_con_mas_de_30_repetido": [{"combinacion": f"{c}|{k}", "meses": int(n),
                                                        "pct_real_total": parte.get(f"{c}|{k}")}
                                                       for (c, k), n in rep30.sort_values(ascending=False).items()],
              "meses_con_todos_los_centros_desfavorables": todos_pos}
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": len(fuera) == 0,
                  "f_y_d": {"que_se_cuenta": "las filas fuera de −10 a +10 %", "favorables": medida["fuera_favorables"],
                            "desfavorables": medida["fuera_desfavorables"]}})
    if len(fuera):
        zona_gris.append({"fila": e["fila"], "cifra": f"{len(fuera)} de {g.numero(len(d))} filas con presupuesto fuera de −10 a "
                          f"+10 % ({g.numero(pct(len(fuera), len(d)), 1, ' %')}): "
                          f"{partido(medida['fuera_favorables'], medida['fuera_desfavorables'])}",
                          "detalle": {k: medida[k] for k in
                          ("mas_de_30", "mas_de_30_favorables", "mas_de_30_desfavorables", "menos_100",
                           "meses_con_todos_los_centros_desfavorables")}})

    # --- Desviaciones que pasan del umbral en un mes ------------------------------------------------------------------
    e = ESPERABLE["umbral"]
    por_encima = [x for x in um["por_mes"] if (x["pct"] or 0) > e["maximo"]]
    medida = {"meses": um["meses"], "meses_por_encima_del_10": len(por_encima),
              "meses_por_encima_del_30": sum(1 for x in um["por_mes"] if (x["pct"] or 0) > e["sospecha"]),
              "meses_sin_ninguna": sum(1 for x in um["por_mes"] if x["pasan"] == 0),
              "pct_minimo": um["pct_mes_minimo"], "pct_maximo": um["pct_mes_maximo"]}
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": not por_encima,
                  "f_y_d": {"que_se_cuenta": "las filas que pasan el umbral", "favorables": um["favorables_que_pasan"],
                            "desfavorables": um["desfavorables_que_pasan"]}})
    if por_encima:
        zona_gris.append({"fila": e["fila"], "cifra": f"{len(por_encima)} de {um['meses']} meses por encima del 10 % "
                          f"de las combinaciones con presupuesto; de las {um['total']['pasan']} filas que pasan, "
                          f"{partido(um['favorables_que_pasan'], um['desfavorables_que_pasan'])}", "detalle": medida})

    # --- Ejecución del presupuesto -------------------------------------------------------------------------------------
    e = ESPERABLE["ejecucion"]
    b, a = e["rango"]
    sb, sa = e["sospecha"]
    fuera_p = {k: v for k, v in eje["planta"].items() if v is not None and not b <= v <= a}
    fuera_c = [{"centro": c, "anio": k, "pct": v, "palabra": palabra_ejecucion(v)} for c, x in eje["por_centro"].items()
               for k, v in x.items() if v is not None and not b <= v <= a]
    sospecha_c = [x for x in fuera_c if not sb <= x["pct"] <= sa]
    # Cada año fuera del rango, con su palabra: por encima del 100 % es desfavorable (reglas de negocio §6)
    fp_f = sum(1 for v in fuera_p.values() if palabra_ejecucion(v) == "favorable")
    fp_d = sum(1 for v in fuera_p.values() if palabra_ejecucion(v) == "desfavorable")
    fc_f = sum(1 for x in fuera_c if x["palabra"] == "favorable")
    fc_d = sum(1 for x in fuera_c if x["palabra"] == "desfavorable")
    medida = {"planta": eje["planta"], "planta_fuera": fuera_p,
              "planta_fuera_palabra": {k: palabra_ejecucion(v) for k, v in fuera_p.items()},
              "centro_anio": sum(len(x) for x in eje["por_centro"].values()),
              "centro_anio_fuera": fuera_c, "centro_anio_fuera_favorables": fc_f, "centro_anio_fuera_desfavorables": fc_d,
              "centro_anio_fuera_de_la_sospecha": sospecha_c}
    filas.append({"fila": e["fila"], "medida": medida, "criterio_propio": e["criterio_propio"], "fuente": e["fuente"],
                  "dentro": not fuera_p and not fuera_c,
                  "f_y_d": {"que_se_cuenta": "los años de la planta o de un centro fuera de 95 a 105 %",
                            "favorables": fp_f + fc_f, "desfavorables": fp_d + fc_d}})
    if fuera_p:
        zona_gris.append({"fila": e["fila"], "cifra": f"{len(fuera_p)} años de la planta fuera de 95 a 105 %: "
                          f"{partido(fp_f, fp_d)}", "detalle": fuera_p})
    if fuera_c:
        zona_gris.append({"fila": e["fila"] + " (por centro)", "cifra": f"{len(fuera_c)} de {medida['centro_anio']} "
                          f"años de un centro fuera de 95 a 105 % ({partido(fc_f, fc_d)}); {len(sospecha_c)} fuera de 85 "
                          f"a 115 %", "detalle": fuera_c})
    # Las filas que no comparan real con presupuesto (rango esperable, peso, toneladas) no llevan F ni D (reglas de negocio §6)
    for f in filas:
        f.setdefault("f_y_d", None)
    no_medidas = [{"fila": k, "motivo": v} for k, v in FILAS_NO_MEDIDAS.items()]
    return {"filas": filas, "zona_gris": zona_gris, "no_medidas": no_medidas}


# =====================================================================================================================
# 9 · Análisis completo
# =====================================================================================================================

def analizar(df, nombres_centro=None, nombres_cuenta=None):
    """Todos los bloques, en un diccionario, sin escribir nada."""
    cerr, sin = separar_poblacion(df)
    rep = reparto(cerr)
    combos_real = {x["combinacion"]: x["real"] for x in rep["por_combinacion"]}
    planta_combos = {x["combinacion"]: x["real"] for x in rep["por_combinacion"] if x["grupo"] == "planta"}
    parejas = {
        "combinaciones": pareto(combos_real),
        "combinaciones_de_la_planta": pareto(planta_combos),
        "centros": pareto({x["centro"]: x["real"] for x in rep["por_centro"]}),
        "cuentas_de_la_planta": pareto({x["cuenta"]: x["real"] for x in rep["por_cuenta"]["planta"]}),
    }
    ser = {k: serie_mensual(cerr, k) for k in ("planta", "division_solar")}
    pesos = {"real": {"planta": pesos_mensuales(cerr, [], "real", "planta")["planta"],
                      "division_solar": pesos_mensuales(cerr, [], "real", "division_solar")["division_solar"],
                      "por_centro": pesos_mensuales(cerr, ["centro_coste"], "real"),
                      "por_combinacion": pesos_mensuales(cerr, ["centro_coste", "cuenta"], "real")},
             "presupuesto": {"planta": pesos_mensuales(cerr, [], "presupuesto", "planta")["planta"],
                             "division_solar": pesos_mensuales(cerr, [], "presupuesto", "division_solar")["division_solar"],
                             "por_centro": pesos_mensuales(cerr, ["centro_coste"], "presupuesto"),
                             "por_combinacion": pesos_mensuales(cerr, ["centro_coste", "cuenta"], "presupuesto")}}
    agosto = {"real_planta": resumen_agosto(pesos["real"]["planta"]),
              "presupuesto_planta": resumen_agosto(pesos["presupuesto"]["planta"])}
    um = umbral(cerr)
    mant = pareja_ago_sep(cerr, "MANT", "622")
    ton = toneladas(cerr)
    eje = ejecucion(cerr)
    esp = lo_esperable(cerr, rep, ser["planta"], um, ton, eje)
    return {
        "poblacion": {"filas": int(len(df)), "cerradas": int(len(cerr)), "sin_cerrar": resumen_sin_cerrar(sin),
                      "meses_cerrados": int(cerr["mes"].nunique()),
                      "primer_mes": etiqueta_mes(cerr["mes"].min()), "ultimo_mes": etiqueta_mes(cerr["mes"].max()),
                      "centros": rep["centros"], "combinaciones": rep["combinaciones"],
                      "cuentas": int(cerr["cuenta"].nunique()),
                      "claves_repetidas": int(df.duplicated(CLAVES).sum()),
                      "filas_por_grupo": {k: int((grupo(cerr) == k).sum()) for k in ("planta", "division_solar")}},
        "tipificacion": tipificar(df),
        "numericas": numericas(cerr),
        "categoricas": categoricas(cerr),
        "reparto": rep, "pareto": parejas,
        "ritmo": {"series": ser, "pesos": pesos, "agosto": agosto},
        "umbral": um, "mant_622": mant,
        "toneladas": ton, "ejecucion": eje, "lo_esperable": esp,
        "nombres_centro": nombres_centro or {}, "nombres_cuenta": nombres_cuenta or {},
    }


# =====================================================================================================================
# 10 · Hallazgos, alertas, hipótesis, comprobaciones y pendientes
# =====================================================================================================================

def eur(x, d=2):
    """Importe en euros a la española, con 2 decimales (reglas de negocio §6, «Redondeo y decimales»)."""
    return g.numero(x, d, " €")


def por(x, d=1):
    """Porcentaje a la española."""
    return g.numero(x, d, " %")


def frente(real, presupuesto):
    """Dónde queda un gasto real frente a su presupuesto, con su palabra (reglas de negocio §6), para una frase."""
    p_ = palabra(diferencia(real, presupuesto))
    return {"favorable": "por debajo del presupuesto, favorable", "desfavorable": "por encima del presupuesto, "
            "desfavorable"}.get(p_, p_ or "sin presupuesto")


def esperable_de(r, nombre):
    """La fila medida de «Lo esperable» por su nombre."""
    return next(f for f in r["lo_esperable"]["filas"] if f["fila"] == ESPERABLE[nombre]["fila"])


def interpretar(r):
    """Hallazgos, alertas e hipótesis, con su cifra calculada de los resultados (comprobaciones 3, 8 y 10)."""
    rep, um, pa = r["reparto"], r["umbral"], r["pareto"]["combinaciones"]
    pl, so = rep["por_grupo"]["planta"], rep["por_grupo"]["division_solar"]
    centros_planta = [c for c in rep["por_centro"] if c["grupo"] == "planta"]
    tres = centros_planta[:3]
    ser = r["ritmo"]["series"]["planta"]
    ago = r["ritmo"]["agosto"]
    gasto = esperable_de(r, "gasto")
    hallazgos = [
        {"id": "H-01", "texto": f"La planta reúne {eur(pl['real'], 2)} del real de los meses cerrados "
                                f"({por(pl['pct_real_total'])}); la división solar, {eur(so['real'], 2)}. Tres centros, "
                                f"{', '.join(c['centro'] for c in tres[:-1])} y {tres[-1]['centro']}, suman el "
                                f"{por(sum(c['pct_real_total'] for c in tres))} del total.",
         "dimensiones_comprobadas": ["grupo", "centro", "cuenta"], "filas": r["poblacion"]["cerradas"], "columna": "real"},
        {"id": "H-02", "texto": f"{pa['elementos_hasta_80']} de las {pa['elementos_total']} combinaciones de centro y "
                                f"cuenta ({por(pa['pct_elementos_hasta_80'])}) quedan dentro del 80 % del real; con la "
                                f"siguiente, {pa['elementos_para_llegar_al_80']} lo alcanzan. Ninguna tiene real negativo.",
         "dimensiones_comprobadas": ["combinación", "planta frente a división solar"], "filas": r["poblacion"]["cerradas"],
         "columna": "real"},
        {"id": "H-03", "texto": f"El real de la planta va de {eur(ser['minimo']['real'])} en {mes_largo(ser['minimo']['mes'])} "
                                f"a {eur(ser['maximo']['real'])} en {mes_largo(ser['maximo']['mes'])}. "
                                f"{gasto['medida']['meses_fuera']} de los {gasto['medida']['meses']} meses caen fuera del "
                                f"rango esperable de 1,25 a 1,67 millones.",
         "dimensiones_comprobadas": ["mes", "año"], "filas": ser and len(ser["meses"]), "columna": "real"},
        {"id": "H-04", "texto": f"Agosto pesa el {por(ago['real_planta']['agosto'])} del real de la planta de 2023 a "
                                f"2025, frente a una media del {por(ago['real_planta']['media_otros_once'])} en los otros "
                                f"once meses. En el presupuesto pesa el {por(ago['presupuesto_planta']['agosto'])}.",
         "dimensiones_comprobadas": ["mes del año", "centro", "combinación"], "filas": 36, "columna": "real y presupuesto"},
        {"id": "H-05", "texto": f"Pasan el umbral de D1 {um['total']['pasan']} de {g.numero(um['total']['filas_con_presupuesto'])} "
                                f"filas con presupuesto ({por(um['total']['pct'])}): "
                                f"{partido(um['favorables_que_pasan'], um['desfavorables_que_pasan'])}. "
                                f"Por mes, del {por(um['pct_mes_minimo'])} "
                                f"al {por(um['pct_mes_maximo'])}; {um['meses_por_encima_del_10']} de {um['meses']} meses "
                                f"pasan del 10 % esperable.",
         "dimensiones_comprobadas": ["mes", "combinación", "planta frente a división solar"],
         "filas": um["total"]["filas_con_presupuesto"], "columna": "real y presupuesto"},
        {"id": "H-06", "texto": f"{len(um['repetidas'])} combinaciones pasan el umbral en {MESES_REPETIDA} meses o más: "
                                + "; ".join(f"{x['combinacion'].replace('|', ' ')} en {x['meses_que_pasa']} "
                                            f"({partido(x['favorables'], x['desfavorables'])})"
                                            for x in um["por_combinacion"] if x["combinacion"] in um["repetidas"]) + ".",
         "dimensiones_comprobadas": ["combinación", "mes"], "filas": um["total"]["filas_con_presupuesto"],
         "columna": "real y presupuesto"},
    ]
    mant = r["mant_622"]
    if mant:
        # Cada mes de la pareja, con su rango y sus años partidos en favorables y desfavorables (reglas de negocio §6)
        def tramo(nombre):
            """«de −83.686 € a −28.419 €, con 4 favorables y ninguna desfavorable» para agosto o septiembre."""
            v = [x[nombre] for x in mant if x[nombre] is not None]
            p_ = [x[f"{nombre}_palabra"] for x in mant]
            return (f"de {eur(min(v))} a {eur(max(v))}, con "
                    f"{partido(p_.count('favorable'), p_.count('desfavorable'))}") if v else "sin presupuesto"
        hallazgos.append({"id": "H-07", "texto": f"En mantenimiento, cuenta 622, en los {len(mant)} años cerrados agosto "
                          f"va {tramo('agosto')}; septiembre va {tramo('septiembre')}.",
                          "dimensiones_comprobadas": ["año", "mes"], "filas": 2 * len(mant), "columna": "real y presupuesto"})
    tc = r["toneladas"]["por_centro"]
    # Cuántos centros quedan por debajo (desfavorable) y por encima (favorable) de sus toneladas presupuestadas
    pt = [v["palabra"] for v in tc.values()]
    hallazgos.append({"id": "H-08", "texto": f"Las toneladas reales quedan por debajo de las presupuestadas, desfavorable, "
                      f"en {pt.count('desfavorable')} de los {len(tc)} centros de la planta y por encima, favorable, en "
                      f"{pt.count('favorable')}"
                      + (f"; sin desviación en {pt.count('sin desviación')}" if "sin desviación" in pt else "")
                      + f": del {por(min(v['real_sobre_presupuesto_pct'] for v in tc.values()))} "
                      f"al {por(max(v['real_sobre_presupuesto_pct'] for v in tc.values()))}.",
                      "dimensiones_comprobadas": ["centro", "mes"], "filas": r["toneladas"]["filas_centro_mes"],
                      "columna": "toneladas_reales y toneladas_presupuestadas"})

    alertas = []
    for i, z in enumerate(r["lo_esperable"]["zona_gris"], start=1):
        alertas.append({"id": f"A-{i:02d}", "texto": f"Zona gris en «{z['fila']}»: {z['cifra']}.", "origen": None,
                        "fila_esperable": z["fila"]})
    n = len(alertas)
    sp = um["sin_presupuesto"]
    alertas.append({"id": f"A-{n + 1:02d}", "texto": f"{sp['filas']} filas de meses cerrados no tienen presupuesto o lo "
                    f"tienen a cero ({sp['sin_fila']} sin fila y {sp['con_cero']} a cero), con {eur(sp['real'], 2)} de real: "
                    f"no tienen porcentaje y van a D10. No se dicen favorables ni desfavorables hasta que se revisen con "
                    f"su responsable.", "origen": None})
    sc = r["poblacion"]["sin_cerrar"]
    alertas.append({"id": f"A-{n + 2:02d}", "texto": f"Noviembre y diciembre de 2026 no están cerrados: {sc['filas']} "
                    f"filas con {eur(sc['presupuesto'], 2)} de presupuesto, fuera de todos los cálculos.", "origen": None})
    alertas.append({"id": f"A-{n + 3:02d}", "texto": f"2026 tiene {r['ejecucion']['meses_2026']} meses cerrados: no se "
                    f"compara con un año entero.", "origen": None})
    ag = r["toneladas"]["agostos"]
    if ag:
        minimo = min(ag, key=lambda c: (ag[c]["pct_de_la_mediana"] or 100, c))
        x = ag[minimo]
        alertas.append({"id": f"A-{len(alertas) + 1:02d}", "texto": "Anomalía concentrada en las toneladas de agosto: "
                        + "; ".join(f"{c}, agosto de {v['anio_mas_bajo']} con {g.numero(v['mas_bajo'])} t, el "
                                    f"{por(v['pct_de_la_mediana'])} de la mediana de sus otros agostos" for c, v in ag.items())
                        + f". El más bajo es {minimo} en {x['anio_mas_bajo']}. Afecta a la entidad de las preguntas 5 y 6 "
                        f"de ese mes; cae fuera de los demás agostos; coincide con la diferencia entre centros de "
                        f"calidad C-28, que corrección dejó para explicar con control de gestión. No se interpreta el "
                        f"coste ni la actividad de ese mes hasta que se explique.", "origen": None,
                        "fila_esperable": "agosto más bajo de cada centro principal"})
    for h in r.get("heredadas", []):
        alertas.append({"id": f"A-{len(alertas) + 1:02d}", "texto": h["texto"], "origen": h["origen"]})

    hipotesis = [
        {"id": "Hi-01", "texto": "La pareja agosto favorable y septiembre desfavorable de mantenimiento, cuenta 622, puede "
                                 "ser calendario: el servicio de la parada de agosto se apunta cuando entra, en septiembre.",
         "alternativas_revisadas": "tamaño del grupo: es una sola combinación, la que más meses pasa; calendario: es la "
                                   "lectura propuesta; regresión a la media: se repite los cuatro años; causa al revés: no "
                                   "aplica; variable que no está: la fecha en que se prestó cada servicio",
         "que_haria_falta": "la fecha en que se prestó cada servicio, que los datos no traen (CP-003)"},
        {"id": "Hi-02", "texto": f"Que {um['meses_por_encima_del_10']} meses pasen del 10 % esperable puede venir de unas "
                                 f"pocas combinaciones que se repiten: sin las {len(um['repetidas'])} que pasan en "
                                 f"{MESES_REPETIDA} meses o más, pasa el {por(um['sin_las_repetidas']['pct'])} de las filas "
                                 f"con presupuesto ({partido(um['sin_las_repetidas']['favorables'], um['sin_las_repetidas']['desfavorables'])}). "
                                 f"También puede ser que el rango, de criterio propio, sea estrecho.",
         "alternativas_revisadas": "tamaño del grupo: 50 combinaciones por mes; calendario: agosto y septiembre en la "
                                   "622; regresión a la media: las repetidas lo son todos los años; causa al revés: no "
                                   "aplica; variable que no está: cómo se hizo el presupuesto de cada combinación",
         "que_haria_falta": "que control de gestión confirme el rango (reglas de negocio §13) y diga cómo se presupuesta cada "
                            "combinación repetida"},
        {"id": "Hi-03", "texto": "El agosto más bajo de las toneladas puede ser un dato mal cargado o una parada más larga "
                                 "ese año.",
         "alternativas_revisadas": "tamaño del grupo: un solo mes por centro; calendario: es agosto, mes de parada; "
                                   "regresión a la media: los demás agostos son parecidos entre sí; causa al revés: no "
                                   "aplica; variable que no está: las horas de parada de ese agosto",
         "que_haria_falta": "las horas de parada de ese agosto por equipo, que no están en esta tabla, junto con la "
                            "confirmación de control de gestión"},
    ]
    return hallazgos, alertas, hipotesis


def heredadas(calidad, correccion):
    """Problemas de calidad de las tablas que llegan a real_presupuesto_mes, con lo que decidió la corrección."""
    if not calidad:
        return []
    motivos = {s["problema_calidad"]: s["motivo"] for s in (correccion or {}).get("sin_cambios", [])}
    fuentes = {"extracto_sap": ("centro_coste", "importe"), "presupuesto": ("importe",),
               "actividad": ("cantidad (toneladas", "toneladas")}
    salida = []
    for p in calidad.get("problemas", []):
        cols = fuentes.get(p.get("tabla"))
        if cols and any(str(p.get("columna") or "").startswith(c) for c in cols):
            salida.append({"origen": f"calidad-datos {p['id']}",
                           "texto": f"Heredada de calidad ({p['tabla']}, {p['columna']}): {p['resultado']}. "
                                    f"Corrección: {motivos.get(p['id'], 'sin decisión')}"})
    return salida


def comprobaciones(r):
    """Estado de las dieciocho comprobaciones del método."""
    pa = r["pareto"]["combinaciones"]
    ser = r["ritmo"]["series"]["planta"]
    lineal = ser["tendencia"]["lineal"]
    tip = r["numericas"]
    senales = [f"{k}: {', '.join(n for n, v in x['senales'].items() if v)}" for k, x in tip.items()
               if x.get("n") and any(x["senales"].values())]
    c = [
        ("1 Tiempo", "aplicada_con_resultado", f"{r['poblacion']['meses_cerrados']} meses cerrados enteros, de "
         f"{r['poblacion']['primer_mes']} a {r['poblacion']['ultimo_mes']}; noviembre y diciembre de 2026 fuera; dos "
         f"granularidades, mes y año completo; 2026 con 10 meses no se compara con un año entero"),
        ("2 Pareto y ABC", "aplicada_con_resultado", f"{pa['elementos_hasta_80']} de {pa['elementos_total']} "
         f"combinaciones en la clase A; cuatro parejas en la tabla"),
        ("3 Respaldo de cada cifra", "aplicada_con_resultado", "cada hallazgo lleva sus filas y su columna"),
        ("4 Datos personales en el informe", "aplicada_sin_nada_relevante", "ninguna columna trae nombres, correos, "
         "teléfonos, documentos ni cuentas bancarias; los centros van por código"),
        ("5 Códigos sin etiqueta", "aplicada_sin_nada_relevante", "centros y cuentas tienen su nombre en sus dimensiones; "
         "las magnitudes, su unidad"),
        ("6 Reproducibilidad", "aplicada_con_resultado", "versiones, fecha y huellas en el JSON y en el contexto"),
        ("7 Correlaciones", "no_aplica", "no hay variable objetivo ni se pidió"),
        ("8 Forma de las hipótesis", "aplicada_con_resultado", "cada hipótesis con lo que faltaría y las cinco "
         "alternativas repasadas"),
        ("9 Variables asimétricas", "aplicada_con_resultado", "los importes por fila son asimétricos: se dan con su "
         "mediana"),
        ("10 Gráficos", "aplicada_con_resultado", "un eje por gráfico, títulos calculados del dato, meses con su nombre"),
        ("11 Series de negocio", "aplicada_con_resultado", f"media móvil de {VENTANA_MOVIL} meses, interanual, "
         f"estacionalidad de 2023 a 2025, tendencia lineal con R² {g.numero(lineal['r2'] or 0, 2)} y CAGR; la variación "
         f"contra el mes anterior no se calcula (reglas de negocio §2)"),
        ("12 Frente al objetivo", "no_aplica", "el caso no tiene modelo predictivo (ficha §1.3)"),
        ("13 Discreta o continua", "aplicada_con_resultado", f"límite de {r['tipificacion']['limite_discreta']} valores; "
         f"importes y toneladas son continuas"),
        ("14 Texto", "no_aplica", "no hay columnas de texto libre"),
        ("15 Alta cardinalidad", "aplicada_sin_nada_relevante", "ninguna categórica pasa de 50 valores"),
        ("16 Observaciones de la persona", "aplicada_sin_nada_relevante", "el apartado queda vacío para la persona"),
        ("17 La tabla de estadísticos se lee", "aplicada_con_resultado" if senales else "aplicada_sin_nada_relevante",
         "; ".join(senales) if senales else "ninguna señal"),
        ("18 Lo esperable", "aplicada_con_resultado", f"{len(r['lo_esperable']['filas'])} filas medidas, "
         f"{len(r['lo_esperable']['zona_gris'])} entradas de zona gris"),
    ]
    return [{"comprobacion": n, "estado": e, "detalle": d} for n, e, d in c]


def pendientes(r, observaciones, cp_005):
    """Un pendiente por cada entrada de zona gris (clave: su fila) y el criterio que falta; con su respuesta si la hay."""
    respuestas = {o.get("responde_a"): {"texto": o.get("texto"), "fecha": o.get("fecha")} for o in observaciones
                  if o.get("responde_a")}
    salida = []
    for z in r["lo_esperable"]["zona_gris"]:
        salida.append({"id": z["fila"], "tabla": TABLA, "columna": "",
                       "pregunta": f"¿Se explica con control de gestión o cambia el rango? {z['cifra']}",
                       "opciones": ["el dato se explica", "el rango de «Lo esperable» cambia"],
                       "respuesta": respuestas.get(z["fila"])})
    ag = r["toneladas"].get("agostos")
    if ag:
        salida.append({"id": "agosto más bajo de cada centro principal", "tabla": TABLA, "columna": "toneladas_reales",
                       "pregunta": "¿El agosto más bajo de las toneladas de cada centro principal es un dato bien "
                                   "cargado o hay que revisarlo en calidad?",
                       "opciones": ["dato bien cargado: una parada más larga", "dato que se revisa en calidad"],
                       "respuesta": respuestas.get("agosto más bajo de cada centro principal")})
    if cp_005:
        salida.append({"id": "CP-005", "tabla": TABLA, "columna": "cuenta",
                       "pregunta": "¿En qué clase de «peso de cada clase de cuenta» entra cada cuenta sin clase en las reglas?",
                       "opciones": ["en la clase de su subgrupo del plan contable", "aparte, sin clase"],
                       "respuesta": respuestas.get("CP-005")})
    return salida


# =====================================================================================================================
# 11 · Informe HTML (de los resultados ya pasados a JSON)
# =====================================================================================================================

def h(texto):
    """Escapa un texto para el HTML."""
    return html.escape(str(texto))


def bloque_grafico(titulo, subtitulo, svg):
    """Un gráfico con su título, que dice lo que se ve, y su subtítulo con la fuente."""
    return (f'<div class="grafico"><p class="g-titulo">{h(titulo)}</p><p class="g-subtitulo">{h(subtitulo)} '
            f'Fuente: tabla de real y presupuesto.</p>{svg}</div>')


def tabla_html(cabeceras, filas, numericas_=()):
    """Tabla con las columnas numéricas a la derecha."""
    th = "".join(f'<th class="num">{h(c)}</th>' if i in numericas_ else f"<th>{h(c)}</th>"
                 for i, c in enumerate(cabeceras))
    cuerpo = "".join("<tr>" + "".join(f'<td class="num">{h(v)}</td>' if i in numericas_ else f"<td>{h(v)}</td>"
                                      for i, v in enumerate(fila)) + "</tr>" for fila in filas)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{cuerpo}</tbody></table><p class=\"fuente\">Fuente: tabla de real y presupuesto.</p>"


def nombre_centro(r, c):
    """Código y nombre de un centro, si se conoce."""
    n = r["nombres_centro"].get(c)
    return f"{c} {n}" if n else c


def nombre_cuenta(r, c):
    """Código y nombre de una cuenta, si se conoce."""
    n = r["nombres_cuenta"].get(c)
    return f"{c} {n}" if n else c


def construir_html(r):
    """El informe entero, con la estructura de la plantilla del informe, a partir del JSON."""
    rep, um, pa, ser = r["reparto"], r["umbral"], r["pareto"], r["ritmo"]["series"]
    pob = r["poblacion"]
    partes = []

    def sec(titulo, contenido):
        """Un apartado con su id."""
        ident = re.sub(r"[^a-z]+", "-", titulo.lower())
        partes.append(f'<section id="{ident}"><h2>{h(titulo)}</h2>{contenido}</section>')

    def p(t):
        """Un párrafo."""
        return f"<p>{h(t)}</p>"

    def lista(items):
        """Una lista de viñetas."""
        return "<ul>" + "".join(f"<li>{h(x)}</li>" for x in items) + "</ul>"

    # --- Resumen ejecutivo --------------------------------------------------------------------------------------
    hal = {x["id"]: x["texto"] for x in r["hallazgos"]}
    resumen = [hal["H-01"], hal["H-05"], hal["H-06"], hal.get("H-07"), f"Siguiente paso: {r['siguiente_texto']}."]
    sec("Resumen ejecutivo", lista([x for x in resumen if x]))

    # --- Contexto ------------------------------------------------------------------------------------------------
    ent = r["entradas"]
    sec("Contexto", p(f"Se analiza la tabla de real y presupuesto por centro, cuenta y mes: {g.numero(pob['filas'])} filas y "
                      f"{len(COLUMNAS)} columnas. Cada fila es un centro, una cuenta y un mes. El periodo cerrado va de "
                      f"{mes_largo(pob['primer_mes'])} a {mes_largo(pob['ultimo_mes'])}, con {pob['meses_cerrados']} meses.")
        + p("La tabla no trae la venta ni el comprometido. Noviembre y diciembre de 2026 tienen presupuesto sin real. "
            "La división solar se analiza aparte de la planta.")
        + tabla_html(["Fichero", "Filas", "Huella SHA-256"], [[Path(e["ruta"]).name, e.get("filas", ""), e["sha256"]]
                                                              for e in ent], (1,))
        + p(f"Ejecutado el {r['fecha_ejecucion'][:10]} con Python {r['entorno']['python']}, pandas {r['entorno']['pandas']}, "
            f"numpy {r['entorno']['numpy']}, pyarrow {r['entorno']['pyarrow']} y matplotlib {r['entorno']['matplotlib']}."))

    # --- Visión general: población y bloque 1 -----------------------------------------------------------------------
    sc = pob["sin_cerrar"]
    pl, so = rep["por_grupo"]["planta"], rep["por_grupo"]["division_solar"]
    cuerpo = p(f"Entran {g.numero(pob['cerradas'])} filas de meses cerrados, {g.numero(pob['filas_por_grupo']['planta'])} de la planta y "
               f"{pob['filas_por_grupo']['division_solar']} de la división solar. Hay {pob['centros']} centros, "
               f"{pob['cuentas']} cuentas y {pob['combinaciones']} combinaciones de centro y cuenta; la clave no se repite.")
    cuerpo += p(f"De noviembre y diciembre de 2026 solo se dan {sc['filas']} filas y {eur(sc['presupuesto'], 2)} de "
                f"presupuesto: {sc['por_grupo']['planta']['filas']} filas de la planta y "
                f"{sc['por_grupo']['division_solar']['filas']} de la división solar.")
    cuerpo += "<h3>El reparto del real</h3>"
    cuerpo += p(f"En los meses cerrados el real suma {eur(rep['real_total'], 2)} y el presupuesto {eur(rep['presupuesto_total'], 2)}: "
                f"el real queda {frente(rep['real_total'], rep['presupuesto_total'])}. "
                f"La planta lleva {eur(pl['real'], 2)} de real; la división solar, {eur(so['real'], 2)}.")
    centros = rep["por_centro"]
    cuerpo += bloque_grafico(f"{centros[0]['centro']} reúne el {por(centros[0]['pct_real_total'])} del real, más que ningún otro centro",
                             "Real de los meses cerrados por centro, en euros; la planta primero.",
                             g.barras_ordenadas([nombre_centro(r, c["centro"]) for c in centros], [c["real"] for c in centros],
                                                unidad=" €", ordenar=False, medida="real"))
    cuerpo += tabla_html(["Centro", "Grupo", "Real (€)", "Parte del total (%)", "Parte de su grupo (%)"],
                         [[nombre_centro(r, c["centro"]), c["grupo"].replace("division_solar", "división solar"),
                           g.numero(c["real"], 2), g.numero(c["pct_real_total"], 1), g.numero(c["pct_real_grupo"], 1)]
                          for c in centros], (2, 3, 4))
    cp = rep["por_cuenta"]["planta"]
    cuerpo += bloque_grafico(f"La cuenta {cp[0]['cuenta']} lleva el {por(cp[0]['pct_real_grupo'])} del real de la planta",
                             "Real de la planta en los meses cerrados por cuenta, en euros.",
                             g.barras_ordenadas([nombre_cuenta(r, c["cuenta"]) for c in cp], [c["real"] for c in cp],
                                                unidad=" €", medida="real"))
    cs = rep["por_cuenta"]["division_solar"]
    cuerpo += p("En la división solar: " + "; ".join(f"{nombre_cuenta(r, c['cuenta'])}, {por(c['pct_real_grupo'])}"
                                                    for c in cs) + ", sobre su propio real.")
    pc = pa["combinaciones"]
    cuerpo += bloque_grafico(f"{pc['elementos_hasta_80']} de {pc['elementos_total']} combinaciones quedan dentro del 80 % del real",
                             "Parte del real que reúnen las combinaciones de centro y cuenta, de mayor a menor.",
                             g.curva_acumulada([e["valor"] for e in pc["elementos"]],
                                               marcas=(10, 20, 50) if pc["elementos_total"] >= 20 else (50,)))
    filas_p = []
    for nombre, x in pa.items():
        filas_p.append([nombre.replace("_", " "), x["elementos_total"], x.get("elementos_hasta_80", ""),
                        g.numero(x["pct_elementos_hasta_80"], 1) if x.get("curva") else "",
                        x.get("elementos_para_llegar_al_80", ""),
                        " · ".join(f"{k} {v['elementos']} ({g.numero(v['pct_total'], 1)} %)" for k, v in x.get("clases", {}).items())])
    cuerpo += tabla_html(["Pareja con el real", "Elementos", "Clase A", "Clase A (%)", "Para llegar al 80 %", "Clases ABC"],
                         filas_p, (1, 2, 3, 4))
    sec("Visión general", cuerpo)

    # --- Variables numéricas ------------------------------------------------------------------------------------
    num = r["numericas"]
    filas_n = []
    for k, x in num.items():
        if not x.get("n"):
            continue
        d_ = 0 if k.startswith("toneladas") else 2     # toneladas sin decimales; los importes, con dos
        filas_n.append([k.replace("|", " · ").replace("division_solar", "división solar"), x["n"], g.numero(x["media"], d_),
                        g.numero(x["mediana"], d_), g.numero(x["desviacion"], d_), g.numero(x["minimo"], d_),
                        g.numero(x["p25"], d_), g.numero(x["p75"], d_), g.numero(x["maximo"], d_)])
    cuerpo = p("Los importes se miden por fila; las toneladas, una vez por centro y mes, separadas por su medida.")
    cuerpo += tabla_html(["Magnitud", "Filas", "Media", "Mediana", "Desviación", "Mínimo", "Cuartil 25", "Cuartil 75",
                          "Máximo"], filas_n, (1, 2, 3, 4, 5, 6, 7, 8))
    cuerpo += '<div class="fila-bloque"><div class="fila">'
    cuerpo += bloque_grafico(f"La mitad de las filas de la planta tiene menos de {eur(r['numericas']['real|planta']['mediana'])} de real",
                             "Filas de la planta en meses cerrados por tramo de real.",
                             g.histograma(r["_histogramas"]["real_planta"], unidad=" €", ancho=g.ANCHO_FILA,
                                          medida="filas"))
    cuerpo += bloque_grafico(f"Las toneladas tratadas de un centro principal en un mes van de {g.numero(min(r['_histogramas']['toneladas_tratadas']))} "
                             f"a {g.numero(max(r['_histogramas']['toneladas_tratadas']))} t",
                             "Meses cerrados de trituración, molienda y flotación por tramo de toneladas.",
                             g.histograma(r["_histogramas"]["toneladas_tratadas"], unidad=" t", ancho=g.ANCHO_FILA,
                                          medida="meses"))
    cuerpo += "</div></div>"
    tc = r["toneladas"]["por_centro"]
    orden_t = sorted(tc, key=lambda c: (tc[c]["real_sobre_presupuesto_pct"], c))
    cuerpo += "<h3>Las toneladas</h3>"
    # Cada centro lleva su F o su D: por debajo de sus toneladas presupuestadas es desfavorable (reglas de negocio §6)
    cuerpo += bloque_grafico(f"{orden_t[0]} es el más bajo: queda en el {por(tc[orden_t[0]]['real_sobre_presupuesto_pct'])} "
                             f"de sus toneladas presupuestadas, {tc[orden_t[0]]['palabra']}",
                             "Toneladas reales entre presupuestadas de los meses cerrados, una vez por centro y mes; F "
                             "favorable, D desfavorable.",
                             g.barras_ordenadas([f"{nombre_centro(r, c)} · {letra(tc[c]['palabra'])}" for c in orden_t],
                                                [tc[c]["real_sobre_presupuesto_pct"] for c in orden_t], decimales=1,
                                                unidad=" %", ordenar=False, medida="toneladas reales sobre presupuestadas"))
    cuerpo += tabla_html(["Centro", "Toneladas reales", "Toneladas presupuestadas", "Reales sobre presupuestadas (%)",
                          "F o D"],
                         [[nombre_centro(r, c), g.numero(tc[c]["toneladas_reales"]),
                           g.numero(tc[c]["toneladas_presupuestadas"]), g.numero(tc[c]["real_sobre_presupuesto_pct"], 1),
                           letra(tc[c]["palabra"])] for c in orden_t], (1, 2, 3))
    ag = r["toneladas"]["agostos"]
    anios_ag = sorted({a for v in ag.values() for a in v["por_anio"]})
    cuerpo += p("Toneladas de agosto de cada centro principal, por año:")
    cuerpo += tabla_html(["Centro"] + anios_ag + ["Más bajo sobre la mediana de los otros (%)"],
                         [[nombre_centro(r, c)] + [g.numero(v["por_anio"].get(a, 0)) for a in anios_ag]
                          + [g.numero(v["pct_de_la_mediana"], 1)] for c, v in ag.items()],
                         tuple(range(1, len(anios_ag) + 2)))
    aux = r["toneladas"]["auxiliares_con_las_toneladas_de"]
    cuerpo += p(f"Los auxiliares llevan las toneladas de {', '.join(aux) if aux else 'ningún principal'}, como dice D4. "
                f"La división solar no tiene toneladas.")
    sec("Variables numéricas", cuerpo)

    # --- Variables categóricas ----------------------------------------------------------------------------------
    cat = r["categoricas"]
    filas_c = []
    for c, x in cat.items():
        for v in x["categorias"]:
            filas_c.append([c, v["valor"], f"{v['entidades']} de {x['entidades']} ({x['entidad'].replace('_coste', '')})",
                            g.numero(v["pct_real"], 1)])
    cl = cat["clase_centro"]["categorias"]
    cuerpo = p("Los atributos son de un centro o de una cuenta: se cuentan por centro o por cuenta distintos, no por fila.")
    cuerpo += bloque_grafico(f"Los centros de clase {cl[0]['valor']} reúnen el {por(cl[0]['pct_real'])} del real",
                             "Real de los meses cerrados por clase de centro, en euros.",
                             g.barras_ordenadas([x["valor"] for x in cl], [x["real"] for x in cl], unidad=" €",
                                                medida="real"))
    cuerpo += tabla_html(["Atributo", "Valor", "Entidades", "Parte del real (%)"], filas_c, (3,))
    sec("Variables categóricas", cuerpo)

    # --- Análisis temporal: bloques 2 y 3 ------------------------------------------------------------------------
    sp = ser["planta"]
    cuerpo = "<h3>El ritmo de los meses</h3>"
    # La serie de 46 meses va en una línea por año completo: linea_tiempo de assets/ para con 46 periodos (la marca del
    # eje vertical que queda fuera de la vista choca con el primer mes) y la pieza común no se cambia
    # Cada mes de la planta con su palabra: el real por debajo del presupuesto es favorable (reglas de negocio §6)
    palabras_mes = [palabra(diferencia(a, b)) for a, b in zip(sp["real"], sp["presupuesto"])]
    completos = sp["anios_completos"]
    por_anio_real = {a: [v for m, v in zip(sp["meses"], sp["real"]) if m[:4] == a] for a in completos}
    por_anio_pres = {a: [v for m, v in zip(sp["meses"], sp["presupuesto"]) if m[:4] == a] for a in completos}
    cuerpo += p(f"El real de la planta queda por debajo del presupuesto, favorable, en {palabras_mes.count('favorable')} "
                f"de {len(sp['meses'])} meses cerrados. Queda por encima, desfavorable, en "
                f"{palabras_mes.count('desfavorable')}"
                + (f"; sin desviación en {palabras_mes.count('sin desviación')}" if "sin desviación" in palabras_mes else "")
                + ".")
    cuerpo += bloque_grafico(f"Agosto es el mes más bajo del real de la planta en "
                             f"{sum(1 for a in completos if min(por_anio_real[a]) == por_anio_real[a][MES_AGOSTO - 1])} "
                             f"de los {len(completos)} años completos",
                             "Real de la planta por mes, una línea por año completo, en euros.",
                             g.linea_tiempo(MESES_ES, por_anio_real, unidad=" €", ancho=960, medida="real"))
    cuerpo += bloque_grafico(f"Agosto es el mes más bajo del presupuesto de la planta en "
                             f"{sum(1 for a in completos if min(por_anio_pres[a]) == por_anio_pres[a][MES_AGOSTO - 1])} "
                             f"de los {len(completos)} años completos",
                             "Presupuesto de la planta por mes, una línea por año completo, en euros.",
                             g.linea_tiempo(MESES_ES, por_anio_pres, unidad=" €", ancho=960, medida="presupuesto"))
    resto = [i for i, m in enumerate(sp["meses"]) if m[:4] not in completos]
    cuerpo += tabla_html(["Mes", "Real (€)", "Presupuesto (€)", "F o D", f"Media de {VENTANA_MOVIL} meses (€)",
                          "Contra el mismo mes del año anterior (%)"],
                         [[mes_largo(sp["meses"][i]), g.numero(sp["real"][i], 2), g.numero(sp["presupuesto"][i], 2),
                           letra(palabras_mes[i]),
                           g.numero(sp["media_movil"][i], 2) if sp["media_movil"][i] is not None else "",
                           g.numero(sp["interanual_pct"][i], 1) if sp["interanual_pct"][i] is not None else ""]
                          for i in resto], (1, 2, 4, 5))
    trimestres = [i for i, m in enumerate(sp["meses"]) if sp["media_movil"][i] is not None and int(m[5:]) % 3 == 0]
    cuerpo += p(f"Media de los {VENTANA_MOVIL} meses anteriores al cierre de cada trimestre: "
                + "; ".join(f"{mes_largo(sp['meses'][i])}, {eur(sp['media_movil'][i])}" for i in trimestres) + ".")
    t = sp["tendencia"]
    anual = sp["anual"]
    cuerpo += p("Por año: " + "; ".join(f"{a}, {eur(v['real'])} de real y {eur(v['presupuesto'])} de presupuesto en "
                                         f"{v['meses']} meses, desviación {palabra(diferencia(v['real'], v['presupuesto']))}"
                                         for a, v in anual.items()) + ".")
    if sp["cagr"]:
        cuerpo += p(f"De {sp['cagr']['desde']} a {sp['cagr']['hasta']} el real crece un {por(sp['cagr']['pct'])} al año. "
                    f"La tendencia lineal de los {len(sp['meses'])} meses tiene un R² de {g.numero(t['lineal']['r2'], 2)}: "
                    f"describe, no prevé.")
    inter = [x for x in sp["interanual_pct"] if x is not None]
    cuerpo += p(f"Contra el mismo mes del año anterior, el real cambia entre un {por(min(inter))} y un {por(max(inter))}. "
                f"No se compara con el mes anterior: lo prohíben las reglas por la parada de agosto.")
    pr, pp = r["ritmo"]["pesos"]["real"]["planta"], r["ritmo"]["pesos"]["presupuesto"]["planta"]
    cuerpo += bloque_grafico(f"Agosto pesa el {por(pr[str(MES_AGOSTO)])} del real de la planta de 2023 a 2025",
                             "Peso de cada mes del año en el real y en el presupuesto de la planta, de 2023 a 2025, sobre "
                             "el total de los tres años.",
                             g.barras_ordenadas(MESES_LARGOS, {"real": [pr[str(m)] for m in range(1, 13)],
                                                               "presupuesto": [pp[str(m)] for m in range(1, 13)]},
                                                decimales=2, unidad=" %", ordenar=False, medida="peso"))
    ss = ser["division_solar"]
    cuerpo += p(f"En la división solar el real va de {eur(ss['minimo']['real'])} en {mes_largo(ss['minimo']['mes'])} a "
                f"{eur(ss['maximo']['real'])} en {mes_largo(ss['maximo']['mes'])}. Su peso por mes y el de cada centro y "
                f"combinación quedan en el JSON.")
    cuerpo += "<h3>Las desviaciones</h3>"
    # Sin ninguna fila que pase, la línea sería plana en cero: se dice en el texto y no se dibuja
    if not um["total"]["pasan"]:
        cuerpo += p("Ninguna fila pasa el umbral en ningún mes.")
    else:
        cuerpo += bloque_grafico(f"Pasan el umbral entre el {por(um['pct_mes_minimo'])} y el {por(um['pct_mes_maximo'])} de las "
                             f"filas con presupuesto de cada mes",
                             "Filas que pasan el umbral de D1 sobre las filas con presupuesto de ese mes, en porcentaje; "
                             "una línea por año completo. La tabla de debajo parte cada mes en favorables (F) y "
                             "desfavorables (D).",
                             g.linea_tiempo(MESES_ES, {a: [x["pct"] for x in um["por_mes"] if x["mes"][:4] == a]
                                                       for a in completos},
                                            decimales=1, unidad=" %", ancho=960, medida="filas que pasan"))
    # Todos los meses cerrados, con las filas que pasan partidas en F y D (reglas de negocio §6): el gráfico no las parte
    cuerpo += tabla_html(["Mes", "Pasan", "F", "D", "Filas con presupuesto", "Pasan (%)"],
                         [[mes_largo(x["mes"]), x["pasan"], x["favorables"], x["desfavorables"],
                           x["filas_con_presupuesto"], g.numero(x["pct"], 1)] for x in um["por_mes"]], (1, 2, 3, 4, 5))
    pg = um["por_grupo"]

    def pasan_grupo(k):
        """«297 de 1.794 filas, 201 favorables y 96 desfavorables»; sin ninguna que pase, solo el recuento."""
        x = pg[k]
        return (f"{x['pasan']} de {g.numero(x['filas_con_presupuesto'])} filas"
                + (f", {partido(x['favorables'], x['desfavorables'])}" if x["pasan"] else ""))
    cuerpo += p(f"En la planta pasan {pasan_grupo('planta')}. En la división solar, {pasan_grupo('division_solar')}. "
                f"En total pasan {um['total']['pasan']}: "
                f"{partido(um['favorables_que_pasan'], um['desfavorables_que_pasan'])}.")
    combos = [x for x in um["por_combinacion"] if x["meses_que_pasa"] > 0]
    # Cada combinación lleva en su nombre los meses que pasa partidos en F y D (reglas de negocio §6)
    nombre_combo = {x["combinacion"]: f"{x['combinacion'].replace('|', ' ')} · {x['favorables']} F · "
                                      f"{x['desfavorables']} D" for x in combos}
    cuerpo += "" if not combos else bloque_grafico(f"{len(um['repetidas'])} combinaciones pasan el umbral en {MESES_REPETIDA} meses o más",
                             f"Meses de los {um['meses']} cerrados en que cada combinación pasa el umbral, con cuántos son "
                             f"favorables (F) y cuántos desfavorables (D); en naranja, las de {MESES_REPETIDA} meses o más.",
                             g.barras_ordenadas([nombre_combo[x["combinacion"]] for x in combos],
                                                [x["meses_que_pasa"] for x in combos],
                                                destacar=[nombre_combo[x["combinacion"]] for x in combos
                                                          if x["combinacion"] in um["repetidas"]], medida="meses"))
    cuerpo += "" if not combos else tabla_html(["Combinación", "Meses que pasa", "F", "D", "Meses con presupuesto"],
                                               [[x["combinacion"].replace("|", " "), x["meses_que_pasa"], x["favorables"],
                                                 x["desfavorables"], x["meses_con_presupuesto"]] for x in combos],
                                               (1, 2, 3, 4))
    mant = r["mant_622"]
    if mant:
        etiquetas, valores = [], []
        for x in mant:
            for nombre in ("agosto", "septiembre"):
                if x[nombre] is not None:
                    etiquetas.append(f"{nombre} {x['anio']} · {letra(x[f'{nombre}_palabra'])}")
                    valores.append(x[nombre])
        cuerpo += bloque_grafico(f"En la 622 de mantenimiento agosto sale favorable en {sum(1 for x in mant if (x['agosto'] or 0) < 0)} "
                                 f"de {len(mant)} años y septiembre desfavorable en "
                                 f"{sum(1 for x in mant if (x['septiembre'] or 0) > 0)}",
                                 "Desviación de agosto y de septiembre, real menos presupuesto, en euros; negativa es "
                                 "favorable. F favorable, D desfavorable.",
                                 g.barra_divergente(etiquetas, valores, decimales=0, unidad=" €", medida="desviación"))
        # La misma pareja en tabla, cada desviación con su F o su D (reglas de negocio §6)
        cuerpo += tabla_html(["Año", "Agosto (€)", "F o D", "Septiembre (€)", "F o D"],
                             [[x["anio"], g.numero(x["agosto"], 2) if x["agosto"] is not None else "",
                               letra(x["agosto_palabra"]),
                               g.numero(x["septiembre"], 2) if x["septiembre"] is not None else "",
                               letra(x["septiembre_palabra"])] for x in mant], (1, 3))
    # --- La ejecución del presupuesto, por año: la planta y cada centro, con su F o su D (reglas de negocio §6) -------------
    eje = r["ejecucion"]
    cuerpo += "<h3>La ejecución del presupuesto</h3>"
    pal_c = [v for x in eje["palabra_por_centro"].values() for v in x.values() if v]
    cuerpo += p(f"La ejecución es el real entre el presupuesto de los meses cerrados de cada año. De los {len(pal_c)} años "
                f"de un centro de la planta, {partido(pal_c.count('favorable'), pal_c.count('desfavorable'))}"
                + (f"; sin desviación, {pal_c.count('sin desviación')}" if "sin desviación" in pal_c else "") + ".")
    filas_ej = [["planta", a, g.numero(v, 1), letra(eje["palabra_planta"][a])] for a, v in eje["planta"].items()
                if v is not None]
    filas_ej += [[nombre_centro(r, c), a, g.numero(v, 1), letra(eje["palabra_por_centro"][c][a])]
                 for c, x in eje["por_centro"].items() for a, v in x.items() if v is not None]
    cuerpo += tabla_html(["Centro", "Año", "Ejecución (%)", "F o D"], filas_ej, (2,))
    sec("Análisis temporal", cuerpo)

    # --- Hallazgos, alertas e hipótesis ---------------------------------------------------------------------------
    sec("Hallazgos principales", lista([f"{x['texto']} Columna: {x['columna']}; dimensiones comprobadas: "
                                        f"{', '.join(x['dimensiones_comprobadas'])}." for x in r["hallazgos"]]))
    esp = r["lo_esperable"]
    filas_e = []
    # Las filas que comparan real con presupuesto llevan lo que cuentan partido en F y D (reglas de negocio §6)
    for f in esp["filas"]:
        x = f.get("f_y_d")
        fyd = (f"{x['favorables']} F y {x['desfavorables']} D en {x['que_se_cuenta']}" if x
               else "no compara real con presupuesto")
        filas_e.append([f["fila"], "dentro" if f["dentro"] else "zona gris", fyd,
                        "sí" if f["criterio_propio"] else "no", f["fuente"]])
    cuerpo = lista([x["texto"] for x in r["alertas"]])
    cuerpo += "<h3>Lo esperable</h3>"
    cuerpo += p(f"Se miden {len(esp['filas'])} filas de la tabla «Lo esperable». Las de criterio propio pueden tener mal "
                f"el rango: lo que cae fuera se pregunta y no se corrige.")
    cuerpo += tabla_html(["Fila", "Resultado", "F y D", "Criterio propio", "Fuente"], filas_e)
    cuerpo += p("Estas filas no se miden aquí:") + lista([f"{x['fila']}: {x['motivo']}" for x in esp["no_medidas"]])
    sec("Alertas y limitaciones", cuerpo)
    sec("Hipótesis y preguntas abiertas", lista([f"{x['texto']} Faltaría: {x['que_haria_falta']}. Alternativas "
                                                 f"repasadas: {x['alternativas_revisadas']}." for x in r["hipotesis"]]))
    obs = r["observaciones"]
    sec("Observaciones de la persona", lista([f"{o.get('fecha')} · {o.get('bloque')} · {o.get('tipo')}: {o.get('texto')}"
                                              for o in obs]) if obs else p("Todavía no hay observaciones."))
    sec("Comprobaciones aplicadas", tabla_html(["Comprobación", "Estado", "Detalle"],
                                               [[c["comprobacion"], c["estado"].replace("_", " "), c["detalle"]]
                                                for c in r["comprobaciones"]]))
    sec("Parámetros usados", tabla_html(["Parámetro", "Valor", "Origen"],
                                        [[x["nombre"], x["valor"], x["origen"]] for x in r["parametros"]])
        + p("Teoría aplicada: " + "; ".join(f"{x['apartado']}, {x['por_que']}" for x in r["teoria_aplicada"]) + "."))
    sec("Datos personales", p(r["datos_personales"]["texto"]))
    sec("Siguiente paso", p(r["siguiente_texto"]))

    css = RUTA_CSS.read_text(encoding="utf-8")
    nav = "".join(f'<a href="#{re.sub(r"[^a-z]+", "-", t.lower())}">{h(t)}</a><br>' for t in
                  ["Resumen ejecutivo", "Contexto", "Visión general", "Variables numéricas", "Variables categóricas",
                   "Análisis temporal", "Hallazgos principales", "Alertas y limitaciones",
                   "Hipótesis y preguntas abiertas", "Observaciones de la persona", "Comprobaciones aplicadas",
                   "Parámetros usados", "Datos personales", "Siguiente paso"])
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Análisis exploratorio de real y '
            f'presupuesto</title><style>{css}</style></head><body><nav><p class="informe-titulo">Análisis exploratorio</p>'
            f'<p class="informe-fecha">Datos a {FECHA_DATOS}</p>{nav}</nav><main><div class="pagina">'
            f'<h1>Análisis exploratorio de real y presupuesto por centro, cuenta y mes</h1>{"".join(partes)}'
            f'</div></main></body></html>')


# =====================================================================================================================
# 12 · Ejecución
# =====================================================================================================================

def leer_json(ruta):
    """Lee un JSON si existe; None si no."""
    if ruta is None or not Path(ruta).exists():
        return None
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def entorno():
    """Versiones de Python y de las librerías usadas."""
    return {"ejecutable": Path(sys.executable).name, "python": platform.python_version(), "pandas": pd.__version__,
            "numpy": np.__version__, "pyarrow": pyarrow.__version__, "matplotlib": matplotlib.__version__}


def datos_personales():
    """El apartado de datos personales."""
    existe = RUTA_PROTECCION.exists()
    texto = ("No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección porque "
             "no hay datos personales (reglas de negocio §9). Los centros y las cuentas van por su código y su nombre. Los "
             "responsables de cada centro van por su cargo y no están en esta tabla. Este análisis no usa ni deja ninguna "
             "columna de datos personales." if not existe else
             "Existe docs/fuentes/proteccion-datos.json: revisar lo que dice antes de publicar.")
    return {"proteccion_existe": existe, "texto": texto}


TEORIA = [
    {"apartado": "describir sin corregir", "por_que": "el exploratorio describe sin corregir, con las columnas tipificadas por papel"},
    {"apartado": "solo descriptiva", "por_que": "solo descriptiva: no se contrasta ninguna diferencia"},
    {"apartado": "mediana y media", "por_que": "la mediana al lado de la media en importes asimétricos"},
    {"apartado": "tipo de gráfico", "por_que": "histograma para las continuas, barras para los rankings, líneas para la serie"},
    {"apartado": "Pareto y ABC", "por_que": "Pareto y ABC: A hasta el 80 %, B hasta el 95 %"},
    {"apartado": "series temporales", "por_que": "media móvil hacia atrás de 12 meses, interanual, estacionalidad y CAGR"},
    {"apartado": "hallazgo, alerta e hipótesis", "por_que": "hallazgo, alerta e hipótesis separados; ninguna causa"},
    {"apartado": "comprobaciones de siempre", "por_que": "las comprobaciones de siempre: tiempo, Pareto, respaldo, reproducibilidad"},
]


def ejecutar(ruta_entrada, ruta_json, ruta_html, entradas_extra=None, ruta_calidad=None, ruta_correccion=None,
             ruta_reglas=None, ruta_transformacion=None):
    """Lee, analiza, escribe el JSON y el HTML del mismo diccionario. Escribe el JSON también si para o falla."""
    inicio = time.time()
    anterior = leer_json(ruta_json) or {}
    observaciones = anterior.get("observaciones", []) or []
    entradas = [{"ruta": str(Path(ruta_entrada).relative_to(CASO)) if Path(ruta_entrada).is_relative_to(CASO)
                 else Path(ruta_entrada).name, "sha256": huella(ruta_entrada)}]
    extra = dict(entradas_extra) if entradas_extra else {}
    for nombre, ruta in extra.items():
        entradas.append({"ruta": str(Path(ruta).relative_to(CASO)), "sha256": huella(ruta)})
    base = {"metodo": METODO, "version_metodo": VERSION_METODO, "script": SCRIPT, "fecha_datos": FECHA_DATOS,
            "fecha_ejecucion": dt.datetime.now().isoformat(timespec="seconds"), "entradas": entradas,
            "entorno": entorno(), "observaciones": observaciones, "frente_al_objetivo": None,
            "dataset": {"ruta": entradas[0]["ruta"], "sha256": entradas[0]["sha256"]}}
    try:
        # Entrada de la fase anterior: OK o AVISO y la huella de la tabla, la de sus salidas
        if ruta_transformacion is not None:
            tr = leer_json(ruta_transformacion)
            if tr is None or tr.get("resultado", {}).get("estado") not in ("OK", "AVISO"):
                raise Parada("transformacion-datos.json falta o no está en OK ni en AVISO")
            salida = {s["tabla"]: s["sha256"] for s in tr.get("salidas", [])}
            if salida.get(TABLA) != entradas[0]["sha256"]:
                raise Parada("la huella de real_presupuesto_mes no es la de transformacion-datos.json")
        # Las filas de «Lo esperable» que se miden tienen que estar en las reglas de negocio
        if ruta_reglas is not None:
            reglas = Path(ruta_reglas).read_text(encoding="utf-8")
            faltan = [e["fila"] for e in ESPERABLE.values() if f"| {e['fila']} |" not in reglas]
            if faltan:
                raise Parada(f"filas de Lo esperable que ya no están en las reglas: {faltan}")
        df = cargar(ruta_entrada)
        entradas[0].update({"filas": int(len(df)), "columnas": int(df.shape[1])})
        nombres_centro, nombres_cuenta, cal = {}, {}, None
        if "dim_centro_coste" in extra:
            dc = pd.read_parquet(extra["dim_centro_coste"])
            nombres_centro = dict(zip(dc["centro_coste"], dc["nombre"]))
        if "dim_cuenta" in extra:
            du = pd.read_parquet(extra["dim_cuenta"])
            nombres_cuenta = dict(zip(du["cuenta"], du["nombre"]))
        r = analizar(df, nombres_centro, nombres_cuenta)
        if "calendario" in extra:
            cerr, sin = separar_poblacion(df)
            r["calendario"] = comprobar_calendario(cerr, sin, pd.read_parquet(extra["calendario"]))
        r["heredadas"] = heredadas(leer_json(ruta_calidad), leer_json(ruta_correccion))
        hallazgos, alertas, hipotesis = interpretar(r)
        cp_005 = bool(r["lo_esperable"]["filas"][1]["medida"]["cuentas_sin_clase"])
        pend = pendientes(r, observaciones, cp_005)
        abiertos = [x for x in pend if x["respuesta"] is None]
        cerr, _ = separar_poblacion(df)
        planta = cerr.loc[grupo(cerr) == "planta"]
        tcm = toneladas_centro_mes(planta)
        r["_histogramas"] = {"real_planta": [float(v) for v in planta["real"]],
                             "toneladas_tratadas": [float(v) for v in tcm.loc[(tcm["clase_centro"] == "principal") & (
                                 tcm["medida_actividad"] == "toneladas_tratadas"), "toneladas_reales"]]}
        siguiente = ("indicadores-y-analisis (paso 5), después de que la persona responsable escriba sus observaciones y "
                     "se vuelva a ejecutar este análisis" + ("; CP-005 sigue abierta" if cp_005 else ""))
        um = r["umbral"]
        para_siguientes = {
            "filas_umbral_por_mes": [{"mes": x["mes"], "pasan": x["pasan"], "favorables": x["favorables"],
                                      "desfavorables": x["desfavorables"],
                                      "filas_con_presupuesto": x["filas_con_presupuesto"], "pct": x["pct"]}
                                     for x in um["por_mes"]],
            "meses_por_combinacion": [{"combinacion": x["combinacion"], "meses_que_pasa": x["meses_que_pasa"],
                                       "favorables": x["favorables"], "desfavorables": x["desfavorables"],
                                       "meses_con_presupuesto": x["meses_con_presupuesto"]} for x in um["por_combinacion"]],
            "mant_622_agosto_septiembre": r["mant_622"],
            "peso_mes_real_por_combinacion": r["ritmo"]["pesos"]["real"]["por_combinacion"],
            "toneladas_real_sobre_presupuesto_por_centro": {c: v["real_sobre_presupuesto_pct"]
                                                           for c, v in r["toneladas"]["por_centro"].items()},
            "toneladas_palabra_por_centro": {c: v["palabra"] for c, v in r["toneladas"]["por_centro"].items()},
            "ejecucion_palabra_por_centro": r["ejecucion"]["palabra_por_centro"],
            "real_por_centro": {c["centro"]: c["real"] for c in r["reparto"]["por_centro"]},
        }
        resultado = {"estado": "AVISO" if abiertos else "OK", "riesgo": "medio" if abiertos else "bajo",
                     "resumen": f"{um['total']['pasan']} de {um['total']['filas_con_presupuesto']} filas con presupuesto "
                                f"pasan el umbral de D1, {partido(um['favorables_que_pasan'], um['desfavorables_que_pasan'])}; "
                                f"{len(r['lo_esperable']['zona_gris'])} entradas de zona gris y "
                                f"{len(abiertos)} pendientes abiertos.",
                     "artefactos": [str(Path(ruta_json).name), str(Path(ruta_html).name)],
                     "siguiente": siguiente, "fallos": []}
        r.update(base)
        r.update({"resultado": resultado, "pendientes": pend, "premisa": {"afirmacion": None,
                  "la_sostienen_los_datos": None}, "hallazgos": hallazgos, "alertas": alertas, "hipotesis": hipotesis,
                  "comprobaciones": comprobaciones(r), "tipificacion": r["tipificacion"],
                  "parametros": PARAMETROS_SKILL + PARAMETROS_CASO, "teoria_aplicada": TEORIA,
                  "datos_personales": datos_personales(), "siguiente_paso": "con_esto_basta",
                  "siguiente_texto": siguiente, "para_pasos_siguientes": para_siguientes})
        r = limpiar(r)
        texto_html = construir_html(r)
        histos = r.pop("_histogramas")
        r["histogramas_n"] = {k: len(v) for k, v in histos.items()}
        huellas_fin = [huella(ruta_entrada)] + [huella(x) for x in extra.values()]
        r["huellas_iguales_al_final"] = huellas_fin == [e["sha256"] for e in entradas]
        r["duracion_segundos"] = round(time.time() - inicio, 2)
        texto_json = json.dumps(r, ensure_ascii=False, indent=1, allow_nan=False)
        Path(ruta_json).write_text(texto_json, encoding="utf-8")
        Path(ruta_html).write_text(texto_html, encoding="utf-8")
        return r
    except Parada as e:
        base["resultado"] = {"estado": "PARADO", "riesgo": "alto", "resumen": str(e), "artefactos": [],
                             "siguiente": "resolver el motivo y volver a ejecutar", "fallos": [str(e)]}
        Path(ruta_json).write_text(json.dumps(limpiar(base), ensure_ascii=False, indent=1), encoding="utf-8")
        return base
    except Exception:
        base["resultado"] = {"estado": "ERROR", "riesgo": "alto", "resumen": "fallo técnico", "artefactos": [],
                             "siguiente": "revisar el fallo", "fallos": [traceback.format_exc()]}
        Path(ruta_json).write_text(json.dumps(limpiar(base), ensure_ascii=False, indent=1), encoding="utf-8")
        raise


def main():
    """Ejecuta el análisis sobre los datos del caso."""
    r = ejecutar(RUTA_ENTRADA, RUTA_JSON, RUTA_HTML, entradas_extra=RUTAS_EXTRA, ruta_calidad=RUTA_CALIDAD,
                 ruta_correccion=RUTA_CORRECCION, ruta_reglas=RUTA_REGLAS, ruta_transformacion=RUTA_TRANSFORMACION)
    estado = r["resultado"]["estado"]
    print(f"estado {estado}: {r['resultado']['resumen']} ({r.get('duracion_segundos')} s)")
    return 0 if estado in ("OK", "AVISO") else 1


if __name__ == "__main__":
    sys.exit(main())
