"""Transformación de los datos de Coureval.

Aplica docs/negocio/reglas-transformacion.md (CV-CG-14, aprobado por la dirección financiera el
27/11/2026) sobre las 22 tablas corregidas y el Calendario:

- las siete dimensiones, con clase_centro, medida_actividad y flexibiliza; dim_proyecto con el cruce 1;
- las tablas de hechos con su mes; la amortización partida en contable (área 1) y fiscal (área 15);
- la clase D16 y el pedido avisado de cada pedido (cruce 2) y de cada partida con pedido (cruce 3);
- real_presupuesto_mes, una fila por centro, cuenta y mes (cruce 4 completo por los dos lados y cruces 5, 6 y 7);
- el registro de exclusiones EX-01 a EX-10, contado aquí y comparado con el del diseño.

Solo hace los cruces 1 a 7 del plan aprobado (informes/modelado-datos.json), con los controles de integracion-datos.
No calcula ninguna desviación, reparto, coste por tonelada ni cuadre. Guarda las 23 tablas en data/processed/ solo si
pasan todas las validaciones. Deja informes/transformacion-datos.json y, generado de él,
informes/transformacion-datos.md. La primera vez que aplica cada regla escribe su ficha en
docs/modelo/registro-transformaciones.md; si la regla no cambia, no vuelve a escribirla.

Depende de: informes/correccion-datos.json (scripts/03_correccion_datos.py) y de informes/modelado-datos.json con
data/processed/calendario.parquet (scripts/04_modelado_datos.py). Los dos tienen que estar en OK o AVISO, con el
diseño aprobado, y las huellas de las tablas corregidas tienen que ser las de la corrección.

Uso:
    python -W error scripts/05_transformacion_datos.py
Sale con 0 si termina en OK o AVISO y con 1 si para (PARADO) o falla (ERROR).
"""

import datetime as dt
import hashlib
import inspect
import json
import math
import platform
import re
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow

# =====================================================================================================================
# 0 · Configuración
# =====================================================================================================================

# --- 0.1 · Rutas y fechas: todo desde la carpeta del caso -----------------------------------------------------------
CASO = Path(__file__).resolve().parents[1]
PROCESSED = CASO / "data" / "processed"
INFORMES = CASO / "informes"
RUTA_CORRECCION = INFORMES / "correccion-datos.json"
RUTA_MODELADO = INFORMES / "modelado-datos.json"
RUTA_CALENDARIO = PROCESSED / "calendario.parquet"
RUTA_REGISTRO = CASO / "docs" / "modelo" / "registro-transformaciones.md"
RUTA_PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
METODO = "transformacion-datos"
VERSION_METODO = "20/11/2026"
RUTA_JSON = INFORMES / "transformacion-datos.json"
RUTA_MD = INFORMES / "transformacion-datos.md"
FECHA_DATOS = "2026-10-31"          # fecha de referencia, reglas de negocio §5
ALCANCE_DESDE = "2023-01-01"        # ficha §1.5
ULTIMO_MES_CERRADO = "2026-10"      # D8
SIN_REGLA = "SIN_REGLA"             # el valor por defecto delata la condición que falta

# --- 0.2 · Reglas de las dimensiones (reglas de transformación §1) ------------------------------------------------
# Clase del centro por su nodo (reglas de negocio §3; diseño §3): igual al nodo o que empiece por él
REGLAS_NODO = [("igual", "Coureval/planta/produccion", "principal"),
               ("igual", "Coureval/planta/servicios", "auxiliar"),
               ("prefijo", "Coureval/solar/", "division_solar")]
# Medida de actividad de D4, punto 2: la de cada principal; los auxiliares, las tratadas de trituración
MEDIDA_PRINCIPAL = {"TRIT": "toneladas_tratadas", "MOLI": "toneladas_tratadas", "FLOT": "toneladas_tratadas",
                    "EXPE": "toneladas_concentrado"}
MEDIDA_AUXILIARES = "toneladas_tratadas"
CENTRO_MEDIDA_AUXILIARES = "TRIT"   # D4, punto 2: «las que entran en la planta»
# Cuentas que se flexibilizan (D4, punto 1): gasto de comportamiento variable y la energía de los suministros
NATURALEZA_GASTO = "gasto"
COMPORTAMIENTO_FLEXIBLE = "variable"
CUENTA_ENERGIA = "628"

# --- 0.3 · Reglas de los hechos (reglas de transformación §2 y §3) ------------------------------------------------
AREA_CONTABLE = "1"                 # diseño, decisión 1
AREA_FISCAL = "15"
TIPO_CORRECTIVO = "avería"          # D16
TIPO_PREVENTIVO = "mantenimiento"   # D16

# --- 0.4 · Actividad presupuestada de D4, punto 3 (reglas de transformación §4, CP-002) ---------------------------
MES_AGOSTO = 8
ACTIVIDAD_ANUAL = 1200000.0         # D4 punto 3 y D7: toneladas del año de trituración, las del briefing
ANIOS_RENDIMIENTO = (2023, 2025)    # D4 punto 3: años de los que sale el rendimiento de molienda, flotación y expedición
TOLERANCIA_PESO = 1e-9              # el peso de agosto tiene que dar lo mismo en todos los años y meses normales
TOLERANCIA_TONELADAS = 1e-6         # el año sumado tiene que dar 1,2 millones por el rendimiento del centro

# --- 0.5 · Lo que usa el registro de exclusiones (diseño §2; scripts/04_modelado_datos.py) ------------------------
CUENTA_EN_CURSO = "232"
ORIGEN_LIQUIDACION = "liquidacion"
TIPO_PROYECTO_OBRAS = "clientes"
CUENTA_REPUESTOS = "602"            # D16: repuestos de mantenimiento, cuenta 602 de MANT (diseño, cruce 10)
CENTRO_MANTENIMIENTO = "MANT"

# --- 0.6 · Cruces 1 a 7, como están en el plan aprobado: el script comprueba que el JSON del diseño dice lo mismo ---
PLAN_ESPERADO = {1: ("N:1", "left"), 2: ("N:1", "left"), 3: ("N:1", "left"), 4: ("1:1", "outer"),
                 5: ("N:1", "left"), 6: ("N:1", "left"), 7: ("N:1", "left")}
VALIDATE = {"N:1": "many_to_one", "1:1": "one_to_one"}

# --- 0.7 · Fecha de la que sale el mes de cada tabla de hechos (reglas de transformación §2; diseño §6) -----------
MES_DE = {"extracto_sap": ("hechos_partidas", "fecha_contabilizacion"),
          "presupuesto": ("hechos_presupuesto", "ejercicio+periodo"),
          "presupuesto_mantenimiento": ("hechos_presupuesto_mantenimiento", "ejercicio+periodo"),
          "mayor_contable": ("hechos_mayor", "ejercicio+periodo"),
          "pedidos": ("hechos_pedidos", "fecha_recepcion"),
          "actividad": ("hechos_actividad", "periodo"),
          "consumos": ("hechos_consumos", "periodo"),
          "energia": ("hechos_energia", "periodo"),
          "claves_reparto": ("claves_reparto", "periodo"),
          "balance_inmovilizado": ("hechos_balance_inmovilizado", "periodo"),
          "sucesos_mantenimiento": ("hechos_sucesos_mantenimiento", "fecha_inicio"),
          "obras_solares": ("hechos_obras", "fecha_fin")}
SIN_MES = {"proyecto_flujos": "hechos_flujos_proyecto"}   # años 0 a 10: no se unen al Calendario (diseño §6)
DIMENSIONES = {"centros_coste": "dim_centro_coste", "cuentas": "dim_cuenta", "activos_fijos": "dim_activo",
               "proveedores": "dim_proveedor", "clientes": "dim_cliente", "comerciales": "dim_comercial"}
# Magnitudes en euros de cada tabla de origen, que se cuadran en céntimos antes y después
EUROS = {"extracto_sap": ["importe"], "presupuesto": ["importe"], "presupuesto_mantenimiento": ["importe"],
         "mayor_contable": ["importe"], "pedidos": ["importe_pedido", "importe_recibido", "importe_facturado"],
         "consumos": ["importe"], "energia": ["importe"], "obras_solares": ["importe"],
         "proyecto_flujos": ["flujo"], "amortizaciones": ["dotacion"], "elementos_pep": ["presupuesto"]}

# --- 0.8 · Qué es una fila de cada salida (diseño §3; reglas de transformación) ------------------------------------
QUE_ES_UNA_FILA = {
    "dim_centro_coste": "un centro de coste", "dim_cuenta": "una cuenta", "dim_proyecto": "un elemento de proyecto "
    "con los atributos de su proyecto", "dim_activo": "un activo", "dim_proveedor": "un proveedor",
    "dim_cliente": "un cliente de la división solar", "dim_comercial": "un comercial",
    "hechos_partidas": "una partida", "hechos_presupuesto": "un centro, una cuenta y un mes de presupuesto",
    "hechos_presupuesto_mantenimiento": "un mes y una clase del presupuesto de repuestos de mantenimiento",
    "hechos_mayor": "una cuenta, un mes y un origen de la financiera", "hechos_pedidos": "un pedido",
    "hechos_actividad": "un centro, una medida y un mes", "hechos_consumos": "un centro, un material y un mes",
    "hechos_energia": "un centro de la planta y un mes", "hechos_balance_inmovilizado": "un mes, con los saldos a su "
    "último día", "hechos_sucesos_mantenimiento": "una parada de un equipo", "hechos_obras": "una obra solar",
    "hechos_flujos_proyecto": "un año, de 0 a 10, del proyecto propuesto",
    "hechos_amortizacion_contable": "un activo y un mes del área 1",
    "hechos_amortizacion_fiscal": "un activo y un año cerrado del área 15",
    "claves_reparto": "un auxiliar, un principal y un mes", "real_presupuesto_mes": "un centro, una cuenta y un mes"}

# --- 0.9 · Teoría aplicada ------------------------------------------------------
TEORIA = [
    {"apartado": "clases con np.select", "por_que": "clase_centro y clase_d16 con np.select y SIN_REGLA por defecto: si alguna fila "
                                    "lo recibe falta una condición y el script para"},
    {"apartado": "agregación", "por_que": "al pasar las partidas a centro, cuenta y mes se suman los flujos "
                                            "(importes) y se cuadran antes y después; las toneladas son un nivel "
                                            "que no se suma entre centros"},
    {"apartado": "el mes de cada hecho", "por_que": "el mes de cada hecho es su fecha llevada al periodo mes (to_period) y a su "
                                    "primer día, que es como se une al Calendario"},
]
RESULTADO = {True: "pasa", False: "falla"}


class Parada(Exception):
    """El script para a propósito por una de sus reglas; info lleva el detalle del cruce o de la regla."""

    def __init__(self, mensaje, info=None):
        super().__init__(mensaje)
        self.info = info


# =====================================================================================================================
# 1 · Utilidades
# =====================================================================================================================

def huella(ruta):
    """Huella SHA-256 de un fichero."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def en_centimos(serie):
    """Importe en céntimos enteros; para si algún valor tiene más de dos decimales."""
    x = pd.to_numeric(serie, errors="raise").astype("float64")
    c = (x * 100).round()
    malos = (x * 100 - c).abs() > 1e-6
    if malos.any():
        raise Parada(f"{int(malos.sum())} importes con más de dos decimales")
    return c.astype("Int64")


def suma_cent(serie):
    """Suma exacta de una columna de euros, en céntimos enteros (los vacíos no suman)."""
    return int(en_centimos(serie).sum())


def euros(cent):
    """Céntimos enteros a euros con dos decimales."""
    return cent / 100


def a_fecha(serie):
    """Pasa una columna de fecha del Parquet (date32 o timestamp) a datetime de pandas."""
    return pd.to_datetime(serie.astype("object"))


def mes_de(serie):
    """Primer día del mes de cada fecha, con la resolución del Calendario; vacío si la fecha está vacía."""
    return a_fecha(serie).dt.to_period("M").dt.start_time.astype("datetime64[us]")


def mes_de_ejercicio(ejercicio, periodo):
    """Primer día del mes formado con el ejercicio y el periodo en texto; para si alguno no forma un mes."""
    anio = pd.to_numeric(ejercicio, errors="coerce")
    mes = pd.to_numeric(periodo, errors="coerce")
    malos = anio.isna() | mes.isna() | ~mes.between(1, 12)
    if malos.any():
        raise Parada(f"{int(malos.sum())} filas con ejercicio o periodo que no forman un mes")
    return pd.to_datetime(pd.DataFrame({"year": anio.astype(int), "month": mes.astype(int), "day": 1})) \
        .astype("datetime64[us]")


def claves_de(df, claves):
    """Conjunto de claves sin vacíos de una tabla, como tuplas."""
    return set(df[claves].dropna().itertuples(index=False, name=None))


# =====================================================================================================================
# 2 · Cruce con los controles de integracion-datos
# =====================================================================================================================

def cruzar(orden, partida, se_une, izq, der, claves, cardinalidad, tipo, magnitudes, sufijos=("", "_y")):
    """Cruza dos tablas con la auditoría previa y el control posterior de integracion-datos.

    magnitudes: lista de (nombre, columna, lado), con lado «partida» o «se_une»; sus sumas en céntimos no pueden
    cambiar. Devuelve el resultado con la columna _merge y la ficha del cruce. Para (Parada) si el maestro tiene claves
    repetidas o vacías, si el formato de la clave no es igual a los dos lados, si pandas no valida la cardinalidad o si
    cambian las filas o las sumas; en esos casos mide el efecto sin validar y no devuelve el resultado.
    """
    info = {"orden": orden, "partida": partida, "se_une": se_une, "clave": claves, "tipo_cruce": tipo,
            "cardinalidad_esperada": cardinalidad}
    rep_der = der.duplicated(claves, keep=False)
    rep_izq = izq.duplicated(claves, keep=False)
    info["repetidas_maestro"] = {"claves": int(len(der.loc[rep_der, claves].drop_duplicates())),
                                 "filas": int(rep_der.sum())}
    if cardinalidad == "1:1":
        info["repetidas_partida"] = {"claves": int(len(izq.loc[rep_izq, claves].drop_duplicates())),
                                     "filas": int(rep_izq.sum())}
    info["claves_nulas"] = {"partida": int(izq[claves].isna().any(axis=1).sum()),
                            "se_une": int(der[claves].isna().any(axis=1).sum())}
    info["formato_igual"] = all(str(izq[c].dtype) == str(der[c].dtype) for c in claves)
    info["cardinalidad_observada"] = ("1" if not rep_izq.any() else "N") + ":" + ("1" if not rep_der.any() else "N")

    # Huérfanas en los dos sentidos, contadas con los conjuntos de claves antes de cruzar
    ki, kd = claves_de(izq, claves), claves_de(der, claves)
    tuplas = list(izq[claves].itertuples(index=False, name=None))
    huerf = pd.Series([all(pd.notna(v) for v in t) and t not in kd for t in tuplas], index=izq.index, dtype=bool)
    peso = []
    for nombre, col, lado in magnitudes:
        if lado == "partida":
            total = suma_cent(izq[col])
            parte = suma_cent(izq.loc[huerf, col])
            peso.append({"magnitud": nombre, "pct": round(parte / total * 100, 4) if total else None})
    info["huerfanas_partida"] = {"claves": len(ki - kd), "filas": int(huerf.sum()), "peso": peso}
    info["huerfanas_maestro"] = {"claves": len(kd - ki)}
    info["filas_antes"] = len(izq)
    info["filas_se_une"] = len(der)

    antes = {}
    for nombre, col, lado in magnitudes:
        antes[nombre] = suma_cent((izq if lado == "partida" else der)[col])

    def parar(motivo):
        """Mide el efecto rehaciendo el cruce sin validar, solo para contarlo, y para."""
        sin_validar = pd.merge(izq, der, on=claves, how=tipo, suffixes=sufijos)
        info.update({"filas_despues": len(sin_validar), "hecho": False, "motivo_parada": motivo,
                     "sumas_control": [{"magnitud": n, "antes": euros(antes[n]), "despues": None,
                                        "coincide": None} for n in antes]})
        raise Parada(f"cruce {orden} ({partida} con {se_une}) parado: {motivo}", info)

    maestro_repetido = rep_der.any() or (cardinalidad == "1:1" and rep_izq.any())
    if maestro_repetido:
        parar("claves repetidas en el maestro, que la cardinalidad esperada no admite")
    if info["claves_nulas"]["se_une"]:
        parar("claves vacías en el maestro: pandas las emparejaría con las vacías de la partida")
    if not info["formato_igual"]:
        parar("la clave no tiene el mismo tipo a los dos lados")
    try:
        df = pd.merge(izq, der, on=claves, how=tipo, validate=VALIDATE[cardinalidad], indicator=True,
                      suffixes=sufijos)
    except pd.errors.MergeError as e:
        parar(f"pandas no valida la cardinalidad: {e}")

    # Control posterior: filas, resultado de indicator y sumas
    n = df["_merge"].value_counts()
    info["indicator"] = {"ambos": int(n.get("both", 0)), "solo_partida": int(n.get("left_only", 0)),
                         "solo_se_une": int(n.get("right_only", 0))}
    info["filas_despues"] = len(df)
    sumas = []
    for nombre, col, lado in magnitudes:
        despues = suma_cent(df[col])
        sumas.append({"magnitud": nombre, "antes": euros(antes[nombre]), "despues": euros(despues),
                      "coincide": antes[nombre] == despues})
    info["sumas_control"] = sumas
    sin_pareja = info["huerfanas_partida"]["filas"] + info["claves_nulas"]["partida"]
    info["huerfanas_cuadran"] = info["indicator"]["solo_partida"] == sin_pareja
    filas_bien = len(df) == len(izq) if tipo == "left" else \
        len(df) == len(izq) + len(der) - info["indicator"]["ambos"]
    if not filas_bien:
        info.update({"hecho": False, "motivo_parada": "las filas cambiaron en el cruce"})
        raise Parada(f"cruce {orden}: las filas cambiaron ({len(izq)} → {len(df)})", info)
    if not all(s["coincide"] for s in sumas):
        info.update({"hecho": False, "motivo_parada": "una suma de control cambió en el cruce"})
        raise Parada(f"cruce {orden}: una suma de control cambió", info)
    if not info["huerfanas_cuadran"]:
        info.update({"hecho": False, "motivo_parada": "las huérfanas contadas antes no son las left_only"})
        raise Parada(f"cruce {orden}: las huérfanas no cuadran con el cruce", info)
    info.update({"hecho": len(df) > 0 or len(izq) == 0, "motivo_parada": None})
    return df, info


# =====================================================================================================================
# 3 · Dimensiones (reglas de transformación §1)
# =====================================================================================================================

def construir_dim_centro(cc):
    """dim_centro_coste: clase_centro desde nodo_jerarquia (np.select con SIN_REGLA) y medida_actividad de D4."""
    nodo = cc["nodo_jerarquia"]
    condiciones, clases = [], []
    for modo, patron, clase in REGLAS_NODO:
        c = nodo.eq(patron) if modo == "igual" else nodo.str.startswith(patron)
        condiciones.append(c.fillna(False).astype(bool).to_numpy())
        clases.append(clase)
    clase = np.select(condiciones, clases, default=SIN_REGLA)
    sin_regla = int((clase == SIN_REGLA).sum())
    if sin_regla:
        raise Parada(f"{sin_regla} centros con un nodo_jerarquia que no está en las reglas: clase {SIN_REGLA}")
    d = cc.copy()
    d["clase_centro"] = clase
    medida = pd.Series([None] * len(d), index=d.index, dtype="object")
    principal, auxiliar = d["clase_centro"].eq("principal"), d["clase_centro"].eq("auxiliar")
    medida[principal] = d.loc[principal, "centro_coste"].map(MEDIDA_PRINCIPAL)
    medida[auxiliar] = MEDIDA_AUXILIARES
    sin_medida = int((principal & medida.isna()).sum())
    if sin_medida:
        raise Parada(f"{sin_medida} centros principales sin medida de actividad en D4")
    d["medida_actividad"] = medida.astype("str")
    return d


def construir_dim_cuenta(cu):
    """dim_cuenta: flexibiliza es verdadero en las cuentas de gasto variables y en la de energía (D4, punto 1)."""
    d = cu.copy()
    variable = d["naturaleza"].eq(NATURALEZA_GASTO).fillna(False) & d["comportamiento"].eq(COMPORTAMIENTO_FLEXIBLE).fillna(False)
    d["flexibiliza"] = (variable | d["cuenta"].eq(CUENTA_ENERGIA).fillna(False)).astype(bool)
    return d


def construir_dim_proyecto(elementos, proyectos):
    """dim_proyecto: cada elemento con los atributos de su proyecto (cruce 1, N:1 por la izquierda)."""
    df, info = cruzar(1, "elementos_pep", "proyectos", elementos, proyectos, ["proyecto"], "N:1", "left",
                      [("presupuesto", "presupuesto", "partida")], sufijos=("", "_proyecto"))
    return df.drop(columns="_merge"), info


# =====================================================================================================================
# 4 · Hechos con su mes (reglas de transformación §2)
# =====================================================================================================================

def con_mes(df, fecha):
    """Copia de la tabla con la columna mes, el primer día del mes con que se une al Calendario."""
    d = df.copy()
    d["mes"] = mes_de_ejercicio(d["ejercicio"], d["periodo"]) if fecha == "ejercicio+periodo" else mes_de(d[fecha])
    return d


def separar_amortizacion(am):
    """Parte la amortización: área 1 contable con mes; área 15 fiscal con anio, el año cerrado (diseño, decisión 1)."""
    otras = ~am["area_amortizacion"].isin([AREA_CONTABLE, AREA_FISCAL])
    if otras.any():
        raise Parada(f"{int(otras.sum())} filas de amortización de un área que no es la {AREA_CONTABLE} ni la {AREA_FISCAL}")
    contable = am.loc[am["area_amortizacion"].eq(AREA_CONTABLE)].reset_index(drop=True)
    contable["mes"] = mes_de(contable["periodo"])
    fiscal = am.loc[am["area_amortizacion"].eq(AREA_FISCAL)].reset_index(drop=True)
    fiscal["anio"] = a_fecha(fiscal["periodo"]).dt.year.astype("int64")
    return contable, fiscal


# =====================================================================================================================
# 5 · Clase D16 y pedido avisado (reglas de transformación §3)
# =====================================================================================================================

def clase_d16_de_pedidos(pedidos, sucesos):
    """Clase D16 de cada pedido por el tipo de su parada (cruce 2). Sin suceso es id_suceso vacío; un id_suceso que
    no está en las paradas recibe SIN_REGLA y para el script."""
    df, info = cruzar(2, "hechos_pedidos", "hechos_sucesos_mantenimiento", pedidos, sucesos[["id_suceso", "tipo"]],
                      ["id_suceso"], "N:1", "left",
                      [(c, c, "partida") for c in ("importe_pedido", "importe_recibido", "importe_facturado")])
    tipo = df["tipo"]
    condiciones = [tipo.eq(TIPO_CORRECTIVO).fillna(False), tipo.eq(TIPO_PREVENTIVO).fillna(False),
                   df["id_suceso"].isna(), tipo.notna()]
    clase = np.select([c.astype(bool).to_numpy() for c in condiciones],
                      ["correctivo", "preventivo", "resto", "resto"], default=SIN_REGLA)
    sin_regla = int((clase == SIN_REGLA).sum())
    info["sin_regla"] = sin_regla
    if sin_regla:
        raise Parada(f"{sin_regla} pedidos con un id_suceso que no está en las paradas: clase {SIN_REGLA}", info)
    por_pedido = pd.Series(clase, index=df["pedido"].to_numpy())
    return pedidos["pedido"].map(por_pedido).astype("str"), info


def calcular_avisado(fecha_pedido, fecha_recepcion):
    """D17: verdadero si el pedido es anterior al primer día del mes en que se recibe; vacío si no se ha recibido."""
    pedido = a_fecha(fecha_pedido)
    mes_recepcion = mes_de(fecha_recepcion)
    avisado = pd.Series(pd.array((pedido < mes_recepcion).to_numpy(), dtype="boolean"), index=fecha_pedido.index)
    avisado[mes_recepcion.isna().to_numpy() | pedido.isna().to_numpy()] = pd.NA
    return avisado


def pedido_de_partidas(partidas, pedidos):
    """Fecha de pedido, clase D16 y avisado de cada partida con pedido (cruce 3, N:1 por la izquierda)."""
    df, info = cruzar(3, "hechos_partidas", "hechos_pedidos", partidas,
                      pedidos[["pedido", "fecha_pedido", "clase_d16", "avisado"]], ["pedido"], "N:1", "left",
                      [("importe", "importe", "partida")])
    return df.drop(columns="_merge"), info


# =====================================================================================================================
# 6 · Real y presupuesto por centro, cuenta y mes (reglas de transformación §4)
# =====================================================================================================================

def construir_calendario_mensual(cal):
    """Una fila por mes del Calendario con su mes_cerrado; para si un mes tiene días cerrados y abiertos a la vez."""
    distintos = cal.groupby("inicio_mes")["mes_cerrado"].nunique()
    if (distintos > 1).any():
        raise Parada("un mes del Calendario tiene días cerrados y sin cerrar")
    out = cal.drop_duplicates("inicio_mes")[["inicio_mes", "mes_cerrado"]].rename(columns={"inicio_mes": "mes"})
    out["mes"] = out["mes"].astype("datetime64[us]")
    out["mes_cerrado"] = out["mes_cerrado"].astype(bool)
    return out.reset_index(drop=True)


def calcular_actividad(hp, hact, dcc):
    """Actividad presupuestada de D4, punto 3, con los datos y todos sus decimales (reglas de negocio 1.12).

    - peso de agosto: presupuesto de la cuenta 628 de los centros de la planta (clase distinta de la división solar)
      en agosto ÷ el de un mes normal; los importes se suman en céntimos enteros. Para si no da lo mismo en todos los
      años y en los once meses normales.
    - rendimiento de molienda, flotación y expedición: sus toneladas reales de 2023 a 2025 ÷ las de trituración;
      para si a un centro le falta algún mes de esos años.
    - toneladas del año: 1,2 millones × rendimiento; un mes normal = año ÷ (11 + peso); agosto = normal × peso.
    """
    # Peso de agosto con la planta, sin la división solar y sin el presupuesto de otras cuentas
    planta = set(dcc.loc[~dcc["clase_centro"].eq("division_solar"), "centro_coste"])
    energia = hp.loc[hp["cuenta"].eq(CUENTA_ENERGIA) & hp["centro_coste"].isin(planta)].copy()
    energia["cent"] = en_centimos(energia["importe"])
    por_mes = energia.groupby("mes")["cent"].sum()
    en_agosto = por_mes.index.month == MES_AGOSTO
    agosto, normales = por_mes[en_agosto], por_mes[~en_agosto]
    if agosto.empty or len(normales) != 11 * len(agosto) or (normales <= 0).any():
        raise Parada("el presupuesto de energía de la planta no trae un agosto y once meses normales por año")
    peso = 11 * int(agosto.sum()) / int(normales.sum())
    razones = [int(agosto[agosto.index.year == m.year].iloc[0]) / int(v) for m, v in normales.items()]
    desviacion = max(abs(r - peso) for r in razones)
    if desviacion > TOLERANCIA_PESO:
        raise Parada(f"el peso de agosto no es el mismo en todos los años y meses normales: {desviacion}")

    # Rendimiento de cada centro sobre trituración: una cifra por centro y mes, de la tabla de actividad
    desde, hasta = ANIOS_RENDIMIENTO
    pares = set(MEDIDA_PRINCIPAL.items())
    act = hact.loc[[x in pares for x in zip(hact["centro_coste"], hact["medida"])]]
    act = act.loc[act["mes"].dt.year.between(desde, hasta)]
    meses_esperados = 12 * (hasta - desde + 1)
    toneladas = {}
    for centro in MEDIDA_PRINCIPAL:
        propias = act.loc[act["centro_coste"].eq(centro)]
        if len(propias) != meses_esperados or propias["mes"].duplicated().any():
            raise Parada(f"{centro} no tiene sus {meses_esperados} meses de toneladas reales de {desde} a {hasta}")
        toneladas[centro] = math.fsum(propias["cantidad"])
    rendimiento = {c: v / toneladas[CENTRO_MEDIDA_AUXILIARES] for c, v in toneladas.items()}

    # Toneladas del año, de un mes normal y de agosto
    por_centro = {}
    for centro, r in rendimiento.items():
        anual = ACTIVIDAD_ANUAL * r
        normal = anual / (11 + peso)
        por_centro[centro] = {"anual": anual, "normal": normal, "agosto": normal * peso}
    return {"peso_agosto": peso, "peso_desviacion_maxima": desviacion, "peso_meses_comparados": len(razones),
            "rendimiento": rendimiento, "toneladas": por_centro}


def toneladas_presupuestadas(medida, mes, centro, actividad):
    """Actividad presupuestada de D4, punto 3: la de agosto o la de un mes normal de cada centro; vacía sin medida.

    Cada principal lleva la suya; los auxiliares toman la de trituración, que es la que entra en la planta.
    """
    agosto = mes.dt.month.eq(MES_AGOSTO)
    clave = centro.where(centro.isin(list(actividad["toneladas"])), CENTRO_MEDIDA_AUXILIARES).where(medida.notna())
    normal = clave.map({k: v["normal"] for k, v in actividad["toneladas"].items()})
    de_agosto = clave.map({k: v["agosto"] for k, v in actividad["toneladas"].items()})
    return de_agosto.where(agosto, normal).astype("float64")


def construir_real_presupuesto(hp, hpart, dcu, dcc, hact, calm, actividad):
    """real_presupuesto_mes: cruce 4 completo por los dos lados y cruces 5, 6 y 7 por la izquierda.

    Las partidas de gasto con centro de los meses cerrados se suman por centro, cuenta y mes en céntimos enteros. El
    presupuesto queda vacío sin fila de presupuesto; el real vale cero en un mes cerrado sin partidas y queda vacío en
    uno sin cerrar. Las toneladas presupuestadas salen de la actividad calculada con calcular_actividad. Devuelve la
    tabla, los cuatro cruces y las sumas de control.
    """
    claves = ["centro_coste", "cuenta", "mes"]
    hp, hpart, hact = hp.copy(), hpart.copy(), hact.copy()
    for t in (hp, hpart, hact):
        t["mes"] = t["mes"].astype("datetime64[us]")
    gasto = set(dcu.loc[dcu["naturaleza"].eq(NATURALEZA_GASTO).fillna(False), "cuenta"])
    cerrados = set(calm.loc[calm["mes_cerrado"], "mes"])
    es_gasto = hpart["centro_coste"].notna() & hpart["cuenta"].isin(gasto)
    en_alcance = hpart["mes"].isin(cerrados)
    pg = hpart.loc[es_gasto & en_alcance].copy()
    pg["cent"] = en_centimos(pg["importe"])
    hp["cent"] = en_centimos(hp["importe"])

    # 6.1 · Agregar antes del cruce 4: los flujos se suman al grano del presupuesto
    real = pg.groupby(claves, as_index=False).agg(real_cent=("cent", "sum"))
    pres = hp.groupby(claves, as_index=False).agg(presupuesto_cent=("cent", "sum"))
    real["real"] = euros(real["real_cent"].astype("int64"))
    pres["presupuesto"] = euros(pres["presupuesto_cent"].astype("int64"))
    control = {"presupuesto_cent": int(hp["cent"].sum()), "real_cent": int(pg["cent"].sum()), "partidas_real": len(pg),
               "partidas_gasto_fuera_de_meses_cerrados": int((es_gasto & ~en_alcance).sum()),
               "filas_presupuesto": len(hp)}

    # 6.2 · Cruce 4: presupuesto con real, completo por los dos lados (diseño §8, decisión 5)
    df, c4 = cruzar(4, "hechos_presupuesto", "partidas de gasto con centro",
                    pres[claves + ["presupuesto"]], real[claves + ["real"]], claves, "1:1", "outer",
                    [("presupuesto", "presupuesto", "partida"), ("real", "real", "se_une")])
    origen = df["_merge"].astype("str").map({"both": "ambos", "left_only": "solo_presupuesto",
                                             "right_only": "solo_real"})

    # 6.3 · mes_cerrado del Calendario: búsqueda por mes validada N:1
    df = df.merge(calm, on="mes", how="left", validate="many_to_one")
    if df["mes_cerrado"].isna().any():
        raise Parada(f"{int(df['mes_cerrado'].isna().sum())} filas con un mes fuera del Calendario")
    df["mes_cerrado"] = df["mes_cerrado"].astype(bool)
    df["real"] = df["real"].where(df["real"].notna() | ~df["mes_cerrado"], 0.0)
    control.update({"filas": len(df), "ambos": int(origen.eq("ambos").sum()),
                    "solo_presupuesto": int(origen.eq("solo_presupuesto").sum()),
                    "solo_presupuesto_cerrados": int((origen.eq("solo_presupuesto") & df["mes_cerrado"]).sum()),
                    "solo_presupuesto_sin_cerrar": int((origen.eq("solo_presupuesto") & ~df["mes_cerrado"]).sum()),
                    "solo_real": int(origen.eq("solo_real").sum())})
    df = df.drop(columns="_merge")
    mags = [("presupuesto", "presupuesto", "partida"), ("real", "real", "partida")]

    # 6.4 · Cruces 5 y 6: atributos de la cuenta y del centro
    df, c5 = cruzar(5, "real_presupuesto_mes", "dim_cuenta", df,
                    dcu[["cuenta", "naturaleza", "comportamiento", "flexibiliza"]], ["cuenta"], "N:1", "left", mags)
    df, c6 = cruzar(6, "real_presupuesto_mes", "dim_centro_coste", df.drop(columns="_merge"),
                    dcc[["centro_coste", "clase_centro", "medida_actividad"]], ["centro_coste"], "N:1", "left", mags)
    df = df.drop(columns="_merge")

    # 6.5 · Cruce 7: toneladas reales de la medida de D4 de cada centro; los auxiliares toman las de trituración
    df["centro_medida"] = np.select([df["clase_centro"].eq("principal").to_numpy(),
                                     df["clase_centro"].eq("auxiliar").to_numpy()],
                                    [df["centro_coste"].to_numpy(dtype=object), CENTRO_MEDIDA_AUXILIARES], default=None)
    df["centro_medida"] = df["centro_medida"].astype("str")
    pares = set(MEDIDA_PRINCIPAL.items())
    act = hact.loc[[p in pares for p in zip(hact["centro_coste"], hact["medida"])],
                   ["centro_coste", "medida", "mes", "cantidad"]]
    act = act.rename(columns={"centro_coste": "centro_medida", "medida": "medida_actividad",
                              "cantidad": "toneladas_reales"})
    df, c7 = cruzar(7, "real_presupuesto_mes", "hechos_actividad", df, act,
                    ["centro_medida", "medida_actividad", "mes"], "N:1", "left", mags)
    df = df.drop(columns=["_merge", "centro_medida"])
    df["toneladas_reales"] = df["toneladas_reales"].where(df["mes_cerrado"])
    df["toneladas_presupuestadas"] = toneladas_presupuestadas(df["medida_actividad"], df["mes"], df["centro_coste"], actividad)

    columnas = ["centro_coste", "cuenta", "mes", "presupuesto", "real", "mes_cerrado", "clase_centro",
                "medida_actividad", "naturaleza", "comportamiento", "flexibiliza", "toneladas_reales",
                "toneladas_presupuestadas"]
    df = df[columnas].sort_values(claves).reset_index(drop=True)
    return df, [c4, c5, c6, c7], control


def comprobar_cuadre_real(rpm, control):
    """Para si el presupuesto o el real de la tabla no suman, al céntimo, lo que sus tablas de origen."""
    real, pres = suma_cent(rpm["real"]), suma_cent(rpm["presupuesto"])
    if real != control["real_cent"] or pres != control["presupuesto_cent"]:
        raise Parada(f"real_presupuesto_mes no cuadra: real {euros(real)} frente a {euros(control['real_cent'])}; "
                     f"presupuesto {euros(pres)} frente a {euros(control['presupuesto_cent'])}")
    return {"real": euros(real), "presupuesto": euros(pres)}


# =====================================================================================================================
# 7 · Registro de exclusiones (reglas de transformación §5; reglas de negocio §7, población)
# =====================================================================================================================

def activos_por_mes(activos, meses):
    """Pares activo-mes: vivos al último día del mes, antes del alta, después de la baja y en curso (la 232)."""
    definitivos = activos.loc[activos["cuenta"] != CUENTA_EN_CURSO]
    alta, baja = a_fecha(definitivos["fecha_alta"]), a_fecha(definitivos["fecha_baja"])
    r = {"pares": 0, "vivos": 0, "antes_del_alta": 0, "despues_de_la_baja": 0, "en_curso": 0}
    for mes in meses:
        fin = mes + pd.offsets.MonthEnd(0)
        dado_de_alta = alta <= fin
        de_baja = baja.notna() & (baja <= fin)
        r["vivos"] += int((dado_de_alta & ~de_baja).sum())
        r["antes_del_alta"] += int((~dado_de_alta).sum())
        r["despues_de_la_baja"] += int((dado_de_alta & de_baja).sum())
        r["en_curso"] += int((activos["cuenta"] == CUENTA_EN_CURSO).sum())
    r["pares"] = r["vivos"] + r["antes_del_alta"] + r["despues_de_la_baja"] + r["en_curso"]
    return r


def exclusiones(t, calm):
    """Cuenta cada clase de exclusión sobre las tablas transformadas, con su importe en euros exactos."""
    hp_, hpr, hpm = t["hechos_partidas"], t["hechos_presupuesto"], t["hechos_presupuesto_mantenimiento"]
    dcu, dcc, ob, af = t["dim_cuenta"], t["dim_centro_coste"], t["hechos_obras"], t["dim_activo"]
    gasto = set(dcu.loc[dcu["naturaleza"].eq(NATURALEZA_GASTO), "cuenta"])
    es_gasto = hp_["centro_coste"].notna() & hp_["cuenta"].isin(gasto)
    cerrados = calm.loc[calm["mes_cerrado"], "mes"]
    abiertos = set(calm.loc[~calm["mes_cerrado"], "mes"])
    fc = a_fecha(hp_["fecha_contabilizacion"])
    fin = pd.Timestamp(ULTIMO_MES_CERRADO + "-01") + pd.offsets.MonthEnd(0)
    imp = lambda df, m: euros(suma_cent(df.loc[m, "importe"]))
    r = []
    fuera = (fc < pd.Timestamp(ALCANCE_DESDE)) | (fc > fin)
    r.append({"id": "EX-01", "filas": int(fuera.sum()), "importe": imp(hp_, fuera)})
    ab, abm = hpr["mes"].isin(abiertos), hpm["mes"].isin(abiertos)
    r.append({"id": "EX-02", "filas": int(ab.sum()), "importe": imp(hpr, ab),
              "filas_presupuesto_mantenimiento": int(abm.sum()), "importe_presupuesto_mantenimiento": imp(hpm, abm)})
    r.append({"id": "EX-03", "filas": int((~es_gasto).sum()), "importe": imp(hp_, ~es_gasto)})
    anual = hpr.groupby(["ejercicio", "centro_coste", "cuenta"])["importe"].sum()
    con_pres = set(anual[anual != 0].index)
    claves = list(zip(hp_["ejercicio"], hp_["centro_coste"], hp_["cuenta"]))
    sin_pres = es_gasto & pd.Series([k not in con_pres for k in claves], index=hp_.index)
    r.append({"id": "EX-04", "filas": int(sin_pres.sum()), "importe": imp(hp_, sin_pres),
              "combinaciones": len({k for k, s in zip(claves, sin_pres) if s})})
    clase = hp_["centro_coste"].map(dcc.set_index("centro_coste")["clase_centro"])
    aux, sol = es_gasto & clase.eq("auxiliar"), es_gasto & clase.eq("division_solar")
    r.append({"id": "EX-05", "centros": int((~dcc["clase_centro"].eq("principal")).sum()),
              "filas": int((aux | sol).sum()), "filas_auxiliares": int(aux.sum()), "importe_auxiliares": imp(hp_, aux),
              "filas_division_solar": int(sol.sum()), "importe_division_solar": imp(hp_, sol)})
    act = t["hechos_actividad"]
    por_centro = {}
    for centro, medida in MEDIDA_PRINCIPAL.items():
        filas = act.loc[act["centro_coste"].eq(centro) & act["medida"].eq(medida) & (act["cantidad"] > 0)]
        por_centro[centro] = int((~cerrados.isin(set(filas["mes"]))).sum())
    r.append({"id": "EX-06", "filas": sum(por_centro.values()), "por_centro": por_centro})
    sin_fin = ob["mes"].isna()
    r.append({"id": "EX-07", "filas": int(sin_fin.sum()), "importe": imp(ob, sin_fin)})
    liq = hp_["origen"].eq(ORIGEN_LIQUIDACION) & hp_["elemento_pep"].notna()
    r.append({"id": "EX-08", "filas": int(liq.sum()), "importe": imp(hp_, liq)})
    dp = t["dim_proyecto"]
    obras = dp["tipo"].eq(TIPO_PROYECTO_OBRAS)
    r.append({"id": "EX-09", "filas": int(obras.sum()), "importe": euros(suma_cent(dp.loc[obras, "presupuesto"]))})
    meses = list(cerrados.sort_values())
    v = activos_por_mes(af, meses)
    baja = a_fecha(af["fecha_baja"])
    bajas = int(((af["cuenta"] != CUENTA_EN_CURSO) & baja.notna() & (baja >= meses[0]) & (baja <= fin)).sum())
    r.append({"id": "EX-10", "filas": v["antes_del_alta"] + v["despues_de_la_baja"], **v,
              "bajas_en_el_periodo": bajas, "activos_en_curso": int((af["cuenta"] == CUENTA_EN_CURSO).sum())})
    return r


def comparar_exclusiones(propias, del_diseno):
    """Compara cada cifra de cada clase con la del registro del diseño; añade los textos del diseño."""
    diseno = {e["id"]: e for e in del_diseno}
    out = []
    for e in propias:
        d = diseno.get(e["id"], {})
        numericas = [k for k, v in e.items() if k != "id" and isinstance(v, (int, float)) and k in d]
        distintas = {k: {"aqui": e[k], "diseno": d[k]} for k in numericas if e[k] != d[k]}
        if isinstance(e.get("por_centro"), dict) and e["por_centro"] != d.get("por_centro"):
            distintas["por_centro"] = {"aqui": e["por_centro"], "diseno": d.get("por_centro")}
        out.append({**e, "que_sale": d.get("que_sale"), "de_que_calculo": d.get("de_que_calculo"),
                    "recuperable": d.get("recuperable"), "coincide": not distintas and bool(d),
                    "distintas": distintas})
    return out


# =====================================================================================================================
# 8 · Registro de transformaciones: una ficha por regla nueva o cambiada
# =====================================================================================================================

ETIQUETAS = ["Tabla y columna", "Cómo estaba", "Problema o finalidad", "Decisión", "Qué se hizo",
             "Quién y con qué permiso", "Comprobación", "Cómo quedó", "Cómo deshacer"]
MARCA = re.compile(r"^## (R-\d{3}) ·[^\n]*\n\n<!-- transformacion: (\S+) · firma: (\w+) -->", flags=re.M)


def firma_de(regla):
    """Huella corta de la definición de una regla: cambia solo si cambia la regla."""
    return hashlib.sha256(json.dumps(regla, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]


def fichas_por_clave(texto):
    """Número de la última ficha de cada transformación del registro."""
    return {clave: num for num, clave, _ in MARCA.findall(texto)}


def escribir_fichas(ruta, fichas):
    """Añade al registro la ficha de cada regla nueva o cambiada; no toca las que ya tiene. Devuelve los números."""
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else "# Registro de transformaciones\n"
    firmas = {clave: firma for _, clave, firma in MARCA.findall(texto)}
    siguiente = max([int(n) for n in re.findall(r"^## R-(\d{3}) ·", texto, flags=re.M)], default=0) + 1
    nuevas = []
    for f in fichas:
        firma = firma_de(f["regla"])
        if firmas.get(f["clave"]) == firma:
            continue
        num = f"R-{siguiente:03d}"
        siguiente += 1
        cabecera = [f"## {num} · {f['titulo']}", "", f"<!-- transformacion: {f['clave']} · firma: {firma} -->", ""]
        if f["clave"] in firmas:
            cabecera += ["La regla de esta transformación cambió: esta ficha sustituye a la anterior.", ""]
        cuerpo = []
        for i, (etiqueta, campo) in enumerate(zip(ETIQUETAS, f["campos"]), start=1):
            cuerpo += [f"**{i}. {etiqueta}.** {campo}", ""]
        texto = texto.rstrip("\n") + "\n\n" + "\n".join(cabecera + cuerpo).rstrip("\n") + "\n"
        nuevas.append(num)
    if nuevas:
        ruta.write_text(texto, encoding="utf-8")
    return nuevas


def codigo(funcion):
    """Bloque de código de una función del script, para la ficha."""
    return "\n\n```python\n" + inspect.getsource(funcion).rstrip() + "\n```"


def miles(x, decimales=2):
    """Número con punto de miles y coma decimal."""
    if isinstance(x, float):
        return f"{x:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{x:,}".replace(",", ".")


def lista(d):
    """Diccionario de cifras como texto: «clave, cifra; clave, cifra»."""
    return "; ".join(f"`{k}`, {miles(v)}" for k, v in d.items())


PERMISO = ("El equipo de análisis de datos, con la petición 09, "
           "que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, "
           "aprobadas por la dirección financiera ese mismo día.")


def preparar_fichas(c):
    """Las cuatro fichas de la petición, con las cifras de esta ejecución (c son los controles)."""
    cls = c["clases_centro"]
    mant = c["mant_602_por_clase"]
    return [
        {"clave": "dimensiones", "titulo": "Las siete dimensiones y el cruce 1",
         "regla": {"nodos": REGLAS_NODO, "medida_principal": MEDIDA_PRINCIPAL, "medida_auxiliares": MEDIDA_AUXILIARES,
                   "centro_medida_auxiliares": CENTRO_MEDIDA_AUXILIARES, "gasto": NATURALEZA_GASTO,
                   "flexible": COMPORTAMIENTO_FLEXIBLE, "energia": CUENTA_ENERGIA, "cruce_1": PLAN_ESPERADO[1]},
         "campos": [
             "`dim_centro_coste` con `clase_centro` y `medida_actividad`; `dim_cuenta` con `flexibiliza`; "
             "`dim_proyecto`, de `elementos_pep` con los atributos de `proyectos`; `dim_activo`, `dim_proveedor`, "
             "`dim_cliente` y `dim_comercial` sin columnas nuevas.",
             "Los maestros corregidos (centros, cuentas, activos, proveedores, clientes y comerciales), con los "
             "elementos de proyecto y los proyectos en dos tablas. No había clase de centro, medida de actividad ni "
             "marca de las cuentas que se flexibilizan.",
             "El presupuesto flexible (D4), el reparto (D5) y el coste por tonelada necesitan saber la clase de cada "
             "centro, su medida de actividad y qué cuentas se flexibilizan. La previsión a terminación lee el "
             "proyecto de cada elemento.",
             "Reglas de transformación §1: la clase sale de `nodo_jerarquia` (reglas de negocio §3, diseño §3); la medida, de "
             "D4 punto 2; `flexibiliza`, de D4 punto 1. El proyecto se junta al elemento con el cruce 1 del plan, N:1 "
             "por la izquierda. `importe_aprobado` es del proyecto: se repite en cada elemento y no se suma.",
             "En `scripts/05_transformacion_datos.py`, apartado 3. La clase lleva `SIN_REGLA` por defecto y el script "
             "para si algún centro lo recibe." + codigo(construir_dim_centro),
             PERMISO,
             f"Filas de las dimensiones, las de su tabla: {lista(c['dim_filas'])}. Claves repetidas: "
             f"{c['dim_claves_repetidas']}. Principales: {', '.join(cls['principal'])}. Auxiliares: "
             f"{', '.join(cls['auxiliar'])}. División solar: {', '.join(cls['division_solar'])}. `flexibiliza` es "
             f"verdadero en {', '.join(c['cuentas_flexibiliza'])}. Elementos sin proyecto: "
             f"{c['dim_proyecto_sin_proyecto']}; el presupuesto de los elementos suma lo mismo antes y después.",
             "`data/processed/dim_*.parquet`, una tabla por dimensión.",
             "Borrar las siete `dim_*.parquet`. Las tablas corregidas no cambian."]},
        {"clave": "hechos_mes", "titulo": "Las tablas de hechos con su mes y la amortización en dos",
         "regla": {"mes_de": MES_DE, "sin_mes": SIN_MES, "areas": [AREA_CONTABLE, AREA_FISCAL]},
         "campos": [
             "Catorce tablas de hechos más `claves_reparto`, con la columna nueva `mes`. "
             "`hechos_amortizacion_fiscal` lleva `anio` en su lugar; `hechos_flujos_proyecto` no lleva mes.",
             "Cada tabla traía su fecha (día, día y hora, o ejercicio y periodo en texto). La amortización mezclaba "
             "el área 1, contable por mes, con el área 15, fiscal por año.",
             "Cada hecho se une al Calendario por el primer día de su mes (diseño §6). Si las dos áreas fueran "
             "juntas, la fiscal fechada el 1 de diciembre se sumaría a la contable de diciembre.",
             "Reglas de transformación §2 y decisión 1 del diseño. El mes de los pedidos es el de recepción, porque "
             "el real nace con la entrada (D2); el de las obras, el de fin (reglas de negocio §5). `acumulada` es un saldo que no "
             "se suma entre meses ni entre años.",
             "En `scripts/05_transformacion_datos.py`, apartado 4." + codigo(separar_amortizacion),
             PERMISO,
             f"Cada tabla tiene las filas de su origen: {lista(c['hechos_filas'])}. "
             f"Las partidas suman {miles(c['hechos_partidas_importe'])} €; el presupuesto, "
             f"{miles(c['hechos_presupuesto_importe'])} €. Amortización contable: {miles(c['amortizacion_contable_filas'])} "
             f"filas con {miles(c['amortizacion_contable_dotacion'])} € de dotación. Fiscal: "
             f"{miles(c['amortizacion_fiscal_filas'])} filas con {miles(c['amortizacion_fiscal_dotacion'])} €. Juntas "
             f"suman las {miles(c['amortizacion_juntas_filas'])} filas y los "
             f"{miles(c['amortizacion_juntas_dotacion'])} € de la corrección. Quedan sin mes "
             f"{c['pedidos_sin_recibir']} pedidos sin recibir y {c['hechos_obras_sin_mes']} obras sin terminar.",
             "`data/processed/hechos_*.parquet` y `claves_reparto.parquet`, con las columnas de su tabla corregida "
             "más `mes` o `anio`.",
             "Borrar esas tablas. Las tablas corregidas no cambian."]},
        {"clave": "d16_avisado", "titulo": "La clase D16 y el pedido avisado, con los cruces 2 y 3",
         "regla": {"correctivo": TIPO_CORRECTIVO, "preventivo": TIPO_PREVENTIVO, "sin_suceso": "id_suceso vacío",
                   "avisado": "fecha_pedido < primer día del mes de fecha_recepcion",
                   "cruces": [PLAN_ESPERADO[2], PLAN_ESPERADO[3]]},
         "campos": [
             "`hechos_pedidos.clase_d16` y `hechos_pedidos.avisado`; en `hechos_partidas`, `fecha_pedido`, "
             "`clase_d16` y `avisado` de su pedido.",
             "El pedido traía su `id_suceso` y sus fechas; la partida, su `pedido`. Ninguna tabla decía la clase de "
             "mantenimiento ni si el pedido estuvo en el comprometido de un cierre anterior.",
             "D16 separa el real de repuestos de mantenimiento en correctivo, preventivo y resto. D17 mide qué parte "
             "del sobrecoste se vio antes de recibir lo pedido.",
             "Reglas de transformación §3. Correctivo, un pedido ligado a una parada de tipo avería; preventivo, a una "
             "de tipo mantenimiento; resto, todo lo demás, sin suceso o de otro tipo (D16). Avisado, si se pidió antes "
             "del primer día del mes en que se recibe; vacío si no se ha recibido (D17). Un `id_suceso` que no está en "
             "las paradas recibe `SIN_REGLA` y para el script.",
             "En `scripts/05_transformacion_datos.py`, apartado 5." + codigo(clase_d16_de_pedidos)
             + codigo(calcular_avisado),
             PERMISO,
             f"Pedidos por clase: {lista(c['pedidos_por_clase'])}. Avisados, "
             f"{miles(c['pedidos_avisados'])}; sin avisar, {miles(c['pedidos_sin_avisar'])}; sin recibir, "
             f"{c['pedidos_sin_recibir']}. Partidas sin pedido, {miles(c['hechos_partidas_sin_pedido'])}, con las tres "
             f"columnas vacías. Partidas de la 602 de mantenimiento: correctivo {miles(mant['correctivo']['partidas'])} y "
             f"{miles(mant['correctivo']['importe'])} €; preventivo {miles(mant['preventivo']['partidas'])} y "
             f"{miles(mant['preventivo']['importe'])} €; resto {miles(mant['resto']['partidas'])} y "
             f"{miles(mant['resto']['importe'])} €. Ningún pedido ni ninguna partida gana o pierde filas.",
             "Tres columnas nuevas en `hechos_pedidos.parquet` y en `hechos_partidas.parquet`.",
             "Quitar esas columnas o volver a generar las dos tablas sin ellas. Las tablas corregidas no cambian."]},
        {"clave": "real_presupuesto", "titulo": "Real y presupuesto por centro, cuenta y mes, con los cruces 4 a 7",
         "regla": {"gasto": NATURALEZA_GASTO, "actividad_anual": ACTIVIDAD_ANUAL, "cuenta_peso": CUENTA_ENERGIA,
                   "anios_rendimiento": list(ANIOS_RENDIMIENTO), "agosto": MES_AGOSTO,
                   "calculo": "peso = agosto ÷ mes normal de la 628 de la planta; rendimiento sobre trituración; "
                              "normal = año ÷ (11 + peso); agosto = normal × peso",
                   "centro_medida_auxiliares": CENTRO_MEDIDA_AUXILIARES, "medida_principal": MEDIDA_PRINCIPAL,
                   "cruces": [PLAN_ESPERADO[k] for k in (4, 5, 6, 7)]},
         "campos": [
             "Tabla nueva `real_presupuesto_mes`: `centro_coste`, `cuenta`, `mes`, `presupuesto`, `real`, "
             "`mes_cerrado`, `clase_centro`, `medida_actividad`, `naturaleza`, `comportamiento`, `flexibiliza`, "
             "`toneladas_reales` y `toneladas_presupuestadas`.",
             "El presupuesto venía por centro, cuenta y mes; el real, en partidas sueltas.",
             "Es la base de las preguntas 1 a 5: el presupuesto y el real al mismo grano, con lo que necesita el "
             "presupuesto flexible (D4).",
             "Reglas de transformación §4 y diseño §8. Las partidas de gasto con centro se suman por centro, cuenta "
             "y mes. El cruce 4 va completo por los dos lados: sin fila de presupuesto queda vacío (D10); en un mes "
             "cerrado sin partidas el real vale cero; en noviembre y diciembre de 2026 queda vacío (reglas de negocio §5). Las "
             "toneladas presupuestadas son las de D4 punto 3, calculadas con los datos y todos sus decimales: el peso "
             "de agosto sale del presupuesto de la 628 de la planta sin la división solar; el rendimiento de "
             "molienda, flotación y expedición, de sus toneladas reales de 2023 a 2025 sobre las de trituración; "
             "trituración y los auxiliares, 1,2 millones al año. Toneladas e importes no se suman entre centros.",
             "En `scripts/05_transformacion_datos.py`, apartado 6. Los importes se suman en céntimos enteros."
             + codigo(calcular_actividad) + codigo(toneladas_presupuestadas),
             PERMISO + " Las toneladas presupuestadas pasaron el 28/11/2026 de cifras redondeadas a un cálculo con los datos "
             "(reglas de negocio 1.12, reglas de transformación 1.2), que la dirección financiera aprobó ese día.",
             f"{miles(c['rpm_filas'])} filas: {miles(c['rpm_con_presupuesto_y_real'])} con presupuesto y real, "
             f"{c['rpm_solo_presupuesto']} solo con presupuesto ({c['rpm_solo_presupuesto_sin_cerrar']} de meses sin "
             f"cerrar y {c['rpm_solo_presupuesto_cerrados']} de meses cerrados) y {c['rpm_solo_real']} solo con real. "
             f"Presupuesto, {miles(c['rpm_presupuesto'])} €; real, {miles(c['rpm_real'])} € de "
             f"{miles(c['rpm_partidas_real'])} partidas de gasto con centro. Las dos sumas cuadran al céntimo con su "
             f"origen. Toneladas reales con dato en {miles(c['rpm_toneladas_reales_con_dato'])} filas. Peso de agosto, "
             f"{c['rpm_peso_agosto']}; toneladas de un mes normal y de agosto: {c['rpm_toneladas_mes']}.",
             "`data/processed/real_presupuesto_mes.parquet`, sin clave repetida.",
             "Borrar `real_presupuesto_mes.parquet`. Ninguna otra tabla depende de ella."]},
    ]


# =====================================================================================================================
# 9 · Transformación completa
# =====================================================================================================================

def transformar(datos, cal, tiempos):
    """Construye las 23 tablas y devuelve las tablas, los cruces y las sumas de control de real_presupuesto_mes."""
    t, cruces = {}, []
    reloj = time.perf_counter()

    # 9.1 · Dimensiones y cruce 1
    t["dim_centro_coste"] = construir_dim_centro(datos["centros_coste"])
    t["dim_cuenta"] = construir_dim_cuenta(datos["cuentas"])
    t["dim_proyecto"], c1 = construir_dim_proyecto(datos["elementos_pep"], datos["proyectos"])
    cruces.append(c1)
    for origen, nombre in DIMENSIONES.items():
        if nombre not in t:
            t[nombre] = datos[origen].copy()
    tiempos["dimensiones"] = round(time.perf_counter() - reloj, 2)
    reloj = time.perf_counter()

    # 9.2 · Hechos con su mes y amortización en dos
    for origen, (nombre, fecha) in MES_DE.items():
        t[nombre] = con_mes(datos[origen], fecha)
    for origen, nombre in SIN_MES.items():
        t[nombre] = datos[origen].copy()
    t["hechos_amortizacion_contable"], t["hechos_amortizacion_fiscal"] = separar_amortizacion(datos["amortizaciones"])
    tiempos["hechos"] = round(time.perf_counter() - reloj, 2)
    reloj = time.perf_counter()

    # 9.3 · Cruces 2 y 3: clase D16 y avisado en pedidos y partidas
    pedidos = t["hechos_pedidos"]
    pedidos["clase_d16"], c2 = clase_d16_de_pedidos(pedidos, t["hechos_sucesos_mantenimiento"])
    pedidos["avisado"] = calcular_avisado(pedidos["fecha_pedido"], pedidos["fecha_recepcion"])
    t["hechos_partidas"], c3 = pedido_de_partidas(t["hechos_partidas"], pedidos)
    cruces += [c2, c3]
    tiempos["cruces_2_y_3"] = round(time.perf_counter() - reloj, 2)
    reloj = time.perf_counter()

    # 9.4 · Cruces 4 a 7: real y presupuesto por centro, cuenta y mes
    calm = construir_calendario_mensual(cal)
    actividad = calcular_actividad(t["hechos_presupuesto"], t["hechos_actividad"], t["dim_centro_coste"])
    rpm, c47, control = construir_real_presupuesto(t["hechos_presupuesto"], t["hechos_partidas"], t["dim_cuenta"],
                                                   t["dim_centro_coste"], t["hechos_actividad"], calm, actividad)
    control["actividad"] = actividad
    control["cuadre"] = comprobar_cuadre_real(rpm, control)
    t["real_presupuesto_mes"] = rpm
    cruces += c47
    tiempos["real_presupuesto_mes"] = round(time.perf_counter() - reloj, 2)
    return t, cruces, control, calm


def controles_de(t, control, cruces):
    """Las cifras de control de la petición, calculadas sobre las tablas que se van a guardar."""
    dcc, dcu, hp_, hpe, rpm = (t["dim_centro_coste"], t["dim_cuenta"], t["hechos_partidas"], t["hechos_pedidos"],
                              t["real_presupuesto_mes"])
    dims = ["dim_centro_coste", "dim_cuenta", "dim_proyecto", "dim_activo", "dim_proveedor", "dim_cliente",
            "dim_comercial"]
    clave_dim = {"dim_centro_coste": "centro_coste", "dim_cuenta": "cuenta", "dim_proyecto": "elemento_pep",
                 "dim_activo": "activo", "dim_proveedor": "proveedor", "dim_cliente": "cliente",
                 "dim_comercial": "comercial"}
    hechos = [n for n, _ in MES_DE.values()] + list(SIN_MES.values()) + ["hechos_amortizacion_contable",
                                                                          "hechos_amortizacion_fiscal"]
    mant = hp_.loc[hp_["cuenta"].eq(CUENTA_REPUESTOS) & hp_["centro_coste"].eq(CENTRO_MANTENIMIENTO)]
    por_clase = {k: {"partidas": len(g), "importe": euros(suma_cent(g["importe"]))}
                 for k, g in mant.groupby("clase_d16", dropna=True)}
    ac, af_ = t["hechos_amortizacion_contable"], t["hechos_amortizacion_fiscal"]
    c1 = next(c for c in cruces if c["orden"] == 1)
    return {
        "dim_filas": {d: len(t[d]) for d in dims},
        "dim_claves_repetidas": int(sum(t[d][clave_dim[d]].duplicated().sum() for d in dims)),
        "clases_centro": {k: sorted(g["centro_coste"]) for k, g in dcc.groupby("clase_centro")},
        "cuentas_flexibiliza": sorted(dcu.loc[dcu["flexibiliza"], "cuenta"]),
        "dim_proyecto_sin_proyecto": c1["indicator"]["solo_partida"],
        "hechos_filas": {h: len(t[h]) for h in hechos},
        "hechos_partidas_importe": euros(suma_cent(hp_["importe"])),
        "hechos_partidas_sin_pedido": int(hp_["pedido"].isna().sum()),
        "hechos_presupuesto_importe": euros(suma_cent(t["hechos_presupuesto"]["importe"])),
        "hechos_obras_sin_mes": int(t["hechos_obras"]["mes"].isna().sum()),
        "amortizacion_contable_filas": len(ac),
        "amortizacion_contable_dotacion": euros(suma_cent(ac["dotacion"])),
        "amortizacion_fiscal_filas": len(af_),
        "amortizacion_fiscal_dotacion": euros(suma_cent(af_["dotacion"])),
        "amortizacion_juntas_filas": len(ac) + len(af_),
        "amortizacion_juntas_dotacion": euros(suma_cent(ac["dotacion"]) + suma_cent(af_["dotacion"])),
        "pedidos_por_clase": {k: int(v) for k, v in hpe["clase_d16"].value_counts().sort_index().items()},
        "pedidos_avisados": int(hpe["avisado"].eq(True).sum()),
        "pedidos_sin_avisar": int(hpe["avisado"].eq(False).sum()),
        "pedidos_sin_recibir": int(hpe["avisado"].isna().sum()),
        "mant_602_por_clase": por_clase,
        "mant_602_sin_pedido": int(mant["pedido"].isna().sum()),
        "rpm_filas": len(rpm),
        "rpm_claves_repetidas": int(rpm.duplicated(["centro_coste", "cuenta", "mes"]).sum()),
        "rpm_con_presupuesto_y_real": control["ambos"],
        "rpm_solo_presupuesto": control["solo_presupuesto"],
        "rpm_solo_presupuesto_sin_cerrar": control["solo_presupuesto_sin_cerrar"],
        "rpm_solo_presupuesto_cerrados": control["solo_presupuesto_cerrados"],
        "rpm_solo_real": control["solo_real"],
        "rpm_filas_cerradas": int(rpm["mes_cerrado"].sum()),
        "rpm_filas_sin_cerrar": int((~rpm["mes_cerrado"]).sum()),
        "rpm_presupuesto": control["cuadre"]["presupuesto"],
        "rpm_real": control["cuadre"]["real"],
        "rpm_partidas_real": control["partidas_real"],
        "rpm_toneladas_reales_con_dato": int(rpm["toneladas_reales"].notna().sum()),
        "rpm_peso_agosto": control["actividad"]["peso_agosto"],
        "rpm_toneladas_mes": "; ".join(f"{k}, {v['normal']:.4f} y {v['agosto']:.4f}"
                                       for k, v in control["actividad"]["toneladas"].items()),
        "rpm_filas_division_solar": int(rpm["clase_centro"].eq("division_solar").sum()),
    }


# =====================================================================================================================
# 10 · Validaciones: cada una se calcula con lo que se ejecutó
# =====================================================================================================================

def validar(datos, t, cruces, control, calm):
    """Comprueba el efecto de las transformaciones antes de guardar nada."""
    v = []

    def anota(validacion, condicion, detalle=None):
        """Apunta una validación con su resultado calculado."""
        v.append({"validacion": validacion, "resultado": RESULTADO[bool(condicion)], "detalle": detalle})

    # Dimensiones: filas de su tabla y clave única
    for origen, nombre in DIMENSIONES.items():
        clave = datos[origen].columns[0]
        anota(f"{nombre}: filas de {origen} y clave {clave} única",
              len(t[nombre]) == len(datos[origen]) and not t[nombre][clave].duplicated().any()
              and t[nombre][clave].notna().all(), {"filas": len(t[nombre])})
    dp = t["dim_proyecto"]
    anota("dim_proyecto: filas de elementos_pep, elemento único, ninguno sin proyecto",
          len(dp) == len(datos["elementos_pep"]) and not dp["elemento_pep"].duplicated().any()
          and dp["nombre_proyecto"].notna().all(), {"filas": len(dp)})

    # Hechos: filas y columnas de origen sin cambios; magnitudes en euros al céntimo
    for origen, (nombre, fecha) in list(MES_DE.items()) + [(o, (n, None)) for o, n in SIN_MES.items()]:
        orig, out = datos[origen], t[nombre]
        iguales = len(out) == len(orig) and out[list(orig.columns)].reset_index(drop=True).equals(orig.reset_index(drop=True))
        anota(f"{nombre}: filas y columnas de {origen} sin cambios", iguales, {"filas": len(out)})
        for col in EUROS.get(origen, []):
            anota(f"{nombre}.{col}: suma igual al céntimo", suma_cent(out[col]) == suma_cent(orig[col]),
                  {"suma": euros(suma_cent(out[col]))})
        if fecha:
            vacias_fecha = int(orig["ejercicio"].isna().sum()) if fecha == "ejercicio+periodo" else int(orig[fecha].isna().sum())
            dentro = out["mes"].dropna().isin(set(calm["mes"])).all()
            anota(f"{nombre}.mes: vacío solo donde falta la fecha y dentro del Calendario",
                  int(out["mes"].isna().sum()) == vacias_fecha and dentro,
                  {"vacias": int(out["mes"].isna().sum())})
    am = datos["amortizaciones"]
    ac, af_ = t["hechos_amortizacion_contable"], t["hechos_amortizacion_fiscal"]
    anota("amortización: contable más fiscal son las filas y la dotación de la corrección",
          len(ac) + len(af_) == len(am) and suma_cent(ac["dotacion"]) + suma_cent(af_["dotacion"]) == suma_cent(am["dotacion"]),
          {"contable": len(ac), "fiscal": len(af_)})
    anota("amortización: ninguna fila del área fiscal en la contable ni al revés",
          ac["area_amortizacion"].eq(AREA_CONTABLE).all() and af_["area_amortizacion"].eq(AREA_FISCAL).all())

    # Clase D16 y avisado
    hpe, hp_ = t["hechos_pedidos"], t["hechos_partidas"]
    anota("clase_d16: ninguna fila con SIN_REGLA", not hpe["clase_d16"].eq(SIN_REGLA).any())
    anota("avisado: vacío exactamente en los pedidos sin recibir",
          hpe["avisado"].isna().equals(hpe["fecha_recepcion"].isna()))
    anota("partidas: columnas de pedido vacías exactamente en las partidas sin pedido",
          hp_["fecha_pedido"].isna().equals(hp_["pedido"].isna()) and hp_["clase_d16"].isna().equals(hp_["pedido"].isna()))

    # Cruces
    for c in cruces:
        anota(f"cruce {c['orden']}: hecho, filas y sumas de control sin cambios",
              c["hecho"] and all(s["coincide"] for s in c["sumas_control"]),
              {"filas_antes": c["filas_antes"], "filas_despues": c["filas_despues"]})

    # real_presupuesto_mes
    rpm = t["real_presupuesto_mes"]
    anota("real_presupuesto_mes: clave centro, cuenta y mes sin repetir",
          not rpm.duplicated(["centro_coste", "cuenta", "mes"]).any())
    anota("real_presupuesto_mes: presupuesto y real cuadran al céntimo con su origen",
          suma_cent(rpm["presupuesto"]) == control["presupuesto_cent"] and suma_cent(rpm["real"]) == control["real_cent"],
          control["cuadre"])
    anota("real_presupuesto_mes: real vacío solo y siempre en los meses sin cerrar",
          rpm["real"].isna().equals(~rpm["mes_cerrado"]))
    solar_o_abierto = rpm["clase_centro"].eq("division_solar") | ~rpm["mes_cerrado"]
    anota("real_presupuesto_mes: toneladas vacías en la división solar y en los meses sin cerrar",
          rpm.loc[solar_o_abierto, "toneladas_reales"].isna().all()
          and rpm.loc[rpm["clase_centro"].eq("division_solar"), "toneladas_presupuestadas"].isna().all())
    anota("real_presupuesto_mes: ninguna partida de gasto fuera de los meses cerrados",
          control["partidas_gasto_fuera_de_meses_cerrados"] == 0,
          {"partidas": control["partidas_gasto_fuera_de_meses_cerrados"]})
    act = control["actividad"]
    anota("peso de agosto: el mismo en los cuatro años y en los once meses normales",
          act["peso_desviacion_maxima"] <= TOLERANCIA_PESO,
          {"peso": act["peso_agosto"], "meses_comparados": act["peso_meses_comparados"]})
    for centro, v_ in act["toneladas"].items():
        anual = 11 * v_["normal"] + v_["agosto"]
        anota(f"toneladas presupuestadas de {centro}: once meses normales y agosto dan 1,2 millones por su rendimiento",
              abs(anual - ACTIVIDAD_ANUAL * act["rendimiento"][centro]) <= TOLERANCIA_TONELADAS,
              {"anual": anual, "rendimiento": act["rendimiento"][centro]})
    return v


# =====================================================================================================================
# 11 · Informe para la persona, generado del JSON
# =====================================================================================================================

def informe_md(r):
    """Genera informes/transformacion-datos.md a partir del diccionario del JSON."""
    res = r["resultado"]
    c = r.get("controles") or {}
    L = ["# Informe de transformación de datos", "", f"**Estado: {res['estado']}.** {res['resumen']}", "",
         "## Fuente", "",
         f"- Entrada: las {len(r['entradas']) - 1} tablas corregidas de `data/processed/` y el Calendario "
         f"(`data/processed/calendario.parquet`).",
         f"- Salida: {len(r['salidas'])} tablas en `data/processed/`, con el nombre que llevan en el modelo.",
         "- Contexto: `reglas-transformacion.md`, `modelo-datos.md`, `reglas-negocio.md` y el plan de cruces de "
         "`informes/modelado-datos.json`.",
         f"- Ejecución: {r['fecha_ejecucion']}; datos a {r['fecha_datos']}; Python {r['entorno']['version_python']}, "
         f"pandas {r['entorno']['pandas']}.", "", "| Entrada | Filas | Huella SHA-256 |", "|---|---:|---|"]
    L += [f"| `{e['ruta']}` | {miles(e['filas'])} | `{e['sha256'][:16]}…` |" for e in r["entradas"]]
    L += ["", "## Objetivo", "",
          "Dejar las tablas del modelo listas para el análisis de las once preguntas y para Power BI. Son siete "
          "dimensiones, las tablas de hechos con su mes, la clase de mantenimiento y el pedido avisado. Se añade la "
          "tabla de real y presupuesto por centro, cuenta y mes. Esta fase no calcula desviaciones, repartos, coste "
          "por tonelada ni cuadres: los hace el análisis de cada pregunta con los cruces 8 a 23.", "",
          "## Transformaciones aplicadas", "", "| Id | Transformación | Resultado | Ficha |", "|---|---|---|---|"]
    L += [f"| {x['id']} | {x['transformacion']} | {x['resultado']} | {x['ficha'] or '—'} |" for x in r["transformaciones"]]
    L += ["", "## Variables generadas", "", "| Columna | Tablas | Fórmula | Sale de | Unidad |", "|---|---|---|---|---|"]
    L += [f"| `{x['columna']}` | {', '.join(x['tablas'])} | {x['formula']} | {', '.join(x['columnas_origen'])} | "
          f"{x['unidad'] or '—'} |" for x in r["variables_generadas"]]
    marcadas = [x["columna"] for x in r["variables_generadas"]
                if x["informacion_posterior"] or x["sale_del_objetivo"] or x["suma_de_otras"]]
    L += ["", "Ninguna variable usa información posterior a su fila, sale de una variable objetivo o es suma de otras: "
          "el caso no tiene modelo predictivo." if not marcadas else f"Variables marcadas: {', '.join(marcadas)}.", "",
          "## Transformaciones pendientes", ""]
    L += ["Ninguna: todas las reglas del fichero de transformación se pudieron aplicar."] if not r["pendientes"] else \
        [f"- {p['id']}: {p['pregunta']}" for p in r["pendientes"]]
    L += ["", "## Cambios estructurales", ""]
    for g in r["cambios_granularidad"]:
        L += [f"De {g['antes']} a {g['despues']}. Las sumas cuadran al céntimo:", ""]
        L += [f"- {s['magnitud']}: {miles(s['antes'])} € antes y {miles(s['despues'])} € después; "
              f"{'coinciden' if s['coincide'] else 'NO coinciden'}." for s in g["sumas_control"]]
        L.append("")
    L += ["| Cruce | Partida | Se une | Tipo | Filas antes | Filas después | Sin pareja en la partida | Sin pareja en "
          "el maestro | Cardinalidad | Hecho |", "|---:|---|---|---|---:|---:|---:|---:|---|---|"]
    for x in r["cruces"]:
        L.append(f"| {x['orden']} | {x['partida']} | {x['se_une']} | {x['tipo_cruce']} | {miles(x['filas_antes'])} | "
                 f"{miles(x['filas_despues'])} | {miles(x['huerfanas_partida']['filas'] + x['claves_nulas']['partida'])} | "
                 f"{miles(x['huerfanas_maestro']['claves'])} | {x['cardinalidad_esperada']} esperada, "
                 f"{x['cardinalidad_observada']} observada | {'sí' if x['hecho'] else 'NO'} |")
    L += ["", "En los cruces 2 y 3, las filas sin pareja de la partida son las de clave vacía: pedidos sin suceso y "
          "partidas sin pedido. En el cruce 7 son las de la división solar, que no tiene medida de actividad, más las "
          "de los meses sin cerrar, que no tienen toneladas. Todas se quedan con las columnas del maestro vacías. En el "
          "cruce 4 son el presupuesto sin real y el real sin presupuesto, que se quedan los dos.",
          "", "## Validación", ""]
    fallan = [x for x in r["validaciones"] if x["resultado"] != "pasa"]
    L += [f"Se calcularon {len(r['validaciones'])} validaciones sobre lo ejecutado. "
          + ("Todas pasan." if not fallan else f"Fallan {len(fallan)}:")]
    L += [f"- {x['validacion']}" for x in fallan]
    if c:
        L += ["", "Cifras de control:", "",
              f"- real_presupuesto_mes: {miles(c['rpm_filas'])} filas, {miles(c['rpm_filas_cerradas'])} de meses cerrados "
              f"y {miles(c['rpm_filas_sin_cerrar'])} de meses sin cerrar.",
              f"- Presupuesto: {miles(c['rpm_presupuesto'])} €. Real: {miles(c['rpm_real'])} €, de "
              f"{miles(c['rpm_partidas_real'])} partidas de gasto con centro.",
              f"- Pedidos por clase: {lista(c['pedidos_por_clase'])}.",
              f"- Pedidos avisados: {miles(c['pedidos_avisados'])}; sin avisar, {miles(c['pedidos_sin_avisar'])}; sin "
              f"recibir, {c['pedidos_sin_recibir']}."]
    L += ["", "## Registro de exclusiones", "",
          "Cada clase sale de algún cálculo de las preguntas. Ninguna se quita de las tablas: la quita la pregunta que "
          "la excluye. Las cifras salen del código y se comparan con el registro del diseño.", "",
          "| Id | Qué sale | De qué cálculo | Filas | Importe (€) | Se puede recuperar | Igual que el diseño |",
          "|---|---|---|---:|---:|---|---|"]
    for e in r["exclusiones"]:
        imp = miles(e["importe"]) if "importe" in e else "—"
        if "importe_auxiliares" in e:
            imp = f"auxiliares {miles(e['importe_auxiliares'])}; división solar {miles(e['importe_division_solar'])}"
        if "importe_presupuesto_mantenimiento" in e:
            imp += f"; mantenimiento {miles(e['importe_presupuesto_mantenimiento'])}"
        L.append(f"| {e['id']} | {e['que_sale']} | {e['de_que_calculo']} | {miles(e['filas'])} | {imp} | "
                 f"{e['recuperable']} | {'sí' if e['coincide'] else 'NO: ' + json.dumps(e['distintas'], ensure_ascii=False)} |")
    L += ["", "## Dataset generado", ""]
    L += [f"- `{s['ruta']}`: {miles(s['filas'])} filas, {s['columnas']} columnas; una fila es {s['que_es_una_fila']}."
          for s in r["salidas"]] or ["No se guardó ninguna tabla."]
    L += ["", "`real_presupuesto_mes` es una tabla de análisis: si se carga en Power BI, va sin relación con las de "
          "hechos. Sus toneladas e importes no se suman entre filas de centros distintos.", "",
          "## Datos personales", "", r["datos_personales"]["texto"], "",
          "## Teoría aplicada", ""]
    L += [f"- {x['apartado']}: {x['por_que']}." for x in r["teoria_aplicada"]]
    if res.get("fallos"):
        L += ["", "## Motivo de la parada", ""] + [f"- {x}" for x in res["fallos"]]
    return "\n".join(L) + "\n"


# =====================================================================================================================
# 12 · Ejecución
# =====================================================================================================================

def comprobar_entrada(correccion, modelado):
    """Para si la corrección o el diseño no están en OK o AVISO, si el diseño no está aprobado o si el plan cambió."""
    for nombre, j in (("correccion-datos", correccion), ("modelado-datos", modelado)):
        if j["resultado"]["estado"] not in ("OK", "AVISO"):
            raise Parada(f"{nombre}.json está en {j['resultado']['estado']}")
    if not modelado.get("aprobado", {}).get("aprobado"):
        raise Parada("el diseño del modelo no está aprobado")
    plan = {p["orden"]: (p["cardinalidad"], p["tipo_cruce"]) for p in modelado["plan_cruces"]}
    distintos = [k for k, v in PLAN_ESPERADO.items() if plan.get(k) != v]
    if distintos:
        raise Parada(f"los cruces {distintos} del plan aprobado no son los que hace este script")


def variables_generadas():
    """Las columnas nuevas, con su fórmula, su origen, su unidad y las tres marcas."""
    def var(col, tablas, formula, origen, unidad=None):
        return {"columna": col, "tablas": tablas, "formula": formula, "columnas_origen": origen, "unidad": unidad,
                "informacion_posterior": False, "sale_del_objetivo": False, "suma_de_otras": False}
    return [
        var("clase_centro", ["dim_centro_coste", "real_presupuesto_mes"], "principal, auxiliar o division_solar según "
            "el nodo (np.select; SIN_REGLA para)", ["nodo_jerarquia"]),
        var("medida_actividad", ["dim_centro_coste", "real_presupuesto_mes"], "medida de D4 del centro; vacía en la "
            "división solar", ["centro_coste", "clase_centro"]),
        var("flexibiliza", ["dim_cuenta", "real_presupuesto_mes"], "gasto de comportamiento variable o cuenta 628",
            ["naturaleza", "comportamiento", "cuenta"]),
        var("mes", [n for n, _ in MES_DE.values()] + ["hechos_amortizacion_contable", "real_presupuesto_mes"],
            "primer día del mes de la fecha del hecho", ["la fecha de cada tabla (reglas de transformación §2)"]),
        var("anio", ["hechos_amortizacion_fiscal"], "año del periodo, el año cerrado", ["periodo"]),
        var("clase_d16", ["hechos_pedidos", "hechos_partidas"], "correctivo si la parada es avería, preventivo si es "
            "mantenimiento, resto en lo demás", ["id_suceso", "tipo (cruce 2)", "pedido (cruce 3)"]),
        var("avisado", ["hechos_pedidos", "hechos_partidas"], "fecha_pedido anterior al primer día del mes de "
            "fecha_recepcion; vacío sin recibir", ["fecha_pedido", "fecha_recepcion"]),
        var("fecha_pedido", ["hechos_partidas"], "la del pedido de la partida (cruce 3)", ["pedido"]),
        var("presupuesto", ["real_presupuesto_mes"], "suma del presupuesto de centro, cuenta y mes; vacío sin fila",
            ["hechos_presupuesto.importe"], "euros"),
        var("real", ["real_presupuesto_mes"], "suma de las partidas de gasto con centro; cero en mes cerrado sin "
            "partidas; vacío sin cerrar", ["hechos_partidas.importe"], "euros"),
        var("mes_cerrado", ["real_presupuesto_mes"], "la del Calendario para ese mes (D8)", ["calendario.mes_cerrado"]),
        var("toneladas_reales", ["real_presupuesto_mes"], "cantidad de la medida de D4 del centro ese mes (cruce 7)",
            ["hechos_actividad.cantidad"], "toneladas"),
        var("toneladas_presupuestadas", ["real_presupuesto_mes"], "cifra de D4 punto 3 de un mes normal o de agosto; la "
            "propia en molienda y flotación", ["medida_actividad", "centro_coste", "mes"], "toneladas"),
    ]


def main():
    """Transforma, valida, guarda solo si todo pasa y deja el JSON, el informe y las fichas del registro."""
    inicio = time.perf_counter()
    tiempos, fallos, salidas, cruces, validaciones, controles, excl, fichas_nuevas = {}, [], [], [], [], None, [], []
    control, estado, motivo_cruce, entradas = None, "OK", None, []
    correccion = json.loads(RUTA_CORRECCION.read_text(encoding="utf-8"))
    modelado = json.loads(RUTA_MODELADO.read_text(encoding="utf-8"))
    tablas = [s["tabla"] for s in correccion["salidas"]]
    rutas = {s["tabla"]: CASO / s["ruta"] for s in correccion["salidas"]}
    antes = {t: huella(rutas[t]) for t in tablas}
    antes_cal = huella(RUTA_CALENDARIO)
    try:
        # 12.1 · Al empezar: los JSON anteriores y las huellas de entrada
        comprobar_entrada(correccion, modelado)
        distintas = [s["tabla"] for s in correccion["salidas"] if antes[s["tabla"]] != s["sha256"]]
        if distintas:
            raise Parada(f"la huella de {distintas} no es la de su salida en correccion-datos.json")
        reloj = time.perf_counter()
        datos = {t: pd.read_parquet(rutas[t]) for t in tablas}
        cal = pd.read_parquet(RUTA_CALENDARIO)
        tiempos["lectura"] = round(time.perf_counter() - reloj, 2)
        entradas = [{"ruta": s["ruta"], "sha256": antes[s["tabla"]], "filas": len(datos[s["tabla"]]),
                     "columnas": len(datos[s["tabla"]].columns)} for s in correccion["salidas"]]
        entradas.append({"ruta": "data/processed/calendario.parquet", "sha256": antes_cal, "filas": len(cal),
                         "columnas": len(cal.columns)})

        # 12.2 · Transformar, contar y validar
        t, cruces, control, calm = transformar(datos, cal, tiempos)
        reloj = time.perf_counter()
        controles = controles_de(t, control, cruces)
        excl = comparar_exclusiones(exclusiones(t, calm), modelado["exclusiones"])
        validaciones = validar(datos, t, cruces, control, calm)
        tiempos["exclusiones_y_validaciones"] = round(time.perf_counter() - reloj, 2)
        if any(v["resultado"] != "pasa" for v in validaciones):
            estado = "PARADO"
            fallos += [v["validacion"] for v in validaciones if v["resultado"] != "pasa"]
        else:
            # 12.3 · Guardar solo después de validar; ninguna salida pisa una entrada
            reloj = time.perf_counter()
            for nombre in QUE_ES_UNA_FILA:
                ruta = PROCESSED / f"{nombre}.parquet"
                if ruta in rutas.values() or ruta == RUTA_CALENDARIO:
                    raise Parada(f"{nombre} pisaría una tabla de entrada")
                t[nombre].to_parquet(ruta, index=False)
                salidas.append({"tabla": nombre, "ruta": f"data/processed/{nombre}.parquet", "sha256": huella(ruta),
                                "filas": len(t[nombre]), "columnas": len(t[nombre].columns),
                                "que_es_una_fila": QUE_ES_UNA_FILA[nombre]})
            fichas_nuevas = escribir_fichas(RUTA_REGISTRO, preparar_fichas(controles))
            tiempos["guardado_y_registro"] = round(time.perf_counter() - reloj, 2)
            if not all(e["coincide"] for e in excl):
                estado = "AVISO"
    except Parada as e:
        estado = "PARADO"
        fallos.append(str(e))
        if e.info and "orden" in e.info:
            motivo_cruce = e.info
    except Exception:
        estado = "ERROR"
        fallos.append(traceback.format_exc())

    # 12.4 · Huellas al final, JSON e informe
    despues = {tb: huella(rutas[tb]) for tb in tablas}
    iguales = all(antes[tb] == despues[tb] for tb in tablas) and antes_cal == huella(RUTA_CALENDARIO)
    if not iguales:
        estado = "ERROR"
        fallos.append("las huellas de las tablas de entrada cambiaron durante la ejecución")
    if motivo_cruce and all(c.get("orden") != motivo_cruce["orden"] for c in cruces):
        cruces = cruces + [motivo_cruce]
    num = fichas_por_clave(RUTA_REGISTRO.read_text(encoding="utf-8")) if RUTA_REGISTRO.exists() else {}
    transformaciones = [
        {"id": "T-01", "transformacion": "siete dimensiones; clase_centro, medida_actividad y flexibiliza",
         "columnas": ["clase_centro", "medida_actividad", "flexibiliza"], "regla": "reglas-transformacion §1",
         "ficha": num.get("dimensiones")},
        {"id": "T-02", "transformacion": "dim_proyecto: elementos con su proyecto (cruce 1)",
         "columnas": ["atributos de proyectos"], "regla": "reglas-transformacion §1", "ficha": num.get("dimensiones")},
        {"id": "T-03", "transformacion": "tablas de hechos con su mes", "columnas": ["mes"],
         "regla": "reglas-transformacion §2", "ficha": num.get("hechos_mes")},
        {"id": "T-04", "transformacion": "amortización partida en contable y fiscal", "columnas": ["mes", "anio"],
         "regla": "reglas-transformacion §2; diseño, decisión 1", "ficha": num.get("hechos_mes")},
        {"id": "T-05", "transformacion": "clase D16 de cada pedido (cruce 2)", "columnas": ["clase_d16"],
         "regla": "reglas-transformacion §3; D16", "ficha": num.get("d16_avisado")},
        {"id": "T-06", "transformacion": "pedido avisado", "columnas": ["avisado"], "regla": "reglas-transformacion §3; D17",
         "ficha": num.get("d16_avisado")},
        {"id": "T-07", "transformacion": "fecha de pedido, clase D16 y avisado de cada partida (cruce 3)",
         "columnas": ["fecha_pedido", "clase_d16", "avisado"], "regla": "reglas-transformacion §3",
         "ficha": num.get("d16_avisado")},
        {"id": "T-08", "transformacion": "real_presupuesto_mes (cruces 4 a 7)",
         "columnas": ["presupuesto", "real", "mes_cerrado", "toneladas_reales", "toneladas_presupuestadas"],
         "regla": "reglas-transformacion §4", "ficha": num.get("real_presupuesto")},
    ]
    for x in transformaciones:
        x["resultado"] = "aplicada" if salidas else "no guardada"
    sumas = []
    if control:
        sumas = [{"magnitud": "presupuesto", "antes": euros(control["presupuesto_cent"]),
                  "despues": control["cuadre"]["presupuesto"],
                  "coincide": round(euros(control["presupuesto_cent"]), 2) == control["cuadre"]["presupuesto"]},
                 {"magnitud": "real", "antes": euros(control["real_cent"]), "despues": control["cuadre"]["real"],
                  "coincide": round(euros(control["real_cent"]), 2) == control["cuadre"]["real"]}]
    siguiente = {"OK": "el equipo de análisis rehace las cifras principales; después, la carga en Power BI y el "
                       "análisis de las preguntas con los cruces 8 a 23",
                 "AVISO": "revisar las exclusiones que no coinciden con el diseño antes del análisis",
                 "PARADO": "revisar el motivo de la parada; no se guardó ninguna tabla",
                 "ERROR": "corregir el fallo técnico y volver a ejecutar"}[estado]
    resumen = (f"{len(salidas)} tablas guardadas; {len(cruces)} cruces; "
               f"{sum(v['resultado'] == 'pasa' for v in validaciones)} de {len(validaciones)} validaciones pasan; "
               f"{len(fichas_nuevas)} fichas nuevas en el registro.")
    r = {
        "metodo": METODO, "version_metodo": VERSION_METODO,
        "script": "scripts/05_transformacion_datos.py", "fecha_datos": FECHA_DATOS,
        "fecha_ejecucion": dt.datetime.now().isoformat(timespec="seconds"), "entradas": entradas,
        "resultado": {"estado": estado, "riesgo": {"OK": "bajo", "AVISO": "medio"}.get(estado, "alto"),
                      "resumen": resumen,
                      "artefactos": ["informes/transformacion-datos.json", "informes/transformacion-datos.md"]
                      + [s["ruta"] for s in salidas]
                      + (["docs/modelo/registro-transformaciones.md"] if fichas_nuevas else []),
                      "siguiente": siguiente, "fallos": fallos},
        "pendientes": [],
        "entorno": {"python": Path(sys.executable).name, "version_python": platform.python_version(), "pandas": pd.__version__,
                    "pyarrow": pyarrow.__version__, "numpy": np.__version__},
        "parametros": {"actividad_anual": {"valor": ACTIVIDAD_ANUAL, "fuente": "reglas D4 punto 3 (briefing); D7"},
                       "actividad_presupuestada": {"valor": (control or {}).get("actividad"),
                                                   "fuente": "calculada con los datos, sin redondear; reglas de "
                                                             "negocio 1.12, D4 punto 3"},
                       "anios_rendimiento": {"valor": list(ANIOS_RENDIMIENTO), "fuente": "reglas D4 punto 3"},
                       "centro_medida_auxiliares": {"valor": CENTRO_MEDIDA_AUXILIARES, "fuente": "reglas D4 punto 2"},
                       "cuenta_energia": {"valor": CUENTA_ENERGIA, "fuente": "reglas D4 punto 1"},
                       "tipos_d16": {"valor": [TIPO_CORRECTIVO, TIPO_PREVENTIVO], "fuente": "reglas D16"},
                       "areas_amortizacion": {"valor": [AREA_CONTABLE, AREA_FISCAL], "fuente": "diseño, decisión 1"}},
        "salidas": salidas, "transformaciones": transformaciones, "variables_generadas": variables_generadas(),
        "cambios_granularidad": [{"antes": "las partidas de gasto con centro y las filas de presupuesto",
                                  "despues": "un centro, una cuenta y un mes en real_presupuesto_mes",
                                  "sumas_control": sumas}] if sumas else [],
        "cruces": cruces, "validaciones": validaciones, "pendiente_modelo": [], "particion": None,
        "controles": controles, "exclusiones": excl, "fichas_nuevas": fichas_nuevas,
        "teoria_aplicada": TEORIA,
        "datos_personales": {"proteccion_existe": RUTA_PROTECCION.exists(),
                             "texto": "No existe `docs/fuentes/proteccion-datos.json`: los datos no "
                                      "pasaron por la protección porque no hay datos personales (reglas de negocio §9). "
                                      "Clientes, proveedores y comerciales llegan con código; los responsables de "
                                      "cada centro, por su cargo. Esta fase no usa ni deja ninguna columna de datos "
                                      "personales. El código de comercial sigue como atributo en `dim_comercial` y "
                                      "`hechos_obras`; no se presentan resultados por comercial."},
        "huellas_iguales_al_final": iguales, "tiempos_segundos": tiempos,
        "duracion_segundos": round(time.perf_counter() - inicio, 2),
    }
    RUTA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=2, allow_nan=False, default=str), encoding="utf-8")
    RUTA_MD.write_text(informe_md(r), encoding="utf-8")
    print(f"{Path(sys.executable).name}\nestado {estado}; {len(salidas)} tablas; huellas iguales: {iguales}; "
          f"fichas nuevas: {fichas_nuevas}; tiempos {tiempos}; {r['duracion_segundos']} s")
    for x in fallos:
        print("FALLO:", x)
    return 0 if estado in ("OK", "AVISO") else 1


if __name__ == "__main__":
    sys.exit(main())
