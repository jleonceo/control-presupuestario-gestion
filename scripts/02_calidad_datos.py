"""Diagnóstico de la calidad de los datos de Coureval.

Lee las 22 tablas de data/raw/ como texto, sin cambiarlas, parte del diccionario del origen
(docs/fuentes/diccionario-datos-origen.json) y aplica el plan aprobado el 27/11/2026
(informes/plan_calidad_datos.md): los once bloques del método, las comprobaciones de la carga, las reglas de negocio,
las afirmaciones del diccionario de la organización entre tablas, lo que dejó el reconocimiento, los cruces y las
reglas candidatas. Deja informes/calidad-datos.json y, generado de él, informes/calidad-datos.md.

Diagnostica y no corrige: no escribe en data/ ni guarda ninguna tabla cruzada.

Depende de: docs/fuentes/diccionario-datos-origen.json, que deja scripts/01_diccionario_datos.py. El
script comprueba que existe, que no paró y que la huella de cada tabla es la suya antes de tomar sus cifras.

Uso:
    python -W error scripts/02_calidad_datos.py
Sale con 0 si termina y con 1 si una comprobación de la validación falla (el JSON queda con estado ERROR).
"""

import hashlib
import json
import math
import platform
import re
import sys
import time
import unicodedata
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

# =====================================================================================================================
# 0 · Configuración del caso
# =====================================================================================================================

# --- 0.1 · Rutas y fechas: todo desde la carpeta del caso, para que funcione lo lance quien lo lance ----------------
CASO = Path(__file__).resolve().parents[1]
RAW = CASO / "data" / "raw"
DICCIONARIO = CASO / "docs" / "fuentes" / "diccionario-datos-origen.json"
PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
SALIDA_JSON = CASO / "informes" / "calidad-datos.json"
SALIDA_MD = CASO / "informes" / "calidad-datos.md"
METODO = "calidad-datos"
VERSION_METODO = "20/11/2026"
FECHA_DATOS = "2026-10-31"  # reglas de negocio §5: fecha de referencia, último día del mes que se cierra
CORTE = pd.Timestamp(FECHA_DATOS)
ANTIGUO = pd.Timestamp("2026-04-30")  # D3: pedido el 30/04/2026 o antes
PLAN_APROBADO = {"por": "persona responsable del proyecto", "fecha": "2026-11-27"}

# --- 0.2 · Parámetros del método, con el valor del plan aprobado (apartado 5) y su origen --------
PARAMETROS = {
    "limite_iqr": 1.5,
    "limite_z_robusto": 3.5,
    "segmento_minimo": 30,
    "concentracion": 2.0,
    "rara_pct": 2.5,
    "rara_min": 5,
    "codigo_numerico_pct": 5.0,
    "colas": 10,
    "fecha_excel": [20000, 60000],
    "horizonte": FECHA_DATOS,
}
ORIGEN_PARAMETROS = [
    ("límite del rango intercuartílico", "limite_iqr", "por defecto; las reglas del caso no fijan otro"),
    ("límite del z robusto", "limite_z_robusto", "por defecto; las reglas no fijan otro"),
    ("segmento mínimo para el reparto de nulos", "segmento_minimo", "por defecto"),
    ("concentración de nulos en un segmento", "concentracion", "por defecto: el doble del porcentaje global"),
    ("categoría rara", ["rara_pct", "rara_min"], "la de diccionario-datos, como manda el método"),
    ("código de ausencia numérico candidato", "codigo_numerico_pct",
     "por defecto; el método dice que se fijó sin fuente y se revisa con el primer caso que lo use"),
    ("colas de cada magnitud", "colas", "por defecto"),
    ("fecha de Excel candidata", "fecha_excel", "por defecto; aquí no hay fechas guardadas como número"),
    ("horizonte de fechas futuras", "horizonte",
     "reglas de negocio §5, fecha de referencia; con las excepciones del apartado 6 del plan"),
]

# --- 0.3 · El año de cada fila, para el reparto de vacíos y las cifras por año (plan, apartado 5) ----------------
ANIO_DE = {
    "extracto_sap": "ejercicio", "mayor_contable": "ejercicio", "presupuesto": "ejercicio",
    "presupuesto_mantenimiento": "ejercicio", "pedidos": "fecha_pedido", "sucesos_mantenimiento": "fecha_inicio",
    "obras_solares": "fecha_venta", "actividad": "periodo", "energia": "periodo", "consumos": "periodo",
    "claves_reparto": "periodo", "amortizaciones": "periodo", "balance_inmovilizado": "periodo",
    "activos_fijos": "fecha_alta", "proyectos": "fecha_inicio", "clientes": "fecha_alta", "comerciales": "fecha_alta",
}

# --- 0.4 · Meses esperados: 46 cerrados (reglas de negocio §5 y D8); el presupuesto llega a diciembre de 2026 (reglas de negocio §5) ----
MESES_CERRADOS = [f"{a}-{m:02d}" for a in range(2023, 2027) for m in range(1, 13) if (a, m) <= (2026, 10)]
MESES_PRESUPUESTO = [f"{a}-{m:02d}" for a in range(2023, 2027) for m in range(1, 13)]
TABLAS_PRESUPUESTO = {"presupuesto", "presupuesto_mantenimiento"}

# --- 0.5 · Fechas futuras: qué columnas no se marcan, por las reglas de negocio §5 y los datos necesarios §3 (plan, apartado 6)
EXCEPCION_FUTURO = {
    ("proyectos", "fecha_inicio"): "las fechas de los proyectos cubren su vida entera",
    ("proyectos", "fecha_fin_prevista"): "las fechas de los proyectos cubren su vida entera",
    ("proyectos", "fecha_fin_real"): "las fechas de los proyectos cubren su vida entera",
    ("activos_fijos", "fecha_alta"): "las fechas de los activos, con altas desde 2008",
    ("activos_fijos", "fecha_baja"): "las fechas de los activos, con altas desde 2008",
    ("centros_coste", "valido_desde"): "validez del centro",
    ("centros_coste", "valido_hasta"): "9999-12-31 es el código documentado de «el centro sigue»",
}

# --- 0.6 · Vacíos por fila: columnas que se quitan en el segundo recuento (plan, apartado 5, y reglas de negocio §3) --------
CASI_VACIAS = {
    "extracto_sap": ["centro_coste", "elemento_pep", "proyecto", "activo", "pedido", "pedido_venta"],
    "pedidos": ["centro_coste", "elemento_pep", "activo"],
}

# --- 0.7 · Magnitudes que mezclan unidades: se miden por unidad (plan, bloque 3.3) ------------------------------
UNIDAD_DE = {("actividad", "cantidad"): "medida", ("claves_reparto", "cantidad"): "base"}

# --- 0.8 · Lo esperable de las reglas de negocio §7, solo columnas de origen (plan, apartado 8) ----------------------------
# Leyes y recuperación en tanto por uno, como llegan (diccionario de la organización).
ESPERABLE_ACTIVIDAD = {
    "ley_cabeza": {"fila": "ley de cabeza", "rango": (0.0030, 0.0045), "sospecha": (0.0020, 0.0060)},
    "recuperacion": {"fila": "recuperación", "rango": (0.83, 0.87), "sospecha": (0.75, 0.92)},
    "ley_concentrado": {"fila": "ley del concentrado", "rango": (0.18, 0.21), "sospecha": (0.15, 0.28)},
}
TONELADAS = {"rango": (90000, 110000), "sospecha": (80000, 120000)}
CENTROS_TRATAN = ["TRIT", "MOLI", "FLOT"]
ESPERABLE_OBRAS = {"kw_vivienda": (3, 10), "kw_sospecha": 50, "precio_kw": (1000, 1400),
                   "precio_kw_sospecha": (800, 1600), "horas_vivienda": (20, 80), "horas_kw": (4, 12),
                   "horas_kw_sospecha": 25}
ACCION_ESPERABLE = "preguntar a control de gestión (reglas de negocio §13: las filas «criterio propio» las confirma control de gestión); no se quita ni se corrige"

# --- 0.9 · Constantes de las fórmulas del diccionario de la organización ----------------------------------------
PRECIO_COBRE = 8800.96  # €/t de cobre, pérdida de producción
CUENTAS_CONTRATO = ["640", "642", "625", "628"]  # reglas de negocio §5: personal, Seguridad Social, seguros y suministros
EMISORES = ["MANT", "ENER", "LABO", "ADMI"]  # reglas de negocio §3 y D5
PRINCIPALES = ["TRIT", "MOLI", "FLOT", "EXPE"]

# --- 0.10 · Las tres preguntas del diccionario, cerradas con las reglas el 27/11/2026 ---------------------------
CERRADAS = {
    "P-01": "cerrada el 27/11/2026 con las reglas: las categorías se quedan como vienen; ninguna de las once preguntas "
            "del caso usa esta columna",
    "P-02": "cerrada el 27/11/2026 con las reglas: los porcentajes de −0,0001 y +0,0001 con cantidad cero son el "
            "redondeo a cuatro decimales que hace sumar 1 a las cuatro partes de cada emisor y mes; valen cero",
    "P-03": "cerrada el 27/11/2026 con las reglas: es el coste de materiales de la venta, calculado con la fórmula del "
            "diccionario de la organización; las obras sin terminar no entran en el margen ni en las horas (reglas de negocio §7)",
}

# --- 0.11 · Textos que pueden ser un código de ausencia (bloque 3.4 y comprobaciones §4) ------------------------
CODIGOS_TEXTO = {"none", "null", "n/a", "na", "-", "pendiente", "unknown", "desconocido", "sin dato", "sin datos",
                 "s/d", "nan", "?", "no consta"}
CODIGOS_FECHA = {"0000-00-00", "1900-01-01"}
INSTRUCCION = re.compile(r"ignora|olvida lo anterior|recalcula|instrucci|prompt|eres un", re.I)
TILDES_QUE_FALTAN = {"ingenieria": "ingeniería"}  # plan, bloque 3.7

# --- 0.12 · La teoría aplicada ------------------------------------------------
TEORIA = [
    "el orden del diagnóstico, del diccionario del origen a los estadísticos",
    "vacíos por columna, por fila sin las casi vacías y códigos de ausencia",
    "duplicados exactos, por clave y casi duplicados",
    "valores únicos y categorías raras, solo como diagnóstico",
    "escala, colas y atípicos por rango intercuartílico y z robusto; atípico no es error",
    "lo que el diagnóstico automático no ve (semántica, tiempo y cruces) y qué se entrega",
]

# =====================================================================================================================
# 1 · Lectura de la fuente
# =====================================================================================================================

def huella(ruta):
    """Huella SHA-256 de un fichero, leído en bytes."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def huellas_raw():
    """Las huellas de las tablas CSV de data/raw/, por nombre de tabla."""
    return {p.stem: huella(p) for p in sorted(RAW.glob("*.csv"))}


def leer_texto(tabla):
    """Lee una tabla como dice el README de data/raw/: todo como texto y el vacío como cadena vacía."""
    return pd.read_csv(RAW / f"{tabla}.csv", dtype=str, keep_default_na=False, encoding="utf-8")


def convertir(df, campos):
    """Pasa cada columna a su tipo por el rol que le dio el diccionario del origen; los vacíos quedan como nulo.

    Las magnitudes a número, los códigos a entero y las fechas en segundos, porque valido_hasta llega al 9999-12-31.
    Identificadores, claves, categorías y texto se quedan como texto, para cruzar sin perder ceros ni formato.
    Devuelve la tabla con tipos y cuántos valores no vacíos no convierten en cada columna.
    """
    t = df.copy()
    fallos = {}
    for c in campos:
        col, rol = c["columna"], c["rol"]
        s = df[col].where(df[col] != "")
        if rol == "magnitud":
            t[col] = pd.to_numeric(s, errors="coerce").astype("float64")
        elif rol == "codigo":
            t[col] = pd.to_numeric(s, errors="coerce").astype("Int64")
        elif rol == "fecha":
            t[col] = _fecha(s, con_hora=c["tipo_leido"] != "fecha")
        else:
            continue
        fallos[col] = int((s.notna() & t[col].isna()).sum())
    return t, fallos


def _fecha(s, con_hora=False):
    """Convierte aaaa-mm-dd (con hh:mm:ss si lleva hora) a fecha en segundos; lo que no tiene esa forma queda nulo."""
    patron = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}" if con_hora else r"\d{4}-\d{2}-\d{2}"
    valido = s.notna() & s.fillna("").str.fullmatch(patron)
    return s.where(valido).astype("datetime64[s]")


# =====================================================================================================================
# 2 · Métodos generales de calidad (sin nada del caso: se prueban con datos pequeños)
# =====================================================================================================================

def vacio(s):
    """Máscara de vacío: cadena vacía en texto o nulo en una columna con tipo."""
    return s.isna() | (s.astype(str) == "") if s.dtype == object or str(s.dtype) == "str" else s.isna()


def reparto_vacios(df, columna, dimensiones, params):
    """Porcentaje de vacíos de una columna en cada segmento de cada dimensión y su veredicto (bloque 3.4).

    Concentrados: algún segmento con el mínimo de filas llega al doble del porcentaje global. Repartidos: ninguno.
    No se puede saber: sin dimensión o sin ningún segmento con el mínimo de filas.
    """
    v = vacio(df[columna])
    global_pct = float(v.mean() * 100) if len(df) else 0.0
    res = {"global_pct": global_pct, "dimensiones": list(dimensiones), "segmentos": []}
    if v.sum() == 0:
        res["veredicto"] = "sin_nulos"
        return res
    hay_segmento = False
    concentrado = False
    for d in dimensiones:
        g = pd.DataFrame({"seg": df[d].astype(str), "v": v}).groupby("seg")["v"].agg(["mean", "size"])
        for seg, fila in g.iterrows():
            pct = float(fila["mean"] * 100)
            grande = int(fila["size"]) >= params["segmento_minimo"]
            hay_segmento = hay_segmento or grande
            explica = grande and pct >= params["concentracion"] * global_pct
            concentrado = concentrado or explica
            res["segmentos"].append({"dimension": d, "segmento": seg, "pct": round(pct, 2), "filas": int(fila["size"]),
                                     "explica": bool(explica)})
    res["veredicto"] = "concentrados" if concentrado else ("repartidos" if hay_segmento else "no_se_puede_saber")
    return res


def atipicos(s, params):
    """Cuenta los valores que marcan el rango intercuartílico y el z robusto (bloque 3.8). Solo detecta."""
    x = s.dropna().astype(float)
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    iqr = q3 - q1
    mediana = x.median()
    mad = (x - mediana).abs().median()
    res = {"n": int(len(x)), "q1": float(q1), "q3": float(q3), "mediana": float(mediana), "mad": float(mad),
           "limite_iqr": params["limite_iqr"], "limite_z": params["limite_z_robusto"]}
    if len(x) == 0 or (iqr == 0 and mad == 0):
        res.update({"dispersion_cero": True, "iqr": 0, "z_robusto": 0, "los_dos": 0})
        return res
    m_iqr = (x < q1 - params["limite_iqr"] * iqr) | (x > q3 + params["limite_iqr"] * iqr) if iqr > 0 else x != x
    # z robusto: 0,6745 × (x − mediana) / MAD; con MAD cero no se puede calcular y se registra como nulo
    m_z = (0.6745 * (x - mediana).abs() / mad > params["limite_z_robusto"]) if mad > 0 else None
    res.update({"dispersion_cero": False, "iqr": int(m_iqr.sum()),
                "z_robusto": int(m_z.sum()) if m_z is not None else None,
                "los_dos": int((m_iqr & m_z).sum()) if m_z is not None else None})
    if m_z is None:
        res["nota"] = "la desviación absoluta mediana es cero: el z robusto no se puede calcular"
    return res


def cifras_enteras(v):
    """Número de cifras de la parte entera de un valor; 0 si su valor absoluto es menor que 1."""
    e = int(abs(v))
    return 0 if e == 0 else len(str(e))


def escala(s):
    """Cifras enteras de cada valor y si saltan de orden de magnitud (comprobaciones §3).

    Hay salto cuando entre dos números de cifras con valores queda uno vacío: los valores forman dos grupos separados.
    El factor es la razón entre las medianas de los dos grupos, redondeada a una potencia de 10; es uniforme si la
    razón queda a menos de una décima de esa potencia en escala logarítmica. Los ceros se cuentan aparte: un cero no
    tiene escala, y si hace de código lo mira el bloque 3.4.
    """
    todos = s.dropna().astype(float)
    x = todos[todos != 0]
    cifras = x.map(cifras_enteras)
    cuenta = cifras.value_counts().sort_index()
    presentes = list(cuenta.index)
    hueco = None
    for a, b in zip(presentes, presentes[1:]):
        if b - a > 1:
            hueco = (a, b)
            break
    res = {"cifras": {str(k): int(v) for k, v in cuenta.items()}, "ceros": int((todos == 0).sum()),
           "salto": hueco is not None, "hueco_entre_cifras": list(hueco) if hueco else None, "factor": None,
           "factor_uniforme": None}
    if hueco:
        bajo = x[cifras <= hueco[0]].abs().median()
        alto = x[cifras >= hueco[1]].abs().median()
        if bajo > 0:
            exp = math.log10(alto / bajo)
            res["factor"] = int(10 ** round(exp))
            res["factor_uniforme"] = bool(abs(exp - round(exp)) < 0.1)
    return res


def colas(s, n):
    """Los n valores distintos más bajos y más altos con su recuento y el mayor salto entre dos seguidos (§7)."""
    cuenta = s.dropna().astype(float).value_counts().sort_index()
    valores = list(cuenta.index)
    salto = None
    if len(valores) > 1:
        dif = np.diff(valores)
        i = int(np.argmax(dif))
        salto = {"desde": float(valores[i]), "hasta": float(valores[i + 1])}
    return {"bajos": [{"valor": float(v), "filas": int(c)} for v, c in cuenta.head(n).items()],
            "altos": [{"valor": float(v), "filas": int(c)} for v, c in cuenta.tail(n).items()],
            "mayor_salto": salto}


def forma_de_codigo(valor, resto):
    """Si un valor tiene forma de código: cero, −1, solo nueves (99, 999…) o separado del resto más que su rango."""
    if valor in (0, -1) or (abs(valor) >= 99 and float(valor).is_integer() and set(str(int(abs(valor)))) == {"9"}):
        return True
    if resto.nunique() < 2:
        return False
    hueco = min(abs(valor - resto.min()), abs(valor - resto.max()))
    return bool(hueco > resto.max() - resto.min())


def codigos_numericos(s, params):
    """Valores en un extremo del rango que pueden ser un código de ausencia (comprobaciones §4).

    Candidato: concentra el porcentaje mínimo de filas o más, se repite (un valor que sale una vez no hace de código) y
    tiene forma de código: cero, −1, solo nueves o separado del resto de valores más que el rango de ese resto.
    """
    x = s.dropna().astype(float)
    if len(x) == 0 or x.nunique() < 2:
        return []
    res = []
    for extremo in sorted({x.min(), x.max()}):
        filas = int((x == extremo).sum())
        pct = filas / len(x) * 100
        if pct >= params["codigo_numerico_pct"] and filas >= 2 and forma_de_codigo(extremo, x[x != extremo]):
            res.append({"codigo": float(extremo), "filas": filas, "pct_filas": round(pct, 2)})
    return res


def normalizar_nombre(nombre):
    """Nombre de columna en minúsculas, sin tildes y con guion bajo (comprobaciones §9)."""
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", sin_tildes.lower())).strip("_")


def nombres_de_columna(tabla, columnas):
    """Señala los nombres con espacios, tildes, mayúsculas, símbolos o puntos y las colisiones al normalizar."""
    normal = {c: normalizar_nombre(c) for c in columnas}
    res = []
    for c, n in normal.items():
        otros = [o for o, m in normal.items() if m == n and o != c]
        res.append({"tabla": tabla, "columna": c, "normalizado": n, "cambia": c != n,
                    "colision_con": otros[0] if otros else ""})
    return res


def sin_pareja(izq, col_izq, der, col_der, magnitud=None, magnitud_der=None):
    """Claves de cada lado sin pareja en el otro, con las filas y los euros que arrastran (comprobaciones §13).

    Los vacíos no son claves: no cuentan como sin pareja. Se cuenta también después de igualar el formato (quitar
    espacios y pasar a mayúsculas), sin guardar el cambio.
    """
    ki = izq[col_izq].astype(str)
    kd = der[col_der].astype(str)
    ki, kd = ki[ki != ""], kd[kd != ""]
    si, sd = set(ki), set(kd)
    falta_i = ki[~ki.isin(sd)]
    falta_d = kd[~kd.isin(si)]
    norm = lambda z: {str(v).strip().upper() for v in z}
    res = {
        "sin_pareja_izquierda": len(set(falta_i)), "filas_sin_pareja_izquierda": int(len(falta_i)),
        "importe_sin_pareja_izquierda": round(float(izq.loc[falta_i.index, magnitud].sum()), 2) if magnitud else None,
        "sin_pareja_derecha": len(set(falta_d)), "filas_sin_pareja_derecha": int(len(falta_d)),
        "importe_sin_pareja_derecha": round(float(der.loc[falta_d.index, magnitud_der].sum()), 2) if magnitud_der else None,
        "unica_en_maestro": bool(not kd.duplicated().any()),
        "sin_pareja_izquierda_formato_igualado": len(norm(si) - norm(sd)),
        "sin_pareja_derecha_formato_igualado": len(norm(sd) - norm(si)),
        "ejemplos_izquierda": sorted(set(falta_i))[:15],
        "ejemplos_derecha": sorted(set(falta_d))[:15],
        "max_filas_por_clave_izquierda": int(ki.value_counts().max()) if len(ki) else 0,
    }
    res["formato_distinto"] = bool(res["sin_pareja_izquierda_formato_igualado"] != res["sin_pareja_izquierda"]
                                   or res["sin_pareja_derecha_formato_igualado"] != res["sin_pareja_derecha"])
    return res


def validar(r, antes, despues, con_vacios, magnitudes, parametros):
    """Las comprobaciones 6, 7, 9 y 10 de la validación del método; devuelve la lista de fallos.

    6: cada variable con vacíos tiene su veredicto de reparto. 7: cada cruce tiene sus claves sin pareja en los dos
    lados. 9: las huellas de data/raw/ no cambian. 10: cada magnitud tiene su escala y sus colas, y el JSON lleva los
    parámetros con que se ejecutó.
    """
    fallos = []
    veredictos = {(x["tabla"], x["columna"]): x.get("veredicto") for x in r["nulos_por_segmento"]}
    for t, c in con_vacios:
        if veredictos.get((t, c)) not in ("sin_nulos", "repartidos", "concentrados", "no_se_puede_saber"):
            fallos.append(f"6 {t}.{c}: tiene vacíos y no tiene veredicto de reparto")
    for x in r["cruces"]:
        if x.get("sin_pareja_izquierda") is None or x.get("sin_pareja_derecha") is None:
            fallos.append(f"7 {x['izquierda']} → {x['derecha']}: falta el recuento sin pareja de un lado")
    for t in sorted(set(antes) | set(despues)):
        if antes.get(t) != despues.get(t):
            fallos.append(f"9 {t}: la huella cambió durante la ejecución")
    con_escala = {(x["tabla"], x["columna"]) for x in r["escala"]}
    con_colas = {(x["tabla"], x["columna"]) for x in r["colas"]}
    for t, c, _ in magnitudes:
        if (t, c) not in con_escala:
            fallos.append(f"10 {t}.{c}: magnitud sin escala")
        if (t, c) not in con_colas:
            fallos.append(f"10 {t}.{c}: magnitud sin colas")
    en_json = {p["nombre"] for p in r["parametros"]}
    for p in parametros:
        if p not in en_json:
            fallos.append(f"10 falta el parámetro «{p}» en el JSON")
    return fallos


def cerrar_con_error(r, fallos, ruta):
    """Escribe el JSON con estado ERROR y los fallos y devuelve el código de salida 1."""
    r.setdefault("resultado", {})
    r["resultado"].update({"estado": "ERROR", "riesgo": "alto",
                           "resumen": f"la validación falló en {len(fallos)} comprobaciones; nada de esta ejecución vale",
                           "fallos": fallos})
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(limpiar(r), ensure_ascii=False, indent=1), encoding="utf-8")
    for f in fallos:
        print("ERROR:", f)
    return 1


def limpiar(o):
    """Pasa a tipos de JSON: NaN e infinitos como null, enteros y decimales de numpy a los de Python."""
    if isinstance(o, dict):
        return {str(k): limpiar(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [limpiar(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if (math.isnan(o) or math.isinf(o)) else (float(o) + 0.0)  # + 0.0 quita el −0,0
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if o is pd.NA or o is pd.NaT:
        return None
    if isinstance(o, (pd.Timestamp, np.datetime64)):
        return str(pd.Timestamp(o).date())
    return o


# =====================================================================================================================
# 3 · Ayudas del caso
# =====================================================================================================================

def anio(T, tabla):
    """El año de cada fila de una tabla, de su ejercicio o de su fecha (plan, apartado 5); None si no tiene."""
    col = ANIO_DE.get(tabla)
    if col is None:
        return None
    s = T[tabla][col]
    return s.astype("Int64") if col == "ejercicio" else s.dt.year.astype("Int64")


def por_anio(T, tabla, mascara):
    """Cuenta las filas de una máscara por año, cuando la tabla tiene fecha o ejercicio."""
    a = anio(T, tabla)
    if a is None:
        return None
    return {str(k): int(v) for k, v in a[mascara].value_counts().sort_index().items()}


def suma_por_anio(T, tabla, mascara, columna):
    """Suma una magnitud de las filas de una máscara por año."""
    a = anio(T, tabla)
    if a is None:
        return None
    g = T[tabla].loc[mascara].groupby(a[mascara])[columna].sum()
    return {str(k): round(float(v), 2) for k, v in g.items()}


def mes(s):
    """Mes aaaa-mm de una columna de fechas."""
    return s.dt.strftime("%Y-%m")


def mes_de(ejercicio, periodo):
    """Mes aaaa-mm de un ejercicio y un periodo."""
    return ejercicio.astype(str) + "-" + periodo.astype(int).map(lambda p: f"{p:02d}")


class Registro:
    """Reúne los problemas con su id correlativo (C-01, C-02…), que es el que citan los pasos siguientes."""

    def __init__(self):
        self.problemas = []

    def add(self, bloque, tabla, columna, resultado, filas, total, observacion, accion, decision=False, **extra):
        """Añade un problema con su cifra, sus filas y su porcentaje sobre la tabla."""
        p = {"id": f"C-{len(self.problemas) + 1:02d}", "bloque": bloque, "tabla": tabla, "columna": columna,
             "resultado": resultado, "filas_afectadas": int(filas) if filas is not None else None,
             "pct_filas": round(filas / total * 100, 2) if filas is not None and total else None,
             "observacion": observacion, "posible_accion": accion, "decision_de_negocio": bool(decision)}
        p.update(extra)
        self.problemas.append(p)
        return p["id"]


# =====================================================================================================================
# 4 · Bloques 3.1 a 3.3 · inspección, estructura, tipos y escala
# =====================================================================================================================

def cobertura(T, D):
    """Primer y último mes de cada tabla y meses presentes frente a los esperados (bloque 3.1)."""
    res = []
    for t in D:
        col = ANIO_DE.get(t)
        if col is None:
            continue
        df = T[t]
        if col == "ejercicio":
            meses = mes_de(df["ejercicio"], df["periodo"])
        else:
            meses = mes(df[col].dropna())
        presentes = sorted(set(meses))
        entidad = t in ("activos_fijos", "proyectos", "clientes", "comerciales", "pedidos", "sucesos_mantenimiento",
                        "obras_solares")
        esperados = MESES_PRESUPUESTO if t in TABLAS_PRESUPUESTO else MESES_CERRADOS
        faltan = [m for m in esperados if m not in presentes] if not entidad else None
        res.append({"tabla": t, "columna": col, "primer_mes": presentes[0], "ultimo_mes": presentes[-1],
                    "meses_presentes": len(presentes), "meses_esperados": None if entidad else len(esperados),
                    "meses_que_faltan": faltan,
                    "nota": "tabla de entidades: la fecha es la del hecho; no se espera una fila por mes" if entidad else ""})
    return res


def estructura(R, D, dic, reg):
    """Columnas constantes, nombres (§9) y forma de la tabla (§1) (bloque 3.2)."""
    constantes, nombres, dobles = [], [], []
    for t in D:
        for c in dic[t]["campos"]:
            if c["distintos"] == 1:
                constantes.append({"tabla": t, "columna": c["columna"], "valor": R[t][c["columna"]].iloc[0]})
        nombres += nombres_de_columna(t, list(R[t].columns))
        for c in dic[t]["campos"]:
            if c["rol"] not in ("categorica", "texto_libre", "clave"):
                continue
            s = R[t][c["columna"]]
            s = s[s != ""]
            for sep in ("/", " - ", "|", ";"):
                pct = float(s.str.contains(sep, regex=False).mean() * 100) if len(s) else 0.0
                if pct >= 95:
                    dobles.append({"tabla": t, "columna": c["columna"], "separador": sep, "pct": round(pct, 2),
                                   "partes": sorted(int(v) for v in set(s.str.count(re.escape(sep)) + 1))})
    # id_origen mezcla identificadores de varias tablas: se describe su forma por origen
    ex = R["extracto_sap"]
    forma = ex["id_origen"].str.replace(r"\d", "9", regex=True).str.replace(r"[a-záéíóúñ]", "a", regex=True)
    mezcla = (pd.DataFrame({"origen": ex["origen"], "forma": forma}).groupby(["origen", "forma"]).size()
              .reset_index(name="filas").to_dict("records"))
    dobles.append({"tabla": "extracto_sap", "columna": "id_origen", "separador": None, "pct": None,
                   "formas_por_origen": mezcla,
                   "nota": "mezcla números, códigos de pedido y claves propias según el origen (diccionario de la organización)"})
    for d in dobles:
        if d["columna"] == "nodo_jerarquia":
            reg.add("3.2", d["tabla"], d["columna"], f"el {num(d['pct'], 1)} % de los valores lleva «/» y se parte en {', '.join(map(str, d['partes']))} partes",
                    int(len(R[d["tabla"]])), len(R[d["tabla"]]),
                    "columna con varios datos: empresa, negocio y área de la jerarquía estándar",
                    "si un análisis usa el área, separarla en la preparación; no cambia ninguna cifra")
    reg.add("3.2", "extracto_sap", "id_origen", f"{len(mezcla)} formas de clave distintas según el origen",
            len(ex), len(ex), "es el identificador en la tabla de origen de cada partida; su forma depende del origen",
            "cruzar por id_origen solo dentro de un mismo origen")
    # periodos repartidos en columnas: un año o un mes como palabra del nombre de la columna (comprobaciones §1)
    meses = {"ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic", "enero", "febrero",
             "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"}
    periodos = [{"tabla": t, "columna": c} for t in D for c in R[t].columns
                if re.search(r"(19|20)\d{2}", c) or meses & set(c.split("_"))]
    return {"constantes": constantes, "dobles": dobles, "periodos_en_columnas": periodos}, nombres


def tabla_de_tipos(R, D, dic, no_convierten):
    """Por columna: tipo leído, tipo que toca por su rol, muestra y porcentaje que no convierte (§6)."""
    toca = {"magnitud": "decimal", "codigo": "entero", "fecha": "fecha", "identificador": "texto", "clave": "texto",
            "categorica": "texto", "texto_libre": "texto"}
    res = []
    for t in D:
        for c in dic[t]["campos"]:
            col = c["columna"]
            s = R[t][col]
            no_vacios = s[s != ""]
            distintos = set(no_vacios.str.strip().str.lower().unique())
            avisos = []
            if 2 <= len(distintos) <= 2 and distintos <= {"s", "n", "si", "sí", "no", "1", "0", "true", "false"}:
                avisos.append("booleano_enmascarado")
            if c["rol"] == "fecha" and no_vacios.str.fullmatch(r"\d{5}(\.\d+)?").any():
                avisos.append("fecha_excel")
            if c["rol"] in ("codigo", "clave", "identificador") and len(no_vacios) and no_vacios.str.fullmatch(r"\d+").all():
                avisos.append("codigo_numerico")
            if c["rol"] in ("categorica", "texto_libre") and no_vacios.str.match(r"^\d+\s+[^\d\s]").mean() > 0.5:
                avisos.append("texto_con_numero")
            if c["rol"] == "categorica" and no_vacios.str.match(r"^[<>]|\+$").any():
                avisos.append("texto_ordenado")
            filas = len(s)
            nc = c.get("no_convierten") or 0
            res.append({"tabla": t, "columna": col, "leido": "texto (dtype=str)", "tipo_declarado": c["tipo_leido"],
                        "rol": c["rol"], "toca": toca.get(c["rol"], "texto"),
                        "pct_no_convierte": round(nc / filas * 100, 2) if filas else None,
                        "no_convierten_al_convertir": no_convierten.get(t, {}).get(col, 0),
                        "muestra": list(no_vacios.drop_duplicates().head(3)), "aviso": " | ".join(avisos)})
    return res


def redondeo_d11(T, t, mascara):
    """Cuántas filas de la máscara son el último mes de amortización contable de un activo (D11: recoge los céntimos).

    Último mes: la acumulada del área 1 llega al coste del activo. En el extracto, la partida de amortización lleva en
    id_origen el id_amortizacion de la dotación (las dos patas, 681 y 281). En otra tabla devuelve 0.
    """
    mascara = mascara.reindex(T[t].index, fill_value=False)
    am, af = T["amortizaciones"], T["activos_fijos"].set_index("activo")
    ultimo = (am["area_amortizacion"] == 1) & ((am["acumulada"] - am["activo"].map(af["coste"])).abs() < 0.005)
    if t == "amortizaciones":
        return int((mascara & ultimo).sum())
    if t == "extracto_sap":
        ids = set(am.loc[ultimo, "id_amortizacion"].astype(str))
        ex = T["extracto_sap"]
        es = ex["origen"].eq("amortizacion") & ex["id_origen"].isin(ids)
        return int((mascara & es).sum())
    return 0


def magnitudes_de(dic, D):
    """Las magnitudes del diccionario del origen, partidas por unidad donde la columna mezcla unidades."""
    res = []
    for t in D:
        for c in dic[t]["campos"]:
            if c["rol"] == "magnitud":
                res.append((t, c["columna"], UNIDAD_DE.get((t, c["columna"]))))
    return res


def escala_colas_atipicos(T, magnitudes, reg):
    """Escala (§3), colas (§7) y atípicos (bloque 3.8) de cada magnitud; por unidad donde se mezclan."""
    esc, col, out = [], [], []
    for t, c, unidad in magnitudes:
        grupos = [(None, T[t][c])] if unidad is None else [(u, T[t].loc[T[t][unidad] == u, c])
                                                             for u in sorted(T[t][unidad].unique())]
        for u, s in grupos:
            base = {"tabla": t, "columna": c, "unidad": u}
            e = escala(s)
            if e["salto"]:
                bajos = s.notna() & (s != 0) & (s.abs().map(lambda v: cifras_enteras(v) if v == v else -1) <= e["hueco_entre_cifras"][0])
                e["filas_grupo_bajo"] = int(bajos.sum())
                e["grupo_bajo_explicado_por_d11"] = redondeo_d11(T, t, bajos)
                e["explicacion"] = ("el grupo bajo son los céntimos del redondeo que recoge el último mes de amortización "
                                    "de un activo (D11)") if e["grupo_bajo_explicado_por_d11"] == e["filas_grupo_bajo"] else None
            esc.append({**base, **e})
            col.append({**base, **colas(s, PARAMETROS["colas"])})
            a = atipicos(s, PARAMETROS)
            out.append({**base, **a})
            if e["salto"] and not e.get("explicacion"):
                reg.add("3.3", t, c, f"cifras enteras {e['cifras']}; factor {e['factor']}, uniforme {e['factor_uniforme']}"
                        + (f" (unidad {u})" if u else ""), int(s.notna().sum()), len(T[t]),
                        "salto de orden de magnitud entre dos grupos de valores: posible escala perdida o lo que mide la columna",
                        "mirar con lo que mide la columna antes de tratarlo como atípico; no aplicarle los límites del bloque 3.8")
    return esc, col, out


# =====================================================================================================================
# 5 · Bloque 3.4 · valores ausentes
# =====================================================================================================================

def dimensiones_de(T, t, columna):
    """Una copia de la tabla con su año y las dimensiones del plan que tiene: año, centro de coste y cuenta.

    No se segmenta una columna por sí misma ni un maestro por su propia clave (una fila por segmento).
    """
    df = T[t].copy()
    dims = []
    a = anio(T, t)
    if a is not None:
        df["año"] = a.astype(str)
        dims.append("año")
    for d in ("centro_coste", "cuenta"):
        if d in df.columns and d != columna and t not in ("centros_coste", "cuentas"):
            dims.append(d)
    return df, dims


def vacios(T, R, D, dic, reg):
    """Reparto de vacíos por segmento, vacíos por fila y códigos de ausencia (bloque 3.4)."""
    reparto, con_vacios = [], []
    for t in D:
        for c in dic[t]["campos"]:
            if c["nulos"] > 0:
                con_vacios.append((t, c["columna"]))
                df, dims = dimensiones_de(T, t, c["columna"])
                rv = reparto_vacios(df, c["columna"], dims, PARAMETROS)
                explican = [dict(s) for s in rv["segmentos"] if s["explica"]]
                reparto.append({"tabla": t, "columna": c["columna"], "vacios": c["nulos"], **rv,
                                "segmentos_que_explican": explican})
    for x in reparto:
        for s in x["segmentos"] + x["segmentos_que_explican"]:
            s.pop("explica", None)
        if x["veredicto"] == "concentrados":
            exp = "; ".join(f"{s['dimension']} {s['segmento']}, {num(s['pct'], 1)} % en {num(s['filas'])} filas"
                            for s in x["segmentos_que_explican"][:4])
            reg.add("3.4", x["tabla"], x["columna"], f"vacíos concentrados: {num(x['global_pct'], 1)} % global; {exp}",
                    x["vacios"], len(T[x["tabla"]]), "un reparto concentrado cambia las comparaciones entre segmentos; "
                    "si el vacío es un código documentado, se ve en los códigos de ausencia",
                    "tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5)")
    # la tabla como dimensión: el vacío de un mismo concepto en el extracto y en los pedidos (plan, apartado 5)
    entre_tablas = []
    for concepto in ("centro_coste", "elemento_pep", "activo"):
        segs = [{"dimension": "tabla", "segmento": t, "pct": round(float(vacio(T[t][concepto]).mean() * 100), 2),
                 "filas": len(T[t])} for t in ("extracto_sap", "pedidos")]
        entre_tablas.append({"columna": concepto, "dimensiones": ["tabla"], "segmentos": segs,
                             "nota": "el vacío lo explica el objeto de la partida o del pedido, que es uno solo (reglas de negocio §3)"})
    # vacíos por fila, con todas las columnas y sin las casi vacías del plan
    por_fila = []
    for t in D:
        n = (R[t] == "").sum(axis=1)
        excl = CASI_VACIAS.get(t, [])
        m = (R[t].drop(columns=excl) == "").sum(axis=1)
        por_fila.append({"tabla": t, "con_todas": {str(k): int(v) for k, v in n.value_counts().sort_index().items()},
                         "sin_casi_vacias": {str(k): int(v) for k, v in m.value_counts().sort_index().items()},
                         "excluidas": excl})
    return reparto, con_vacios, por_fila, entre_tablas


def codigos_de_ausencia(T, R, D, dic, magnitudes, reg):
    """Códigos de ausencia: los documentados del plan (apartado 7), recalculados, y los que aparezcan sin documentar."""
    res = []

    def reparto(t, mascara):
        """Reparto de las filas de un código por año, centro y cuenta."""
        df = T[t]
        out = {"por_anio": por_anio(T, t, mascara)}
        for d in ("centro_coste", "cuenta"):
            if d in df.columns:
                out[f"por_{d}"] = {(k if k else "vacío"): int(v) for k, v in df.loc[mascara, d].value_counts().items()}
        return out

    def add(t, col, codigo, tipo, mascara, coincide, condicion=None, mismas=None,
            fuente="reglas de negocio §5 y diccionario de la organización", **extra):
        """Registra un código con sus filas y si cae en las mismas filas que la condición que lo explica."""
        n = int(mascara.sum())
        mismas_filas = None if condicion is None else bool((mascara == condicion).all())
        res.append({"tabla": t, "columna": col, "codigo": codigo, "tipo": tipo, "filas": n,
                    "pct_filas": round(n / len(T[t]) * 100, 2), "documentado": True, "fuente": fuente,
                    "coincide_con": coincide, "condicion_mismas_filas": mismas_filas,
                    "filas_de_la_condicion": None if condicion is None else int(condicion.sum()),
                    "mismas_filas_que": mismas or [], **reparto(t, mascara), **extra})

    P, A, S, C = T["pedidos"], T["activos_fijos"], T["sucesos_mantenimiento"], T["centros_coste"]
    # pedidos: el suceso 0 es «no es un repuesto»; los que sí tienen suceso tienen que ser de la 602 de mantenimiento
    cero = R["pedidos"]["id_suceso"] == "0"
    con_suceso = ~cero
    add("pedidos", "id_suceso", 0, "numerico", cero, "no es un repuesto", fuente="diccionario de la organización",
        pedidos_con_suceso=int(con_suceso.sum()),
        pedidos_con_suceso_fuera_de_602_mant=int((con_suceso & ~((P["cuenta"] == "602") & (P["centro_coste"] == "MANT"))).sum()))
    add("centros_coste", "valido_hasta", "9999-12-31", "fecha", R["centros_coste"]["valido_hasta"] == "9999-12-31",
        "el centro sigue", fuente="diccionario de la organización y README")
    add("pedidos", "fecha_recepcion", "vacío", "vacio", R["pedidos"]["fecha_recepcion"] == "",
        "pedido sin recibir: importe_recibido 0", P["importe_recibido"] == 0, ["importe_recibido = 0"])
    add("pedidos", "fecha_factura", "vacío", "vacio", R["pedidos"]["fecha_factura"] == "",
        "pedido sin facturar: importe_facturado 0", P["importe_facturado"] == 0, ["importe_facturado = 0"])
    sin_fin = R["obras_solares"]["fecha_fin"] == ""
    for c in ("fecha_fin", "horas_reales", "coste_mano_obra", "margen_directo"):
        add("obras_solares", c, "vacío", "vacio", R["obras_solares"][c] == "", "obra sin terminar", sin_fin,
            ["fecha_fin", "horas_reales", "coste_mano_obra", "margen_directo"])
    add("activos_fijos", "fecha_baja", "vacío", "vacio", R["activos_fijos"]["fecha_baja"] == "", "activo vivo")
    add("centros_coste", "metros_cuadrados", 0, "numerico", C["metros_cuadrados"] == 0,
        "centro que no recibe reparto del laboratorio", ~C["centro_coste"].isin(PRINCIPALES))
    en_curso = A["clase_activo"] == "inmovilizado en curso"
    for c in ("vida_util_anios", "coef_fiscal_max"):
        add("activos_fijos", c, 0, "numerico", A[c] == 0, "inmovilizado en curso", en_curso,
            ["vida_util_anios", "coef_fiscal_max", "renglon_fiscal"])
    add("activos_fijos", "renglon_fiscal", "vacío", "vacio", R["activos_fijos"]["renglon_fiscal"] == "",
        "inmovilizado en curso", en_curso, ["vida_util_anios", "coef_fiscal_max"])
    alta_posterior = A["fecha_alta"] > pd.Timestamp("2022-12-31")
    for c in ("acumulada_inicial", "acumulada_fiscal_inicial"):
        add("activos_fijos", c, 0, "numerico", A[c] == 0, "alta después de 2022", alta_posterior,
            ["acumulada_inicial", "acumulada_fiscal_inicial"])
    add("sucesos_mantenimiento", "coste_repuesto", 0, "numerico", S["coste_repuesto"] == 0, "parada sin pieza",
        R["sucesos_mantenimiento"]["familia_pieza"] == "", ["familia_pieza"])
    add("sucesos_mantenimiento", "familia_pieza", "vacío", "vacio", R["sucesos_mantenimiento"]["familia_pieza"] == "",
        "parada sin pieza", S["coste_repuesto"] == 0, ["coste_repuesto"])
    for c in ("t_dia_equipo", "perdida_produccion"):
        add("sucesos_mantenimiento", c, 0, "numerico", S[c] == 0, "parada de expedición, que no pierde producción",
            S["centro_coste"] == "EXPE", ["t_dia_equipo", "perdida_produccion"])
    cu = T["cuentas"]
    add("cuentas", "comportamiento", "vacío", "vacio", R["cuentas"]["comportamiento"] == "",
        "cuentas de balance, coste secundario y trabajos para el inmovilizado",
        cu["naturaleza"].isin(["balance", "coste secundario"]) | cu["cuenta"].isin(["731", "733"]))
    pr = T["proyectos"]
    add("proyectos", "fecha_fin_real", "vacío", "vacio", R["proyectos"]["fecha_fin_real"] == "",
        "proyecto sin terminar", pr["estado"] != "completo")
    add("presupuesto", "importe", 0, "numerico", T["presupuesto"]["importe"] == 0,
        "D10: presupuesto cero se trata igual que sin presupuesto", fuente="reglas D10")
    add("balance_inmovilizado", "inmovilizado_en_curso", 0, "numerico",
        T["balance_inmovilizado"]["inmovilizado_en_curso"] == 0, "sin inversión en curso ese mes",
        fuente="diccionario de la organización (saldo del 232)")
    cl0 = T["claves_reparto"]["cantidad"] == 0
    add("claves_reparto", "cantidad", 0, "numerico", cl0,
        "receptor sin horas de parada de mantenimiento ese mes", fuente="diccionario de la organización (horas de los sucesos)",
        fuera_de_la_base_horas=int((cl0 & (T["claves_reparto"]["base"] != "horas")).sum()),
        por_receptor={k: int(v) for k, v in T["claves_reparto"].loc[cl0, "centro_receptor"].value_counts().items()})
    add("obras_solares", "descuento", 0, "numerico", T["obras_solares"]["descuento"] == 0, "obra sin descuento",
        fuente="diccionario de la organización: descuento de 0 a 0,08")
    documentados = {(x["tabla"], x["columna"], str(x["codigo"])) for x in res}

    # búsqueda general: textos, fechas y números en un extremo que no estén en la lista documentada
    nuevos = []
    for t in D:
        for c in dic[t]["campos"]:
            s = R[t][c["columna"]]
            if c["rol"] in ("categorica", "texto_libre", "clave", "identificador"):
                bajo = s.str.strip().str.lower()
                for cod in sorted(set(bajo[bajo.isin(CODIGOS_TEXTO)])):
                    nuevos.append((t, c["columna"], cod, "texto", bajo == cod))
                solo_esp = (s != "") & (s.str.strip() == "")
                if solo_esp.any():
                    nuevos.append((t, c["columna"], "solo espacios", "texto", solo_esp))
            if c["rol"] == "fecha":
                for cod in CODIGOS_FECHA:
                    if (s.str[:10] == cod).any():
                        nuevos.append((t, c["columna"], cod, "fecha", s.str[:10] == cod))
    for t, c, u in magnitudes:
        grupos = [(None, T[t][c])] if u is None else [(v, T[t].loc[T[t][u] == v, c]) for v in sorted(T[t][u].unique())]
        for v, s in grupos:
            for cand in codigos_numericos(s, PARAMETROS):
                cod = int(cand["codigo"]) if float(cand["codigo"]).is_integer() else cand["codigo"]
                if (t, c, str(cod)) in documentados:
                    continue
                m = T[t][c] == cand["codigo"] if u is None else (T[t][c] == cand["codigo"]) & (T[t][u] == v)
                nuevos.append((t, c + (f" ({u} {v})" if v else ""), cod, "numerico", m))
    for t, c, cod, tipo, m in nuevos:
        n = int(m.sum())
        otras = [o for o in T[t].columns if o != c and o in R[t].columns and m.any()
                 and ((R[t].loc[m, o] == "").all() or (T[t].loc[m, o].nunique() == 1 and T[t][o].nunique() > 1))]
        res.append({"tabla": t, "columna": c, "codigo": cod, "tipo": tipo, "filas": n,
                    "pct_filas": round(n / len(T[t]) * 100, 2), "documentado": False, "fuente": None,
                    "coincide_con": "", "condicion_mismas_filas": None, "filas_de_la_condicion": None,
                    "mismas_filas_que": otras[:8], **reparto(t, m)})
        comparten = [f"{o} = {R[t].loc[m, o].iloc[0] or 'vacío'}" for o in otras
                     if T[t][o].dtype == object or str(T[t][o].dtype) == "str"][:3]
        reg.add("3.4", t, c, f"el valor {cod} aparece en {n} filas en un extremo del rango, sin estar en la lista de "
                "códigos documentados del plan", n, len(T[t]),
                "comprobaciones §12: no está en el plan; puede ser un dato o un código"
                + (f"; esas filas comparten {', '.join(comparten)}" if comparten else ""),
                "la corrección mide si tratarlo como código cambia alguna respuesta; si es una lectura con varias "
                "opciones, decide la persona responsable")
    for x in res:
        if x["documentado"] and x["condicion_mismas_filas"] is False:
            reg.add("3.4", x["tabla"], x["columna"],
                    f"{x['filas']} filas con el código frente a {x['filas_de_la_condicion']} de la condición que lo explica",
                    abs(x["filas"] - x["filas_de_la_condicion"]), len(T[x["tabla"]]),
                    f"el código documentado «{x['coincide_con']}» no cae exactamente en las filas de su condición",
                    "revisar las filas que no coinciden antes de corregir")
    return res


# =====================================================================================================================
# 6 · Bloques 3.5 a 3.9 · duplicados, claves, categóricas, fechas
# =====================================================================================================================

def duplicados(T, R, D, dic, reg):
    """Duplicados exactos, sin identificadores, por clave, casi duplicados y lógicos (bloque 3.5 y §5)."""
    res = []
    for t in D:
        ids = [c["columna"] for c in dic[t]["campos"] if c["rol"] == "identificador"]
        clave = dic[t]["clave"]
        resto = [c for c in R[t].columns if c not in ids]
        res.append({"tabla": t, "exactos": int(R[t].duplicated().sum()),
                    "exactos_sin_identificadores": int(R[t][resto].duplicated().sum()) if resto else 0,
                    "identificadores_quitados": ids, "clave": clave,
                    "clave_unica": bool(not R[t].duplicated(subset=clave).any()),
                    "por_clave": int(R[t].duplicated(subset=clave).sum()),
                    "clave_negocio": dic[t]["clave_negocio"],
                    "por_clave_negocio": int(R[t].duplicated(subset=dic[t]["clave_negocio"]).sum())
                    if dic[t]["clave_negocio"] else None,
                    "casi_duplicados": None, "logicos": None})
    por = {x["tabla"]: x for x in res}
    for x in res:
        if x["exactos_sin_identificadores"]:
            t = x["tabla"]
            resto = [c for c in R[t].columns if c not in x["identificadores_quitados"]]
            m = R[t][resto].duplicated(keep=False)
            extra = {}
            if t == "extracto_sap":
                # una partida repetida es un hecho: se enseña dónde está y se pregunta, porque las reglas no lo fijan
                filas = R[t][m]
                extra = {"documentos": sorted(filas["documento"].unique()), "origenes": sorted(filas["origen"].unique()),
                         "importes": sorted(float(v) for v in filas["importe"].unique()),
                         "textos": sorted(filas["texto"].unique()),
                         "lectura_abierta": {"pregunta": "¿Las partidas iguales del extracto (mismo documento, cuenta, "
                                             "objeto, texto e importe, en posiciones distintas) son dos apuntes reales "
                                             "o uno grabado dos veces?",
                                             "opciones": ["dos apuntes reales: se quedan los dos",
                                                          "un apunte grabado dos veces: sobra uno"]}}
            reg.add("3.5", t, None, f"filas que repiten otra al quitar "
                    f"{', '.join(x['identificadores_quitados'])}: {x['exactos_sin_identificadores']}; {int(m.sum())} filas en esos grupos",
                    int(m.sum()), len(R[t]),
                    "comprobaciones §5: sin identificador dos hechos reales pueden coincidir; es evidencia, no un error",
                    "mirar si son el mismo hecho repetido o hechos distintos iguales antes de quitar nada; la corrección "
                    "mide si cambia alguna respuesta", **extra)
    # casi duplicados en pedidos: mismo proveedor, fecha, cuenta e importe
    p = R["pedidos"]
    k = ["proveedor", "fecha_pedido", "cuenta", "importe_pedido"]
    m = p.duplicated(subset=k, keep=False)
    por["pedidos"]["casi_duplicados"] = int(m.sum())
    por["pedidos"]["casi_duplicados_criterio"] = "mismo proveedor, fecha de pedido, cuenta e importe pedido"
    por["pedidos"]["casi_duplicados_grupos"] = int(p[m].groupby(k).ngroups)
    if m.any():
        grupos = (p[m].groupby(k).agg(pedidos=("pedido", list), centro=("centro_coste", "first"),
                                      estados=("estado", lambda s: sorted(set(s)))).reset_index().to_dict("records"))
        por["pedidos"]["casi_duplicados_detalle"] = grupos
        reg.add("3.5", "pedidos", "pedido", f"{int(m.sum())} pedidos en {por['pedidos']['casi_duplicados_grupos']} grupos "
                "con el mismo proveedor, fecha, cuenta e importe", int(m.sum()), len(p),
                "pueden ser compras iguales hechas el mismo día o un pedido grabado dos veces",
                "comprobar con su responsable si son pedidos distintos; la corrección mide si cambia alguna respuesta",
                por_anio=por_anio(T, "pedidos", m),
                por_cuenta={k2: int(v) for k2, v in p.loc[m, "cuenta"].value_counts().items()}, grupos=grupos,
                lectura_abierta={"pregunta": "¿Los pedidos con el mismo proveedor, fecha, cuenta e importe son pedidos "
                                             "distintos o uno grabado más de una vez?",
                                 "opciones": ["pedidos distintos: se quedan todos", "un pedido repetido: sobran las copias"]})
    # casi duplicados en el extracto: el mismo apunte salvo el importe, con importe distinto
    e = R["extracto_sap"]
    k = [c for c in e.columns if c not in ("id_apunte", "documento", "posicion", "importe")]
    m = e.duplicated(subset=k, keep=False) & ~e.duplicated(subset=k + ["importe"], keep=False)
    por["extracto_sap"]["casi_duplicados"] = int(m.sum())
    por["extracto_sap"]["casi_duplicados_criterio"] = ("todas las columnas iguales salvo el identificador, el "
                                                       "documento, la posición y el importe, con importe distinto")
    if m.any():
        reg.add("3.5", "extracto_sap", "importe", f"{int(m.sum())} partidas iguales a otras en todo salvo el importe",
                int(m.sum()), len(e), "el mismo apunte con otro importe, en los documentos "
                f"{', '.join(sorted(e.loc[m, 'documento'].unique()))}: puede ser un apunte partido",
                "mirarlo junto con las partidas idénticas del mismo documento",
                por_origen={k2: int(v) for k2, v in e.loc[m, "origen"].value_counts().items()})
    # duplicados lógicos: nombres que coinciden al normalizar
    for t, col in (("elementos_pep", "nombre"), ("proveedores", "nombre")):
        n = R[t][col].map(lambda v: normalizar_nombre(v))
        m = n.duplicated(keep=False)
        grupos = (R[t][m].assign(_n=n[m]).groupby("_n")[dic[t]["clave"][0]].apply(list).to_dict())
        por[t]["logicos"] = int(m.sum())
        por[t]["logicos_grupos"] = [{"nombre": g, "claves": v} for g, v in list(grupos.items())[:10]]
        if m.any():
            distintos = None
            if t == "elementos_pep":
                distintos = int(R[t][m].assign(_n=n[m]).groupby("_n")["proyecto"].nunique().eq(
                    R[t][m].assign(_n=n[m]).groupby("_n").size()).sum())
                por[t]["grupos_con_cada_elemento_en_un_proyecto_distinto"] = distintos
            reg.add("3.5", t, col, f"{int(m.sum())} filas en {len(grupos)} nombres que coinciden al normalizar"
                    + (f"; en {distintos} de los {len(grupos)} grupos cada elemento es de un proyecto distinto"
                       if distintos is not None else ""),
                    int(m.sum()), len(R[t]), "la misma entidad con dos códigos, o dos entidades con el mismo nombre: "
                    "deduplicar entidades no es deduplicar hechos",
                    "no se juntan: es un nombre repetido, no una entidad repetida, si cada uno es de un proyecto distinto",
                    grupos=por[t]["logicos_grupos"])
    return res


def claves_y_grano(T, R, D, dic, reg):
    """Clave, unicidad, grano documentado y grano observado de cada tabla (bloque 3.6)."""
    res = []
    for t in D:
        res.append({"tabla": t, "grano_documentado": dic[t]["que_es_una_fila"], "clave": dic[t]["clave"],
                    "clave_unica": dic[t]["clave_unica"], "clave_negocio": dic[t]["clave_negocio"],
                    "clave_negocio_unica": dic[t]["clave_negocio_unica"]})
    am = T["amortizaciones"]
    granos = am.groupby("area_amortizacion").agg(filas=("activo", "size"), activos=("activo", "nunique"),
                                                 meses_distintos=("periodo", lambda s: s.dt.month.nunique()),
                                                 primer=("periodo", "min"), ultimo=("periodo", "max"))
    detalle = {str(k): {kk: (str(vv.date()) if isinstance(vv, pd.Timestamp) else int(vv)) for kk, vv in v.items()}
               for k, v in granos.to_dict("index").items()}
    for x in res:
        if x["tabla"] == "amortizaciones":
            x["granos_observados"] = detalle
    reg.add("3.6", "amortizaciones", "area_amortizacion",
            f"dos granos en la misma tabla: área 1 en {detalle.get('1', {}).get('meses_distintos')} meses del año; "
            f"área 15 en {detalle.get('15', {}).get('meses_distintos')} mes (diciembre)",
            int(len(am)), len(am), "la contable es mensual y la fiscal anual, como dice el diccionario de la organización",
            "separar las dos áreas antes de sumar dotaciones; no mezclar contable y fiscal (reglas de negocio §10)")
    return res


def categoricas(T, R, D, dic, reg):
    """Categorías raras del diccionario (§10), formato de las categorías e instrucciones en el texto (bloque 3.7)."""
    raras, formato, instrucciones = [], [], []
    for t in D:
        n = len(R[t])
        for c in dic[t]["campos"]:
            col = c["columna"]
            if c["rol"] == "categorica" and c.get("valores"):
                for v in c["valores"]:
                    if v["frecuencia"] < PARAMETROS["rara_min"] or v["frecuencia"] / n * 100 < PARAMETROS["rara_pct"]:
                        raras.append({"tabla": t, "columna": col, "categoria": v["valor"], "filas": v["frecuencia"],
                                      "pct": round(v["frecuencia"] / n * 100, 2), "de_diccionario": True,
                                      "es_codigo_de_ausencia": v["valor"].strip().lower() in CODIGOS_TEXTO})
            if c["rol"] in ("categorica", "clave", "identificador"):
                s = R[t][col]
                s = s[s != ""]
                bordes = int((s != s.str.strip()).sum())
                variantes = s.drop_duplicates().map(lambda v: normalizar_nombre(v)).duplicated().sum()
                if bordes or variantes:
                    formato.append({"tabla": t, "columna": col, "espacios_al_borde": bordes,
                                    "variantes_mayusculas_o_tildes": int(variantes)})
            if c["rol"] == "texto_libre":
                m = R[t][col].str.contains(INSTRUCCION)
                for i in R[t].index[m]:
                    instrucciones.append({"tabla": t, "columna": col, "fila": int(i)})
    for x in formato:
        reg.add("3.7", x["tabla"], x["columna"], f"{x['espacios_al_borde']} valores con espacios al borde; "
                f"{x['variantes_mayusculas_o_tildes']} variantes de mayúsculas o tildes", None, None,
                "la misma categoría escrita de dos formas", "normalizar en la corrección")
    sin_tilde = []
    for t in D:
        for c in dic[t]["campos"]:
            if c["rol"] != "categorica":
                continue
            for mal, bien in TILDES_QUE_FALTAN.items():
                m = R[t][c["columna"]] == mal
                if m.any():
                    otras = sorted({v for v in R[t][c["columna"]].unique() if re.search(r"[áéíóú]", v)})
                    sin_tilde.append({"tabla": t, "columna": c["columna"], "valor": mal, "con_tilde": bien,
                                      "filas": int(m.sum()), "categorias_con_tilde_en_la_columna": otras})
                    reg.add("3.7", t, c["columna"], f"«{mal}» en {int(m.sum())} filas, sin la tilde de «{bien}»",
                            int(m.sum()), len(R[t]), f"la columna escribe con tilde otras categorías: {', '.join(otras[:3])}",
                            "escribirla con tilde en la corrección si se usa la columna; P-01, "
                            + CERRADAS["P-01"], decision=True)
    return raras, formato, instrucciones, sin_tilde


def fechas(T, R, D, dic, reg):
    """Mínimo, máximo, inválidas, convención y fechas futuras de cada columna de fecha (bloque 3.9)."""
    res = []
    for t in D:
        for c in dic[t]["campos"]:
            if c["rol"] != "fecha":
                continue
            col = c["columna"]
            s, texto = T[t][col], R[t][col]
            no_vacio = texto[texto != ""]
            iso = no_vacio.str.fullmatch(r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?")
            excepcion = EXCEPCION_FUTURO.get((t, col))
            futuras = s > CORTE + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            res.append({"tabla": t, "columna": col, "minimo": s.min(), "maximo": s.max(),
                        "invalidas": int(c.get("no_convierten") or 0), "vacias": int((texto == "").sum()),
                        "convencion": "aaaa-mm-dd", "demostrada": bool(iso.all()),
                        "motivo_convencion": "el año va delante con cuatro cifras: día y mes no se pueden intercambiar",
                        "horizonte": None if excepcion else FECHA_DATOS, "excepcion": excepcion,
                        "futuras": None if excepcion else int(futuras.sum()),
                        "futuras_por_anio": None if excepcion else por_anio(T, t, futuras.fillna(False))})
    return res


# =====================================================================================================================
# 7 · Bloque 3.10 · reglas de negocio, afirmaciones del diccionario de la organización y reconocimiento
# =====================================================================================================================

def comprobacion(id_, que, fuente, cifra, por_anio_=None, **extra):
    """Una comprobación con su cifra y, si la tabla tiene fecha o ejercicio, su reparto por año."""
    return {"id": id_, "que": que, "fuente": fuente, "resultado": cifra, "por_anio": por_anio_, **extra}


def reglas_de_negocio(T, R, reg, control):
    """Las reglas de negocio del plan, apartado 8: cada una medida en los datos; ninguna se aplica."""
    ex, pe, ob, am, af, cu, pr, cc = (T[t] for t in ("extracto_sap", "pedidos", "obras_solares", "amortizaciones",
                                                      "activos_fijos", "cuentas", "presupuesto", "centros_coste"))
    my, pm, cl = T["mayor_contable"], T["presupuesto_mantenimiento"], T["claves_reparto"]
    res = []
    nat = dict(zip(cu["cuenta"], cu["naturaleza"]))
    ex_nat = ex["cuenta"].map(nat)
    ex_mes = mes_de(ex["ejercicio"], ex["periodo"])
    con_cc, con_pep = R["extracto_sap"]["centro_coste"] != "", R["extracto_sap"]["elemento_pep"] != ""

    # R-01 · Un vacío no consta y no se rellena (§5): vacíos fuera de los casos normales
    a = (R["pedidos"]["fecha_recepcion"] == "") & (pe["importe_recibido"] > 0)
    b = (R["pedidos"]["fecha_factura"] == "") & (pe["importe_facturado"] > 0)
    terminada = R["obras_solares"]["fecha_fin"] != ""
    cols = ["horas_reales", "coste_mano_obra", "margen_directo"]
    c = terminada & (R["obras_solares"][cols] == "").any(axis=1)
    c2 = ~terminada & (R["obras_solares"][cols] != "").any(axis=1)
    baja = af.set_index("activo")["fecha_baja"]
    am1 = am[am["area_amortizacion"] == 1]
    mes_baja = am1["activo"].map(baja).dt.to_period("M")
    d = am1["periodo"].dt.to_period("M") > mes_baja
    res.append(comprobacion("R-01", "vacíos fuera de los casos normales", "reglas de negocio §5",
                            {"pedido_con_recibido_sin_fecha_recepcion": int(a.sum()),
                             "pedido_con_facturado_sin_fecha_factura": int(b.sum()),
                             "obra_terminada_con_horas_costes_o_margen_vacios": int(c.sum()),
                             "obra_sin_terminar_con_horas_mano_de_obra_o_margen": int(c2.sum()),
                             "dotaciones_contables_despues_del_mes_de_baja": int(d.sum())}))
    control["vacios_fuera_de_lo_normal"] = int(a.sum() + b.sum() + c.sum() + c2.sum() + d.sum())

    # R-02 · Noviembre y diciembre de 2026 sin real (§5 y D8)
    pasan = {"extracto_sap.fecha_contabilizacion": int((ex["fecha_contabilizacion"] > CORTE).sum()),
             "pedidos.fecha_pedido": int((pe["fecha_pedido"] > CORTE).sum()),
             "pedidos.fecha_recepcion": int((pe["fecha_recepcion"] > CORTE).sum()),
             "sucesos_mantenimiento.fecha_inicio": int((T["sucesos_mantenimiento"]["fecha_inicio"] >= CORTE + pd.Timedelta(days=1)).sum())}
    for t in ("actividad", "energia", "consumos", "claves_reparto", "amortizaciones", "balance_inmovilizado"):
        pasan[f"{t}.periodo"] = int((T[t]["periodo"] > CORTE).sum())
    pasan["mayor_contable.ejercicio_periodo"] = int(((my["ejercicio"] == 2026) & (my["periodo"] > 10)).sum())
    control["partidas_despues_corte"] = pasan["extracto_sap.fecha_contabilizacion"]
    control["mayor_nov_dic_2026"] = pasan["mayor_contable.ejercicio_periodo"]
    # combinaciones de centro, cuenta y mes cerrado con presupuesto distinto de cero y sin ninguna partida
    pr_mes = mes_de(pr["ejercicio"], pr["periodo"])
    cerr = pr_mes.isin(MESES_CERRADOS) & (pr["importe"] != 0)
    hay = set(zip(ex["centro_coste"], ex["cuenta"], ex_mes))
    sin = cerr & ~pd.Series([k in hay for k in zip(pr["centro_coste"], pr["cuenta"], pr_mes)], index=pr.index)
    res.append(comprobacion("R-02", "nada real después del 31/10/2026; combinaciones con presupuesto sin partidas en un mes cerrado",
                            "reglas de negocio §5 y D8", {"filas_despues_del_corte": pasan,
                                               "combinaciones_con_presupuesto_sin_partida": int(sin.sum()),
                                               "su_presupuesto": round(float(pr.loc[sin, "importe"].sum()), 2)},
                            por_anio(T, "presupuesto", sin),
                            por_cuenta={k: int(v) for k, v in pr.loc[sin, "cuenta"].value_counts().items()},
                            nota="su real es cero, no un vacío (reglas de negocio §5)"))

    # R-03 · Una partida, un solo objeto real (§3), por naturaleza de la cuenta
    obj = {}
    for n_ in ("gasto", "ingreso", "coste secundario", "balance"):
        m = ex_nat == n_
        obj[n_] = {"partidas": int(m.sum()), "con_centro_y_elemento": int((m & con_cc & con_pep).sum()),
                   "sin_ninguno": int((m & ~con_cc & ~con_pep).sum())}
    control["gasto_partidas"] = obj["gasto"]["partidas"]
    control["gasto_centro_y_pep"] = obj["gasto"]["con_centro_y_elemento"]
    control["gasto_sin_objeto"] = obj["gasto"]["sin_ninguno"]
    # en los pedidos: centro, elemento o activo, uno solo salvo el activo en curso de P2, que va con su elemento
    n_obj = sum((R["pedidos"][x] != "").astype(int) for x in ("centro_coste", "elemento_pep", "activo"))
    res.append(comprobacion("R-03", "una partida va a un solo objeto real: centro o elemento de proyecto", "reglas de negocio §3",
                            obj, por_anio(T, "extracto_sap", (ex_nat == "gasto") & ((con_cc & con_pep) | (~con_cc & ~con_pep))),
                            pedidos_por_numero_de_objetos={str(k): int(v) for k, v in n_obj.value_counts().sort_index().items()},
                            nota="en balance no se exige objeto: el inmovilizado va por activo"))

    # R-04 · Partida dentro de la validez de su centro (§5)
    desde = ex["centro_coste"].map(cc.set_index("centro_coste")["valido_desde"])
    hasta = ex["centro_coste"].map(cc.set_index("centro_coste")["valido_hasta"])
    fuera = con_cc & ((ex["fecha_contabilizacion"] < desde) | (ex["fecha_contabilizacion"] > hasta))
    control["partidas_fuera_validez_centro"] = int(fuera.sum())
    res.append(comprobacion("R-04", "partida dentro de las fechas de validez de su centro", "reglas de negocio §5",
                            int(fuera.sum()), por_anio(T, "extracto_sap", fuera)))

    # R-05 · Los gastos de contrato no pasan por pedido (§5)
    pc = pe["cuenta"].isin(CUENTAS_CONTRATO)
    xc = ex["origen"].isin(["gasto_fijo", "energia"]) & (R["extracto_sap"]["pedido"] != "")
    control["pedidos_cuentas_contrato"] = int(pc.sum())
    control["partidas_contrato_con_pedido"] = int(xc.sum())
    res.append(comprobacion("R-05", "los gastos de contrato no pasan por pedido", "reglas de negocio §5",
                            {"pedidos_en_640_642_625_628": int(pc.sum()),
                             "partidas_gasto_fijo_o_energia_con_pedido": int(xc.sum())}, por_anio(T, "pedidos", pc)))

    # R-06 · Euros y sin IVA (§6)
    iva_ex = ex["cuenta"].str.startswith("47")
    iva_my = my["cuenta"].str.startswith("47")
    control["partidas_moneda_no_eur"] = int((ex["moneda"] != "EUR").sum())
    res.append(comprobacion("R-06", "todo en euros y sin IVA", "reglas de negocio §6",
                            {"partidas_moneda_no_eur": int((ex["moneda"] != "EUR").sum()),
                             "partidas_en_cuentas_de_iva": int(iva_ex.sum()), "lineas_mayor_en_cuentas_de_iva": int(iva_my.sum())}))

    # R-07 · Fechas fuera del horizonte: en el bloque 3.9 (se cita aquí)
    res.append(comprobacion("R-07", "fechas fuera del horizonte, con las excepciones del plan", "reglas de negocio §5 y datos necesarios §3",
                            "ver el apartado Fechas"))

    # R-08 · D10: gasto en un centro y una cuenta sin presupuesto o con presupuesto cero ese año
    anual = pr.groupby(["ejercicio", "centro_coste", "cuenta"])["importe"].sum()
    g = ex[(ex_nat == "gasto") & con_cc]
    bud = pd.Series([anual.get(k, np.nan) for k in zip(g["ejercicio"], g["centro_coste"], g["cuenta"])], index=g.index)
    m10 = bud.isna() | (bud == 0)
    sel = g[m10]
    control["d10_partidas"] = int(m10.sum())
    control["d10_importe"] = round(float(sel["importe"].sum()), 2)
    det = (sel.groupby(["ejercicio", "centro_coste", "cuenta"])["importe"].agg(["size", "sum"]).reset_index()
           .rename(columns={"size": "partidas", "sum": "importe"}))
    det["importe"] = det["importe"].round(2)
    det["presupuesto"] = ["cero" if anual.get(k, None) == 0 else "sin fila"
                          for k in zip(det["ejercicio"], det["centro_coste"], det["cuenta"])]
    res.append(comprobacion("R-08", "D10: partidas de gasto en un centro y una cuenta sin presupuesto o con cero ese año",
                            "reglas D10", {"partidas": int(m10.sum()), "importe": control["d10_importe"]},
                            por_anio(T, "extracto_sap", m10.reindex(ex.index, fill_value=False)),
                            detalle=det.to_dict("records")))
    reg.add("3.10", "extracto_sap", "centro_coste", f"{int(m10.sum())} partidas, {eur(control['d10_importe'])}, en "
            f"{len(det)} combinaciones de año, centro y cuenta sin presupuesto o con presupuesto cero",
            int(m10.sum()), len(ex), "D10: punto de revisión con su responsable, no un error ni un ahorro",
            "revisar con el responsable de cada centro antes de corregir la imputación (D10)", detalle=det.to_dict("records"))

    # R-09 · D3: pedidos abiertos y antiguos
    abierto = pe["estado"] == "abierto"
    comp = pe["importe_pedido"] - pe["importe_recibido"]
    antiguo = abierto & (pe["fecha_pedido"] <= ANTIGUO)
    control["pedidos_abiertos"] = int(abierto.sum())
    control["pedidos_antiguos"] = int(antiguo.sum())
    control["comprometido_antiguos"] = round(float(comp[antiguo].sum()), 2)
    control["comprometido_abiertos"] = round(float(comp[abierto].sum()), 2)
    estado_coherente = int((abierto != (pe["importe_recibido"] < pe["importe_pedido"])).sum())
    ant = pe[antiguo].assign(comprometido=comp[antiguo], mes_pedido=mes(pe.loc[antiguo, "fecha_pedido"]))
    por_cc = ant.groupby(ant["centro_coste"].replace("", "sin centro"))["comprometido"].agg(["size", "sum"]).round(2)
    res.append(comprobacion("R-09", "D3: pedidos abiertos a 31/10/2026 y pedidos antiguos (pedidos el 30/04/2026 o antes)",
                            "reglas D3", {"abiertos": control["pedidos_abiertos"],
                                          "comprometido_abiertos": control["comprometido_abiertos"],
                                          "antiguos": control["pedidos_antiguos"],
                                          "comprometido_antiguos": control["comprometido_antiguos"],
                                          "estado_abierto_sin_recibido_menor_que_pedido": estado_coherente},
                            por_anio(T, "pedidos", antiguo),
                            antiguos_por_centro={k: {"pedidos": int(v["size"]), "comprometido": float(v["sum"])}
                                                 for k, v in por_cc.iterrows()},
                            antiguos_por_cuenta={k: int(v) for k, v in ant["cuenta"].value_counts().items()},
                            antiguos_por_mes={k: int(v) for k, v in ant["mes_pedido"].value_counts().sort_index().items()}))
    reg.add("3.10", "pedidos", "estado", f"{control['pedidos_antiguos']} pedidos abiertos pedidos el 30/04/2026 o antes, "
            f"con {eur(control['comprometido_antiguos'])} de comprometido, de {control['pedidos_abiertos']} abiertos con "
            f"{eur(control['comprometido_abiertos'])}", control["pedidos_antiguos"], len(pe),
            "D3: pedido antiguo; el dominio de estado no tiene anulado, así que no se sabe si alguno ya no se espera",
            "revisar con su responsable; no se corrigen (D3)")

    # R-10 · D14: la financiera frente a la analítica, por año y cuenta
    a14 = ex.groupby(["ejercicio", "cuenta"])["importe"].sum()
    b14 = my.groupby(["ejercicio", "cuenta"])["importe"].sum()
    cuad = pd.concat([a14.rename("extracto"), b14.rename("mayor")], axis=1).fillna(0.0)
    cuad["diferencia"] = (cuad["extracto"] - cuad["mayor"]).round(2)
    difs = cuad[cuad["diferencia"] != 0].reset_index()
    control["d14_combinaciones"] = int(len(cuad))
    control["d14_con_diferencia"] = int(len(difs))
    control["d14_suma_diferencias"] = round(float(difs["diferencia"].sum()), 2)
    control["d14_diferencias"] = sorted([{"ejercicio": int(r_["ejercicio"]), "cuenta": r_["cuenta"],
                                          "diferencia": float(r_["diferencia"])} for _, r_ in difs.iterrows()],
                                        key=lambda x: (x["cuenta"], x["ejercicio"]))
    origen_ex, origen_my = set(ex["origen"]), set(my["origen"])
    solo_mayor = my[~my["origen"].isin(origen_ex)]
    solo_ana = sorted(set(ex["cuenta"]) - set(my["cuenta"]))
    m662 = my["cuenta"] == "662"
    control["mayor_662_lineas"] = int(m662.sum())
    control["mayor_662_importe"] = round(float(my.loc[m662, "importe"].sum()), 2)
    control["mayor_lineas_por_origen"] = {k: int(v) for k, v in my["origen"].value_counts().items()}
    res.append(comprobacion("R-10", "D14: extracto menos mayor por ejercicio y cuenta, al céntimo", "reglas D14",
                            {"combinaciones": control["d14_combinaciones"], "con_diferencia": control["d14_con_diferencia"],
                             "suma_diferencias": control["d14_suma_diferencias"]},
                            {str(k): round(float(v), 2) for k, v in difs.groupby("ejercicio")["diferencia"].sum().items()},
                            diferencias=control["d14_diferencias"],
                            lineas_mayor_sin_origen_en_el_extracto={
                                f"{o} {cta}": {"lineas": int(len(g_)), "importe": round(float(g_["importe"].sum()), 2)}
                                for (o, cta), g_ in solo_mayor.groupby(["origen", "cuenta"])},
                            cuentas_solo_en_la_analitica={c_: round(float(ex.loc[ex["cuenta"] == c_, "importe"].sum()), 2)
                                                          for c_ in solo_ana},
                            nota="sin clasificar: clasificar cada diferencia en las cuatro clases de D14 es la conciliación"))
    for x in control["d14_diferencias"]:
        orig = my[(my["ejercicio"] == x["ejercicio"]) & (my["cuenta"] == x["cuenta"]) & ~my["origen"].isin(origen_ex)]
        reg.add("3.10", "mayor_contable", "importe", f"cuenta {x['cuenta']} en {x['ejercicio']}: extracto menos mayor = "
                f"{eur(x['diferencia'])}", int(((my["ejercicio"] == x["ejercicio"]) & (my["cuenta"] == x["cuenta"])).sum()),
                len(my), "diferencia entre la financiera y la analítica (D14), sin clasificar; líneas del mayor sin "
                f"origen en el extracto: {', '.join(sorted(set(orig['origen']))) or 'ninguna'}",
                "clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase",
                ejercicio=x["ejercicio"], cuenta=x["cuenta"], importe=x["diferencia"])

    # R-11 · D16: las tres partes del presupuesto de mantenimiento suman la 602 de MANT de cada mes
    s16 = pm.groupby(["ejercicio", "periodo"])["importe"].sum().round(2)
    b16 = pr[(pr["centro_coste"] == "MANT") & (pr["cuenta"] == "602")].groupby(["ejercicio", "periodo"])["importe"].sum().round(2)
    c16 = pd.concat([s16.rename("partes"), b16.rename("presupuesto")], axis=1)
    desc = c16["partes"].isna() | c16["presupuesto"].isna() | ((c16["partes"] - c16["presupuesto"]).abs() > 0.005)
    control["d16_meses"] = int(len(c16))
    control["d16_descuadrados"] = int(desc.sum())
    reparto_16 = pm.pivot_table(index=["ejercicio", "periodo"], columns="clase", values="importe", aggfunc="sum")
    pct16 = (reparto_16.div(reparto_16.sum(axis=1), axis=0) * 100).round(2)
    res.append(comprobacion("R-11", "D16: correctivo, preventivo y resto suman el presupuesto de la 602 de mantenimiento",
                            "reglas D16", {"meses": control["d16_meses"], "descuadrados": control["d16_descuadrados"]},
                            reparto_pct_min={k: float(v) for k, v in pct16.min().items()},
                            reparto_pct_max={k: float(v) for k, v in pct16.max().items()},
                            nota="D16 fija preventivo 42 %, correctivo 35 % y resto lo que queda"))

    # R-12 · D5: el reparto solo va de auxiliar a principal y las cuatro partes de cada emisor y mes suman 1
    emis = sorted(cl["centro_emisor"].unique())
    rec_emisor = cl["centro_receptor"].isin(EMISORES)
    sumas = cl.groupby(["centro_emisor", "periodo"])["porcentaje"].sum().round(4)
    control["d5_emisores"] = emis
    control["d5_emisor_como_receptor"] = int(rec_emisor.sum())
    control["d5_grupos_no_suman_1"] = int((sumas != 1).sum())
    res.append(comprobacion("R-12", "D5: ningún auxiliar reparte a otro auxiliar; las cuatro partes suman 1", "reglas D5",
                            {"emisores": emis, "receptores": sorted(cl["centro_receptor"].unique()),
                             "filas_con_un_emisor_como_receptor": control["d5_emisor_como_receptor"],
                             "grupos_emisor_mes": int(len(sumas)), "grupos_que_no_suman_1": control["d5_grupos_no_suman_1"],
                             "bases_por_emisor": {e: sorted(cl.loc[cl["centro_emisor"] == e, "base"].unique()) for e in emis}},
                            por_anio(T, "claves_reparto", rec_emisor)))
    return res


def afirmaciones_organizacion(T, R, reg):
    """Las afirmaciones del diccionario de la organización que unen dos tablas o llevan una fórmula (plan, apartado 8)."""
    ex, en, co, su, ob, am, af, pe, ac = (T[t] for t in ("extracto_sap", "energia", "consumos", "sucesos_mantenimiento",
                                                          "obras_solares", "amortizaciones", "activos_fijos", "pedidos",
                                                          "actividad"))
    res = []
    ex_mes = mes_de(ex["ejercicio"], ex["periodo"])

    # A-01 · el importe de los consumos es la 602 de ese centro y mes en el extracto
    m602 = ex["cuenta"] == "602"
    p602 = ex[m602].groupby([ex.loc[m602, "centro_coste"], ex_mes[m602]])["importe"].sum()
    v = pd.Series([p602.get(k, 0.0) for k in zip(co["centro_coste"], mes(co["periodo"]))], index=co.index)
    dif = (co["importe"] - v).round(2)
    res.append(comprobacion("A-01", "consumos.importe es la 602 de ese centro y mes en el extracto",
                            "diccionario de la organización, consumos", {"filas": int(len(co)), "distintas": int((dif != 0).sum()),
                                                                         "suma_diferencias": round(float(dif.sum()), 2)},
                            por_anio(T, "consumos", dif != 0)))

    # A-02 · energía: importe = kwh × precio y es la partida de la 628 de ese centro y mes
    f = (en["kwh"] * en["precio_kwh"]).round(2)
    d1 = (en["importe"] - f).abs() > 0.005
    m628 = (ex["cuenta"] == "628") & (ex["origen"] == "energia")
    e628 = ex[m628].groupby([ex.loc[m628, "centro_coste"], ex_mes[m628]])["importe"].sum()
    v = pd.Series([e628.get(k, np.nan) for k in zip(en["centro_coste"], mes(en["periodo"]))], index=en.index)
    d2 = v.isna() | ((en["importe"] - v).abs() > 0.005)
    res.append(comprobacion("A-02", "energia.importe = kwh × precio_kwh y es la partida de la 628 (origen energía) del centro y mes",
                            "diccionario de la organización, energia",
                            {"filas": int(len(en)), "formula_distinta": int(d1.sum()), "sin_partida_o_distinta": int(d2.sum())},
                            por_anio(T, "energia", d1 | d2)))

    # A-03 · pérdida de producción = t_dia × horas ÷ 24 × ley de cabeza × recuperación del mes × 8.800,96
    fl = ac[ac["centro_coste"] == "FLOT"]
    ley = fl[fl["medida"] == "ley_cabeza"].set_index(mes(fl.loc[fl["medida"] == "ley_cabeza", "periodo"]))["cantidad"]
    rec = fl[fl["medida"] == "recuperacion"].set_index(mes(fl.loc[fl["medida"] == "recuperacion", "periodo"]))["cantidad"]
    m_ = mes(su["fecha_inicio"])
    f = (su["t_dia_equipo"] * su["horas_paradas"] / 24 * m_.map(ley) * m_.map(rec) * PRECIO_COBRE).round(2)
    d = (su["perdida_produccion"] - f).abs()
    res.append(comprobacion("A-03", "perdida_produccion = t_dia_equipo × horas ÷ 24 × ley de cabeza × recuperación del mes × 8.800,96",
                            "diccionario de la organización, sucesos_mantenimiento",
                            {"filas": int(len(su)), "distintas_mas_de_un_centimo": int((d > 0.015).sum()),
                             "distintas_mas_de_un_euro": int((d > 1).sum()), "mayor_diferencia": round(float(d.max()), 2)},
                            por_anio(T, "sucesos_mantenimiento", d > 0.015)))

    # A-04 · las ocho fórmulas de las obras
    term = ob["fecha_fin"].notna()
    form = {
        "kw": (ob["paneles"] * ob["w_panel"] / 1000).round(4),
        "importe": (ob["precio_kw"] * ob["kw"] * (1 - ob["descuento"])).round(2),
        "dias": np.ceil((ob["kw"] / 3.5).round(6)),
        "operarios": np.where(ob["kw"] <= 6, 2.0, 3.0),
        "horas_reales": ob["dias"] * ob["operarios"] * 8,
        "coste_mano_obra": (ob["horas_reales"] * ob["coste_hora"]).round(2),
        "coste_materiales": (ob["paneles"] * ob["w_panel"] * 0.12 + 400 + 80 * ob["kw"] + 109 * ob["kw"] + 400).round(2),
        "margen_directo": (ob["importe"] - ob["coste_mano_obra"] - ob["coste_materiales"]).round(2),
    }
    detalle = {}
    for c, f in form.items():
        tol = 0.00005 if c == "kw" else 0.005
        aplica = term if c in ("horas_reales", "coste_mano_obra", "margen_directo") else pd.Series(True, index=ob.index)
        mal = aplica & ((ob[c] - f).abs() > tol)
        detalle[c] = {"filas_que_aplica": int(aplica.sum()), "distintas": int(mal.sum()),
                      "mayor_diferencia": round(float((ob.loc[mal, c] - f[mal]).abs().max()), 4) if mal.any() else 0.0,
                      "por_anio": por_anio(T, "obras_solares", mal)}
        if mal.any():
            extra = {"obras": [int(v) for v in ob.loc[mal, "id_obra"]]}
            if c == "importe":
                # el producto exacto, con los textos del fichero: si acaba en medio céntimo, la diferencia es de redondeo
                exacto = [Decimal(p) * Decimal(k) * (1 - Decimal(d)) * 100 for p, k, d in
                          zip(R["obras_solares"].loc[mal, "precio_kw"], R["obras_solares"].loc[mal, "kw"],
                              R["obras_solares"].loc[mal, "descuento"])]
                extra["en_medio_centimo"] = sum(1 for v in exacto if v % 1 == Decimal("0.5"))
                extra["lectura_abierta"] = {
                    "pregunta": "¿Qué importe vale en las obras cuyo precio por kilovatio por potencia acaba en medio "
                                "céntimo: el del fichero, redondeado hacia abajo, o el de la fórmula con medio céntimo hacia arriba?",
                    "opciones": ["el del fichero, que es el que se cobró", "el de la fórmula del diccionario de la organización"]}
            reg.add("3.10", "obras_solares", c, f"{int(mal.sum())} obras no cumplen la fórmula del diccionario de la "
                    f"organización; mayor diferencia {num(detalle[c]['mayor_diferencia'], 2)}", int(mal.sum()), len(ob),
                    "comprobaciones §12: la fórmula escrita no da el valor del dato",
                    "preguntar a control de gestión qué valor vale; la corrección mide si cambia alguna respuesta", **extra)
    res.append(comprobacion("A-04", "las ocho fórmulas de las obras: kW, importe, días, operarios, horas reales, mano de obra, "
                            "materiales y margen", "diccionario de la organización, obras_solares", detalle))

    # A-05 · amortización fiscal: la de un año no pasa del máximo de la tabla; la acumulada no pasa de la contable
    fis = am[am["area_amortizacion"] == 15].copy()
    con = am[am["area_amortizacion"] == 1]
    a = af.set_index("activo")
    anio_f = fis["periodo"].dt.year
    alta = fis["activo"].map(a["fecha_alta"])
    baja = fis["activo"].map(a["fecha_baja"])
    # meses del año desde el siguiente al de alta (D11) hasta el de baja incluido: cota superior de los meses
    ini = np.maximum((alta.dt.year * 12 + alta.dt.month + 1), anio_f * 12 + 1)
    fin = np.minimum(baja.dt.year.fillna(9999) * 12 + baja.dt.month.fillna(12), anio_f * 12 + 12)
    meses_ = (fin - ini + 1).clip(lower=0)
    maximo = (fis["activo"].map(a["coste"]) * fis["activo"].map(a["coef_fiscal_max"]) * meses_ / 12).round(2)
    pasa = fis["dotacion"] > maximo + 0.01
    ultima_con = con.sort_values("periodo").groupby("activo")
    acum_con = []
    for act, per in zip(fis["activo"], fis["periodo"]):
        g_ = con[(con["activo"] == act) & (con["periodo"] <= per)]
        acum_con.append(g_.sort_values("periodo")["acumulada"].iloc[-1] if len(g_) else a.loc[act, "acumulada_inicial"])
    acum_con = pd.Series(acum_con, index=fis.index)
    pasa2 = fis["acumulada"] > acum_con + 0.01
    del ultima_con
    res.append(comprobacion("A-05", "fiscal del año ≤ coste × coef_fiscal_max × meses ÷ 12; fiscal acumulada ≤ contable acumulada",
                            "diccionario de la organización, amortizaciones (Ley 27/2014, art. 12.1.a y 11.3.1.º)",
                            {"filas_fiscales": int(len(fis)), "dotacion_fiscal_por_encima_del_maximo": int(pasa.sum()),
                             "acumulada_fiscal_por_encima_de_la_contable": int(pasa2.sum())},
                            {str(k): int(v) for k, v in anio_f[pasa | pasa2].value_counts().sort_index().items()},
                            nota="los meses se cuentan desde el siguiente al de alta hasta el de baja incluido; D11 no fija "
                                 "aún el mes de baja, así que el máximo es una cota superior"))
    for c_, m_ in (("dotacion", pasa), ("acumulada", pasa2)):
        if m_.any():
            reg.add("3.10", "amortizaciones", c_, f"{int(m_.sum())} filas fiscales por encima de su límite", int(m_.sum()),
                    len(am), "el diccionario de la organización dice que no pasa nunca", "preguntar a control de gestión")

    # A-06 · lo recibido de cada pedido es su partida del extracto
    rec_ex = ex[R["extracto_sap"]["pedido"] != ""].groupby("pedido")["importe"].sum()
    v = pe["pedido"].map(rec_ex).fillna(0.0)
    d = (pe["importe_recibido"] - v).round(2)
    res.append(comprobacion("A-06", "importe_recibido de cada pedido = la suma de sus partidas del extracto",
                            "diccionario de la organización, pedidos", {"pedidos": int(len(pe)), "distintos": int((d != 0).sum()),
                                                                        "suma_diferencias": round(float(d.sum()), 2),
                                                                        "recibido_sin_partida": int(((pe["importe_recibido"] > 0) & ~pe["pedido"].isin(rec_ex.index)).sum())},
                            por_anio(T, "pedidos", d != 0)))

    # A-07 · las horas de montaje cargadas a las obras y abonadas a montaje suman cero
    h = ex[ex["cuenta"] == "sec_horas_montaje"]
    por_mes_h = h.groupby(mes_de(h["ejercicio"], h["periodo"]))["importe"].sum().round(2)
    res.append(comprobacion("A-07", "las horas de montaje (sec_horas_montaje) suman cero", "README y diccionario de la organización",
                            {"partidas": int(len(h)), "suma": round(float(h["importe"].sum()), 2),
                             "meses_que_no_suman_cero": int((por_mes_h != 0).sum())},
                            {str(k): round(float(v), 2) for k, v in h.groupby("ejercicio")["importe"].sum().round(2).items()}))
    # cada afirmación que los datos no cumplen va a problemas con su cifra (A-04 y A-05 ya van arriba, por columna)
    donde = {"A-01": ("consumos", "importe", ["distintas"]), "A-02": ("energia", "importe", ["formula_distinta", "sin_partida_o_distinta"]),
             "A-03": ("sucesos_mantenimiento", "perdida_produccion", ["distintas_mas_de_un_centimo"]),
             "A-06": ("pedidos", "importe_recibido", ["distintos", "recibido_sin_partida"]),
             "A-07": ("extracto_sap", "importe", ["meses_que_no_suman_cero"])}
    for x in res:
        if x["id"] not in donde:
            continue
        t, c, claves = donde[x["id"]]
        malos = {k: x["resultado"][k] for k in claves if x["resultado"][k]}
        if malos or (x["id"] == "A-07" and x["resultado"]["suma"] != 0):
            texto = "; ".join(f"{k.replace('_', ' ')} {v}" for k, v in malos.items()) or f"suma {x['resultado']['suma']}"
            reg.add("3.10", t, c, f"{x['id']}: {texto}", max(malos.values()) if malos else None, len(T[t]),
                    f"{x['que']}: los datos no cumplen la afirmación del diccionario de la organización",
                    "preguntar a control de gestión; la corrección mide si cambia alguna respuesta")
    return res


def lo_esperable(T, reg):
    """Rangos de «Lo esperable» (reglas de negocio §7) sobre columnas de origen: lo que cae fuera se pregunta, nunca se quita."""
    ac, ob, cli = T["actividad"], T["obras_solares"], T["clientes"]
    res = []
    # toneladas tratadas al mes
    tt = ac[(ac["medida"] == "toneladas_tratadas") & ac["centro_coste"].isin(CENTROS_TRATAN)].copy()
    tt["agosto"] = tt["periodo"].dt.month == 8
    normal = tt[~tt["agosto"]]
    fuera = normal[(normal["cantidad"] < TONELADAS["rango"][0]) | (normal["cantidad"] > TONELADAS["rango"][1])]
    sosp = normal[(normal["cantidad"] < TONELADAS["sospecha"][0]) | (normal["cantidad"] > TONELADAS["sospecha"][1])]
    ago = tt[tt["agosto"]]
    minimo_normal = normal.groupby([normal["centro_coste"], normal["periodo"].dt.year])["cantidad"].min()
    sin_parada = [r_ for _, r_ in ago.iterrows() if r_["cantidad"] >= minimo_normal.get((r_["centro_coste"], r_["periodo"].year), np.inf)]
    res.append({"fila": "toneladas tratadas al mes", "tabla": "actividad", "columna": "actividad.cantidad (toneladas_tratadas)",
                "rango": TONELADAS["rango"], "sospecha": TONELADAS["sospecha"], "filas_medidas": int(len(normal)),
                "fuera_del_rango": int(len(fuera)), "fuera_de_la_sospecha": int(len(sosp)),
                "agostos_sin_bajada": len(sin_parada), "minimo": float(normal["cantidad"].min()),
                "maximo": float(normal["cantidad"].max()), "fuera_total": int(len(fuera) + len(sin_parada)),
                "fuera_por_centro": {k: int(v) for k, v in fuera["centro_coste"].value_counts().items()},
                "por_anio": {str(k): int(v) for k, v in fuera["periodo"].dt.year.value_counts().sort_index().items()}})
    # toneladas distintas entre trituración, molienda y flotación
    piv = tt.pivot_table(index="periodo", columns="centro_coste", values="cantidad")
    pares = {}
    for a_, b_ in (("TRIT", "MOLI"), ("MOLI", "FLOT"), ("TRIT", "FLOT")):
        dif = (piv[a_] - piv[b_]).round(4)
        pct = (dif / piv[a_] * 100)
        pares[f"{a_}-{b_}"] = {"meses": int(len(dif)), "meses_distintos": int((dif != 0).sum()),
                               "mayor_diferencia_t": round(float(dif.abs().max()), 4),
                               "mayor_diferencia_pct": round(float(pct.abs().max()), 4),
                               "diferencia_media_t": round(float(dif.mean()), 4)}
    res.append({"fila": "toneladas tratadas al mes", "tabla": "actividad",
                "columna": "toneladas distintas entre trituración, molienda y flotación", "pares": pares,
                "fuera_total": max(p["meses_distintos"] for p in pares.values())})
    # leyes y recuperación de flotación
    for medida, cfg in ESPERABLE_ACTIVIDAD.items():
        s = ac.loc[ac["medida"] == medida]
        fu = s[(s["cantidad"] < cfg["rango"][0]) | (s["cantidad"] > cfg["rango"][1])]
        so = s[(s["cantidad"] < cfg["sospecha"][0]) | (s["cantidad"] > cfg["sospecha"][1])]
        res.append({"fila": cfg["fila"], "tabla": "actividad", "columna": f"actividad.cantidad ({medida})", "rango": cfg["rango"],
                    "sospecha": cfg["sospecha"], "filas_medidas": int(len(s)), "fuera_del_rango": int(len(fu)),
                    "fuera_de_la_sospecha": int(len(so)), "valores_distintos": int(s["cantidad"].nunique()),
                    "la_misma_todos_los_meses": bool(s["cantidad"].nunique() == 1),
                    "fuera_total": int(len(fu)) + int(s["cantidad"].nunique() == 1),
                    "minimo": float(s["cantidad"].min()), "maximo": float(s["cantidad"].max()),
                    "por_anio": {str(k): int(v) for k, v in fu["periodo"].dt.year.value_counts().sort_index().items()}})
    # obras: potencia, precio por kW y horas de montaje
    tipo = ob["cliente"].map(cli.set_index("cliente")["tipo_cliente"])
    viv = tipo == "particular"
    term = ob["fecha_fin"].notna()
    kw = ob["kw"]
    m_kw = (viv & ((kw < 3) | (kw > 10))) | (kw > ESPERABLE_OBRAS["kw_sospecha"]) | (term & kw.isna())
    res.append({"fila": "potencia de una obra solar", "tabla": "obras_solares", "columna": "obras_solares.kw",
                "rango": ESPERABLE_OBRAS["kw_vivienda"], "filas_medidas": int(viv.sum()),
                "fuera_del_rango": int((viv & ((kw < 3) | (kw > 10))).sum()),
                "fuera_de_la_sospecha": int((kw > ESPERABLE_OBRAS["kw_sospecha"]).sum()),
                "terminadas_sin_potencia": int((term & kw.isna()).sum()), "fuera_total": int(m_kw.sum()),
                "minimo": float(kw.min()), "maximo": float(kw.max()),
                "nota": "el rango de 3 a 10 kW es de vivienda: se mide en las obras de clientes particulares",
                "por_anio": por_anio(T, "obras_solares", m_kw)})
    pk = ob["precio_kw"]
    m_pk = (pk < 1000) | (pk > 1400)
    res.append({"fila": "precio por kilovatio de una obra", "tabla": "obras_solares", "columna": "obras_solares.precio_kw",
                "rango": ESPERABLE_OBRAS["precio_kw"], "sospecha": ESPERABLE_OBRAS["precio_kw_sospecha"],
                "filas_medidas": int(len(ob)), "fuera_del_rango": int(m_pk.sum()),
                "fuera_de_la_sospecha": int(((pk < 800) | (pk > 1600)).sum()), "fuera_total": int(m_pk.sum()),
                "minimo": float(pk.min()), "maximo": float(pk.max()), "por_anio": por_anio(T, "obras_solares", m_pk)})
    hk = ob["horas_reales"] / ob["kw"]
    m_hk = term & ((hk < 4) | (hk > 12))
    m_hv = term & viv & ((ob["horas_reales"] < 20) | (ob["horas_reales"] > 80))
    m_h0 = term & (ob["horas_reales"] == 0)
    m_h = m_hk | m_hv | m_h0
    res.append({"fila": "horas de montaje de una obra", "tabla": "obras_solares",
                "columna": "obras_solares.horas_reales (obras terminadas)",
                "rango": {"horas_vivienda": ESPERABLE_OBRAS["horas_vivienda"], "horas_por_kw": ESPERABLE_OBRAS["horas_kw"]},
                "filas_medidas": int(term.sum()), "fuera_horas_por_kw": int(m_hk.sum()),
                "fuera_horas_vivienda": int(m_hv.sum()),
                "fuera_de_la_sospecha": int((term & (hk > ESPERABLE_OBRAS["horas_kw_sospecha"])).sum()),
                "terminadas_con_cero_horas": int(m_h0.sum()), "fuera_total": int(m_h.sum()),
                "minimo_horas_por_kw": round(float(hk[term].min()), 4), "maximo_horas_por_kw": round(float(hk[term].max()), 4),
                "por_anio": por_anio(T, "obras_solares", m_h)})
    for x in res:
        if not x["fuera_total"]:
            continue
        if "pares" in x:
            texto = "; ".join(f"{k}: {p['meses_distintos']} de {p['meses']} meses distintos, hasta {num(p['mayor_diferencia_t'], 0)} t "
                              f"({num(p['mayor_diferencia_pct'], 1)} %)" for k, p in x["pares"].items())
        else:
            texto = "; ".join(f"{k.replace('_', ' ')} {', '.join(f'{a} {b}' for a, b in v.items()) if isinstance(v, dict) else v}" for k, v in x.items()
                              if k.startswith(("fuera_", "agostos", "terminadas", "la_misma")) and k != "fuera_total" and v)
        reg.add("3.10", x["tabla"], x["columna"].replace(x["tabla"] + ".", ""), texto, x["fuera_total"], len(T[x["tabla"]]),
                f"fuera de «Lo esperable», fila «{x['fila']}» (reglas de negocio §7)", ACCION_ESPERABLE, fila_esperable=x["fila"],
                por_anio=x.get("por_anio"))
    return res


def reconocimiento(T, R, reg, control):
    """Lo que el reconocimiento dejó para este paso (plan, apartado 9), con su medida."""
    cl, pr, ex, my, ob, pe = (T[t] for t in ("claves_reparto", "presupuesto", "extracto_sap", "mayor_contable",
                                              "obras_solares", "pedidos"))
    res = []
    # RK-01 · porcentajes de ±0,0001 con cantidad cero en la clave de mantenimiento (P-02, cerrada)
    neg = cl["porcentaje"] < 0
    cero = (cl["cantidad"] == 0) & (cl["porcentaje"] != 0)
    sumas = cl.groupby(["centro_emisor", "periodo"])["porcentaje"].sum().round(4)
    filas = cl[neg | cero].assign(mes=mes(cl.loc[neg | cero, "periodo"]))
    filas["suma_emisor_mes"] = [float(sumas[(e, p)]) for e, p in zip(filas["centro_emisor"], filas["periodo"])]
    det = filas[["mes", "centro_emisor", "centro_receptor", "cantidad", "porcentaje", "suma_emisor_mes"]].to_dict("records")
    control["claves_porcentaje_negativo"] = int(neg.sum())
    control["claves_cantidad_cero_porcentaje_no_cero"] = int(cero.sum())
    res.append(comprobacion("RK-01", "porcentajes negativos y cantidades cero con porcentaje distinto de cero en las claves",
                            "reconocimiento; pregunta P-02", {"negativos": int(neg.sum()), "cantidad_cero_con_porcentaje": int(cero.sum())},
                            por_anio(T, "claves_reparto", neg | cero), detalle=det))
    reg.add("3.10", "claves_reparto", "porcentaje", f"{int(neg.sum())} porcentajes de −0,0001 y "
            f"{int(cero.sum()) - int(neg.sum())} de +0,0001, todos con cantidad cero", int(cero.sum()), len(cl),
            "P-02, " + CERRADAS["P-02"], "ponerlos a cero en la corrección", decision=True, detalle=det)

    # RK-02 · presupuesto a cero de la amortización de montaje
    mo = (pr["centro_coste"] == "MONT") & (pr["cuenta"] == "681")
    meses_mo = {a_: sorted(pr.loc[mo & (pr["ejercicio"] == a_), "periodo"].astype(int).tolist()) for a_ in range(2023, 2027)}
    xm = ex[(ex["centro_coste"] == "MONT") & (ex["cuenta"] == "681")]
    res.append(comprobacion("RK-02", "presupuesto de MONT y 681: filas a cero, meses sin fila y partidas de esa combinación",
                            "reconocimiento; reglas D10",
                            {"filas_a_cero": int((mo & (pr["importe"] == 0)).sum()),
                             "meses_con_fila_por_anio": {str(k): len(v) for k, v in meses_mo.items()},
                             "meses_a_cero": mes_de(pr.loc[mo & (pr["importe"] == 0), "ejercicio"],
                                                     pr.loc[mo & (pr["importe"] == 0), "periodo"]).tolist(),
                             "partidas_por_anio": {str(k): {"partidas": int(len(g_)), "importe": round(float(g_["importe"].sum()), 2)}
                                                   for k, g_ in xm.groupby("ejercicio")},
                             "presupuesto_por_anio": {str(k): round(float(v), 2) for k, v in
                                                      pr[mo].groupby("ejercicio")["importe"].sum().items()}}))
    reg.add("3.10", "presupuesto", "importe", f"MONT y 681: {int((mo & (pr['importe'] == 0)).sum())} meses a cero en 2024 "
            f"y {12 - len(meses_mo[2025])} meses sin fila en 2025", int((mo & (pr["importe"] == 0)).sum()), len(pr),
            "D10 ya dice cómo se trata: punto de revisión", "revisar con el responsable de montaje (D10)")

    # RK-03 · 662 del mayor, fuera del maestro de cuentas
    m = my["cuenta"] == "662"
    res.append(comprobacion("RK-03", "líneas del mayor en la 662, que no está en el maestro de cuentas", "reconocimiento; reglas D14",
                            {"lineas": int(m.sum()), "importe": round(float(my.loc[m, "importe"].sum()), 2),
                             "origenes": sorted(my.loc[m, "origen"].unique()), "texto": sorted(my.loc[m, "texto"].unique())},
                            suma_por_anio(T, "mayor_contable", m, "importe")))
    reg.add("3.11", "mayor_contable", "cuenta", f"la 662 tiene {int(m.sum())} líneas y {eur(my.loc[m, 'importe'].sum())} "
            "en el mayor y no está en el maestro de cuentas", int(m.sum()), len(my),
            "D14: una cuenta del mayor fuera del maestro no es un error por sí sola", "clasificarla en la conciliación (D14)")

    # RK-04 · la factura sin pedido de una bomba nueva cargada a reparaciones
    fd = my[my["origen"] == "factura_directa"]
    bomba = fd[fd["texto"].str.contains("bomba", case=False)]
    detalle = []
    for _, b in bomba.iterrows():
        pareja = ex[(ex["ejercicio"] == b["ejercicio"]) & ((ex["importe"] - b["importe"]).abs() < 0.005)]
        detalle.append({"ejercicio": int(b["ejercicio"]), "periodo": int(b["periodo"]), "cuenta": b["cuenta"],
                        "importe": float(b["importe"]), "texto": b["texto"], "partidas_con_el_mismo_importe_ese_año": int(len(pareja))})
    res.append(comprobacion("RK-04", "la factura sin pedido de una bomba nueva", "reconocimiento; reglas D14", detalle))

    # RK-05 · obras sin terminar con coste de materiales: con y sin partida de la 602 en el extracto (P-03, cerrada)
    sin_term = ob["fecha_fin"].isna()
    peps = set(ob.loc[sin_term, "elemento_pep"])
    con_602 = set(ex.loc[(ex["cuenta"] == "602") & ex["elemento_pep"].isin(peps), "elemento_pep"])
    con_alguna = set(ex.loc[ex["elemento_pep"].isin(peps), "elemento_pep"])
    res.append(comprobacion("RK-05", "obras sin terminar con coste de materiales: con partida de la 602 en el extracto y sin ella",
                            "reconocimiento; pregunta P-03",
                            {"sin_terminar": int(sin_term.sum()), "con_coste_materiales": int((sin_term & ob["coste_materiales"].notna()).sum()),
                             "con_partida_602": len(con_602), "sin_partida_602": len(peps - con_602),
                             "con_alguna_partida": len(con_alguna),
                             "coste_materiales_sin_terminar": round(float(ob.loc[sin_term, "coste_materiales"].sum()), 2)},
                            por_anio(T, "obras_solares", sin_term)))
    reg.add("3.4", "obras_solares", "coste_materiales", f"{int(sin_term.sum())} obras sin terminar traen coste de materiales; "
            f"{len(con_602)} con partida de la 602 en el extracto", int(sin_term.sum()), len(ob),
            "P-03, " + CERRADAS["P-03"], "ninguna: no entran en el margen ni en las horas (reglas de negocio §7, población)", decision=True)
    control["obras_sin_fecha_fin"] = int(sin_term.sum())

    # RK-06 · fechas de inicio del montaje de las obras sin terminar, después del corte
    fut = ob["fecha_inicio"] > CORTE
    res.append(comprobacion("RK-06", "obras con inicio del montaje después del 31/10/2026 y si son las mismas sin fecha_fin",
                            "plan, apartado 6", {"inicio_despues_del_corte": int(fut.sum()),
                                                 "mismas_que_sin_fecha_fin": bool((fut == sin_term).all()),
                                                 "ultimo_inicio": ob.loc[fut, "fecha_inicio"].max(),
                                                 "ventas": sorted(mes(ob.loc[fut, "fecha_venta"]).unique())},
                            por_anio(T, "obras_solares", fut)))
    reg.add("3.9", "obras_solares", "fecha_inicio", f"{int(fut.sum())} obras con el inicio del montaje después del "
            f"31/10/2026, hasta el {ob.loc[fut, 'fecha_inicio'].max().date()}", int(fut.sum()), len(ob),
            "fecha futura que las excepciones del plan no cubren: es la fecha prevista de una obra vendida y sin terminar",
            "preguntar a control de gestión si es la fecha prevista; no se quita")
    return res


def reglas_candidatas(T, R):
    """Las doce reglas candidatas del plan (apartado 11): se cuentan y quedan sin aprobar."""
    pe, ob, af, am, ex, py, bi, su, cl = (T[t] for t in ("pedidos", "obras_solares", "activos_fijos", "amortizaciones",
                                                          "extracto_sap", "proyectos", "balance_inmovilizado",
                                                          "sucesos_mantenimiento", "claves_reparto"))
    am1 = am.sort_values(["activo", "area_amortizacion", "periodo"])
    baja_acum = am1.groupby(["activo", "area_amortizacion"])["acumulada"].diff() < -0.005
    rc = [
        ("RC-01", "pedidos", ["fecha_recepcion", "fecha_pedido"], "la fecha de recepción no va antes de la fecha de pedido",
         pe["fecha_recepcion"] < pe["fecha_pedido"]),
        ("RC-02", "pedidos", ["fecha_factura", "fecha_recepcion"], "la fecha de factura no va antes de la de recepción",
         pe["fecha_factura"] < pe["fecha_recepcion"]),
        ("RC-03", "pedidos", ["importe_recibido", "importe_pedido", "importe_facturado"],
         "lo recibido no pasa de lo pedido y lo facturado no pasa de lo recibido",
         (pe["importe_recibido"] > pe["importe_pedido"] + 0.005) | (pe["importe_facturado"] > pe["importe_recibido"] + 0.005)),
        ("RC-04", "pedidos", ["importe_pedido"], "el importe pedido es mayor que cero", pe["importe_pedido"] <= 0),
        ("RC-05", "obras_solares", ["fecha_venta", "fecha_inicio", "fecha_fin"],
         "la venta va antes del inicio del montaje y el inicio antes del fin",
         (ob["fecha_venta"] > ob["fecha_inicio"]) | (ob["fecha_inicio"] > ob["fecha_fin"])),
        ("RC-06", "activos_fijos", ["fecha_baja", "fecha_alta", "acumulada_inicial", "coste"],
         "la baja no va antes del alta; la acumulada inicial no pasa del coste",
         (af["fecha_baja"] < af["fecha_alta"]) | (af["acumulada_inicial"] > af["coste"] + 0.005)),
        ("RC-07", "amortizaciones", ["acumulada"], "la acumulada de un activo no baja de un periodo al siguiente dentro de su área",
         baja_acum.reindex(am.index, fill_value=False)),
        ("RC-08", "extracto_sap", ["ejercicio", "periodo", "fecha_contabilizacion"],
         "ejercicio y periodo son el año y el mes de fecha_contabilizacion",
         (ex["ejercicio"] != ex["fecha_contabilizacion"].dt.year) | (ex["periodo"] != ex["fecha_contabilizacion"].dt.month)),
        ("RC-09", "proyectos", ["fecha_inicio", "fecha_fin_prevista", "fecha_fin_real"],
         "el inicio va antes del fin previsto y del fin real",
         (py["fecha_inicio"] > py["fecha_fin_prevista"]) | (py["fecha_inicio"] > py["fecha_fin_real"])),
        ("RC-10", "balance_inmovilizado", ["amortizacion_acumulada", "inmovilizado_bruto"],
         "la amortización acumulada no pasa del inmovilizado bruto", bi["amortizacion_acumulada"] > bi["inmovilizado_bruto"]),
        ("RC-11", "sucesos_mantenimiento", ["horas_paradas"], "las horas de parada son mayores que cero", su["horas_paradas"] <= 0),
        ("RC-12", "claves_reparto", ["cantidad", "porcentaje"], "una cantidad cero lleva porcentaje cero",
         (cl["cantidad"] == 0) & (cl["porcentaje"] != 0)),
    ]
    res = []
    for id_, t, cols, regla, m in rc:
        m = m.fillna(False).astype(bool)
        res.append({"id": id_, "tabla": t, "columnas": cols, "regla": regla, "filas_que_incumplen": int(m.sum()),
                    "por_anio": por_anio(T, t, m), "aprobada": False})
    return res


# =====================================================================================================================
# 8 · Bloque 3.11 · cruces entre tablas
# =====================================================================================================================

# (izquierda, columna, derecha, columna, cardinalidad, supuesta, magnitud izquierda, magnitud derecha, reconocimiento)
# reconocimiento: (sin pareja de la izquierda en la derecha, sin pareja de la derecha en la izquierda), del plan §10
RELACIONES = [
    ("extracto_sap", "cuenta", "cuentas", "cuenta", "N:1", False, "importe", None, (0, 1)),
    ("extracto_sap", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe", None, (0, 0)),
    ("extracto_sap", "elemento_pep", "elementos_pep", "elemento_pep", "N:1", False, "importe", "presupuesto", (0, 15)),
    ("extracto_sap", "proyecto", "proyectos", "proyecto", "N:1", False, "importe", "importe_aprobado", (0, 1)),
    ("extracto_sap", "activo", "activos_fijos", "activo", "N:1", False, "importe", "coste", (0, 0)),
    ("extracto_sap", "pedido", "pedidos", "pedido", "N:1", False, "importe", "importe_pedido", (0, 73)),
    ("extracto_sap", "pedido_venta", "obras_solares", "pedido_venta", "N:1", True, "importe", "importe", (0, 13)),
    ("mayor_contable", "cuenta", "cuentas", "cuenta", "N:1", True, "importe", None, (1, 2)),
    ("presupuesto", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe", None, (0, 0)),
    ("presupuesto", "cuenta", "cuentas", "cuenta", "N:1", False, "importe", None, (0, 11)),
    ("pedidos", "proveedor", "proveedores", "proveedor", "N:1", False, "importe_pedido", None, (0, 4)),
    ("pedidos", "elemento_pep", "elementos_pep", "elemento_pep", "N:1", False, "importe_pedido", "presupuesto", (0, 7)),
    ("pedidos", "activo", "activos_fijos", "activo", "N:1", False, "importe_pedido", "coste", (0, 47)),
    ("pedidos", "id_suceso", "sucesos_mantenimiento", "id_suceso", "N:1", True, "importe_pedido", "coste_repuesto", (1, 320)),
    ("sucesos_mantenimiento", "activo", "activos_fijos", "activo", "N:1", False, "coste_repuesto", "coste", (0, 43)),
    ("obras_solares", "elemento_pep", "elementos_pep", "elemento_pep", "1:1", False, "importe", "presupuesto", (0, 12)),
    ("obras_solares", "cliente", "clientes", "cliente", "N:1", False, "importe", None, (0, 0)),
    ("obras_solares", "comercial", "comerciales", "comercial", "N:1", False, "importe", None, (0, 0)),
    ("elementos_pep", "proyecto", "proyectos", "proyecto", "N:1", False, "presupuesto", "importe_aprobado", (0, 0)),
    ("amortizaciones", "activo", "activos_fijos", "activo", "N:1", False, "dotacion", "coste", (0, 9)),
    ("activos_fijos", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "coste", None, (0, 0)),
    ("claves_reparto", "centro_receptor", "centros_coste", "centro_coste", "N:1", False, None, None, (0, 6)),
    ("actividad", "centro_coste", "centros_coste", "centro_coste", "N:1", False, None, None, (0, 5)),
    ("energia", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe", None, (0, 2)),
    ("consumos", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe", None, (0, 8)),
    ("proyecto_flujos", "proyecto", "proyectos", "proyecto", "N:1", False, "flujo", "importe_aprobado", (0, 6)),
    # las que el reconocimiento no cruzó (plan §10)
    ("claves_reparto", "centro_emisor", "centros_coste", "centro_coste", "N:1", False, None, None, None),
    ("sucesos_mantenimiento", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "coste_repuesto", None, None),
    ("pedidos", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe_pedido", None, None),
    ("pedidos", "cuenta", "cuentas", "cuenta", "N:1", False, "importe_pedido", None, None),
    ("comerciales", "centro_coste", "centros_coste", "centro_coste", "N:1", False, None, None, None),
    ("activos_fijos", "cuenta", "cuentas", "cuenta", "N:1", False, "coste", None, None),
    ("presupuesto_mantenimiento", "centro_coste", "centros_coste", "centro_coste", "N:1", False, "importe", None, None),
    ("presupuesto_mantenimiento", "cuenta", "cuentas", "cuenta", "N:1", False, "importe", None, None),
]


# Claves sin pareja que ya tienen su problema en otro bloque: aquí se cuentan y no se repiten (cada cosa, una vez)
SIN_PAREJA_EXPLICADA = {
    ("pedidos", "id_suceso"): "es el código 0 documentado, «no es un repuesto» (códigos de ausencia)",
    ("mayor_contable", "cuenta"): "es la 662, que va en lo que dejó el reconocimiento (RK-03) y en D14",
}


def cruces(T, R, reg):
    """Cada relación con su cardinalidad, su formato y sus claves sin pareja en los dos sentidos (bloque 3.11)."""
    res = []
    for iz, ci, de, cd, card, sup, mi, md, rk in RELACIONES:
        izq = T[iz].assign(_k=R[iz][ci])
        der = T[de].assign(_k=R[de][cd])
        p = sin_pareja(izq, "_k", der, "_k", mi, md)
        x = {"izquierda": f"{iz}.{ci}", "derecha": f"{de}.{cd}", "clave": [ci], "cardinalidad_esperada": card,
             "supuesta": sup, **p, "magnitud_izquierda": mi, "magnitud_derecha": md,
             "claves_vacias_izquierda": int((R[iz][ci] == "").sum()),
             "reconocimiento": list(rk) if rk else None,
             "igual_que_el_reconocimiento": None if rk is None else bool((p["sin_pareja_izquierda"], p["sin_pareja_derecha"]) == rk)}
        if card == "1:1":
            x["unica_en_izquierda"] = bool(not R[iz][ci][R[iz][ci] != ""].duplicated().any())
        x["ya_explicada"] = SIN_PAREJA_EXPLICADA.get((iz, ci))
        res.append(x)
        if p["sin_pareja_izquierda"] and not x["ya_explicada"]:
            reg.add("3.11", iz, ci, f"{p['sin_pareja_izquierda']} claves sin pareja en {de}: {p['filas_sin_pareja_izquierda']} "
                    f"filas y {eur(p['importe_sin_pareja_izquierda'])} de {mi}", p["filas_sin_pareja_izquierda"], len(R[iz]),
                    f"claves: {', '.join(map(str, p['ejemplos_izquierda'][:5]))}; una clave sin pareja no es un error por sí sola",
                    "revisar antes de cruzar; no se corrigen claves en este paso")
        if x["igual_que_el_reconocimiento"] is False:
            reg.add("3.11", iz, ci, f"sin pareja {p['sin_pareja_izquierda']} y {p['sin_pareja_derecha']} frente a {rk} del reconocimiento",
                    None, None, "el recuento del script no es el del reconocimiento: manda el del script (plan §13)",
                    "ninguna: se dice")
    # varias columnas
    ex, pr, en, co, ac, pm, cc = (T[t] for t in ("extracto_sap", "presupuesto", "energia", "consumos", "actividad",
                                                  "presupuesto_mantenimiento", "centros_coste"))
    nat = dict(zip(T["cuentas"]["cuenta"], T["cuentas"]["naturaleza"]))
    ex_mes = mes_de(ex["ejercicio"], ex["periodo"])
    g = ex[(ex["cuenta"].map(nat) == "gasto") & (R["extracto_sap"]["centro_coste"] != "")]
    multi = [
        ("extracto_sap (gasto con centro)", "presupuesto", ["ejercicio", "centro_coste", "cuenta"], "N:N",
         g.assign(_k=g["ejercicio"].astype(str) + "|" + g["centro_coste"] + "|" + g["cuenta"]), "importe",
         pr.assign(_k=pr["ejercicio"].astype(str) + "|" + pr["centro_coste"] + "|" + pr["cuenta"]), "importe"),
        ("energia", "extracto_sap (628, origen energía)", ["centro_coste", "mes"], "1:1",
         en.assign(_k=en["centro_coste"] + "|" + mes(en["periodo"])), "importe",
         ex[ex["origen"] == "energia"].assign(_k=ex["centro_coste"] + "|" + ex_mes), "importe"),
        ("consumos", "extracto_sap (602 de FLOT y MOLI)", ["centro_coste", "mes"], "1:N",
         co.assign(_k=co["centro_coste"] + "|" + mes(co["periodo"])), "importe",
         ex[(ex["cuenta"] == "602") & ex["centro_coste"].isin(["FLOT", "MOLI"])].assign(_k=ex["centro_coste"] + "|" + ex_mes), "importe"),
        ("actividad", "extracto_sap (partidas con centro)", ["centro_coste", "mes"], "N:N",
         ac.assign(_k=ac["centro_coste"] + "|" + mes(ac["periodo"])), None,
         ex[R["extracto_sap"]["centro_coste"] != ""].assign(_k=ex["centro_coste"] + "|" + ex_mes), "importe"),
        ("presupuesto_mantenimiento", "presupuesto (MANT, 602)", ["ejercicio", "periodo"], "N:1",
         pm.assign(_k=pm["ejercicio"].astype(str) + "|" + pm["periodo"].astype(str)), "importe",
         pr[(pr["centro_coste"] == "MANT") & (pr["cuenta"] == "602")].assign(_k=pr["ejercicio"].astype(str) + "|" + pr["periodo"].astype(str)), "importe"),
    ]
    for iz, de, clave, card, a, mi, b, md in multi:
        p = sin_pareja(a, "_k", b, "_k", mi, md)
        res.append({"izquierda": iz, "derecha": de, "clave": clave, "cardinalidad_esperada": card, "supuesta": True,
                    **p, "magnitud_izquierda": mi, "magnitud_derecha": md, "reconocimiento": None,
                    "igual_que_el_reconocimiento": None, "varias_columnas": True})
        if p["sin_pareja_izquierda"] and iz.startswith("extracto"):
            pass  # es D10: va con su problema en las reglas de negocio
        elif p["sin_pareja_izquierda"] or (p["sin_pareja_derecha"] and card == "1:1"):
            reg.add("3.11", iz.split(" ")[0], ", ".join(clave), f"{p['sin_pareja_izquierda']} claves de {iz} sin pareja en {de}; "
                    f"{p['sin_pareja_derecha']} al revés", p["filas_sin_pareja_izquierda"], len(a),
                    "relación de varias columnas, supuesta", "revisar antes de cruzar")
    # centro de beneficio de la partida frente al del maestro de centros
    cb = ex["centro_coste"].map(cc.set_index("centro_coste")["centro_beneficio"])
    con = R["extracto_sap"]["centro_coste"] != ""
    distinto = con & (cb != ex["centro_beneficio"])
    res.append({"izquierda": "extracto_sap.centro_beneficio", "derecha": "centros_coste.centro_beneficio (por centro)",
                "clave": ["centro_coste", "centro_beneficio"], "cardinalidad_esperada": "N:1", "supuesta": True,
                "sin_pareja_izquierda": int(distinto.sum()), "sin_pareja_derecha": 0,
                "filas_sin_pareja_izquierda": int(distinto.sum()), "unica_en_maestro": True, "formato_distinto": False,
                "filas_comparadas": int(con.sum()), "reconocimiento": None, "igual_que_el_reconocimiento": None,
                "nota": "solo las partidas con centro; las de elemento de proyecto derivan el centro de beneficio del proyecto"})
    if distinto.any():
        reg.add("3.11", "extracto_sap", "centro_beneficio", f"{int(distinto.sum())} partidas con un centro de beneficio distinto "
                "del de su centro", int(distinto.sum()), len(ex), "el centro de beneficio se deriva del centro", "preguntar a administración")
    return res


# =====================================================================================================================
# 9 · Resultado y pendientes
# =====================================================================================================================

def pendientes_de(candidatas, problemas):
    """Lo que decide la persona responsable: las reglas candidatas y las lecturas con más de una opción (§11 y §12)."""
    res = []
    for rc in candidatas:
        res.append({"id": rc["id"], "tabla": rc["tabla"], "columna": ", ".join(rc["columnas"]),
                    "pregunta": f"¿Se aprueba la regla «{rc['regla']}»? Hoy la incumplen {rc['filas_que_incumplen']} filas.",
                    "opciones": ["aprobarla y llevarla a las reglas por la cascada", "no aprobarla"],
                    "nota": "regla candidata (comprobaciones §11): no se ejecuta como comprobación del caso hasta que se apruebe"})
    for p in problemas:
        if p.get("lectura_abierta"):
            res.append({"id": f"PQ-{p['id']}", "tabla": p["tabla"], "columna": p["columna"] or "",
                        "pregunta": p["lectura_abierta"]["pregunta"], "opciones": p["lectura_abierta"]["opciones"],
                        "nota": "la corrección mide si cambia alguna respuesta"})
    return res


def parametros_json():
    """Una fila por parámetro del método, con el valor usado y de dónde sale."""
    res = []
    for nombre, clave, origen in ORIGEN_PARAMETROS:
        valor = {k: PARAMETROS[k] for k in clave} if isinstance(clave, list) else PARAMETROS[clave]
        res.append({"nombre": nombre, "valor": valor, "origen": origen})
    return res


# =====================================================================================================================
# 10 · Informe Markdown, generado del JSON
# =====================================================================================================================

def num(x, dec=None):
    """Número con punto de miles y coma decimal; «no se puede calcular» si es nulo."""
    if x is None:
        return "no se puede calcular"
    if isinstance(x, bool):
        return "sí" if x else "no"
    if isinstance(x, int) and dec is None:
        return f"{x:,}".replace(",", ".")
    d = 2 if dec is None else dec
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x):
    """Importe en euros con dos decimales."""
    return f"{num(float(x), 2)} €" if x is not None else "no se puede calcular"


def pct(x):
    """Porcentaje con un decimal."""
    return "no se puede calcular" if x is None else f"{num(float(x), 1)} %"


def informe_md(r):
    """El informe para la persona, con los 19 apartados de la plantilla del informe en su orden; solo cifras del JSON."""
    L = []
    w = L.append
    c = r["cifras_de_control"]
    w("# Diagnóstico de calidad de los datos de Coureval\n")
    w(f"Para la persona responsable del caso y para quien haga la corrección. Dice qué se comprobó en las "
      f"{num(len(r['entradas']))} tablas, qué salió y qué queda por decidir. Nada de lo que aquí se describe se ha "
      "corregido.\n")

    w("## 1. Fuente analizada\n")
    w(f"- Carpeta: `data/raw/`, {num(len(r['entradas']))} tablas CSV con {num(r['total_filas'])} filas y "
      f"{num(r['total_bytes'])} bytes. La huella SHA-256 de cada una va en el JSON, en `entradas`.")
    w(f"- Fecha de ejecución: {r['fecha_ejecucion']}. Fecha de los datos: {r['fecha_datos']}.")
    w(f"- Python {r['entorno']['python']} y pandas {r['entorno']['pandas']}.")
    w(f"- Diccionario del origen: {'se partió de él' if r['con_diccionario'] else 'no se partió de él'}; su estado era "
      f"{r['diccionario_estado']}. Las huellas de las {num(len(r['entradas']))} tablas coinciden con las suyas en "
      f"{num(r['huellas_iguales_al_diccionario'])}.")
    w(f"- Plan aprobado por la {r['plan_aprobado']['por']} el {r['plan_aprobado']['fecha']}.")
    w("- Teoría aplicada: " + "; ".join(r["teoria_aplicada"]) + ".\n")

    w("## 2. Resumen\n")
    rc = [p for p in r["pendientes"] if p["id"].startswith("RC-")]
    w(f"El diagnóstico deja {num(len(r['problemas']))} problemas para valorar y {num(len(r['pendientes']))} decisiones "
      f"pendientes de la persona responsable: {num(len(rc))} reglas candidatas y {num(len(r['pendientes']) - len(rc))} "
      "lecturas con más de una opción que las reglas no fijan.\n")
    w(f"- La financiera y la analítica difieren en {num(c['d14_con_diferencia'])} de {num(c['d14_combinaciones'])} "
      f"combinaciones de año y cuenta, por {eur(c['d14_suma_diferencias'])} en total; cada diferencia va sin clasificar.")
    w(f"- Quedan {num(c['pedidos_abiertos'])} pedidos abiertos. De ellos, {num(c['pedidos_antiguos'])} se pidieron el "
      f"30/04/2026 o antes y suman {eur(c['comprometido_antiguos'])} de comprometido.")
    w(f"- Hay {num(c['d10_partidas'])} partidas de gasto en un centro y una cuenta sin presupuesto ese año, por "
      f"{eur(c['d10_importe'])}: son un punto de revisión (D10).")
    fu = [x for x in r["lo_esperable"] if x.get("fuera_total")]
    w(f"- {num(len(fu))} filas de «Lo esperable» tienen valores fuera de su rango; van a control de gestión.")
    if r["preguntas_cerradas"]:
        w(f"- Las {num(len(r['preguntas_cerradas']))} preguntas del diccionario del origen quedaron cerradas con las "
          f"reglas el {r['preguntas_cerradas'][0]['fecha']}; van en sus problemas con lo decidido.")
    w("")

    w("## 3. Inspección general\n")
    w("Las filas, las columnas, los tipos y los roles salen del diccionario del origen y no se recalculan. Aquí va la "
      "cobertura temporal, que el diccionario no da.\n")
    for x in r["cobertura"]:
        extra = "" if x["meses_esperados"] is None else (
            f"; {num(x['meses_presentes'])} de {num(x['meses_esperados'])} meses esperados"
            + (f", faltan {', '.join(x['meses_que_faltan'])}" if x["meses_que_faltan"] else ""))
        w(f"- `{x['tabla']}`: de {x['primer_mes']} a {x['ultimo_mes']}{extra}.")
    w("")

    w("## 4. Estructura\n")
    w(f"Hay {num(len(r['estructura']['constantes']))} columnas constantes. Se registran como evidencia y no como fallo: "
      + ", ".join(f"`{x['tabla']}.{x['columna']}`" for x in r["estructura"]["constantes"]) + ".\n")
    camb = [x for x in r["nombres"] if x["cambia"]]
    col = [x for x in r["nombres"] if x["colision_con"]]
    w(f"- Nombres de columna: {num(len(r['nombres']))} revisados; {num(len(camb))} cambiarían al normalizar y "
      f"{num(len(col))} chocarían con otro de su tabla.")
    for x in r["estructura"]["dobles"]:
        if x["pct"] is not None:
            w(f"- `{x['tabla']}.{x['columna']}` lleva «{x['separador']}» en el {pct(x['pct'])} de los valores: guarda "
              "varios datos en una columna.")
        else:
            w(f"- `{x['tabla']}.{x['columna']}` tiene {num(len(x['formas_por_origen']))} formas de clave según el "
              "origen de la partida.")
    per = r["estructura"]["periodos_en_columnas"]
    w(f"- Columnas con un periodo en el nombre: {num(len(per))}"
      + (": " + ", ".join(f"`{x['tabla']}.{x['columna']}`" for x in per) if per else "") + ".\n")

    w("## 5. Tipos y formatos\n")
    nc = [x for x in r["tipos"] if x["pct_no_convierte"]]
    av = [x for x in r["tipos"] if x["aviso"]]
    w(f"Se revisaron {num(len(r['tipos']))} columnas. {num(len(nc))} tienen valores que no convierten al tipo de su rol. "
      f"Hay {num(len([x for x in av if 'codigo_numerico' in x['aviso']]))} códigos guardados como número, que se "
      "tratan como código.\n")
    for k, nombre in (("booleano_enmascarado", "Booleanos enmascarados"), ("fecha_excel", "Fechas de Excel"),
                      ("texto_con_numero", "Texto con un número dentro"), ("texto_ordenado", "Texto ordenado")):
        n = [f"`{x['tabla']}.{x['columna']}`" for x in av if k in x["aviso"]]
        w(f"- {nombre}: {', '.join(n) if n else 'ninguno'}.")
    salto = [x for x in r["escala"] if x["salto"]]
    w(f"- Escala: {num(len(r['escala']))} magnitudes o unidades medidas. {num(len(salto))} tienen un hueco en sus "
      "cifras enteras" + (": " + "; ".join(f"`{x['tabla']}.{x['columna']}`" + (f" ({x['unidad']})" if x["unidad"] else "")
                                          + f", {num(x['filas_grupo_bajo'])} valores por debajo del hueco"
                                          + (f", {x['explicacion']}" if x.get("explicacion") else ", sin explicar")
                                          for x in salto) if salto else "") + ".")
    w("- El criterio de escala marca un hueco entre números de cifras; un decimal que perdió la coma sin dejar hueco "
      "no se ve con él.\n")

    w("## 6. Valores ausentes\n")
    vs = r["nulos_por_segmento"]
    w(f"Tienen vacíos {num(len(vs))} columnas. Su reparto por año, centro de coste y cuenta da este veredicto:\n")
    for x in vs:
        exp = x.get("segmentos_que_explican") or []
        detalle = ""
        if exp:
            detalle = "; lo explican " + "; ".join(f"{s['dimension']} {s['segmento']} con {pct(s['pct'])} en "
                                                    f"{num(s['filas'])} filas" for s in exp[:3])
        w(f"- `{x['tabla']}.{x['columna']}`: {pct(x['global_pct'])} global, {x['veredicto'].replace('_', ' ')}{detalle}.")
    w("")
    w("El mismo concepto vacío en las dos tablas que lo llevan:\n")
    for x in r["vacios_entre_tablas"]:
        w(f"- `{x['columna']}`: " + "; ".join(f"{s['segmento']} {pct(s['pct'])}" for s in x["segmentos"]) + ".")
    doc = [x for x in r["codigos_de_ausencia"] if x["documentado"]]
    nue = [x for x in r["codigos_de_ausencia"] if not x["documentado"]]
    w(f"\nCódigos de ausencia documentados: {num(len(doc))}. Los que tienen una condición que los explica dicen si caen "
      "en sus mismas filas.\n")
    for x in doc:
        cond = "" if x["condicion_mismas_filas"] is None else (
            " en las mismas filas que su condición" if x["condicion_mismas_filas"] else
            f", {num(x['filas_de_la_condicion'])} filas de la condición: no coinciden")
        w(f"- `{x['tabla']}.{x['columna']}` = {x['codigo']}: {num(x['filas'])} filas ({pct(x['pct_filas'])}), "
          f"{x['coincide_con']}{cond}.")
    w(f"\nCódigos posibles sin documentar: {num(len(nue))}.\n")
    for x in nue:
        w(f"- `{x['tabla']}.{x['columna']}` = {x['codigo']}: {num(x['filas'])} filas ({pct(x['pct_filas'])}).")
    w("\nVacíos por fila, sin las columnas que vacía el objeto de la partida o del pedido:\n")
    for x in r["vacios_por_fila"]:
        if x["excluidas"]:
            w(f"- `{x['tabla']}`: con todas las columnas, " + ", ".join(f"{num(v)} filas con {k}" for k, v in x["con_todas"].items())
              + "; sin ellas, " + ", ".join(f"{num(v)} con {k}" for k, v in x["sin_casi_vacias"].items()) + ".")
    w("")

    w("## 7. Duplicados\n")
    exs = sum(x["exactos"] for x in r["duplicados"])
    rep_clave = [x["tabla"] for x in r["duplicados"] if not x["clave_unica"]]
    w(f"Filas idénticas en todas sus columnas: {num(exs)}. Tablas con la clave repetida: {num(len(rep_clave))}"
      + (f" ({', '.join(rep_clave)})" if rep_clave else "") + ".\n")
    for x in r["duplicados"]:
        if x["exactos_sin_identificadores"] or x.get("casi_duplicados") or x.get("logicos"):
            partes = []
            if x["exactos_sin_identificadores"]:
                partes.append(f"filas que repiten otra al quitar sus identificadores: {num(x['exactos_sin_identificadores'])}")
            if x.get("casi_duplicados"):
                partes.append(f"{num(x['casi_duplicados'])} casi duplicados ({x['casi_duplicados_criterio']})")
            if x.get("logicos"):
                partes.append(f"{num(x['logicos'])} filas con un nombre que coincide al normalizar")
            w(f"- `{x['tabla']}`: " + "; ".join(partes) + ".")
    w("")

    w("## 8. Claves y granularidad\n")
    malas = [x for x in r["claves_y_grano"] if not x["clave_unica"] or x["clave_negocio_unica"] is False]
    w(f"De las {num(len(r['claves_y_grano']))} tablas, {num(len(malas))} tienen repetida su clave o su clave de "
      "negocio.\n")
    am = [x for x in r["claves_y_grano"] if x["tabla"] == "amortizaciones"][0]["granos_observados"]
    w(f"- `amortizaciones` lleva dos granos. El área 1 tiene {num(am['1']['filas'])} filas en "
      f"{num(am['1']['meses_distintos'])} meses distintos del año; el área 15, {num(am['15']['filas'])} filas en "
      f"{num(am['15']['meses_distintos'])} mes.\n")

    w("## 9. Categóricas y texto\n")
    w(f"El diccionario del origen da {num(len(r['categorias_raras']))} categorías raras. Las de los dominios "
      "documentados quedan como evidencia.\n")
    for x in r["sin_tilde"]:
        w(f"- `{x['tabla']}.{x['columna']}`: «{x['valor']}» va sin tilde en {num(x['filas'])} filas.")
    w(f"- Columnas con espacios al borde o variantes de escritura: {num(len(r['formato_categorias']))}.")
    w(f"- Celdas de texto libre con forma de instrucción: {num(len(r['instrucciones_en_texto']))}.\n")

    w("## 10. Numéricas y outliers\n")
    lim = r["outliers"][0] if r["outliers"] else {"limite_iqr": None, "limite_z": None}
    w(f"Se midieron {num(len(r['outliers']))} magnitudes o unidades con el rango intercuartílico "
      f"({num(lim['limite_iqr'], 1)} veces) y el z robusto (límite {num(lim['limite_z'], 1)}). Los límites solo "
      "señalan valores para mirar.\n")
    for x in r["outliers"]:
        nombre = f"`{x['tabla']}.{x['columna']}`" + (f" ({x['unidad']})" if x["unidad"] else "")
        if x["dispersion_cero"]:
            w(f"- {nombre}: dispersión cero, sin atípicos.")
        elif x["iqr"] or x["z_robusto"]:
            w(f"- {nombre}: {num(x['iqr'])} por el rango intercuartílico, {num(x['z_robusto'])} por el z robusto "
              f"y {num(x['los_dos'])} por los dos.")
    w("\nLas colas de cada magnitud, con sus diez valores por lado, están en el JSON, en `colas`.\n")

    w("## 11. Fechas\n")
    iso = sum(1 for x in r["fechas"] if x["demostrada"])
    w(f"De {num(len(r['fechas']))} columnas de fecha, {num(iso)} llegan enteras como aaaa-mm-dd, con el año delante: "
      f"día y mes no se pueden intercambiar. El horizonte de fechas futuras es el {r['fecha_datos']}.\n")
    for x in r["fechas"]:
        fut = x["excepcion"] if x["excepcion"] else f"{num(x['futuras'])} futuras"
        w(f"- `{x['tabla']}.{x['columna']}`: de {x['minimo']} a {x['maximo']}, {num(x['invalidas'])} inválidas, {fut}.")
    w("")

    w("## 12. Reglas lógicas e integridad\n")
    w("Cada regla de negocio se midió en los datos; ninguna se aplicó.\n")
    for x in r["reglas_de_negocio"]:
        w(f"- {x['id']} · {x['que']} ({x['fuente']}): {texto_resultado(x['resultado'])}.")
    w("\nAfirmaciones del diccionario de la organización:\n")
    for x in r["afirmaciones_organizacion"]:
        w(f"- {x['id']} · {x['que']}: {texto_resultado(x['resultado'])}.")
    w("\nLo esperable de las reglas de negocio §7, sobre columnas de origen:\n")
    for x in r["lo_esperable"]:
        if "pares" in x:
            w(f"- {x['columna']}: " + "; ".join(f"{k}, {num(p['meses_distintos'])} de {num(p['meses'])} meses distintos y "
                                               f"hasta {num(p['mayor_diferencia_pct'], 2)} %" for k, p in x["pares"].items()) + ".")
        else:
            w(f"- {x['fila']} ({x['columna']}): {num(x['fuera_total'])} valores fuera; de {num(x.get('minimo', x.get('minimo_horas_por_kw')), 4)} "
              f"a {num(x.get('maximo', x.get('maximo_horas_por_kw')), 4)}.")
    w("\nLo que dejó el reconocimiento:\n")
    for x in r["reconocimiento"]:
        w(f"- {x['id']} · {x['que']}: {texto_resultado(x['resultado'])}.")
    w("")

    w("## 13. Cruces entre tablas\n")
    w(f"Se revisaron {num(len(r['cruces']))} relaciones. La izquierda es la tabla que lleva la clave y la derecha la "
      "tabla con la que se cruza. Una clave sin pareja no es un error por sí sola.\n")
    for x in r["cruces"]:
        imp = "" if not x.get("importe_sin_pareja_izquierda") else f", {eur(x['importe_sin_pareja_izquierda'])}"
        w(f"- {x['izquierda']} → {x['derecha']} ({x['cardinalidad_esperada']}{', supuesta' if x['supuesta'] else ''}): "
          f"{num(x['sin_pareja_izquierda'])} claves sin pareja a la izquierda ({num(x['filas_sin_pareja_izquierda'])} filas{imp}); "
          f"{num(x['sin_pareja_derecha'])} a la derecha"
          + (f"; {x['ya_explicada']}" if x.get("ya_explicada") else "") + ".")
    w("")

    w("## 14. Reglas candidatas para aprobar\n")
    w("Ninguna se ha aplicado. Cada una espera la aprobación de la persona responsable.\n")
    for x in r["reglas_candidatas"]:
        w(f"- {x['id']} · `{x['tabla']}` ({', '.join(x['columnas'])}): {x['regla']}. La incumplen "
          f"{num(x['filas_que_incumplen'])} filas.")
    w("")

    w("## 15. Resumen de problemas detectados\n")
    for p in r["problemas"]:
        w(f"- {p['id']} · `{p['tabla']}{'.' + p['columna'] if p['columna'] else ''}` (bloque {p['bloque']}): {p['resultado']}.")
    w("")

    w("## 16. Posibles acciones\n")
    w("Ninguna se ha ejecutado. Cada una sale del problema que cita.\n")
    for p in r["problemas"]:
        w(f"- {p['id']}: {p['posible_accion']}.")
    w("")

    w("## 17. Parámetros usados\n")
    for p in r["parametros"]:
        w(f"- {p['nombre'][0].upper() + p['nombre'][1:]}: {valor_parametro(p['valor'])}. Origen: {p['origen']}.")
    d = r["dimensiones_reparto_vacios"]
    w(f"- Dimensiones del reparto de vacíos: {', '.join(d['valor'])}. Origen: {d['origen']}.")
    w("")

    w("## 18. Datos personales\n")
    w(r["datos_personales_texto"] + "\n")

    w("## 19. Límites de esta revisión\n")
    w(f"- Relaciones entre tablas revisadas en el bloque 3.11: {num(len(r['cruces']))}, las del plan y las de varias columnas.")
    w("- Dimensiones del reparto de vacíos: año, centro de coste y cuenta, más la tabla para comparar un mismo concepto. "
      "Un segmento no revisado puede esconder una concentración.")
    for x in r["no_aplicado"]:
        w(f"- {x['control'][0].upper() + x['control'][1:]}: {x['motivo']}.")
    return concordar("\n".join(L) + "\n")


def concordar(texto):
    """Pone en singular el nombre que acompaña a un 1 («1 filas» pasa a «1 fila»); no cambia ninguna cifra."""
    singular = {"filas": "fila", "claves": "clave", "partidas": "partida", "obras": "obra", "pedidos": "pedido",
                "valores": "valor", "casi duplicados": "casi duplicado", "combinaciones": "combinación"}
    for pl, sg in singular.items():
        texto = re.sub(rf"(?<![\d.,]) 1 {pl}\b", f" 1 {sg}", texto)
        texto = re.sub(rf"^1 {pl}\b", f"1 {sg}", texto, flags=re.M)
    return texto


PALABRAS = {"vacios": "vacíos", "despues": "después", "energia": "energía", "formula": "fórmula", "mas": "más",
            "centimo": "céntimo", "maximo": "máximo", "dotacion": "dotación", "lineas": "líneas", "iva": "IVA",
            "eur": "EUR", "ultimo": "último", "recepcion": "recepción", "facturado": "facturado", "numero": "número"}


def legible(clave):
    """Una clave del JSON como texto para la persona: sin guiones bajos y con sus tildes."""
    return " ".join(PALABRAS.get(w, w) for w in clave.split("_"))


def valor_parametro(v):
    """El valor de un parámetro escrito para la persona."""
    if isinstance(v, dict) and "rara_pct" in v:
        return f"menos del {num(v['rara_pct'], 1)} % de las filas o menos de {num(v['rara_min'])} apariciones"
    if isinstance(v, dict):
        return "; ".join(f"{legible(k)} {valor_parametro(x)}" for k, x in v.items())
    if isinstance(v, list):
        return " a ".join(valor_parametro(x) for x in v)
    if isinstance(v, float):
        return num(v, 1)
    return num(v) if isinstance(v, int) else str(v)


def texto_resultado(v):
    """Una cifra o un diccionario de cifras, escrito en una línea para el informe."""
    if isinstance(v, dict):
        partes = []
        for k, x in v.items():
            if isinstance(x, (dict, list)):
                continue
            partes.append(f"{legible(k)} {num(x) if isinstance(x, (int, float)) else x}")
        return "; ".join(partes) if partes else "detalle en el JSON"
    if isinstance(v, list):
        return f"{num(len(v))} {'fila' if len(v) == 1 else 'filas'}, detalle en el JSON"
    return num(v) if isinstance(v, (int, float)) else str(v)


# =====================================================================================================================
# 11 · Ejecución
# =====================================================================================================================

def principal():
    """Lee, diagnostica, valida y escribe el JSON y el informe. Devuelve el código de salida."""
    inicio = time.time()
    antes = huellas_raw()
    r = {"metodo": METODO, "version_metodo": VERSION_METODO, "script": "scripts/02_calidad_datos.py",
         "fecha_datos": FECHA_DATOS, "fecha_ejecucion": datetime.now().isoformat(timespec="seconds"),
         "entradas": [], "resultado": {}, "pendientes": []}

    # --- 11.1 · Al empezar: el diccionario del origen, su estado y sus huellas ------------------------
    if not DICCIONARIO.exists():
        r["resultado"] = {"estado": "PARADO", "riesgo": "alto", "resumen": "no existe el diccionario del origen",
                          "artefactos": [], "siguiente": "ejecutar scripts/01_diccionario_datos.py"}
        SALIDA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        return 1
    dic_json = json.loads(DICCIONARIO.read_text(encoding="utf-8"))
    if dic_json["resultado"]["estado"] in ("PARADO", "ERROR"):
        r["resultado"] = {"estado": "PARADO", "riesgo": "alto", "resumen": "el diccionario del origen paró",
                          "artefactos": [], "siguiente": "resolver el diccionario del origen"}
        SALIDA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        return 1
    dic = {t["tabla"]: t for t in dic_json["tablas"]}
    huella_dic = {Path(e["ruta"]).stem: e["sha256"] for e in dic_json["entradas"]}
    D = list(dic)
    iguales = [t for t in D if huella_dic.get(t) == antes.get(t)]
    if len(iguales) != len(D):
        r["resultado"] = {"estado": "PARADO", "riesgo": "alto",
                          "resumen": f"la huella de {', '.join(sorted(set(D) - set(iguales)))} no es la del diccionario",
                          "artefactos": [], "siguiente": "repetir la cadena desde diccionario-datos"}
        SALIDA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        return 1

    # --- 11.2 · Lectura: texto tal cual (R) y con tipos por rol (T) ---------------------------------------------------
    R, T, no_conv = {}, {}, {}
    for t in D:
        R[t] = leer_texto(t)
        T[t], no_conv[t] = convertir(R[t], dic[t]["campos"])
        r["entradas"].append({"ruta": f"data/raw/{t}.csv", "sha256": antes[t], "filas": int(len(R[t])),
                              "columnas": int(R[t].shape[1]), "bytes": (RAW / f"{t}.csv").stat().st_size})

    reg = Registro()
    control = {"total_filas": int(sum(len(R[t]) for t in D))}
    magn = magnitudes_de(dic, D)

    # --- 11.3 · Los bloques del método ------------------------------------------------------------------------------
    r["cobertura"] = cobertura(T, D)
    r["estructura"], r["nombres"] = estructura(R, D, dic, reg)
    r["tipos"] = tabla_de_tipos(R, D, dic, no_conv)
    r["escala"], r["colas"], r["outliers"] = escala_colas_atipicos(T, magn, reg)
    r["nulos_por_segmento"], con_vacios, r["vacios_por_fila"], r["vacios_entre_tablas"] = vacios(T, R, D, dic, reg)
    r["codigos_de_ausencia"] = codigos_de_ausencia(T, R, D, dic, magn, reg)
    r["duplicados"] = duplicados(T, R, D, dic, reg)
    r["claves_y_grano"] = claves_y_grano(T, R, D, dic, reg)
    r["categorias_raras"], r["formato_categorias"], r["instrucciones_en_texto"], r["sin_tilde"] = categoricas(T, R, D, dic, reg)
    r["fechas"] = fechas(T, R, D, dic, reg)
    r["reglas_de_negocio"] = reglas_de_negocio(T, R, reg, control)
    r["afirmaciones_organizacion"] = afirmaciones_organizacion(T, R, reg)
    r["lo_esperable"] = lo_esperable(T, reg)
    r["reconocimiento"] = reconocimiento(T, R, reg, control)
    r["reglas_candidatas"] = reglas_candidatas(T, R)
    r["cruces"] = cruces(T, R, reg)
    for t in D:
        T[t].drop(columns=[c for c in T[t].columns if c.startswith("_")], inplace=True)

    # --- 11.4 · Bloque común y lo propio del método ------------------------------------------------------------------
    r["con_diccionario"] = True
    r["diccionario_estado"] = dic_json["resultado"]["estado"]
    r["huellas_iguales_al_diccionario"] = len(iguales)
    r["total_filas"] = control["total_filas"]
    r["total_bytes"] = int(sum(e["bytes"] for e in r["entradas"]))
    r["entorno"] = {"python": platform.python_version(), "pandas": pd.__version__, "ejecutable": Path(sys.executable).name}
    r["problemas"] = reg.problemas
    r["riesgos_modelo"] = []
    r["datos_personales"] = []
    r["parametros"] = parametros_json()
    r["dimensiones_reparto_vacios"] = {"valor": ["año", "centro_coste", "cuenta", "tabla"],
                                       "origen": "plan aprobado, apartado 5"}
    r["plan_aprobado"] = dict(PLAN_APROBADO)
    r["teoria_aplicada"] = TEORIA
    r["cifras_de_control"] = control
    r["preguntas_cerradas"] = [{"id": k, "decision": v, "fecha": "2026-11-27"} for k, v in CERRADAS.items()]
    proteccion = PROTECCION.exists()
    r["datos_personales_texto"] = (
        "No existe `docs/fuentes/proteccion-datos.json`: los datos no pasaron por la protección. Las reglas "
        "de negocio (§9) dicen que no hay datos personales: clientes, proveedores y comerciales llegan con código y los "
        "responsables de cada centro, por su cargo. El diccionario del origen no encontró ningún patrón de correo, "
        "documento de identidad, cuenta bancaria ni teléfono. Este paso no usa ni deja ninguna columna de datos "
        "personales." if not proteccion else "Existe proteccion-datos.json: revisar este apartado con él.")
    r["no_aplicado"] = [
        {"control": "riesgos para un modelo (comprobaciones §2)", "motivo": "el caso no entrena ningún modelo (ficha §1.6 y datos necesarios §3)"},
        {"control": "huecos de numeración (A08 del pack contable)", "motivo": "la petición fija cinco comprobaciones de la carga y esta no entra"},
        {"control": "A02, A06, A07, A09, A11 y A12 del pack contable", "motivo": "no tienen sobre qué aplicarse en estos datos (plan, apartado 3)"},
        {"control": "copias de data/raw/excel/", "motivo": "no se leen ni se comparan (plan, apartado 3)"},
        {"control": "rangos de «Lo esperable» de cifras calculadas", "motivo": "desviaciones, coste por tonelada, margen y energía por tonelada no son columnas de origen (plan, apartado 8)"},
        {"control": "cuadre del inmovilizado (reglas de negocio §7)", "motivo": "no está en el plan; es un cálculo de la fase de análisis"},
        {"control": "clasificación de las diferencias de D14", "motivo": "es la conciliación, que va después"},
        {"control": "escala de un decimal que perdió la coma sin dejar hueco en las cifras", "motivo": "el criterio del script marca huecos entre números de cifras; un valor como −34 por −3,4 no deja hueco"},
        {"control": "casi duplicados del extracto", "motivo": "se miden como el mismo apunte con otro importe; un documento con una cifra cambiada en el número no se mide"},
    ]
    r["pendientes"] = pendientes_de(r["reglas_candidatas"], reg.problemas)
    n_dec = sum(1 for p in reg.problemas if p["decision_de_negocio"])
    r["resultado"] = {
        "estado": "AVISO" if r["pendientes"] else "OK",
        "riesgo": "medio",
        "resumen": f"{len(reg.problemas)} problemas en {len(D)} tablas, ninguno corregido; {len(r['pendientes'])} "
                   f"pendientes de la persona responsable. {n_dec} problemas llevan una pregunta del diccionario ya "
                   "cerrada con las reglas.",
        "artefactos": ["informes/calidad-datos.json", "informes/calidad-datos.md"],
        "siguiente": "correccion-datos, con este diagnóstico, después de que la persona responsable vea los pendientes",
        "fallos": [],
    }

    # --- 11.5 · Validación en código (6, 7, 9 y 10 del método): si falla, ERROR y no vale nada -----------------------
    despues = huellas_raw()
    r["huellas_iguales_al_final"] = antes == despues
    nombres_param = [p[0] for p in ORIGEN_PARAMETROS]
    fallos = validar(r, antes, despues, con_vacios, magn, nombres_param)
    r["duracion_segundos"] = round(time.time() - inicio, 2)
    if fallos:
        return cerrar_con_error(r, fallos, SALIDA_JSON)

    # --- 11.6 · Escritura: el JSON y, de él, el informe --------------------------------------------------------------
    r = limpiar(r)
    SALIDA_JSON.parent.mkdir(parents=True, exist_ok=True)
    SALIDA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    SALIDA_MD.write_text(informe_md(r), encoding="utf-8")
    print(f"estado {r['resultado']['estado']}; {len(r['problemas'])} problemas; {len(r['pendientes'])} pendientes; "
          f"{r['duracion_segundos']} s")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
