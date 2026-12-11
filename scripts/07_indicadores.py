"""Indicadores y análisis de Coureval.

Contesta las once preguntas de la ficha del caso (apartado 1.3) y la cifra que mide valor (apartado 6) con los
planteamientos aprobados (docs/metodo/04_planteamientos.md) y las reglas de negocio 1.12. Hace los cruces
8 a 23 del modelo de datos (§8), cada uno dentro de la pregunta que lo pide; los cruces 1 a 7 ya están en
data/processed/.

Reglas que mandan sobre todo el cálculo (reglas de negocio §6):
- toda comparación con el presupuesto lleva su F (favorable) o su D (desfavorable), con la tabla de ese apartado, y los
  recuentos salen partidos en F y D;
- se calcula con todos los decimales y solo se redondea al enseñar, en el informe: euros con 2 decimales, porcentajes
  con 1, ratios por unidad con 4 y toneladas sin decimales, con la mitad hacia arriba. El JSON guarda las cifras sin
  redondear.

Las funciones de control de gestión (disponible, previsión a terminación, desviaciones, reparto y VAN) están en el
apartado 2; lo que se adapta en una pregunta se dice en `funcion_adaptada`. Cada cifra principal se calcula también por un segundo
camino que parte de otras tablas. Si no coinciden al céntimo, el script para con ERROR.

Depende de: data/processed/ (tablas de scripts/05_transformacion_datos.py, cuya huella de real_presupuesto_mes
comprueba contra informes/transformacion-datos.json) e informes/analisis-exploratorio__real_presupuesto_mes.json, que
tiene que estar en OK o AVISO. No modifica ninguna tabla.
Deja: informes/indicadores.json e informes/indicadores.md, generado del mismo diccionario.

Uso:
    python -W error scripts/07_indicadores.py
Sale con 0 si termina en OK o AVISO y con 1 si para (PARADO) o falla (ERROR).
"""

import datetime as dt
import hashlib
import json
import math
import platform
import re
import sys
import time
import traceback
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow

# =====================================================================================================================
# 0 · Configuración
# =====================================================================================================================

# --- 0.1 · Rutas: todo desde la carpeta del caso --------------------------------------------------------------------
CASO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CASO / "assets"))
import graficos as g  # noqa: E402  (pieza común de assets/: solo su número a la española)

PROCESSED = CASO / "data" / "processed"
RAW = CASO / "data" / "raw"
INFORMES = CASO / "informes"
RUTA_JSON = INFORMES / "indicadores.json"
RUTA_MD = INFORMES / "indicadores.md"
RUTA_EXPLORATORIO = INFORMES / "analisis-exploratorio__real_presupuesto_mes.json"
RUTA_TRANSFORMACION = INFORMES / "transformacion-datos.json"
RUTA_PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
METODO = "indicadores-y-analisis"
VERSION_METODO = "27/11/2026"
SCRIPT = "scripts/07_indicadores.py"

# Las tablas que lee el script, con su nombre en data/processed/
TABLAS = ["real_presupuesto_mes", "hechos_partidas", "hechos_presupuesto", "hechos_presupuesto_mantenimiento",
          "hechos_pedidos", "hechos_actividad", "hechos_consumos", "hechos_energia", "claves_reparto",
          "dim_centro_coste", "dim_cuenta", "dim_proyecto", "hechos_flujos_proyecto", "hechos_balance_inmovilizado",
          "dim_activo", "hechos_amortizacion_contable", "hechos_amortizacion_fiscal", "hechos_mayor", "hechos_obras"]

# --- 0.2 · Fechas (reglas de negocio §5; D8) -----------------------------------------------------------------------------------
FECHA_DATOS = "2026-10-31"
FECHA_REF = pd.Timestamp(FECHA_DATOS)
ULTIMO_MES_CERRADO = pd.Timestamp("2026-10-01")     # D8: octubre de 2026 o anterior
ANIO_CIERRE = FECHA_REF.year                         # el año que se cierra y se reprevé
ANIO_SIGUIENTE = ANIO_CIERRE + 1                     # el presupuesto que se pide (pregunta 1)


def fecha_pedido_antiguo(fecha_ref):
    """D3: un pedido es antiguo si se pidió seis meses naturales antes de la fecha de referencia o más pronto. La
    referencia es un final de mes (D8), así que el límite es el último día del mes de seis meses antes: el 31/10/2026 da
    el 30/04/2026, el 30/09/2026 da el 31/03/2026 y el 31/08/2026, el 28/02/2026."""
    return fecha_ref - pd.DateOffset(months=MESES_ANTIGUO) + pd.offsets.MonthEnd(0)

# --- 0.3 · Parámetros que fijan las reglas, cada uno con su origen --------------------------------------------------
UMBRAL_PCT = 5                    # D1: mayor que el 5 % del presupuesto
UMBRAL_EUR = 5000                 # D1: y mayor que 5.000 €, a la vez, sin signo
MESES_ANTIGUO = 6                 # D3: más de seis meses naturales antes de la fecha de referencia
FECHA_ANTIGUO = fecha_pedido_antiguo(FECHA_REF)   # D3: con el cierre de octubre de 2026, el 30/04/2026
AVISO_DISPONIBLE_PCT = 5          # políticas §4 e indicadores de la ficha: aviso si es menor del 5 % del anual
VIGILANCIA_PROYECTO = 0.90        # D9: vigilancia si real + comprometido pasa del 90 % de lo aprobado
TASA_DESCUENTO = 0.082            # D6: 8,20 %, en tanto por uno
TASAS_SENSIBILIDAD = (0.06, 0.07, 0.08, 0.082, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14)  # D6 (1.18, CP-007): la tabla de sensibilidad
# D6 (reglas 1.24): tres escenarios de negocio a la tasa de D6, con su factor sobre la inversión (año 0) y sobre los
# ahorros (años 1 en adelante). El 14,6 % es lo que la previsión a terminación de P2 pasa de lo aprobado, como lo
# escriben las reglas; la pregunta 7 comprueba que sigue siendo esa cifra.
ESCENARIOS_D6 = (("inversión un 14,6 % más alta", 1.146, 1.0), ("ahorros un 10 % más bajos", 1.0, 0.9),
                 ("inversión un 14,6 % más alta y ahorros un 10 % más bajos", 1.146, 0.9))
RACHA_ESTRUCTURAL = 8             # D15 (CP-013): 8 meses cerrados seguidos con el mismo signo (regla de rachas del control estadístico)
TARIFA_HORA = 22.58               # reglas de negocio §6: mano de obra = horas reales × 22,58 €
REVISION_HORAS = 0.10             # indicadores de la ficha: revisión si las horas de más pasan del 10 %
TONELADAS_ANUALES = 1_200_000.0   # D4 punto 3 y D7: 1,2 millones de toneladas al año (briefing)
CENTRO_BASE = "TRIT"              # D4 punto 2: los auxiliares se miden con las toneladas de trituración
MEDIDA_FV = "toneladas_tratadas"  # CP-001 resuelta: la fotovoltaica, por tonelada tratada en trituración
ANIOS_PERFIL = (2023, 2024, 2025)  # D7: el peso de cada mes en el real de 2023 a 2025
ANIOS_RENDIMIENTO = (2023, 2025)   # D4 punto 3: rendimiento de molienda, flotación y expedición de 2023 a 2025
ANIOS_REPREVISION = (2023, 2024, 2025)  # reglas de negocio §7, «La reprevisión»: se rehace a junio de 2023 a 2025
MES_REPREVISION = 6
MESES_FV = (4, 5, 6, 7, 8, 9, 10)  # reglas de negocio §7, «La fotovoltaica»: abril a octubre
ANIOS_FV = (2025, 2026)
ANIOS_FISCAL = (2023, 2024, 2025)  # ficha 1.3: la fiscal de 2026 no existe hasta cerrar el año
CUENTA_CONSUMOS = "602"           # reglas de negocio §5: el importe de los consumos es el real de otros aprovisionamientos
CUENTA_AMORTIZACION = "681"
CUENTA_ACUMULADA = "281"          # la contrapartida de cada dotación, que es la que lleva el activo
ORIGEN_AMORTIZACION = "amortizacion"
CENTRO_MONTAJE = "MONT"            # la división solar: sus nóminas se cargan a las obras por horas
CUENTAS_NOMINA = ("640", "642")   # sueldos y cargas sociales
CUENTA_EN_CURSO = "232"
CENTRO_D16, CUENTA_D16 = "MANT", "602"   # D16: repuestos y materiales de mantenimiento
ORIGEN_LIQUIDACION = "liquidacion"  # reglas de negocio §6: el real de un elemento, sin las partidas de liquidación
TIPO_INVERSION = "inversión"      # reglas de negocio §6: las obras solares no entran en la previsión a terminación
ESTADO_COMPLETO = "completo"      # reglas de negocio §3 y §6 (1.14, CP-009): un proyecto completo acaba en su real
CLASE_SOLAR = "division_solar"    # reglas de negocio §3: no entra en la planta
SIN_CALIFICAR = "punto de revisión (D10): ni ahorro ni error hasta revisarlo con su responsable"
CENTIMO = 0.005                   # dos cifras en euros son iguales si no se separan medio céntimo
RELATIVA = 1e-9                   # tolerancia de un ratio calculado por dos caminos

# --- 0.4 · Parámetros del método, con su valor de esta ejecución -----------------------------------
PARAMETROS = [
    {"nombre": "mínimo de casos por grupo o celda", "valor": 30,
     "origen": "parámetros del método; no se usa: ninguna pregunta compara grupos con el total (planteamientos)"},
    {"nombre": "confianza del intervalo", "valor": 0.95, "origen": "parámetro del método; no se usa, por el mismo motivo"},
    {"nombre": "rango para mover los pesos", "valor": None, "origen": "sin valor; ninguna cifra suma componentes con pesos"},
    {"nombre": "periodo para medir hacia adelante", "valor": "la reprevisión rehecha a junio de 2023 a 2025 frente a su real",
     "origen": "reglas de negocio §7, «La reprevisión»"},
    {"nombre": "umbral de desviación (D1)", "valor": f"sin signo, mayor que el {UMBRAL_PCT} % y mayor que {UMBRAL_EUR} €",
     "origen": "reglas de negocio §7, D1"},
    {"nombre": "pedido antiguo (D3)", "valor": FECHA_ANTIGUO.date().isoformat(), "origen": "reglas de negocio §7, D3"},
    {"nombre": "aviso del disponible", "valor": f"negativo o menor del {AVISO_DISPONIBLE_PCT} % del presupuesto anual",
     "origen": "ficha §5; políticas §4"},
    {"nombre": "vigilancia y aviso de un proyecto (D9)", "valor": f"vigilancia por encima del {VIGILANCIA_PROYECTO:.0%} de "
     "lo aprobado; aviso si la previsión pasa de lo aprobado".replace("%", " %"), "origen": "reglas de negocio §7, D9"},
    {"nombre": "tasa de descuento (D6)", "valor": TASA_DESCUENTO, "origen": "reglas de negocio §7, D6"},
    {"nombre": "tasas de la tabla de sensibilidad (D6)", "valor": list(TASAS_SENSIBILIDAD),
     "origen": "reglas de negocio §7, D6 (versión 1.18, CP-007)"},
    {"nombre": "meses seguidos con el mismo signo para que una desviación sea estructural (D15)", "valor": RACHA_ESTRUCTURAL,
     "origen": "reglas de negocio §7, D15 (versión 1.21, CP-013)"},
    {"nombre": "tarifa de la hora de montaje", "valor": TARIFA_HORA, "origen": "reglas de negocio §6"},
    {"nombre": "revisión de horas de una obra", "valor": REVISION_HORAS, "origen": "ficha §5"},
    {"nombre": "toneladas al año", "valor": TONELADAS_ANUALES, "origen": "reglas D4 punto 3 y D7"},
    {"nombre": "años del perfil mensual de 2027", "valor": list(ANIOS_PERFIL), "origen": "reglas D7 (CP-003)"},
    {"nombre": "años del rendimiento", "valor": list(ANIOS_RENDIMIENTO), "origen": "reglas D4 punto 3"},
    {"nombre": "fotovoltaica", "valor": "abril a octubre de 2026 frente a 2025, kWh comprados por tonelada de trituración",
     "origen": "reglas de negocio §7 (CP-001)"},
]

# --- 0.5 · Los planteamientos aprobados (metodo/04_planteamientos.md), copiados tal como están --------------------
PLANTEAMIENTOS = {
    "P1": {"pregunta": "¿Cuántos euros hay que presupuestar en 2027 para cada centro y cuenta, por mes?",
           "decision": "el presupuesto de 2027", "filas": "cierre previsto de 2026 por centro, cuenta y mes",
           "medida": "D7: incremental; las cuentas que se flexibilizan, por las toneladas de 2027 ÷ las del cierre "
                     "previsto; reparto por meses con el peso de cada mes en el real de 2023 a 2025",
           "referencia": "el cierre previsto de 2026 de cada centro y cuenta",
           "rojo": "un reparto por meses con el peso del presupuesto en lugar del real", "funcion": "otra"},
    "P2": {"pregunta": "¿En cuántos euros cerrará 2026 cada centro?", "decision": "el cierre del año",
           "filas": "real de enero a octubre y presupuesto de noviembre y diciembre de 2026; la amortización de esos dos "
                    "meses, del registro de activos",
           "medida": "cierre previsto = real de los meses cerrados + presupuesto de los que quedan, salvo la amortización "
                     "(681), que sale del registro de activos (reglas 1.22)",
           "referencia": "el presupuesto de 2026; la reprevisión rehecha a junio de 2023 a 2025, con la misma regla, frente "
                         "a su real",
           "rojo": "un mes sin cerrar que entra con real cero; la amortización que queda tomada del presupuesto",
           "funcion": "otra"},
    "P3": {"pregunta": "¿Qué pedidos llevan más de seis meses abiertos y por cuántos euros? ¿Cuánto gasto hay en un "
                       "centro y una cuenta sin presupuesto?",
           "decision": "qué pedidos se revisan y qué gasto se reasigna",
           "filas": "pedidos abiertos a 31/10/2026; partidas sin presupuesto en su centro y cuenta",
           "medida": "D3: pedido el 30/04/2026 o antes; D10", "referencia": "el comprometido total",
           "rojo": "un pedido del 01/05/2026 contado como antiguo; una partida sin presupuesto dada por ahorro o por error",
           "funcion": "otra"},
    "P4": {"pregunta": "¿Cuántos euros le quedan disponibles a cada centro a 31/10/2026?", "decision": "qué pedido se para",
           "filas": "cada centro a 31/10/2026",
           "medida": "disponible = presupuesto del año − comprometido de todos sus pedidos abiertos − real",
           "referencia": "el aviso: negativo o menor del 5 % del presupuesto anual",
           "rojo": "un disponible sin los pedidos antiguos en el comprometido; un disponible con el presupuesto de los meses "
                   "cerrados en lugar del del año", "funcion": "disponible"},
    "P5": {"pregunta": "¿Qué desviaciones pasan del umbral? ¿Cuántos euros de cada una se deben a la actividad, al "
                       "precio y a la cantidad?",
           "decision": "qué desviación se explica y a quién",
           "filas": "centro, cuenta y mes cerrados con presupuesto; obras terminadas",
           "medida": "D1; el cuadro de las desviaciones de D4; D15; D16",
           "referencia": "el umbral de D1; la suma de las partes contra la total",
           "rojo": "la cantidad comparada con los kilos del presupuesto en lugar de los de las toneladas reales",
           "funcion": "desviacion_precio_cantidad"},
    "P6": {"pregunta": "¿Cuántos euros cuesta la tonelada en cada centro principal después del reparto?",
           "decision": "el coste por tonelada", "filas": "centros principales en meses con toneladas",
           "medida": "D5: reparto directo de los auxiliares con la clave de cada mes; coste ÷ toneladas. Coste de "
                     "subactividad: coste fijo tras el reparto × (1 − toneladas reales ÷ presupuestadas), solo si las "
                     "reales son menores (reglas 1.24)",
           "referencia": "la suma de los principales después del reparto da el gasto de la planta; el coste fijo de "
                         "cada principal no pasa de su coste",
           "rojo": "un auxiliar que reparte a otro auxiliar; una cuenta que se flexibiliza contada como coste fijo",
           "funcion": "reparto_secundario"},
    "P7": {"pregunta": "¿Qué proyecto acabará por encima de lo aprobado y por cuántos euros?",
           "decision": "si se amplía o se para un proyecto", "filas": "elementos de proyecto a 31/10/2026",
           "medida": "previsión a terminación (reglas, apartado 6); D9", "referencia": "lo aprobado",
           "rojo": "una previsión menor que real más comprometido", "funcion": "prevision_a_terminacion"},
    "P8": {"pregunta": "¿Qué valor actual neto, tasa interna de rentabilidad y plazo de recuperación tiene el proyecto "
                       "propuesto? ¿Cuántos kilovatios hora por tonelada ahorra la fotovoltaica?",
           "decision": "si se aprueba la inversión; el ahorro de la fotovoltaica",
           "filas": "flujos de los años 0 a 10; abril a octubre de 2025 y de 2026",
           "medida": "D6: valor actual neto al 8,20 % con su tabla de sensibilidad, tasa interna y plazo, más tres "
                     "escenarios al 8,20 %: inversión +14,6 %, ahorros −10 % y los dos (reglas 1.24); kWh comprados "
                     "por tonelada de trituración",
           "referencia": "la tasa del 8,20 %; los mismos meses de 2025", "rojo": "flujos sumados sin descontar",
           "funcion": "van_tir_plazo"},
    "P9": {"pregunta": "¿Cuadra al céntimo el registro de activos con el balance cada mes? ¿Qué activos se dieron de alta "
                       "y de baja?",
           "decision": "si el inmovilizado cuadra", "filas": "activos vivos de cada mes; balance del inmovilizado",
           "medida": "cuadre del inmovilizado (reglas, apartado 7)", "referencia": "el balance de administración",
           "rojo": "un activo dado de baja que sigue en el bruto", "funcion": "otra"},
    "P10": {"pregunta": "¿Cuadra la amortización del registro con la contabilidad? ¿Cuántos euros separan la contable de "
                        "la fiscal en cada clase?",
            "decision": "el ajuste del impuesto", "filas": "activos por año, de 2023 a 2025",
            "medida": "D11: contable y fiscal por separado; la diferencia, temporaria y deducible, da un activo por "
                      "impuesto diferido sin importe (reglas 1.24)",
            "referencia": "el mayor de la financiera; la tabla fiscal",
            "rojo": "una amortización que empieza el mes de alta", "funcion": "otra"},
    "P11": {"pregunta": "¿Qué margen directo deja cada obra, en euros y en porcentaje? ¿Cuántas horas de más lleva? "
                        "¿Cuánto margen se va en el descuento?",
            "decision": "el precio y las horas de cada obra", "filas": "obras terminadas",
            "medida": "margen directo (reglas, apartado 6); horas a 22,58 €",
            "referencia": "el importe de la obra; las horas presupuestadas, con la revisión si pasa del 10 %",
            "rojo": "una obra sin terminar que entra en el margen", "funcion": "otra"},
    "valor": {"pregunta": "De cada 100 € que un centro de la planta con pedidos gasta por encima de su presupuesto, "
                          "¿cuántos estaban ya avisados por el comprometido antes de recibir lo pedido?",
              "decision": "decidir sobre un sobrecoste cuando todavía se puede parar o corregir",
              "filas": "centros de la planta, acumulado del año en cada cierre", "medida": "D17",
              "referencia": "el sobrecoste de los centros con pedidos; el de los centros sin pedidos, aparte",
              "rojo": "un centro sin pedidos que entra en la cifra", "funcion": "otra"},
}

# Las cuestiones pendientes que deja este paso (docs/negocio/cuestiones-pendientes.md). CP-006 y CP-007, que
# abrió el cálculo de estos indicadores, se resolvieron el 28/11/2026 (reglas 1.19 y 1.18): ya no queda ninguna.
PENDIENTES = []


class Parada(Exception):
    """El script para a propósito por una de sus reglas; el JSON queda en PARADO con el motivo."""


# =====================================================================================================================
# 1 · Utilidades
# =====================================================================================================================

def sha256(ruta):
    """Huella SHA-256 de un fichero."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def huellas_raw():
    """Huella de cada fichero de data/raw/, también en sus subcarpetas, para comprobar que no cambia."""
    return {str(p.relative_to(CASO)).replace("\\", "/"): sha256(p) for p in sorted(RAW.rglob("*")) if p.is_file()}


def leer_tabla(ruta):
    """Lee un Parquet y pasa cada columna de fecha a datetime64, la forma con que se compara con el calendario."""
    df = pd.read_parquet(ruta)
    for col in df.columns:
        tipo = str(df[col].dtype)
        if tipo.startswith(("date", "datetime", "timestamp")):
            df[col] = df[col].astype("datetime64[us]")
    return df


def fd(valor, mas_es="D", cero="sin desviación"):
    """F o D de una comparación con el presupuesto (reglas de negocio §6). `mas_es`: la palabra de una diferencia positiva; en un
    gasto, positiva es D. Una diferencia de menos de medio céntimo es `cero`."""
    if valor is None or pd.isna(valor):
        return None
    if abs(valor) < CENTIMO:
        return cero
    contraria = "F" if mas_es == "D" else "D"
    return mas_es if valor > 0 else contraria


def fd_disponible(valor):
    """Disponible: negativo es D; cero o positivo, F (reglas de negocio §6)."""
    return None if valor is None or pd.isna(valor) else ("D" if valor <= -CENTIMO else "F")


def fd_prevision(sobre_aprobado):
    """Previsión a terminación: por encima de lo aprobado es D, por debajo F y igual es «sin desviación» (reglas de negocio §6,
    versión 1.13)."""
    return fd(sobre_aprobado, mas_es="D")


def recuento_fd(palabras):
    """Un recuento partido en F, D y sin desviación (reglas de negocio §6)."""
    s = pd.Series(list(palabras), dtype="object")
    return {"F": int((s == "F").sum()), "D": int((s == "D").sum()), "sin desviación": int((s == "sin desviación").sum())}


def mostrar(x, decimales, unidad=""):
    """La cifra que se enseña: redondeada con la mitad hacia arriba, a la española (reglas de negocio §6, «Redondeo»)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "sin dato"
    return g.numero(x, decimales, unidad)


def eur(x):
    """Euros con 2 decimales."""
    return mostrar(x, 2, " €")


def pct(x):
    """Porcentaje con 1 decimal."""
    return mostrar(x, 1, " %")


def ratio(x, unidad):
    """Ratio por unidad con 4 decimales."""
    return mostrar(x, 4, unidad)


def toneladas(x):
    """Toneladas sin decimales."""
    return mostrar(x, 0, " t")


def limpio(x):
    """Pasa un valor a algo que JSON escribe sin NaN ni tipos de numpy: el vacío, null."""
    if isinstance(x, dict):
        return {str(k): limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [limpio(v) for v in x]
    if isinstance(x, (pd.Timestamp, dt.datetime, dt.date)):
        return None if pd.isna(x) else x.isoformat()[:10]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return None if (math.isnan(x) or math.isinf(x)) else float(x)
    if x is pd.NA or x is pd.NaT:
        return None
    return x


def registros(df):
    """Una tabla como lista de filas para el JSON, con su índice como columnas."""
    t = df.reset_index() if (df.index.name or any(df.index.names)) else df
    return [limpio(f) for f in t.to_dict(orient="records")]


def cifra(nombre, valor, unidad, filas, segunda_via, origen_segunda, tolerancia=CENTIMO, palabra=None):
    """Una cifra con su segunda vía: coinciden si se separan menos que la tolerancia (céntimo o relativa)."""
    if valor is None or segunda_via is None:
        coinciden = None
    elif isinstance(valor, (int, np.integer)) and isinstance(segunda_via, (int, np.integer)):
        coinciden = int(valor) == int(segunda_via)
    else:
        coinciden = abs(float(valor) - float(segunda_via)) < tolerancia
    salida = {"nombre": nombre, "valor": limpio(valor), "unidad": unidad, "filas": limpio(filas),
              "segunda_via": limpio(segunda_via), "origen_segunda_via": origen_segunda, "coinciden": limpio(coinciden)}
    if palabra is not None:
        salida["fd"] = palabra
    return salida


def buscar_si_escritos(codigo):
    """Líneas del código que escriben una comprobación o una validación con su sí puesto a mano."""
    claves = ["unidad", "minimo", "empates", "referencia", "azar_en_grupos", "pesos", "hacia_adelante", "cobertura",
              "periodos", "planteamiento_completo", "cifras_con_poblacion", "segunda_via", "minimo_respetado",
              "con_referencia", "comprobaciones_calculadas", "reproducible", "sin_resultados_escritos", "raw_intacto",
              "coinciden", "processed_intacto"]
    patron = re.compile(r"[\"'](" + "|".join(claves) + r")[\"']\s*:\s*True\b")
    return [linea.strip() for linea in codigo.splitlines() if patron.search(linea)]


def mes_texto(m):
    """Un mes como AAAA-MM."""
    return pd.Timestamp(m).strftime("%Y-%m")


def suma_h(s, centros, desde, hasta, cuenta=None):
    """Suma de una serie de las tablas de hechos indexada por centro, cuenta y mes, en unos centros, entre dos meses
    y, si se pide, en una cuenta. Es la base de las segundas vías, que no pasan por real_presupuesto_mes."""
    idx = s.index
    filtro = (idx.get_level_values("centro_coste").isin(list(centros)) & (idx.get_level_values("mes") >= desde)
              & (idx.get_level_values("mes") <= hasta))
    if cuenta is not None:
        filtro = filtro & (idx.get_level_values("cuenta") == cuenta)
    return float(s[filtro].sum())


def tir_por_raices(flujos):
    """Segunda vía de la TIR: las raíces del polinomio del VAN en x = 1 / (1 + r), con numpy. Devuelve la única tasa
    real entre −99 % y 1.000 %, o None si no hay una sola."""
    coef = np.asarray(flujos, dtype=float)[::-1]
    raices = np.roots(coef)
    reales = [float(z.real) for z in raices if abs(z.imag) < 1e-12 and z.real > 0]
    tasas = [1 / x - 1 for x in reales if -0.99 < 1 / x - 1 < 10]
    return tasas[0] if len(tasas) == 1 else None


# =====================================================================================================================
# 2 · Funciones de control de gestión
# =====================================================================================================================

def disponible(presupuesto, real, comprometido, objeto, mes, importe, ultimo_mes_cerrado):
    """Presupuesto y real acumulados hasta el último mes cerrado, presupuesto anual, comprometido, disponible, margen y
    desviación de cada objeto (centro de coste o proyecto). `presupuesto`: una fila por objeto y mes, con los doce meses
    del año; `real`: igual, hasta el último cerrado. `comprometido`: lo pedido y no recibido a esa fecha, una o varias
    filas por objeto. Disponible = presupuesto anual − comprometido − real: un pedido abierto se recibe en los meses que
    quedan, así que consume el presupuesto del año y no solo el de los meses cerrados. Margen = presupuesto hasta el
    cierre − comprometido − real: lo que sobraría al acabar el año si los meses que quedan gastan su presupuesto entero
    y además llegan todos los pedidos abiertos."""
    cierre = pd.Period(ultimo_mes_cerrado, "M")
    ultimo_real = pd.PeriodIndex(real[mes], freq="M").max()
    if ultimo_real < cierre:
        raise ValueError(f"{cierre} se da por cerrado y el real solo llega a {ultimo_real}")

    def hasta_cierre(t):
        return t[pd.PeriodIndex(t[mes], freq="M") <= cierre].groupby(objeto)[importe].sum()

    t = pd.concat({"presupuesto": hasta_cierre(presupuesto), "real": hasta_cierre(real),
                   "presupuesto_anual": presupuesto.groupby(objeto)[importe].sum(),
                   "comprometido": comprometido.groupby(objeto)[importe].sum()}, axis=1).fillna(0.0)
    t["disponible"] = t["presupuesto_anual"] - t["comprometido"] - t["real"]
    t["margen"] = t["presupuesto"] - t["comprometido"] - t["real"]
    t["desviacion"] = t["real"] - t["presupuesto"]
    con_presupuesto = t["presupuesto"].where(t["presupuesto"] != 0)
    t["ejecutado_pct"] = 100 * t["real"] / con_presupuesto
    anual = t["presupuesto_anual"].where(t["presupuesto_anual"] != 0)
    t["con_comprometido_pct"] = 100 * (t["real"] + t["comprometido"]) / anual
    return t


def prevision_a_terminacion(t, aprobado="aprobado", real="real", comprometido="comprometido", pendiente="pendiente"):
    """Por proyecto (una fila cada uno): previsión = real + comprometido + pendiente de contratar, lo que pasa de lo
    aprobado y si acaba por encima."""
    if t[pendiente].isna().any():
        faltan = list(t.index[t[pendiente].isna()])
        raise ValueError(f"sin lo pendiente de contratar en {faltan}: un vacío no es un cero")
    d = t.copy()
    d["prevision"] = d[real] + d[comprometido] + d[pendiente]
    d["sobre_aprobado"] = d["prevision"] - d[aprobado]
    d["sobre_aprobado_pct"] = 100 * d["sobre_aprobado"] / d[aprobado]
    d["ejecutado_pct"] = 100 * d[real] / d[aprobado]
    d["acaba_por_encima"] = d["prevision"] > d[aprobado]
    return d


def desviacion_precio_cantidad(t, cantidad_real, precio_real, consumo_estandar, precio_estandar, actividad_real,
                               actividad_presupuestada=None):
    """Por partida de consumo: presupuesto flexible (consumo estándar por unidad × unidades reales × precio estándar),
    desviación total frente a él, partida en precio y en cantidad, que suman la total, y, si se da la actividad
    presupuestada, la parte que se debe a producir más o menos. En un gasto, positiva es desfavorable."""
    if t[actividad_real].isna().any():
        raise ValueError("sin la actividad real del periodo no hay presupuesto flexible")
    d = t.copy()
    cantidad_estandar = d[consumo_estandar] * d[actividad_real]
    d["real"] = d[cantidad_real] * d[precio_real]
    d["flexible"] = cantidad_estandar * d[precio_estandar]
    d["desviacion"] = d["real"] - d["flexible"]
    d["en_precio"] = (d[precio_real] - d[precio_estandar]) * d[cantidad_real]
    d["en_cantidad"] = (d[cantidad_real] - cantidad_estandar) * d[precio_estandar]
    if actividad_presupuestada is not None:
        d["por_actividad"] = d["flexible"] - d[consumo_estandar] * d[actividad_presupuestada] * d[precio_estandar]
    return d


def reparto_secundario(costes, claves, principales, metodo="directo", orden=None, tolerancia=1e-9):
    """Reparte los auxiliares entre los principales. `costes`: Serie con el coste de cada centro tras el reparto
    primario. `claves`: tabla auxiliar × destino con la parte de cada destino; cada fila suma 1. Directo: cada auxiliar
    da solo a los principales. Escalonado: los auxiliares se reparten en `orden` y cada uno da a los principales y a
    los auxiliares que van después de él."""
    auxiliares = list(claves.index) if orden is None else list(orden)
    c = costes.astype(float).copy()
    total = c.sum()
    for i, aux in enumerate(auxiliares):
        partes = claves.loc[aux].dropna()
        partes = partes[partes != 0]
        validos = set(principales) | (set() if metodo == "directo" else set(auxiliares[i + 1:]))
        ajenos = set(partes.index) - validos
        if ajenos:
            raise ValueError(f"{aux} da a {sorted(ajenos)}, que no pueden recibir con el reparto {metodo}")
        if abs(partes.sum() - 1) > tolerancia:
            raise ValueError(f"la clave de {aux} suma {partes.sum():.4f} y no 1: se perdería o se crearía coste")
        importe, c[aux] = c[aux], 0.0
        for destino, parte in partes.items():
            c[destino] = c.get(destino, 0.0) + importe * parte
    repartido = c[list(principales)]
    if abs(repartido.sum() - total) > CENTIMO:
        raise ValueError(f"los principales suman {repartido.sum():.2f} y había {total:.2f}: queda coste sin repartir")
    return repartido


def van_tir_plazo(flujos, tasa):
    """VAN, TIR y plazo de recuperación. `flujos`: el del año 0 (la inversión, negativa) y los de cada año después.
    `tasa`: en tanto por uno, 0.082 y no 8.2."""
    if not 0 <= tasa < 1:
        raise ValueError(f"tasa {tasa}: va en tanto por uno; un 8 % es 0.08")
    f = np.asarray(flujos, dtype=float)
    anios = np.arange(len(f))

    def valor(r):
        return float((f / (1 + r) ** anios).sum())

    signos = np.sign(f[f != 0])
    cambios = int((signos[1:] != signos[:-1]).sum())
    tir = None
    if cambios == 1 and valor(-0.99) * valor(10.0) < 0:
        bajo, alto = -0.99, 10.0
        for _ in range(200):
            medio = (bajo + alto) / 2
            if valor(bajo) * valor(medio) <= 0:
                alto = medio
            else:
                bajo = medio
        tir = (bajo + alto) / 2
    acumulado = np.cumsum(f)
    llega = np.nonzero(acumulado >= 0)[0]
    plazo = None
    if len(llega) and llega[0] > 0:
        k = int(llega[0])
        plazo = float((k - 1) + -acumulado[k - 1] / f[k])
    return {"van": valor(tasa), "tir": tir, "plazo": plazo, "cambios_de_signo": cambios}


# =====================================================================================================================
# 3 · Cálculo de cada pregunta (funciones puras, sin leer ni escribir ficheros)
# =====================================================================================================================

# --- 3.1 · Preguntas 2 y 1: cierre previsto, reprevisión y presupuesto del año siguiente ---------------------------

def cierre_previsto(rpm, anio, amort_que_queda):
    """Cierre previsto de un año por centro y cuenta: real de los meses cerrados + presupuesto de los que quedan, salvo
    la amortización (681), cuyos meses que quedan salen del registro de activos en `amort_que_queda`, una serie por
    centro (reglas de negocio §7, «La reprevisión», versión 1.22). Un mes sin cerrar entra con su presupuesto y nunca con un real,
    ni de cero (D8)."""
    t = rpm[rpm["mes"].dt.year == anio]
    cerrados, abiertos = t[t["mes_cerrado"]], t[~t["mes_cerrado"]]
    # Un mes sin cerrar con real, aunque sea cero, rompe la regla: el script para antes de sumarlo
    if abiertos["real"].notna().any():
        raise Parada(f"{int(abiertos['real'].notna().sum())} filas de meses sin cerrar de {anio} traen real")
    if cerrados["real"].isna().any():
        raise Parada(f"{int(cerrados['real'].isna().sum())} filas de meses cerrados de {anio} no traen real")
    claves = ["centro_coste", "cuenta"]
    out = pd.concat({"real_cerrado": cerrados.groupby(claves)["real"].sum(),
                     "presupuesto_sin_cerrar": abiertos.groupby(claves)["presupuesto"].sum(min_count=1),
                     "presupuesto_anual": t.groupby(claves)["presupuesto"].sum(min_count=1)}, axis=1)
    out["real_cerrado"] = out["real_cerrado"].fillna(0.0)
    # La amortización que queda va a la 681 de su centro; un centro con amortización y sin 681 en el año para
    es_681 = out.index.get_level_values("cuenta") == CUENTA_AMORTIZACION
    con_681 = set(out.index[es_681].get_level_values("centro_coste"))
    sin_681 = sorted(c for c, v in amort_que_queda.items() if v != 0 and c not in con_681)
    if sin_681:
        raise Parada(f"amortización que queda en {anio} en centros sin cuenta {CUENTA_AMORTIZACION}: {sin_681}")
    # Sin presupuesto en los meses que quedan no se añade nada: es lo que dice la fórmula, y se marca (la 681, no)
    out["sin_presupuesto_que_queda"] = out["presupuesto_sin_cerrar"].isna() & ~es_681
    out["que_queda"] = out["presupuesto_sin_cerrar"].fillna(0.0)
    out.loc[es_681, "que_queda"] = [float(amort_que_queda.get(c, 0.0)) for c in out.index[es_681].get_level_values("centro_coste")]
    out["cierre"] = out["real_cerrado"] + out["que_queda"]
    out["frente_al_presupuesto"] = out["cierre"] - out["presupuesto_anual"]
    out["fd"] = [fd(x) for x in out["frente_al_presupuesto"]]
    return out


def reprevision(rpm, anios, mes_corte, centros, amort_por_anio):
    """La reprevisión rehecha a un mes de corte de años ya cerrados: real hasta el corte + presupuesto del resto, salvo
    la amortización (681), que sale del registro de activos con los activos que había al corte (`amort_por_anio`, una
    serie por centro para cada año), frente al real del año entero, por centro y para el conjunto de los centros
    (reglas de negocio §7, versión 1.22). Error en % del real."""
    filas = []
    for anio in anios:
        if anio not in amort_por_anio:
            raise Parada(f"la reprevisión de {anio} no trae la amortización que queda del registro de activos")
        t = rpm[(rpm["mes"].dt.year == anio) & rpm["centro_coste"].isin(centros)]
        if not t["mes_cerrado"].all():
            raise Parada(f"la reprevisión de {anio} pide el año cerrado")
        antes = t["mes"].dt.month <= mes_corte
        resto = t[~antes & (t["cuenta"] != CUENTA_AMORTIZACION)]
        q = amort_por_anio[anio]
        q = q[q.index.isin(list(centros))].astype(float)
        sin_681 = sorted(set(q[q != 0].index) - set(t.loc[t["cuenta"] == CUENTA_AMORTIZACION, "centro_coste"]))
        if sin_681:
            raise Parada(f"amortización que queda en {anio} en centros sin cuenta {CUENTA_AMORTIZACION}: {sin_681}")
        previsto = (t[antes].groupby("centro_coste")["real"].sum()
                    .add(resto.groupby("centro_coste")["presupuesto"].sum(), fill_value=0.0).add(q, fill_value=0.0))
        real = t.groupby("centro_coste")["real"].sum()
        for c in real.index:
            filas.append({"anio": anio, "centro_coste": c, "previsto": float(previsto.get(c, 0.0)), "real": float(real[c])})
    por_centro = pd.DataFrame(filas)
    por_centro["error"] = por_centro["previsto"] - por_centro["real"]
    por_centro["error_pct"] = 100 * por_centro["error"] / por_centro["real"]
    total = por_centro.groupby("anio")[["previsto", "real"]].sum().reset_index()
    total["error"] = total["previsto"] - total["real"]
    total["error_pct"] = 100 * total["error"] / total["real"]
    return {"por_centro": por_centro, "conjunto": total}


def error_amortizacion_tras_corte(rpm, anios, mes_corte, centros, amort_por_anio):
    """La amortización (681) de los meses tras el corte de la reprevisión, año a año: el real, el presupuesto y lo que
    prevé el registro de activos con los activos del corte (`amort_por_anio`). Dice por qué el error de la reprevisión
    cambia con las reglas 1.22. Error en % del real: (previsto − real) ÷ real, con signo; negativo, se queda corto."""
    filas = []
    for anio in anios:
        if anio not in amort_por_anio:
            raise Parada(f"el error de la amortización de {anio} no trae la amortización del registro de activos")
        t = rpm[(rpm["mes"].dt.year == anio) & rpm["centro_coste"].isin(centros) & (rpm["mes"].dt.month > mes_corte)
                & (rpm["cuenta"] == CUENTA_AMORTIZACION)]
        q = amort_por_anio[anio]
        filas.append({"anio": anio, "real": float(t["real"].sum()), "presupuesto": float(t["presupuesto"].sum()),
                      "registro": float(q[q.index.isin(list(centros))].astype(float).sum())})
    por_anio = pd.DataFrame(filas)
    for via in ("presupuesto", "registro"):
        por_anio[f"error_{via}_pct"] = 100 * (por_anio[via] - por_anio["real"]) / por_anio["real"]
    suma = por_anio[["real", "presupuesto", "registro"]].sum()
    conjunto = {f"error_{via}_pct": float(100 * (suma[via] - suma["real"]) / suma["real"]) for via in ("presupuesto", "registro")}
    return {"por_anio": por_anio, "conjunto": conjunto}


def toneladas_por_centro(rpm):
    """Una fila por centro y mes con las toneladas de su medida (reglas de transformación §4). Para si dos cuentas
    del mismo centro y mes traen toneladas distintas: las toneladas no se suman entre cuentas."""
    t = rpm[rpm["medida_actividad"].notna()]
    distintas = t.groupby(["centro_coste", "mes"])[["toneladas_reales", "toneladas_presupuestadas"]].nunique(dropna=True)
    if (distintas > 1).any().any():
        raise Parada("un centro trae toneladas distintas en cuentas del mismo mes")
    return t.drop_duplicates(["centro_coste", "mes"])[["centro_coste", "mes", "mes_cerrado", "toneladas_reales",
                                                       "toneladas_presupuestadas"]]


def presupuesto_siguiente(rpm, anio_cierre, anios_perfil, anios_rendimiento, toneladas_anuales, centro_base, calendario,
                          amort_que_queda):
    """D7: presupuesto del año siguiente por centro, cuenta y mes. Parte del cierre previsto; las cuentas que se
    flexibilizan de los centros con medida de actividad se multiplican por las toneladas del año siguiente (las del
    briefing por el rendimiento del centro) ÷ las del cierre previsto del centro; las demás quedan en su cierre previsto.
    Se reparte por meses con el peso de cada mes en el real de los años del perfil, combinación a combinación. El gasto
    de un centro y una cuenta sin presupuesto en el año del cierre (D10) no pasa: va aparte, en `pendientes`. La
    amortización (681) no sale del cierre previsto: su total y sus meses son los del `calendario` del registro de activos
    (reglas 1.20, CP-012), con la cifra del cierre solo como referencia. `amort_que_queda` es la amortización de los
    meses sin cerrar del año del cierre, del registro de activos (reglas 1.22)."""
    cierre = cierre_previsto(rpm, anio_cierre, amort_que_queda)
    ton = toneladas_por_centro(rpm)
    # Rendimiento de cada centro sobre el de la base, con las toneladas reales de los años del rendimiento
    en_rend = ton[ton["mes"].dt.year.between(*anios_rendimiento) & ton["mes_cerrado"]]
    reales = en_rend.groupby("centro_coste")["toneladas_reales"].sum()
    rendimiento = reales / reales[centro_base]
    # Toneladas del cierre previsto: reales de los meses cerrados + presupuestadas de los que quedan
    del_anio = ton[ton["mes"].dt.year == anio_cierre]
    t_cierre = (del_anio[del_anio["mes_cerrado"]].groupby("centro_coste")["toneladas_reales"].sum()
                .add(del_anio[~del_anio["mes_cerrado"]].groupby("centro_coste")["toneladas_presupuestadas"].sum(),
                     fill_value=0.0))
    t_siguiente = toneladas_anuales * rendimiento
    factor = t_siguiente / t_cierre
    atributos = rpm.drop_duplicates(["centro_coste", "cuenta"]).set_index(["centro_coste", "cuenta"])[
        ["clase_centro", "medida_actividad", "flexibiliza"]]
    anual = cierre[["cierre"]].join(atributos)
    # El gasto de 2026 en un centro y una cuenta sin presupuesto, o con presupuesto cero, en el año (D10) no pasa a 2027
    # hasta revisarlo con su responsable: sale de la tabla y se da aparte, con su importe (D7, reglas 1.15, CP-010)
    sin_presupuesto = cierre["presupuesto_anual"].reindex(anual.index).fillna(0.0) == 0
    pendientes = cierre.loc[sin_presupuesto, ["real_cerrado", "cierre"]].copy()
    anual = anual[~sin_presupuesto].copy()
    anual["se_flexibiliza"] = anual["flexibiliza"].astype(bool) & anual["medida_actividad"].notna()
    # Un centro que se flexibiliza necesita toneladas en el cierre previsto y un rendimiento con toneladas en el centro
    # base: con un cero, el factor sale infinito o vacío y el presupuesto de 2027 dejaría de ser una cifra
    flexibles = sorted({c for (c, _), f in zip(anual.index, anual["se_flexibiliza"]) if f})
    sin_factor = [c for c in flexibles if not (t_cierre.get(c, 0.0) > 0 and np.isfinite(factor.get(c, np.nan)))]
    if sin_factor:
        raise Parada(f"sin toneladas en el cierre previsto de {anio_cierre} o en el centro base {centro_base} no hay "
                     f"factor de flexibilización para {sin_factor}")
    anual["factor"] = [float(factor[c]) if f else 1.0 for (c, _), f in zip(anual.index, anual["se_flexibiliza"])]
    anual["anual"] = anual["cierre"] * anual["factor"]
    # La 681 sale del calendario del registro de activos, por centro; un centro con cuota en 2027 y sin 681 en 2026 para
    es_amort = anual.index.get_level_values("cuenta") == CUENTA_AMORTIZACION
    por_centro_cal = calendario.groupby("centro_coste")["importe"].sum()
    sin_681 = sorted(set(por_centro_cal.index) - set(anual.index[es_amort].get_level_values("centro_coste")))
    if sin_681:
        raise Parada(f"amortización en {anio_cierre + 1} en centros sin cuenta {CUENTA_AMORTIZACION} en {anio_cierre}: {sin_681}")
    anual["amortizacion_registro"] = es_amort
    anual.loc[es_amort, "factor"] = np.nan
    anual.loc[es_amort, "anual"] = [float(por_centro_cal.get(c, 0.0)) for c in anual.index[es_amort].get_level_values("centro_coste")]
    cal_mes = calendario.groupby(["centro_coste", "mes"])["importe"].sum()
    # Perfil mensual: peso de cada mes del año en el real de los años del perfil, en cada combinación (D7, CP-003)
    hist = rpm[rpm["mes"].dt.year.isin(anios_perfil) & rpm["mes_cerrado"]].copy()
    hist["mes_del_anio"] = hist["mes"].dt.month
    por_mes = hist.groupby(["centro_coste", "cuenta", "mes_del_anio"])["real"].sum()
    total = por_mes.groupby(level=["centro_coste", "cuenta"]).sum()
    sin_perfil = [k for k in anual.index if total.get(k, 0.0) == 0]
    if sin_perfil:
        raise Parada(f"sin real de {anios_perfil[0]} a {anios_perfil[-1]} no hay perfil mensual en {sin_perfil}")
    peso = por_mes / total.reindex(por_mes.index.droplevel("mes_del_anio")).to_numpy()
    filas = []
    for (c, k), fila in anual.iterrows():
        for m in range(1, 13):
            mes_m = pd.Timestamp(anio_cierre + 1, m, 1)
            if fila["amortizacion_registro"]:
                importe = float(cal_mes.get((c, mes_m), 0.0))
                w = importe / fila["anual"] if fila["anual"] else 0.0
            else:
                w = float(peso.get((c, k, m), 0.0))
                importe = fila["anual"] * w
            filas.append({"centro_coste": c, "cuenta": k, "mes": mes_m, "peso": w, "importe": importe})
    mensual = pd.DataFrame(filas)
    suma = mensual.groupby(["centro_coste", "cuenta"])["importe"].sum()
    pesos_suma = mensual.groupby(["centro_coste", "cuenta"])["peso"].sum()
    comprobaciones = {"doce_meses_suman_el_anual": bool(((suma - anual["anual"]).abs() < CENTIMO).all()),
                      "pesos_suman_uno": bool(((pesos_suma - 1).abs()[anual["anual"].reindex(pesos_suma.index) != 0] < 1e-9).all())}
    centros = pd.DataFrame({"rendimiento": rendimiento, "toneladas_siguiente": t_siguiente,
                            "toneladas_cierre": t_cierre, "factor": factor})
    return {"anual": anual, "mensual": mensual, "centros": centros, "comprobaciones": comprobaciones, "cierre": cierre,
            "pendientes": pendientes}


# --- 3.1b · D7: la amortización de 2027 con el calendario del registro de activos (reglas 1.20, CP-012) ----------------

def calendario_amortizacion(activos, amort, anio, ultimo_mes, cuenta_en_curso):
    """Cuota contable de cada activo vivo en cada mes de `anio`, con D11 (lineal y mensual, cuota = coste ÷ meses de vida
    redondeada al céntimo, el mes de baja cuenta, cada mes lo menor entre la cuota y lo que queda por amortizar). Parte
    de la acumulada del registro en el último mes cerrado, o de la inicial si el activo no tiene filas, y avanza mes a
    mes hasta diciembre de `anio`. Un activo dado de baja antes de `anio` no suma. Un activo en curso (cuenta 232) sin
    baja no tiene fecha de entrada en servicio ni vida útil: no se presupuesta y sale aparte, con su coste."""
    getcontext().prec = 40
    ultima = amort[amort["mes"] <= ultimo_mes].sort_values("mes").groupby("activo")["acumulada"].last()
    meses = pd.period_range(pd.Period(ultimo_mes, "M") + 1, f"{anio}-12", freq="M")
    filas = []
    for x in activos[activos["cuenta"] != cuenta_en_curso].itertuples():
        baja = pd.Period(x.fecha_baja, "M") if pd.notna(x.fecha_baja) else None
        if baja is not None and baja < pd.Period(f"{anio}-01", "M"):
            continue
        coste = Decimal(repr(float(x.coste)))
        cuota = (coste / (int(x.vida_util_anios) * 12)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        acum = Decimal(repr(float(ultima.get(x.activo, x.acumulada_inicial))))
        alta = pd.Period(x.fecha_alta, "M")
        for m in meses:
            q = min(cuota, coste - acum) if (m > alta and (baja is None or m <= baja)) else Decimal(0)
            acum += q
            if m.year == anio and q > 0:
                filas.append({"centro_coste": x.centro_coste, "activo": x.activo, "mes": m.to_timestamp(), "importe": float(q)})
    mensual = pd.DataFrame(filas, columns=["centro_coste", "activo", "mes", "importe"])
    mensual["mes"] = mensual["mes"].astype("datetime64[us]")
    en_curso = activos[(activos["cuenta"] == cuenta_en_curso) & activos["fecha_baja"].isna()]
    columnas = [c for c in ["activo", "centro_coste", "descripcion", "fecha_alta", "coste"] if c in en_curso.columns]
    return {"mensual": mensual, "sin_fecha": en_curso[columnas].reset_index(drop=True)}


def dotaciones_681(partidas):
    """Las partidas de la cuenta 681 con el activo que lleva su contrapartida de la 281 en el mismo documento (cruce 14).
    Para si una 681 no tiene contrapartida o no es de amortización."""
    dot = partidas[partidas["origen"] == ORIGEN_AMORTIZACION]
    contrapartida = dot[dot["cuenta"] == CUENTA_ACUMULADA][["documento", "id_origen", "activo"]]
    p681 = dot[dot["cuenta"] == CUENTA_AMORTIZACION].drop(columns=["activo"]).merge(
        contrapartida, on=["documento", "id_origen"], how="left", validate="one_to_one")
    if p681["activo"].isna().any() or len(p681) != int((partidas["cuenta"] == CUENTA_AMORTIZACION).sum()):
        raise Parada("una partida de la 681 sin su contrapartida de la 281, o una 681 que no es de amortización")
    return p681


def amortizacion_cerrada(activos, p681, anio, ultimo_mes, cuenta_en_curso):
    """Segunda vía de la amortización de `anio` por centro, sin recorrer los meses: lo que queda por amortizar (coste −
    acumulada inicial − dotaciones de la 681 hasta el último mes cerrado) y la cuota dan, con meses enteros, lo amortizado
    hasta diciembre de `anio` menos lo amortizado hasta diciembre del año anterior, cada una con su tope de lo que queda."""
    getcontext().prec = 40
    hecho = p681[p681["mes"] <= ultimo_mes].groupby("activo")["importe"].sum()
    fin = pd.Period(ultimo_mes, "M")
    antes = (anio - 1 - fin.year) * 12 + 12 - fin.month
    por_centro = {}
    for x in activos[activos["cuenta"] != cuenta_en_curso].itertuples():
        baja = (pd.Period(x.fecha_baja, "M") - fin).n if pd.notna(x.fecha_baja) else None
        if baja is not None and pd.Period(x.fecha_baja, "M") < pd.Period(f"{anio}-01", "M"):
            continue
        coste = Decimal(repr(float(x.coste)))
        cuota = (coste / (int(x.vida_util_anios) * 12)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        queda = coste - Decimal(repr(float(x.acumulada_inicial))) - Decimal(repr(float(hecho.get(x.activo, 0.0))))
        n_antes, n_hasta = (antes, antes + 12) if baja is None else (min(antes, baja), min(antes + 12, baja))
        total = min(queda, n_hasta * cuota) - min(queda, n_antes * cuota)
        por_centro[x.centro_coste] = por_centro.get(x.centro_coste, Decimal(0)) + max(total, Decimal(0))
    return pd.Series({c: float(v) for c, v in por_centro.items()}, dtype=float)


def activos_al_corte(activos, ultimo_mes):
    """Los activos como se conocían en el último mes cerrado: sin los dados de alta después y sin las bajas posteriores,
    que entonces no se sabían (reglas 1.22, para que la reprevisión no use lo que pasó después del corte)."""
    corte = pd.Period(ultimo_mes, "M")
    a = activos[activos["fecha_alta"].dt.to_period("M") <= corte].copy()
    baja_futura = a["fecha_baja"].notna() & (a["fecha_baja"].dt.to_period("M") > corte)
    a.loc[baja_futura, "fecha_baja"] = pd.NaT
    return a


def amortizacion_que_queda(activos, amort, anio, ultimo_mes, cuenta_en_curso):
    """La amortización de los meses que quedan de `anio` después del último mes cerrado, por centro, con el calendario
    del registro de activos (D11) y los activos que existían en ese mes (reglas de negocio §7, versión 1.22)."""
    if pd.Timestamp(ultimo_mes).year != anio:
        raise Parada(f"la amortización que queda de {anio} pide un último mes cerrado del mismo año: {ultimo_mes}")
    cal = calendario_amortizacion(activos_al_corte(activos, ultimo_mes), amort, anio, ultimo_mes, cuenta_en_curso)
    return cal["mensual"].groupby("centro_coste")["importe"].sum().astype(float)


def amortizacion_que_queda_cerrada(activos, p681, anio, ultimo_mes, cuenta_en_curso):
    """Segunda vía de la amortización que queda, sin recorrer los meses: por activo, lo menor entre lo que queda por
    amortizar (coste − acumulada inicial − dotaciones de la 681 hasta el último mes cerrado) y la cuota por los meses
    que quedan del año. Un activo dado de baja hasta el corte no suma."""
    getcontext().prec = 40
    fin = pd.Period(ultimo_mes, "M")
    if fin.year != anio:
        raise Parada(f"la amortización que queda de {anio} pide un último mes cerrado del mismo año: {ultimo_mes}")
    hecho = p681[p681["mes"] <= ultimo_mes].groupby("activo")["importe"].sum()
    n = 12 - fin.month
    por_centro = {}
    for x in activos_al_corte(activos, ultimo_mes).itertuples():
        if x.cuenta == cuenta_en_curso or pd.notna(x.fecha_baja):
            continue
        coste = Decimal(repr(float(x.coste)))
        cuota = (coste / (int(x.vida_util_anios) * 12)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        queda = coste - Decimal(repr(float(x.acumulada_inicial))) - Decimal(repr(float(hecho.get(x.activo, 0.0))))
        total = max(min(queda, n * cuota), Decimal(0))
        if total > 0:
            por_centro[x.centro_coste] = por_centro.get(x.centro_coste, Decimal(0)) + total
    return pd.Series({c: float(v) for c, v in por_centro.items()}, dtype=float)


def altas_del_anio(activos, amort, centros, anio, ultimo_mes, cuenta_en_curso):
    """Los activos dados de alta en `anio` en unos centros, con lo que han amortizado hasta el último mes cerrado: es lo
    que el presupuesto de ese año no llevaba, porque se aprobó antes de comprarlos."""
    a = activos[(activos["cuenta"] != cuenta_en_curso) & activos["centro_coste"].isin(list(centros))
                & (activos["fecha_alta"].dt.year == anio)]
    dot = amort[(amort["mes"].dt.year == anio) & (amort["mes"] <= ultimo_mes)].groupby("activo")["dotacion"].sum()
    columnas = [c for c in ["activo", "centro_coste", "descripcion", "fecha_alta", "coste"] if c in a.columns]
    return a[columnas].assign(dotacion=a["activo"].map(dot).fillna(0.0)).reset_index(drop=True)


# --- 3.2 · Pregunta 3: pedidos antiguos y gasto sin presupuesto ------------------------------------------------------

def pedidos_abiertos(pedidos, fecha_antiguo):
    """Pedidos abiertos a la fecha de referencia (lo recibido menor que lo pedido), con su comprometido (D2) y si son
    antiguos (D3: pedidos en la fecha o antes, aunque se haya recibido una parte)."""
    ab = pedidos[pedidos["importe_recibido"] < pedidos["importe_pedido"]].copy()
    ab["comprometido"] = ab["importe_pedido"] - ab["importe_recibido"]
    ab["antiguo"] = ab["fecha_pedido"] <= fecha_antiguo
    return ab


def comprometido_por_origen(abiertos):
    """Los pedidos abiertos partidos según quién los pide: un centro de coste o un proyecto. El pedido lleva centro_coste
    o elemento_pep, nunca los dos ni ninguno; si no se cumple, para. Por cada origen: pedidos, comprometido, pedidos
    antiguos, comprometido antiguo y la parte del comprometido que es antigua."""
    de_centro = abiertos["centro_coste"].notna()
    de_proyecto = abiertos["elemento_pep"].notna()
    malos = abiertos.loc[de_centro == de_proyecto, "pedido"].tolist()
    if malos:
        raise Parada(f"pedidos con centro y elemento a la vez, o con ninguno de los dos: {malos[:5]}")
    filas = {}
    for nombre, mascara in (("centros de coste", de_centro), ("proyectos", de_proyecto)):
        parte = abiertos[mascara]
        antiguo = parte["comprometido"].where(parte["antiguo"], 0.0).sum()
        total = parte["comprometido"].sum()
        filas[nombre] = {"pedidos": int(parte["pedido"].nunique()), "comprometido": float(total),
                         "pedidos_antiguos": int(parte.loc[parte["antiguo"], "pedido"].nunique()),
                         "comprometido_antiguo": float(antiguo),
                         "parte_antigua_pct": float(100 * antiguo / total) if total else None}
    return pd.DataFrame.from_dict(filas, orient="index").rename_axis("origen")


def gasto_sin_presupuesto(partidas_gasto, presupuesto):
    """D10: partidas de gasto en un centro y una cuenta sin presupuesto, o con presupuesto cero, en el año de su fecha.
    Son un punto de revisión: no se califican como ahorro ni como error."""
    p = partidas_gasto.copy()
    p["anio"] = p["mes"].dt.year
    pr = presupuesto.assign(anio=presupuesto["mes"].dt.year).groupby(["anio", "centro_coste", "cuenta"])["importe"].sum()
    p["presupuesto_del_anio"] = [pr.get(k, np.nan) for k in zip(p["anio"], p["centro_coste"], p["cuenta"])]
    sin = p[p["presupuesto_del_anio"].isna() | (p["presupuesto_del_anio"] == 0)].copy()
    sin["calificacion"] = SIN_CALIFICAR
    return sin


# --- 3.3 · Pregunta 4: disponible de cada centro --------------------------------------------------------------------

def disponible_centros(rpm, abiertos, anio, ultimo_mes, aviso_pct):
    """Disponible de cada centro (reglas de negocio §6) con la función del 42.11: presupuesto de los doce meses del
    año − comprometido de todos sus pedidos abiertos, antiguos incluidos − real de enero al último mes cerrado. Aviso si
    es negativo o menor que el porcentaje del presupuesto anual."""
    t = rpm[rpm["mes"].dt.year == anio]
    pres = t[t["presupuesto"].notna()][["centro_coste", "mes", "presupuesto"]].rename(columns={"presupuesto": "importe"})
    real = t[t["mes_cerrado"]][["centro_coste", "mes", "real"]].rename(columns={"real": "importe"})
    comp = abiertos[abiertos["centro_coste"].notna()][["centro_coste", "comprometido"]].rename(
        columns={"comprometido": "importe"})
    try:
        d = disponible(pres, real, comp, "centro_coste", "mes", "importe", ultimo_mes)
    except ValueError as e:
        raise Parada(f"disponible: {e}")
    d["aviso"] = (d["disponible"] < 0) | (d["disponible"] < aviso_pct / 100 * d["presupuesto_anual"])
    d["fd"] = [fd_disponible(x) for x in d["disponible"]]
    d["fd_desviacion"] = [fd(x) for x in d["desviacion"]]
    return d


# --- 3.4 · Pregunta 5: umbral de D1, partes de la desviación, correctivo de D16 -------------------------------------

def umbral_d1(rpm, umbral_pct, umbral_eur):
    """D1 en las filas de meses cerrados con presupuesto distinto de cero: pasa si la desviación sin signo es mayor que
    el porcentaje del presupuesto y mayor que el importe, a la vez. Se compara en céntimos enteros, sin el error
    binario de los decimales, para que 5.000 € justos o el 5 % justo no pasen."""
    t = rpm[rpm["mes_cerrado"] & rpm["presupuesto"].notna() & (rpm["presupuesto"] != 0)].copy()
    t["desviacion"] = t["real"] - t["presupuesto"]
    t["desviacion_pct"] = 100 * t["desviacion"] / t["presupuesto"]
    d_c = (t["desviacion"].abs() * 100).round().astype("int64")
    p_c = (t["presupuesto"].abs() * 100).round().astype("int64")
    t["pasa"] = (d_c * 100 > umbral_pct * p_c) & (d_c > umbral_eur * 100)
    t["fd"] = [fd(x) for x in t["desviacion"]]
    return t


def partes_desviacion(filas, consumos, cuenta_consumos):
    """El cuadro de las desviaciones de D4 en las filas que se flexibilizan y tienen toneladas: presupuesto flexible,
    actividad y desviación global; en los reactivos y las bolas, la global se parte en precio y cantidad con la
    función del 42.13. La cantidad se compara con los kilos estándar de las toneladas reales, nunca con los del
    presupuesto. Comprueba que las partes suman real − presupuesto."""
    t = filas[filas["flexibiliza"].astype(bool) & filas["toneladas_reales"].notna()
              & filas["toneladas_presupuestadas"].notna()].copy()
    t["total"] = t["real"] - t["presupuesto"]
    t["flexible"] = t["presupuesto"] * t["toneladas_reales"] / t["toneladas_presupuestadas"]
    t["actividad"] = t["flexible"] - t["presupuesto"]
    t["global"] = t["real"] - t["flexible"]
    con = consumos.rename(columns={"cantidad": "kilos", "importe": "importe_consumo"})[
        ["centro_coste", "mes", "material", "kilos", "importe_consumo", "precio_estandar"]].assign(cuenta=cuenta_consumos)
    t = t.merge(con, on=["centro_coste", "cuenta", "mes"], how="left", validate="one_to_one")
    t["precio"], t["cantidad"], t["kilos_estandar"] = np.nan, np.nan, np.nan
    t["consumo_igual_real"] = pd.array([pd.NA] * len(t), dtype="boolean")
    hay = t["kilos"].notna()
    if hay.any():
        k = t[hay].copy()
        k["precio_real_kilo"] = k["importe_consumo"] / k["kilos"]
        k["kilos_estandar_tonelada"] = k["presupuesto"] / k["toneladas_presupuestadas"] / k["precio_estandar"]
        d = desviacion_precio_cantidad(k, "kilos", "precio_real_kilo", "kilos_estandar_tonelada", "precio_estandar",
                                       "toneladas_reales", "toneladas_presupuestadas")
        t.loc[hay, "precio"] = d["en_precio"].to_numpy()
        t.loc[hay, "cantidad"] = d["en_cantidad"].to_numpy()
        t.loc[hay, "kilos_estandar"] = (k["kilos_estandar_tonelada"] * k["toneladas_reales"]).to_numpy()
        t.loc[hay, "consumo_igual_real"] = ((k["importe_consumo"] - k["real"]).abs() < CENTIMO).to_numpy()
    partes = np.where(hay, t["actividad"] + t["precio"].fillna(0.0) + t["cantidad"].fillna(0.0),
                      t["actividad"] + t["global"])
    t["diferencia_partes"] = partes - t["total"]
    for col in ["total", "actividad", "global", "precio", "cantidad"]:
        t[f"fd_{col}"] = [fd(x) for x in t[col]]
    return t


def consumo_por_tonelada(partes):
    """Reactivos y bolas por centro y año: kilos por tonelada reales y estándar (los kilos que el presupuesto da a las
    toneladas reales), su diferencia en %, la parte en cantidad en euros y los meses favorables y desfavorables. Una
    desviación en cantidad es estructural, D15 (reglas 1.21, CP-013), si lleva RACHA_ESTRUCTURAL meses cerrados seguidos
    con el mismo signo hasta el último mes: entonces se busca la causa y, si es el estándar, se corrige. La racha se
    cuenta desde el último mes hacia atrás; un mes sin desviación o con el signo contrario la corta."""
    t = partes.assign(anio=partes["mes"].dt.year)
    g = t.groupby(["centro_coste", "anio"]).agg(
        kilos=("kilos", "sum"), kilos_estandar=("kilos_estandar", "sum"), toneladas=("toneladas_reales", "sum"),
        cantidad=("cantidad", "sum"), meses=("cantidad", "size"),
        meses_favorables=("cantidad", lambda s: int((s < 0).sum())), meses_desfavorables=("cantidad", lambda s: int((s > 0).sum())))
    g["kilos_real_t"] = g["kilos"] / g["toneladas"]
    g["kilos_estandar_t"] = g["kilos_estandar"] / g["toneladas"]
    g["diferencia_pct"] = 100 * (g["kilos"] / g["kilos_estandar"] - 1)
    g["fd"] = [fd(x) for x in g["cantidad"]]
    # La racha: el signo de la cantidad de cada mes del centro, del último hacia atrás, hasta que cambia o es cero
    por_mes = partes.groupby(["centro_coste", "mes"])["cantidad"].sum()
    racha = {}
    for c, s in por_mes.groupby(level="centro_coste"):
        signos = [fd(x) for x in s.sort_index(level="mes")][::-1]
        n = 0
        while n < len(signos) and signos[n] in ("F", "D") and signos[n] == signos[0]:
            n += 1
        racha[c] = n
    estructural = {c: n >= RACHA_ESTRUCTURAL for c, n in racha.items()}
    return {"por_anio": g, "estructural": estructural, "racha": racha}


def correctivo_mantenimiento(partidas_d16, presupuesto_mant, hasta_mes):
    """D16: la desviación de los repuestos de mantenimiento partida en correctivo, preventivo y resto, cada una frente a
    su parte del presupuesto, por año y en los meses cerrados. Las tres suman la desviación de la cuenta."""
    r = partidas_d16[partidas_d16["mes"] <= hasta_mes]
    p = presupuesto_mant[presupuesto_mant["mes"] <= hasta_mes]
    real = r.groupby([r["mes"].dt.year.rename("anio"), r["clase_d16"].rename("clase")])["importe"].sum()
    pres = p.groupby([p["mes"].dt.year.rename("anio"), p["clase"]])["importe"].sum()
    t = pd.concat({"real": real, "presupuesto": pres}, axis=1).fillna(0.0)
    t["desviacion"] = t["real"] - t["presupuesto"]
    t["fd"] = [fd(x) for x in t["desviacion"]]
    return t


# --- 3.5 · Pregunta 6: reparto de los auxiliares y coste por tonelada ----------------------------------------------

def coste_por_tonelada(rpm, claves, orden=None):
    """D5: cada mes cerrado, el real de cada auxiliar se reparte entre los principales con la clave de ese mes, con la
    función del 42.14 (método directo); coste del principal ÷ sus toneladas. Mensual y acumulado del año. Para si un
    auxiliar reparte a otro auxiliar o si una clave no suma 1."""
    c = rpm[rpm["mes_cerrado"] & (rpm["clase_centro"] != CLASE_SOLAR)]
    principales = [x for x in (orden or sorted(c["centro_coste"].unique()))
                   if x in set(c.loc[c["clase_centro"] == "principal", "centro_coste"])]
    real = c.groupby(["mes", "centro_coste"])["real"].sum()
    ton = toneladas_por_centro(c).set_index(["mes", "centro_coste"])["toneladas_reales"]
    filas, conservacion = [], []
    for mes in sorted(c["mes"].unique()):
        k = claves[claves["mes"] == mes].pivot(index="centro_emisor", columns="centro_receptor", values="porcentaje")
        if k.empty:
            raise Parada(f"{mes_texto(mes)} no tiene claves de reparto")
        centros = sorted(set(principales) | set(k.index) | set(k.columns))
        costes = real.loc[mes].reindex(centros).fillna(0.0)
        try:
            repartido = reparto_secundario(costes, k, principales, metodo="directo")
        except ValueError as e:
            raise Parada(f"reparto de {mes_texto(mes)}: {e}")
        conservacion.append({"mes": pd.Timestamp(mes), "real_planta": float(costes.sum()),
                             "principales_tras_reparto": float(repartido.sum())})
        for p in principales:
            filas.append({"mes": pd.Timestamp(mes), "centro_coste": p, "propio": float(costes[p]),
                          "recibido": float(repartido[p] - costes[p]), "coste": float(repartido[p]),
                          "toneladas": float(ton.get((mes, p), np.nan))})
    mensual = pd.DataFrame(filas)
    sin_ton = mensual["toneladas"].isna() | (mensual["toneladas"] <= 0)
    mensual["coste_tonelada"] = (mensual["coste"] / mensual["toneladas"]).where(~sin_ton)
    mensual["anio"] = mensual["mes"].dt.year
    con = mensual[~sin_ton]
    anual = con.groupby(["anio", "centro_coste"])[["coste", "toneladas"]].sum()
    anual["coste_tonelada"] = anual["coste"] / anual["toneladas"]
    return {"mensual": mensual, "anual": anual, "conservacion": pd.DataFrame(conservacion),
            "meses_sin_toneladas": int(sin_ton.sum()), "principales": principales}


def subactividad(rpm, claves, orden=None):
    """Reglas 1.24: coste de subactividad de cada centro principal y mes cerrado = su coste fijo tras el reparto × (1 −
    toneladas reales ÷ toneladas presupuestadas), solo cuando las reales son menores; si no, cero. La capacidad normal
    son las toneladas presupuestadas del mes (D4, punto 3), que ya llevan la parada de agosto. El coste fijo es el real
    de las cuentas que D4 no flexibiliza: las del centro más las de los auxiliares, repartidas con la clave del mes por
    la misma función que P6 (D5). Un mes sin toneladas presupuestadas queda fuera y se cuenta."""
    c = rpm[rpm["mes_cerrado"] & (rpm["clase_centro"] != CLASE_SOLAR)]
    fijo = c[~(c["flexibiliza"].astype(bool) & c["medida_actividad"].notna())]
    principales = [x for x in (orden or sorted(c["centro_coste"].unique()))
                   if x in set(c.loc[c["clase_centro"] == "principal", "centro_coste"])]
    real_fijo = fijo.groupby(["mes", "centro_coste"])["real"].sum()
    ton = toneladas_por_centro(c).set_index(["mes", "centro_coste"])
    filas, sin_presupuesto = [], 0
    for mes in sorted(c["mes"].unique()):
        k = claves[claves["mes"] == mes].pivot(index="centro_emisor", columns="centro_receptor", values="porcentaje")
        if k.empty:
            raise Parada(f"{mes_texto(mes)} no tiene claves de reparto")
        centros = sorted(set(principales) | set(k.index) | set(k.columns))
        costes = (real_fijo.loc[mes] if mes in real_fijo.index.get_level_values("mes") else pd.Series(dtype=float))
        costes = costes.reindex(centros).fillna(0.0)
        try:
            repartido = reparto_secundario(costes, k, principales, metodo="directo")
        except ValueError as e:
            raise Parada(f"reparto del coste fijo de {mes_texto(mes)}: {e}")
        for p in principales:
            t_real = ton["toneladas_reales"].get((mes, p), np.nan)
            t_pres = ton["toneladas_presupuestadas"].get((mes, p), np.nan)
            if not (np.isfinite(t_pres) and t_pres > 0) or not np.isfinite(t_real):
                sin_presupuesto += 1
                continue
            sin_usar = max(0.0, 1.0 - float(t_real) / float(t_pres))
            filas.append({"mes": pd.Timestamp(mes), "centro_coste": p, "fijo_propio": float(costes[p]),
                          "fijo_recibido": float(repartido[p] - costes[p]), "coste_fijo": float(repartido[p]),
                          "toneladas_reales": float(t_real), "toneladas_presupuestadas": float(t_pres),
                          "capacidad_sin_usar": sin_usar, "subactividad": float(repartido[p]) * sin_usar})
    mensual = pd.DataFrame(filas)
    mensual["anio"] = mensual["mes"].dt.year
    anual = mensual.groupby(["anio", "centro_coste"])[["coste_fijo", "subactividad"]].sum()
    return {"mensual": mensual, "anual": anual, "meses_sin_presupuesto": int(sin_presupuesto)}


# --- 3.6 · Pregunta 7: previsión a terminación de los proyectos de inversión ---------------------------------------

def prevision_proyectos(proyectos, partidas, abiertos, tipo_inversion, origen_liquidacion, vigilancia):
    """Previsión a terminación (reglas de negocio §6): en cada elemento, lo mayor entre su presupuesto y su real más su
    comprometido; el real sin las partidas de liquidación. Lo pendiente de contratar es la diferencia cuando el
    presupuesto es mayor, y con él se usa la función del 42.12. D9: vigilancia si real + comprometido pasa del 90 % de
    lo aprobado; aviso si la previsión pasa de lo aprobado. Un proyecto completo no admite costes nuevos (reglas de negocio §3):
    acaba en su real, sin nada pendiente de contratar (reglas 1.14, CP-009), y si tiene un pedido abierto el dato está
    mal y el script para. Las obras solares no entran."""
    el = proyectos[proyectos["tipo"] == tipo_inversion].set_index("elemento_pep")
    p = partidas[partidas["elemento_pep"].isin(el.index) & (partidas["origen"] != origen_liquidacion)]
    real = p.groupby("elemento_pep")["importe"].sum()
    comp = abiertos[abiertos["elemento_pep"].isin(el.index)].groupby("elemento_pep")["comprometido"].sum()
    t = el[["proyecto", "nombre", "estado", "presupuesto", "importe_aprobado"]].copy()
    t["real"] = real.reindex(t.index).fillna(0.0)
    t["comprometido"] = comp.reindex(t.index).fillna(0.0)
    # Lo pendiente de contratar solo existe si el proyecto admite costes: en uno completo es cero (CP-009)
    completo = t["estado"] == ESTADO_COMPLETO
    abiertos_en_completos = t.index[completo & (t["comprometido"].abs() >= CENTIMO)]
    if len(abiertos_en_completos):
        raise Parada(f"pedidos abiertos en elementos de un proyecto completo, que no admite costes nuevos: "
                     f"{list(abiertos_en_completos)[:5]}")
    t["pendiente"] = (t["presupuesto"] - t["real"] - t["comprometido"]).clip(lower=0.0).where(~completo, 0.0)
    d = prevision_a_terminacion(t, aprobado="presupuesto")
    d["fd"] = [fd_prevision(x) for x in d["sobre_aprobado"]]
    pr = d.groupby("proyecto")[["presupuesto", "real", "comprometido", "pendiente", "prevision"]].sum()
    info = el.drop_duplicates("proyecto").set_index("proyecto")[["importe_aprobado", "estado"]]
    pr = pr.join(info)
    if pr["importe_aprobado"].isna().any():
        raise Parada("un proyecto de inversión sin importe aprobado")
    pr["sobre_aprobado"] = pr["prevision"] - pr["importe_aprobado"]
    pr["sobre_aprobado_pct"] = 100 * pr["sobre_aprobado"] / pr["importe_aprobado"]
    pr["real_mas_comprometido_pct"] = 100 * (pr["real"] + pr["comprometido"]) / pr["importe_aprobado"]
    pr["vigilancia"] = pr["real"] + pr["comprometido"] > vigilancia * pr["importe_aprobado"]
    pr["aviso"] = pr["prevision"] > pr["importe_aprobado"] + CENTIMO
    pr["fd"] = [fd_prevision(x) for x in pr["sobre_aprobado"]]
    return {"elementos": d, "proyectos": pr}


# --- 3.7 · Pregunta 8: inversión propuesta y fotovoltaica ----------------------------------------------------------

def evaluar_inversion(flujos, tasa):
    """D6: valor actual neto, tasa interna y plazo de recuperación con la función del 42.15, más el plazo con los flujos
    descontados (Lo esperable pide decirlos por separado) y la suma sin descontar, que no es el VAN."""
    f = flujos.assign(n=flujos["anio"].astype(int)).sort_values("n")
    if list(f["n"]) != list(range(len(f))):
        raise Parada(f"los flujos no van seguidos desde el año 0: {list(f['n'])}")
    r = van_tir_plazo(f["flujo"].to_numpy(), tasa)
    descontados = f["flujo"].to_numpy() / (1 + tasa) ** f["n"].to_numpy()
    acumulado = np.cumsum(descontados)
    llega = np.nonzero(acumulado >= 0)[0]
    r["plazo_descontado"] = (float((llega[0] - 1) + -acumulado[llega[0] - 1] / descontados[llega[0]])
                             if len(llega) and llega[0] > 0 else None)
    r["suma_sin_descontar"] = float(f["flujo"].sum())
    r["inversion"] = float(-f["flujo"].iloc[0])
    r["anios"] = int(f["n"].max())
    r["flujos"] = [{"anio": int(n), "flujo": float(x), "descontado": float(dd)}
                   for n, x, dd in zip(f["n"], f["flujo"], descontados)]
    return r


def texto_tasa(tasa):
    """Una tasa en tanto por uno como se escribe en las reglas: 6 %, 8,20 %. Sin decimales si es un número entero de puntos."""
    texto = f"{100 * tasa:.2f}"
    texto = texto[:-3] if texto.endswith(".00") else texto
    return texto.replace(".", ",")


def sensibilidad_van(flujos, tasas):
    """D6 (reglas 1.18, CP-007): el valor actual neto de los flujos a cada una de las tasas, con su signo, con la función
    del 42.15. Las tasas van en tanto por uno: una de 8,2 en lugar de 0,082 para el script."""
    f = flujos.assign(n=flujos["anio"].astype(int)).sort_values("n")
    if list(f["n"]) != list(range(len(f))):
        raise Parada(f"los flujos no van seguidos desde el año 0: {list(f['n'])}")
    filas = []
    for tasa in tasas:
        try:
            van = van_tir_plazo(f["flujo"].to_numpy(), tasa)["van"]
        except ValueError as e:
            raise Parada(f"sensibilidad: {e}")
        filas.append({"tasa": float(tasa), "van": float(van),
                      "signo": "positivo" if van > CENTIMO else "negativo" if van < -CENTIMO else "cero"})
    return filas


def escenarios_van(flujos, tasa, escenarios):
    """D6 (reglas 1.24): el valor actual neto de cada escenario de negocio a la tasa de D6, con la función del 42.15. Cada
    escenario multiplica el flujo del año 0, la inversión, por su primer factor y los de los años 1 en adelante, los
    ahorros, por el segundo. Para si el año 0 no es una inversión: el factor de la inversión la abarataría."""
    f = flujos.assign(n=flujos["anio"].astype(int)).sort_values("n")
    if list(f["n"]) != list(range(len(f))):
        raise Parada(f"los flujos no van seguidos desde el año 0: {list(f['n'])}")
    base = f["flujo"].to_numpy(dtype=float)
    if not base[0] < 0:
        raise Parada(f"el flujo del año 0 es {base[0]:.2f} y no una inversión: los escenarios no se aplican")
    filas = []
    for nombre, f_inversion, f_ahorros in escenarios:
        mov = np.concatenate([[base[0] * f_inversion], base[1:] * f_ahorros])
        try:
            van = van_tir_plazo(mov, tasa)["van"]
        except ValueError as e:
            raise Parada(f"escenario {nombre}: {e}")
        filas.append({"escenario": nombre, "factor_inversion": float(f_inversion), "factor_ahorros": float(f_ahorros),
                      "tasa": float(tasa), "van": float(van),
                      "signo": "positivo" if van > CENTIMO else "negativo" if van < -CENTIMO else "cero"})
    return filas


def fotovoltaica(energia, actividad, meses, anios, centro_base, medida):
    """Reglas de negocio §7: kWh comprados por los centros de la planta por tonelada tratada en trituración, en los mismos meses
    de dos años. Menos kWh por tonelada es F. Es una revisión adelantada si lleva menos de un año."""
    e = energia[energia["mes"].dt.month.isin(meses) & energia["mes"].dt.year.isin(anios)]
    a = actividad[(actividad["centro_coste"] == centro_base) & (actividad["medida"] == medida)
                  & actividad["mes"].dt.month.isin(meses) & actividad["mes"].dt.year.isin(anios)]
    kwh = e.groupby(e["mes"].dt.year)["kwh"].sum()
    ton = a.groupby(a["mes"].dt.year)["cantidad"].sum()
    meses_con_dato = {int(y): int(n) for y, n in a.groupby(a["mes"].dt.year).size().items()}
    antes, despues = anios
    r_antes, r_despues = kwh[antes] / ton[antes], kwh[despues] / ton[despues]
    return {"antes": float(r_antes), "despues": float(r_despues), "ahorro": float(r_antes - r_despues),
            "variacion_pct": float(100 * (r_despues - r_antes) / r_antes), "fd": fd(r_despues - r_antes),
            "kwh": {int(k): float(v) for k, v in kwh.items()}, "toneladas": {int(k): float(v) for k, v in ton.items()},
            "meses_con_dato": meses_con_dato}


# --- 3.8 · Pregunta 9: cuadre del inmovilizado ---------------------------------------------------------------------

def cuadre_inmovilizado(activos, amort, partidas, balance, cuenta_en_curso):
    """Reglas de negocio §7, «El cuadre del inmovilizado»: cada mes del balance, el bruto con el coste de los activos vivos a fin
    de mes (dados de alta y no de baja ese día), la amortización acumulada con la suma de la de cada activo vivo (la
    última del registro o, si ya no amortiza, la inicial) y el inmovilizado en curso con el saldo acumulado de su
    cuenta. Con las altas y las bajas de cada mes."""
    definitivos = activos[activos["cuenta"] != cuenta_en_curso]
    am = amort.sort_values("mes")
    curso = partidas[partidas["cuenta"] == cuenta_en_curso]
    filas = []
    for _, b in balance.sort_values("mes").iterrows():
        fin = b["mes"] + pd.offsets.MonthEnd(0)
        vivos = definitivos[(definitivos["fecha_alta"] <= fin)
                            & (definitivos["fecha_baja"].isna() | (definitivos["fecha_baja"] > fin))]
        ultima = am[am["mes"] <= b["mes"]].groupby("activo")["acumulada"].last()
        acumulada = vivos["activo"].map(ultima).fillna(vivos["acumulada_inicial"]).sum()
        en_curso = curso.loc[curso["fecha_contabilizacion"] <= fin, "importe"].sum()
        del_mes = lambda col: definitivos[(definitivos[col] >= b["mes"]) & (definitivos[col] <= fin)]  # noqa: E731
        altas, bajas = del_mes("fecha_alta"), del_mes("fecha_baja")
        filas.append({"mes": b["mes"], "activos_vivos": len(vivos), "bruto_registro": float(vivos["coste"].sum()),
                      "acumulada_registro": float(acumulada), "en_curso_registro": float(en_curso),
                      "bruto_balance": float(b["inmovilizado_bruto"]),
                      "acumulada_balance": float(b["amortizacion_acumulada"]),
                      "en_curso_balance": float(b["inmovilizado_en_curso"]),
                      "altas": len(altas), "coste_altas": float(altas["coste"].sum()),
                      "bajas": len(bajas), "coste_bajas": float(bajas["coste"].sum()),
                      "activos_alta": ", ".join(sorted(altas["activo"])), "activos_baja": ", ".join(sorted(bajas["activo"]))})
    t = pd.DataFrame(filas)
    t["dif_bruto"] = t["bruto_balance"] - t["bruto_registro"]
    t["dif_acumulada"] = t["acumulada_balance"] - t["acumulada_registro"]
    t["dif_en_curso"] = t["en_curso_balance"] - t["en_curso_registro"]
    return t


# --- 3.9 · Pregunta 10: amortización contable y fiscal --------------------------------------------------------------

def recalculo_d11(activos, amort, fiscal, desde, hasta, anios_fiscal, cuenta_en_curso):
    """D11 rehecha activo a activo, frente al registro, con una sola lectura del mes de baja (reglas 1.19, CP-006): el mes
    de baja cuenta como mes de uso, en la contable y en la fiscal. Contable: lineal y mensual desde el mes siguiente al de
    alta hasta el mes de baja incluido, cuota de coste ÷ meses de vida redondeada al céntimo; cada mes lo menor entre la
    cuota y lo que queda por amortizar (así el último mes recoge los céntimos). Fiscal: cada año lo menor entre el
    coeficiente máximo por los meses de uso ÷ 12 y la contable acumulada menos la fiscal acumulada."""
    getcontext().prec = 40
    reg = {(a, mes_texto(m)): Decimal(repr(float(x))) for a, m, x in zip(amort["activo"], amort["mes"], amort["dotacion"])}
    fis = {(a, int(y)): Decimal(repr(float(x))) for a, y, x in zip(fiscal["activo"], fiscal["anio"], fiscal["dotacion"])}
    meses = pd.period_range(desde, hasta, freq="M")
    contable_filas, contable_distintas, ejemplos = 0, 0, []
    fiscal_distintas, casos_fiscal, bajas_sin_amortizar = 0, [], []
    for x in activos[activos["cuenta"] != cuenta_en_curso].itertuples():
        coste = Decimal(repr(float(x.coste)))
        n = int(x.vida_util_anios) * 12
        cuota = (coste / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        alta = pd.Period(x.fecha_alta, "M")
        baja = pd.Period(x.fecha_baja, "M") if pd.notna(x.fecha_baja) else None
        acum = Decimal(repr(float(x.acumulada_inicial)))
        por_anio, servicio = {}, {}
        for m in meses:
            # El mes de baja es mes de uso: con el alta contada desde el mes siguiente, los meses amortizados son el
            # tiempo de uso (D11, 1.19)
            en_servicio = m > alta and (baja is None or m <= baja)
            q = min(cuota, coste - acum) if en_servicio else Decimal(0)
            if baja is not None and m == baja and coste - acum > Decimal("0.005"):
                bajas_sin_amortizar.append(x.activo)
            esperado_reg = reg.get((x.activo, str(m)), Decimal(0))
            contable_filas += 1
            if q != esperado_reg:
                contable_distintas += 1
                if len(ejemplos) < 5:
                    ejemplos.append({"activo": x.activo, "mes": str(m), "d11": float(q), "registro": float(esperado_reg)})
            acum += q
            por_anio[m.year] = por_anio.get(m.year, Decimal(0)) + q
            servicio[m.year] = servicio.get(m.year, 0) + int(en_servicio)
        coef = Decimal(repr(float(x.coef_fiscal_max)))
        cacc = Decimal(repr(float(x.acumulada_inicial)))
        facc = Decimal(repr(float(x.acumulada_fiscal_inicial)))
        for y in anios_fiscal:
            cacc += por_anio.get(y, Decimal(0))
            tope = (coste * coef * servicio.get(y, 0) / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            f = max(Decimal(0), min(tope, cacc - facc))
            facc += f
            registrado = fis.get((x.activo, y), Decimal(0))
            if f != registrado:
                fiscal_distintas += 1
                casos_fiscal.append({"activo": x.activo, "anio": y, "d11": float(f), "registro": float(registrado),
                                     "diferencia": float(registrado - f)})
    return {"contable_filas": contable_filas, "contable_distintas": contable_distintas, "ejemplos": ejemplos,
            "fiscal_distintas": fiscal_distintas, "casos_fiscal": casos_fiscal,
            "bajas_sin_amortizar_contable": sorted(set(bajas_sin_amortizar))}


def amortizacion_por_anio(amort, partidas_681, mayor_681):
    """La dotación contable del registro, la del extracto (cuenta 681) y la del mayor, por año; y las parejas de activo
    y mes en que el registro y el extracto no coinciden (cruces 14 y 15)."""
    t = pd.concat({"registro": amort.groupby(amort["mes"].dt.year)["dotacion"].sum(),
                   "extracto": partidas_681.groupby(partidas_681["mes"].dt.year)["importe"].sum(),
                   "mayor": mayor_681.groupby(mayor_681["mes"].dt.year)["importe"].sum()}, axis=1).fillna(0.0)
    t.index.name = "anio"
    t["registro_menos_extracto"] = t["registro"] - t["extracto"]
    t["registro_menos_mayor"] = t["registro"] - t["mayor"]
    a = amort.groupby(["activo", "mes"])["dotacion"].sum()
    e = partidas_681.groupby(["activo", "mes"])["importe"].sum()
    par = pd.concat({"registro": a, "extracto": e}, axis=1).fillna(0.0)
    distintas = int(((par["registro"] - par["extracto"]).abs() >= CENTIMO).sum())
    return {"por_anio": t, "parejas_activo_mes": len(par), "parejas_distintas": distintas}


def contable_fiscal_por_clase(amort, fiscal, activos, anios):
    """Por clase de activo y año cerrado: contable del registro, fiscal y ajuste del impuesto = fiscal − contable
    (reglas de negocio §6), en base, sin cuota."""
    clase = activos.set_index("activo")["clase_activo"]
    c = amort[amort["mes"].dt.year.isin(anios)]
    f = fiscal[fiscal["anio"].isin(anios)]
    cont = c.groupby([c["activo"].map(clase).rename("clase_activo"), c["mes"].dt.year.rename("anio")])["dotacion"].sum()
    fis = f.groupby([f["activo"].map(clase).rename("clase_activo"), f["anio"]])["dotacion"].sum()
    t = pd.concat({"contable": cont, "fiscal": fis}, axis=1).fillna(0.0)
    t["ajuste"] = t["fiscal"] - t["contable"]
    t["ajuste_pct_contable"] = 100 * t["ajuste"] / t["contable"].where(t["contable"] != 0)
    return t


# --- 3.10 · Pregunta 11: obras terminadas ----------------------------------------------------------------------------

def obras_terminadas(obras, fecha_ref, tarifa, revision):
    """Reglas de negocio §6: solo las obras terminadas a la fecha de referencia. Mano de obra = horas reales × tarifa; margen
    directo = importe − mano de obra − materiales; horas de más = reales ÷ presupuestadas − 1, en revisión si pasa del
    umbral; descuento en euros = precio por kW × kW − importe. Porcentajes de varias obras, con los totales."""
    t = obras[obras["fecha_fin"].notna() & (obras["fecha_fin"] <= fecha_ref)].copy()
    vacios = t[["importe", "horas_reales", "horas_presupuestadas", "coste_materiales"]].isna().sum()
    if vacios.any():
        raise Parada(f"obras terminadas con vacíos: {vacios[vacios > 0].to_dict()}")
    t["mano_obra"] = t["horas_reales"] * tarifa
    t["margen"] = t["importe"] - t["mano_obra"] - t["coste_materiales"]
    t["margen_pct"] = 100 * t["margen"] / t["importe"]
    t["horas_de_mas"] = t["horas_reales"] - t["horas_presupuestadas"]
    t["horas_de_mas_pct"] = 100 * (t["horas_reales"] / t["horas_presupuestadas"] - 1)
    t["revision"] = t["horas_reales"] / t["horas_presupuestadas"] - 1 > revision
    t["desviacion_horas_eur"] = t["horas_de_mas"] * tarifa
    t["fd_horas"] = [fd(x, cero="sin desviación") for x in t["horas_de_mas"]]
    t["descuento_eur"] = t["precio_kw"] * t["kw"] - t["importe"]
    tot = {"obras": int(len(t)), "importe": float(t["importe"].sum()), "mano_obra": float(t["mano_obra"].sum()),
           "materiales": float(t["coste_materiales"].sum()), "margen": float(t["margen"].sum()),
           "horas_presupuestadas": float(t["horas_presupuestadas"].sum()), "horas_reales": float(t["horas_reales"].sum()),
           "descuento_eur": float(t["descuento_eur"].sum()), "obras_en_revision": int(t["revision"].sum()),
           "desviacion_horas_eur": float(t["desviacion_horas_eur"].sum())}
    tot["margen_pct"] = 100 * tot["margen"] / tot["importe"] if tot["importe"] else None
    tot["horas_de_mas_pct"] = (100 * (tot["horas_reales"] / tot["horas_presupuestadas"] - 1)
                               if tot["horas_presupuestadas"] else None)
    tot["margen_sin_descuento_pct"] = (100 * (tot["margen"] + tot["descuento_eur"]) / (tot["importe"] + tot["descuento_eur"])
                                       if tot["importe"] else None)
    tot["horas_fd"] = recuento_fd(t["fd_horas"])
    tot["fd_horas_total"] = fd(tot["horas_reales"] - tot["horas_presupuestadas"])
    return {"obras": t, "totales": tot, "sin_terminar": int(len(obras) - len(t))}


# --- 3.11 · La cifra que mide valor (D17) --------------------------------------------------------------------------

def cifra_que_mide_valor(rpm, partidas_pedido, anio, hasta_mes):
    """D17 con el acumulado del año hasta un cierre: sobrecoste de cada centro de la planta = su desviación acumulada
    cuando es positiva; parte avisada = real de sus pedidos avisados ÷ real de todos sus pedidos del periodo; la cifra
    = suma del sobrecoste avisado ÷ suma del sobrecoste de los centros con pedidos. El sobrecoste de los centros sin
    pedidos no entra: va aparte con su importe. Las falsas alarmas (reglas 1.16, CP-011) son el real de los pedidos
    avisados de los centros de la planta sin sobrecoste ÷ el real de todos sus pedidos avisados."""
    t = rpm[(rpm["mes"].dt.year == anio) & (rpm["mes"] <= hasta_mes) & rpm["mes_cerrado"]
            & (rpm["clase_centro"] != CLASE_SOLAR)]
    centros = sorted(t["centro_coste"].unique())
    real = t.groupby("centro_coste")["real"].sum()
    pres = t.groupby("centro_coste")["presupuesto"].sum()
    p = partidas_pedido[(partidas_pedido["mes"].dt.year == anio) & (partidas_pedido["mes"] <= hasta_mes)
                        & partidas_pedido["centro_coste"].isin(centros)]
    if p["avisado"].isna().any():
        raise Parada("una partida con pedido sin la marca de avisado")
    total_ped = p.groupby("centro_coste")["importe"].sum()
    filas_ped = p.groupby("centro_coste").size()
    avisado = p[p["avisado"].astype(bool)].groupby("centro_coste")["importe"].sum()
    d = pd.DataFrame(index=pd.Index(centros, name="centro_coste"))
    d["real"], d["presupuesto"] = real, pres
    d["desviacion"] = d["real"] - d["presupuesto"]
    d["sobrecoste"] = d["desviacion"].clip(lower=0.0)
    d["partidas_con_pedido"] = filas_ped.reindex(d.index).fillna(0).astype(int)
    d["real_pedidos"] = total_ped.reindex(d.index).fillna(0.0)
    d["real_avisado"] = avisado.reindex(d.index).fillna(0.0)
    d["con_pedidos"] = (d["partidas_con_pedido"] > 0) & (d["real_pedidos"].abs() >= CENTIMO)
    d["parte_avisada"] = (d["real_avisado"] / d["real_pedidos"]).where(d["con_pedidos"])
    d["sobrecoste_avisado"] = d["sobrecoste"] * d["parte_avisada"]
    d["fd"] = [fd(x) for x in d["desviacion"]]
    d["sin_sobrecoste"] = d["sobrecoste"] < CENTIMO
    con = d[d["con_pedidos"]]
    den = float(con["sobrecoste"].sum())
    num = float(con["sobrecoste_avisado"].sum())
    avisado_total = float(d["real_avisado"].sum())
    avisado_sin_sobrecoste = float(d.loc[d["sin_sobrecoste"], "real_avisado"].sum())
    return {"cifra_pct": 100 * num / den if den else None, "sobrecoste_avisado": num, "sobrecoste_con_pedidos": den,
            "falsas_alarmas_pct": 100 * avisado_sin_sobrecoste / avisado_total if abs(avisado_total) >= CENTIMO else None,
            "real_avisado": avisado_total, "real_avisado_sin_sobrecoste": avisado_sin_sobrecoste,
            "sobrecoste_sin_pedidos": float(d.loc[~d["con_pedidos"], "sobrecoste"].sum()),
            "centros_sin_pedidos_con_sobrecoste": [c for c in d.index[~d["con_pedidos"] & (d["sobrecoste"] > 0)]],
            "por_centro": d}


# =====================================================================================================================
# 4 · Las preguntas, con su segunda vía, sus comprobaciones y sus límites
# =====================================================================================================================

def pregunta_base(pid):
    """El bloque de una pregunta con su planteamiento, listo para llenar."""
    p = PLANTEAMIENTOS[pid]
    return {"id": pid, "pregunta": p["pregunta"], "decision": p["decision"],
            "planteamiento": f"metodo/04_planteamientos.md, fila {pid}" if pid != "valor" else
            "metodo/04_planteamientos.md, «La cifra que mide valor»; ficha §6; reglas D17",
            "medida": p["medida"], "referencia_planteada": p["referencia"], "caso_en_rojo": p["rojo"],
            "funcion": p["funcion"], "funcion_adaptada": None, "estado": "OK", "poblacion": {}, "cifras": [],
            "referencia": {}, "comprobaciones": {}, "motivos_null": {}, "sin_conclusion": [], "limites": [], "tablas": {}}


def sin_grupos(q):
    """Las comprobaciones que no tocan a una pregunta sin grupos frente al total quedan null con su motivo."""
    motivo = "los planteamientos no comparan grupos con el total: son cálculos que se cuadran al céntimo"
    for k in ("minimo", "empates", "azar_en_grupos", "pesos"):
        q["comprobaciones"].setdefault(k, None)
        q["motivos_null"].setdefault(k, motivo)
    q["comprobaciones"].setdefault("hacia_adelante", None)
    q["motivos_null"].setdefault("hacia_adelante", "la pregunta no predice nada que se pueda medir en un periodo siguiente")
    return q


def calcular(T):
    """Todas las preguntas sobre las tablas T. Devuelve la lista de bloques y un resumen de las tablas usadas."""
    rpm = T["real_presupuesto_mes"]
    cuentas_gasto = set(T["dim_cuenta"].loc[T["dim_cuenta"]["naturaleza"] == "gasto", "cuenta"])
    orden = list(T["dim_centro_coste"]["centro_coste"])
    clase = T["dim_centro_coste"].set_index("centro_coste")["clase_centro"]
    planta = [c for c in orden if clase[c] != CLASE_SOLAR]
    partidas = T["hechos_partidas"]
    gasto = partidas[partidas["cuenta"].isin(cuentas_gasto) & partidas["centro_coste"].notna()]
    presu = T["hechos_presupuesto"]
    # Segunda vía común: real y presupuesto por centro, cuenta y mes sacados de las tablas de hechos, sin la tabla
    # de real y presupuesto
    real_h = gasto.groupby(["centro_coste", "cuenta", "mes"])["importe"].sum()
    pres_h = presu.groupby(["centro_coste", "cuenta", "mes"])["importe"].sum()
    abiertos = pedidos_abiertos(T["hechos_pedidos"], FECHA_ANTIGUO)
    activos = T["dim_activo"]
    amort = T["hechos_amortizacion_contable"]
    p681 = dotaciones_681(partidas)
    preguntas = []

    # --- Pregunta 2 (antes que la 1, que parte de ella) -------------------------------------------------------------
    q2 = pregunta_base("P2")
    # La amortización (681) de los meses que quedan sale del registro de activos (reglas 1.22): el calendario y, como
    # segunda vía, la forma cerrada con las dotaciones de la 681 del extracto
    que_queda = amortizacion_que_queda(activos, amort, ANIO_CIERRE, ULTIMO_MES_CERRADO, CUENTA_EN_CURSO)
    que_queda_c = amortizacion_que_queda_cerrada(activos, p681, ANIO_CIERRE, ULTIMO_MES_CERRADO, CUENTA_EN_CURSO)
    cortes = {anio: pd.Timestamp(anio, MES_REPREVISION, 1) for anio in ANIOS_REPREVISION}
    que_queda_rep = {anio: amortizacion_que_queda(activos, amort, anio, corte, CUENTA_EN_CURSO) for anio, corte in cortes.items()}
    que_queda_rep_c = {anio: amortizacion_que_queda_cerrada(activos, p681, anio, corte, CUENTA_EN_CURSO)
                       for anio, corte in cortes.items()}
    cierre = cierre_previsto(rpm, ANIO_CIERRE, que_queda)
    por_centro = cierre.groupby(level="centro_coste")[["real_cerrado", "presupuesto_sin_cerrar", "que_queda", "cierre",
                                                       "presupuesto_anual"]].sum().reindex(orden)
    por_centro["frente_al_presupuesto"] = por_centro["cierre"] - por_centro["presupuesto_anual"]
    por_centro["fd"] = [fd(x) for x in por_centro["frente_al_presupuesto"]]
    cierre_planta = float(por_centro.loc[planta, "cierre"].sum())
    pres_planta = float(por_centro.loc[planta, "presupuesto_anual"].sum())
    nd = rpm[(rpm["mes"].dt.year == ANIO_CIERRE) & ~rpm["mes_cerrado"]]
    nd_h = pres_h[pres_h.index.get_level_values("mes") > ULTIMO_MES_CERRADO]
    m_h = suma_h
    ini, fin_anio = pd.Timestamp(ANIO_CIERRE, 1, 1), pd.Timestamp(ANIO_CIERRE, 12, 1)
    def queda_h(centros, desde, hasta, amort_c):
        """Segunda vía de lo que queda: el presupuesto de las tablas de hechos sin la 681 y la amortización en forma
        cerrada (reglas 1.22)."""
        return (m_h(pres_h, centros, desde, hasta) - m_h(pres_h, centros, desde, hasta, cuenta=CUENTA_AMORTIZACION)
                + float(amort_c.reindex(list(centros)).fillna(0.0).sum()))

    primer_abierto = ULTIMO_MES_CERRADO + pd.offsets.MonthBegin(1)
    cierre_planta_h = m_h(real_h, planta, ini, ULTIMO_MES_CERRADO) + queda_h(planta, primer_abierto, fin_anio, que_queda_c)
    cierre_total_h = m_h(real_h, orden, ini, ULTIMO_MES_CERRADO) + queda_h(orden, primer_abierto, fin_anio, que_queda_c)
    rep = reprevision(rpm, ANIOS_REPREVISION, MES_REPREVISION, planta, que_queda_rep)
    # Segunda vía de la reprevisión: con las tablas de hechos y la amortización en forma cerrada
    rep_h = []
    for anio in ANIOS_REPREVISION:
        corte = cortes[anio]
        prev = (m_h(real_h, planta, pd.Timestamp(anio, 1, 1), corte)
                + queda_h(planta, corte + pd.offsets.MonthBegin(1), pd.Timestamp(anio, 12, 1), que_queda_rep_c[anio]))
        realy = m_h(real_h, planta, pd.Timestamp(anio, 1, 1), pd.Timestamp(anio, 12, 1))
        rep_h.append(100 * abs(prev - realy) / realy)
    q2["poblacion"] = {"regla": "real de los meses cerrados + presupuesto de noviembre y diciembre, salvo la amortización, "
                                "que sale del registro de activos; reprevisión de 2023 a 2025 rehecha a junio en los "
                                "ocho centros de la planta, con la misma regla",
                       "periodo": f"{ANIO_CIERRE}; reprevisión {ANIOS_REPREVISION[0]} a {ANIOS_REPREVISION[-1]}",
                       "filas": int((rpm["mes"].dt.year == ANIO_CIERRE).sum()), "unidad": "centro y cuenta",
                       "entidades": int(len(cierre))}
    q2["cifras"] = [
        cifra("presupuesto de noviembre y diciembre de 2026", float(nd["presupuesto"].sum()), "€", int(len(nd)),
              float(nd_h.sum()), "hechos_presupuesto de noviembre y diciembre"),
        cifra("amortización (681) de noviembre y diciembre de 2026 de la planta, con el registro de activos",
              float(que_queda.reindex(planta).fillna(0.0).sum()), "€", None,
              float(que_queda_c.reindex(planta).fillna(0.0).sum()),
              "dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada"),
        cifra("presupuesto de la amortización (681) de noviembre y diciembre de 2026 de la planta, que no se usa",
              m_h(pres_h, planta, primer_abierto, fin_anio, cuenta=CUENTA_AMORTIZACION), "€", None,
              float(nd.loc[nd["centro_coste"].isin(planta) & (nd["cuenta"] == CUENTA_AMORTIZACION), "presupuesto"].sum()),
              "real_presupuesto_mes de noviembre y diciembre"),
        cifra("cierre previsto de 2026 de la planta", cierre_planta, "€", int(len(planta)), cierre_planta_h,
              "partidas de gasto + hechos_presupuesto", palabra=fd(cierre_planta - pres_planta)),
        cifra("cierre previsto de 2026 de los diez centros", float(por_centro["cierre"].sum()), "€", len(orden),
              cierre_total_h, "partidas de gasto + hechos_presupuesto"),
        cifra("error máximo de la reprevisión de la planta, sin signo", float(rep["conjunto"]["error_pct"].abs().max()),
              "%", len(ANIOS_REPREVISION), max(rep_h), "partidas de gasto + hechos_presupuesto", tolerancia=1e-6),
        cifra("error máximo de la reprevisión de un centro, sin signo", float(rep["por_centro"]["error_pct"].abs().max()),
              "%", int(len(rep["por_centro"])), None, None),
    ]
    # La segunda vía del error por centro: el mismo cálculo con las tablas de hechos, centro a centro
    err_c = []
    for anio in ANIOS_REPREVISION:
        corte = pd.Timestamp(anio, MES_REPREVISION, 1)
        for c in planta:
            prev = (m_h(real_h, [c], pd.Timestamp(anio, 1, 1), corte)
                    + queda_h([c], corte + pd.offsets.MonthBegin(1), pd.Timestamp(anio, 12, 1), que_queda_rep_c[anio]))
            realy = m_h(real_h, [c], pd.Timestamp(anio, 1, 1), pd.Timestamp(anio, 12, 1))
            err_c.append(100 * abs(prev - realy) / realy)
    q2["cifras"][-1] = cifra("error máximo de la reprevisión de un centro, sin signo",
                             float(rep["por_centro"]["error_pct"].abs().max()), "%", int(len(rep["por_centro"])),
                             max(err_c), "partidas de gasto + hechos_presupuesto", tolerancia=1e-6)
    # Por qué cambia el error de la reprevisión: la 681 de julio a diciembre con el presupuesto y con el registro. Segunda
    # vía: las tablas de hechos y la amortización en forma cerrada
    err_681 = error_amortizacion_tras_corte(rpm, ANIOS_REPREVISION, MES_REPREVISION, planta, que_queda_rep)
    tras = [(corte + pd.offsets.MonthBegin(1), pd.Timestamp(anio, 12, 1)) for anio, corte in cortes.items()]
    real_681_h = sum(m_h(real_h, planta, d, h, cuenta=CUENTA_AMORTIZACION) for d, h in tras)
    pres_681_h = sum(m_h(pres_h, planta, d, h, cuenta=CUENTA_AMORTIZACION) for d, h in tras)
    reg_681_h = sum(float(que_queda_rep_c[anio].reindex(planta).fillna(0.0).sum()) for anio in ANIOS_REPREVISION)
    q2["cifras"] += [
        cifra("error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el presupuesto",
              err_681["conjunto"]["error_presupuesto_pct"], "%", len(ANIOS_REPREVISION),
              100 * (pres_681_h - real_681_h) / real_681_h, "partidas de gasto + hechos_presupuesto", tolerancia=1e-6),
        cifra("error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el registro de activos",
              err_681["conjunto"]["error_registro_pct"], "%", len(ANIOS_REPREVISION),
              100 * (reg_681_h - real_681_h) / real_681_h,
              "partidas de gasto + amortización en forma cerrada", tolerancia=1e-6),
    ]
    q2["referencia"] = {"que_es": "presupuesto de los doce meses de 2026 de la planta", "valor": pres_planta,
                        "filas": int(rpm[(rpm["mes"].dt.year == ANIO_CIERRE) & rpm["centro_coste"].isin(planta)
                                         & rpm["presupuesto"].notna()].shape[0])}
    sin_que_queda = cierre[cierre["sin_presupuesto_que_queda"]].index.tolist()
    q2["comprobaciones"] = {"unidad": bool(cierre.index.is_unique),
                            "referencia": q2["referencia"]["valor"] is not None,
                            "cobertura": bool(len(cierre) == rpm[rpm["mes"].dt.year == ANIO_CIERRE]
                                              .drop_duplicates(["centro_coste", "cuenta"]).shape[0]),
                            "periodos": bool(nd["real"].isna().all() and nd["mes"].dt.month.min() > ULTIMO_MES_CERRADO.month),
                            "hacia_adelante": bool(len(rep["conjunto"]) == len(ANIOS_REPREVISION))}
    q2["tablas"] = {"por_centro": registros(por_centro), "reprevision_conjunto": registros(rep["conjunto"]),
                    "reprevision_por_centro": registros(rep["por_centro"]), "por_centro_y_cuenta": registros(cierre),
                    "amortizacion_tras_corte": registros(err_681["por_anio"])}
    q2["limites"] = [f"{len(sin_que_queda)} combinaciones tienen real en {ANIO_CIERRE} y ningún presupuesto en noviembre "
                     f"y diciembre ({', '.join(f'{c} {k}' for c, k in sin_que_queda)}): su cierre previsto es solo su "
                     "real, porque la fórmula suma el presupuesto que queda y no hay",
                     "la reprevisión se mide en los ocho centros de la planta, como la rehízo el reconocimiento de los "
                     "datos; la división solar no entra en ese error"]
    preguntas.append(sin_grupos(q2))

    # --- Pregunta 1 ---------------------------------------------------------------------------------------------------
    q1 = pregunta_base("P1")
    cal = calendario_amortizacion(activos, amort, ANIO_SIGUIENTE, ULTIMO_MES_CERRADO, CUENTA_EN_CURSO)
    sig = presupuesto_siguiente(rpm, ANIO_CIERRE, ANIOS_PERFIL, ANIOS_RENDIMIENTO, TONELADAS_ANUALES, CENTRO_BASE,
                                cal["mensual"], que_queda)
    amort_cerrada = amortizacion_cerrada(activos, p681, ANIO_SIGUIENTE, ULTIMO_MES_CERRADO, CUENTA_EN_CURSO)
    anual = sig["anual"]
    # Segunda vía: cierre con las tablas de hechos y toneladas reales de hechos_actividad
    act = T["hechos_actividad"]
    med = T["dim_centro_coste"].set_index("centro_coste")["medida_actividad"]
    centro_medida = {c: (CENTRO_BASE if clase[c] == "auxiliar" else c) for c in planta}
    ton_act = act.set_index(["centro_coste", "medida", "mes"])["cantidad"]

    def ton_h(c, desde, hasta):
        """Toneladas reales del centro de la medida de c entre dos meses, de hechos_actividad."""
        cm = centro_medida[c]
        s = ton_act.xs((cm, med[c]), level=["centro_coste", "medida"])
        return float(s[(s.index >= desde) & (s.index <= hasta)].sum())

    ton_pres_nd = toneladas_por_centro(rpm)
    ton_pres_nd = ton_pres_nd[(ton_pres_nd["mes"].dt.year == ANIO_CIERRE) & ~ton_pres_nd["mes_cerrado"]].groupby(
        "centro_coste")["toneladas_presupuestadas"].sum()
    flex_cuentas = set(T["dim_cuenta"].loc[T["dim_cuenta"]["flexibiliza"].astype(bool), "cuenta"])
    total_h, fuera_h = 0.0, 0.0
    combos = set(real_h[real_h.index.get_level_values("mes").year == ANIO_CIERRE].index.droplevel("mes")) | \
        set(pres_h[pres_h.index.get_level_values("mes").year == ANIO_CIERRE].index.droplevel("mes"))
    desde_rend, hasta_rend = pd.Timestamp(ANIOS_RENDIMIENTO[0], 1, 1), pd.Timestamp(ANIOS_RENDIMIENTO[1], 12, 1)
    base = ton_h(CENTRO_BASE, desde_rend, hasta_rend)
    # En orden: un conjunto se recorre distinto en cada ejecución y la suma cambiaría en la octava decimal
    for c, k in sorted(combos):
        cier = (m_h(real_h, [c], ini, ULTIMO_MES_CERRADO, cuenta=k)
                + m_h(pres_h, [c], ULTIMO_MES_CERRADO + pd.offsets.MonthBegin(1), fin_anio, cuenta=k))
        # Sin presupuesto en el año (D10): su gasto no pasa a 2027 y va aparte (D7, reglas 1.15, CP-010)
        if m_h(pres_h, [c], ini, fin_anio, cuenta=k) == 0:
            fuera_h += cier
            continue
        # La 681 de 2027 sale del registro de activos (reglas 1.20): su segunda vía es la forma cerrada, sin recorrer meses
        if k == CUENTA_AMORTIZACION:
            total_h += float(amort_cerrada.get(c, 0.0))
            continue
        if k in flex_cuentas and c in centro_medida:
            rend = ton_h(c, desde_rend, hasta_rend) / base
            t_c = ton_h(c, ini, ULTIMO_MES_CERRADO) + float(ton_pres_nd[c])
            cier *= TONELADAS_ANUALES * rend / t_c
        total_h += cier
    total_2027 = float(sig["mensual"]["importe"].sum())
    total_planta = float(sig["mensual"].loc[sig["mensual"]["centro_coste"].isin(planta), "importe"].sum())
    pend_d7 = sig["pendientes"]
    # La amortización de 2027 por centro: el calendario del registro frente a copiar el cierre previsto de 2026
    am_centro = cal["mensual"].groupby("centro_coste")["importe"].sum().reindex(orden).fillna(0.0)
    cierre_681 = sig["cierre"].xs(CUENTA_AMORTIZACION, level="cuenta")["cierre"].reindex(orden).fillna(0.0)
    am_tabla = pd.DataFrame({"cierre_previsto_anterior": cierre_681, "calendario_registro": am_centro})
    am_tabla["diferencia"] = am_tabla["calendario_registro"] - am_tabla["cierre_previsto_anterior"]
    am_tabla["fd"] = [fd(x) for x in am_tabla["diferencia"]]
    am_cerrada_planta = float(amort_cerrada.reindex(planta).fillna(0.0).sum())
    cierre_681_h = (m_h(real_h, planta, ini, ULTIMO_MES_CERRADO, cuenta=CUENTA_AMORTIZACION)
                    + float(que_queda_c.reindex(planta).fillna(0.0).sum()))
    sin_fecha = cal["sin_fecha"]
    bal = T["hechos_balance_inmovilizado"]
    en_curso_balance = float(bal.loc[bal["mes"] == ULTIMO_MES_CERRADO, "inmovilizado_en_curso"].sum())
    nombre_ampliacion = (f"coste del inmovilizado en curso sin fecha de entrada en servicio ({'; '.join(sin_fecha['descripcion'])}), "
                         f"que no se presupuesta en {ANIO_SIGUIENTE}")
    q1["poblacion"] = {"regla": "cierre previsto de 2026 de cada centro y cuenta (pregunta 2); perfil del real de 2023 "
                                "a 2025 de la misma combinación", "periodo": f"{ANIO_SIGUIENTE}, por meses",
                       "filas": int(len(sig["mensual"])), "unidad": "centro, cuenta y mes", "entidades": int(len(anual))}
    q1["cifras"] = [
        cifra(f"presupuesto de {ANIO_SIGUIENTE} de los diez centros", total_2027, "€", int(len(sig["mensual"])), total_h,
              "partidas de gasto + hechos_presupuesto; toneladas de hechos_actividad"),
        cifra(f"presupuesto de {ANIO_SIGUIENTE} de la planta", total_planta, "€", None,
              float(anual.loc[anual.index.get_level_values("centro_coste").isin(planta), "anual"].sum()),
              "suma de los totales anuales de cada combinación, sin el reparto por meses"),
        cifra(f"gasto de {ANIO_CIERRE} pendiente de revisar, fuera del presupuesto de {ANIO_SIGUIENTE} (D10)",
              float(pend_d7["cierre"].sum()), "€", int(len(pend_d7)), fuera_h,
              "partidas de gasto y hechos_presupuesto de las combinaciones sin presupuesto del año"),
        cifra(f"amortización (681) de {ANIO_SIGUIENTE} de los diez centros, con el registro de activos", float(am_centro.sum()), "€",
              int(len(cal["mensual"])), float(amort_cerrada.sum()),
              "dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada"),
        cifra(f"amortización (681) de {ANIO_SIGUIENTE} de la planta, con el registro de activos", float(am_centro.reindex(planta).sum()),
              "€", int(len(cal["mensual"])), am_cerrada_planta,
              "dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada"),
        cifra(f"amortización (681) de {ANIO_SIGUIENTE} de la planta menos el cierre previsto de {ANIO_CIERRE}",
              float(am_tabla.loc[planta, "diferencia"].sum()), "€", None, am_cerrada_planta - cierre_681_h,
              "forma cerrada menos el real y el presupuesto de la 681 de las tablas de hechos",
              palabra=fd(float(am_tabla.loc[planta, "diferencia"].sum()))),
        cifra(nombre_ampliacion, float(sin_fecha["coste"].sum()), "€", int(len(sin_fecha)), en_curso_balance,
              "balance del inmovilizado de octubre, inmovilizado en curso"),
    ]
    q1["referencia"] = {"que_es": f"cierre previsto de {ANIO_CIERRE} de los diez centros",
                        "valor": float(sig["cierre"]["cierre"].sum()), "filas": int(len(sig["cierre"]))}
    mensual = sig["mensual"]
    q1["comprobaciones"] = {"unidad": bool(anual.index.is_unique),
                            "referencia": q1["referencia"]["valor"] is not None,
                            "cobertura": bool(sig["comprobaciones"]["doce_meses_suman_el_anual"]
                                              and sig["comprobaciones"]["pesos_suman_uno"]),
                            "periodos": bool(rpm.loc[rpm["mes"].dt.year.isin(ANIOS_PERFIL), "mes_cerrado"].all())}
    centros_t = sig["centros"].loc[[c for c in orden if c in sig["centros"].index]]
    # Por centro: el cierre previsto de 2026 entero, el presupuesto de 2027 y lo que queda aparte por revisar
    por_centro_p1 = pd.concat({"cierre": sig["cierre"].groupby(level="centro_coste")["cierre"].sum(),
                               "anual": anual.groupby(level="centro_coste")["anual"].sum(),
                               "pendiente_de_revisar": pend_d7.groupby(level="centro_coste")["cierre"].sum()},
                              axis=1).reindex(orden).fillna(0.0)
    q1["tablas"] = {"anual": registros(anual.drop(columns=["clase_centro", "medida_actividad"])),
                    "mensual": registros(mensual), "toneladas": registros(centros_t),
                    "por_centro": registros(por_centro_p1), "pendientes_de_revisar": registros(pend_d7),
                    "amortizacion": registros(am_tabla), "ampliacion_aparte": registros(sin_fecha)}
    q1["limites"] = ["sin subida de precios (D7): el presupuesto de 2027 es el cierre previsto movido solo por las toneladas",
                     "la división solar y las cuentas que no se flexibilizan quedan en su cierre previsto de 2026",
                     f"el gasto de {ANIO_CIERRE} en un centro y una cuenta sin presupuesto (D10) no pasa a {ANIO_SIGUIENTE} "
                     "hasta que se revise con su responsable: va aparte, como pendiente de revisar; si se confirma, se añade",
                     f"la amortización (681) de {ANIO_SIGUIENTE} sale del registro de activos: la cuota contable de cada activo vivo, "
                     "mes a mes, hasta que termina de amortizarse, con el mes de baja contado (D11, reglas 1.20, CP-012); no del "
                     f"cierre previsto de {ANIO_CIERRE} ni del peso del real de 2023 a 2025",
                     "un activo en curso sin fecha de entrada en servicio ni vida útil, como la ampliación de la flotación, no "
                     "se presupuesta: no se puede calcular una cuota; se da su coste aparte",
                     "las toneladas de noviembre y diciembre de 2026 que entran en el cierre previsto son las "
                     "presupuestadas: la segunda vía las toma también de la tabla de real y presupuesto"]
    preguntas.insert(0, sin_grupos(q1))

    # --- Pregunta 3 -----------------------------------------------------------------------------------------------------
    q3 = pregunta_base("P3")
    ant = abiertos[abiertos["antiguo"]]
    recibido_partidas = partidas[partidas["pedido"].notna()].groupby("pedido")["importe"].sum()
    comp_p = abiertos["importe_pedido"] - abiertos["pedido"].map(recibido_partidas).fillna(0.0)
    sinp = gasto_sin_presupuesto(gasto[["id_apunte", "centro_coste", "cuenta", "mes", "importe"]], presu)
    # Segunda vía de D10: la tabla de real y presupuesto, por año, centro y cuenta
    ce = rpm[rpm["mes_cerrado"]].assign(anio=rpm["mes"].dt.year)
    anual_rpm = ce.groupby(["anio", "centro_coste", "cuenta"]).agg(real=("real", "sum"),
                                                                    presupuesto=("presupuesto", lambda s: s.sum(min_count=1)))
    sin_rpm = anual_rpm[anual_rpm["presupuesto"].isna() | (anual_rpm["presupuesto"] == 0)]
    sin_rpm = sin_rpm[sin_rpm["real"] != 0]
    combos_sinp = sinp.groupby(["anio", "centro_coste", "cuenta"])["importe"].agg(["size", "sum"])
    q3["poblacion"] = {"regla": "pedidos abiertos a 31/10/2026 (recibido menor que pedido); partidas de gasto con "
                                "centro de 2023 a octubre de 2026", "periodo": "a 31/10/2026; 2023 a 2026",
                       "filas": int(len(abiertos) + len(gasto)), "unidad": "pedido; partida",
                       "entidades": int(abiertos["pedido"].nunique())}
    q3["cifras"] = [
        cifra("pedidos abiertos", int(abiertos["pedido"].nunique()), "pedidos", int(len(abiertos)),
              int((comp_p > CENTIMO).sum()), "pedidos menos sus partidas del extracto"),
        cifra("pedidos antiguos (más de seis meses)", int(ant["pedido"].nunique()), "pedidos", int(len(ant)),
              int(((comp_p > CENTIMO) & abiertos["antiguo"]).sum()), "pedidos menos sus partidas del extracto"),
        cifra("comprometido de los pedidos antiguos", float(ant["comprometido"].sum()), "€", int(len(ant)),
              float(comp_p[abiertos["antiguo"]].sum()), "pedido menos lo recibido según las partidas del extracto"),
        cifra("comprometido total", float(abiertos["comprometido"].sum()), "€", int(len(abiertos)), float(comp_p.sum()),
              "pedido menos lo recibido según las partidas del extracto"),
        cifra("parte del comprometido en pedidos antiguos", 100 * float(ant["comprometido"].sum() / abiertos["comprometido"].sum()),
              "%", int(len(abiertos)), 100 * float(comp_p[abiertos["antiguo"]].sum() / comp_p.sum()),
              "pedido menos lo recibido según las partidas del extracto", tolerancia=1e-6),
        cifra("partidas sin presupuesto en su centro y cuenta (D10)", int(len(sinp)), "partidas", int(len(sinp)), None, None),
        cifra("gasto sin presupuesto en su centro y cuenta (D10)", float(sinp["importe"].sum()), "€", int(len(sinp)),
              float(sin_rpm["real"].sum()), "real_presupuesto_mes por año, centro y cuenta"),
        cifra("combinaciones de año, centro y cuenta sin presupuesto (D10)", int(len(combos_sinp)), "combinaciones",
              int(len(sinp)), int(len(sin_rpm)), "real_presupuesto_mes por año, centro y cuenta"),
    ]
    # El recuento de partidas no se puede rehacer con la tabla de real y presupuesto, que no tiene partidas: se
    # rehace con las partidas de esos años, centros y cuentas, sacadas de la otra vía
    claves_sin = set(sin_rpm.index)
    n_partidas_h = int(sum(1 for k in zip(gasto["mes"].dt.year, gasto["centro_coste"], gasto["cuenta"]) if k in claves_sin))
    q3["cifras"][5] = cifra("partidas sin presupuesto en su centro y cuenta (D10)", int(len(sinp)), "partidas",
                            int(len(sinp)), n_partidas_h, "partidas de las combinaciones sin presupuesto de real_presupuesto_mes")
    # Cifras partidas por origen del pedido. Segunda vía: pedido menos lo recibido según las partidas del extracto, y el
    # origen por el elemento de proyecto (la primera vía lo saca por el centro de coste)
    org = comprometido_por_origen(abiertos)
    es_proy = abiertos["elemento_pep"].notna()
    ant_ab = abiertos["antiguo"]
    q3["cifras"] += [
        cifra("comprometido de los pedidos de centros de coste", org.loc["centros de coste", "comprometido"], "€",
              int(org.loc["centros de coste", "pedidos"]), float(comp_p[~es_proy].sum()),
              "pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto"),
        cifra("comprometido de los pedidos de proyectos", org.loc["proyectos", "comprometido"], "€",
              int(org.loc["proyectos", "pedidos"]), float(comp_p[es_proy].sum()),
              "pedido menos lo recibido según las partidas del extracto, pedidos con elemento de proyecto"),
        cifra("comprometido antiguo de los pedidos de centros de coste", org.loc["centros de coste", "comprometido_antiguo"],
              "€", int(org.loc["centros de coste", "pedidos_antiguos"]), float(comp_p[~es_proy & ant_ab].sum()),
              "pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto"),
        cifra("comprometido antiguo de los pedidos de proyectos", org.loc["proyectos", "comprometido_antiguo"], "€",
              int(org.loc["proyectos", "pedidos_antiguos"]), float(comp_p[es_proy & ant_ab].sum()),
              "pedido menos lo recibido según las partidas del extracto, pedidos con elemento de proyecto"),
        cifra("parte del comprometido de los centros de coste en pedidos antiguos",
              org.loc["centros de coste", "parte_antigua_pct"], "%", int(org.loc["centros de coste", "pedidos"]),
              100 * float(comp_p[~es_proy & ant_ab].sum() / comp_p[~es_proy].sum()),
              "pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto", tolerancia=1e-6),
    ]
    # Restos que pueden no llegar: pedidos antiguos de centros recibidos una sola vez en parte y nada después (a compras)
    ext = partidas[partidas["pedido"].notna()].groupby("pedido")["importe"].agg(["size", "sum"])
    ab_r = abiertos.assign(partidas_n=abiertos["pedido"].map(ext["size"]).fillna(0).astype(int),
                           parte_recibida_pct=100 * abiertos["importe_recibido"] / abiertos["importe_pedido"])
    restos = ab_r[ab_r["antiguo"] & (ab_r["importe_recibido"] > 0) & ab_r["centro_coste"].notna() & (ab_r["partidas_n"] == 1)]
    por_ped = ab_r.assign(recibido_ext=ab_r["pedido"].map(ext["sum"]).fillna(0.0), n_ext=ab_r["pedido"].map(ext["size"]).fillna(0))
    restos_h = por_ped[por_ped["antiguo"] & (por_ped["recibido_ext"] > 0) & por_ped["centro_coste"].notna() & (por_ped["n_ext"] == 1)]
    q3["cifras"] += [
        cifra("restos de pedidos de centros recibidos una sola vez en parte y nada después", int(restos["pedido"].nunique()),
              "pedidos", int(len(restos)), int(restos_h["pedido"].nunique()), "pedidos y sus partidas del extracto, una sola partida"),
        cifra("comprometido de esos restos de pedidos, que pueden no llegar", float(restos["comprometido"].sum()), "€",
              int(len(restos)), float((restos_h["importe_pedido"] - restos_h["recibido_ext"]).sum()),
              "pedido menos lo recibido según las partidas del extracto"),
    ]
    q3["referencia"] = {"que_es": "comprometido total a 31/10/2026", "valor": float(abiertos["comprometido"].sum()),
                        "filas": int(len(abiertos))}
    q3["comprobaciones"] = {"unidad": bool(abiertos["pedido"].is_unique and sinp["id_apunte"].is_unique),
                            "referencia": q3["referencia"]["valor"] is not None,
                            "cobertura": bool(abiertos["comprometido"].gt(0).all()),
                            "periodos": bool((T["hechos_pedidos"]["fecha_pedido"] <= FECHA_REF).all())}
    ab_t = abiertos.assign(objeto=abiertos["centro_coste"].fillna(abiertos["elemento_pep"]))
    q3["tablas"] = {
        "antiguos": registros(ant[["pedido", "fecha_pedido", "centro_coste", "elemento_pep", "cuenta", "importe_pedido",
                                   "importe_recibido", "comprometido"]].sort_values(["fecha_pedido", "pedido"])),
        "abiertos_por_objeto": registros(ab_t.groupby(["objeto", "antiguo"])["comprometido"].agg(["size", "sum"])),
        "por_origen": registros(org),
        "restos_de_pedidos": registros(restos[["pedido", "fecha_pedido", "centro_coste", "cuenta", "importe_pedido",
                                               "importe_recibido", "comprometido", "parte_recibida_pct"]].sort_values("pedido")),
        "sin_presupuesto": registros(combos_sinp.rename(columns={"size": "partidas", "sum": "importe"}).assign(
            calificacion=SIN_CALIFICAR))}
    q3["limites"] = ["ningún pedido trae estado de anulado ni fecha de cierre: un pedido antiguo recibido en parte puede "
                     "no llegar nunca y no se puede saber", "el gasto sin presupuesto no se da por ahorro ni por error "
                     "hasta revisarlo con su responsable (D10); por eso no lleva F ni D"]
    preguntas.append(sin_grupos(q3))

    # --- Pregunta 4 -----------------------------------------------------------------------------------------------------
    q4 = pregunta_base("P4")
    disp = disponible_centros(rpm, abiertos, ANIO_CIERRE, ULTIMO_MES_CERRADO.strftime("%Y-%m"), AVISO_DISPONIBLE_PCT)
    disp = disp.reindex([c for c in orden if c in disp.index])
    # Segunda vía: presupuesto y real de las tablas de hechos; comprometido con las partidas del extracto
    comp_c = (abiertos.assign(c=comp_p)[abiertos["centro_coste"].notna()].groupby("centro_coste")["c"].sum())
    fin_anio = pd.Timestamp(ANIO_CIERRE, 12, 1)
    disp_h = {c: m_h(pres_h, [c], ini, fin_anio) - float(comp_c.get(c, 0.0)) - m_h(real_h, [c], ini, ULTIMO_MES_CERRADO)
              for c in disp.index}
    dif_disp = max(abs(disp.loc[c, "disponible"] - disp_h[c]) for c in disp.index)
    q4["poblacion"] = {"regla": "cada centro: presupuesto de 2026, real de enero a octubre y comprometido de todos sus "
                                "pedidos abiertos", "periodo": "enero a octubre de 2026, a 31/10/2026",
                       "filas": int(len(disp)), "unidad": "centro", "entidades": int(len(disp))}
    q4["cifras"] = [
        cifra("disponible de los diez centros", float(disp["disponible"].sum()), "€", int(len(disp)), float(sum(disp_h.values())),
              "hechos_presupuesto, partidas de gasto y pedidos menos sus partidas"),
        cifra("diferencia mayor entre las dos vías en un centro", float(dif_disp), "€", int(len(disp)), 0.0,
              "cero, si las dos vías coinciden centro a centro"),
        cifra("centros con disponible negativo (D)", int((disp["fd"] == "D").sum()), "centros", int(len(disp)),
              int(sum(1 for v in disp_h.values() if v <= -CENTIMO)), "las tablas de hechos"),
        cifra("centros con aviso", int(disp["aviso"].sum()), "centros", int(len(disp)),
              int(sum(1 for c, v in disp_h.items() if v < 0 or v < AVISO_DISPONIBLE_PCT / 100 * disp.loc[c, "presupuesto_anual"])),
              "las tablas de hechos"),
    ]
    q4["referencia"] = {"que_es": f"el aviso, un disponible negativo o menor del {AVISO_DISPONIBLE_PCT} % del presupuesto "
                                  "anual de cada centro; entre paréntesis, ese 5 % sumado en los diez",
                        "valor": float(disp["presupuesto_anual"].sum() * AVISO_DISPONIBLE_PCT / 100), "filas": int(len(disp))}
    q4["comprobaciones"] = {"unidad": bool(disp.index.is_unique),
                            "referencia": q4["referencia"]["valor"] is not None,
                            "cobertura": bool(set(disp.index) == set(orden)),
                            "periodos": bool(rpm.loc[(rpm["mes"].dt.year == ANIO_CIERRE) & rpm["mes_cerrado"], "mes"].max()
                                             == ULTIMO_MES_CERRADO)}
    q4["tablas"] = {"por_centro": registros(disp), "recuento_fd": recuento_fd(disp["fd"])}
    q4["limites"] = [f"{int(abiertos['centro_coste'].isna().sum())} pedidos abiertos no van a un centro (son de "
                     "proyectos u obras): su comprometido no entra en el disponible de ningún centro",
                     "un centro sin pedidos, porque gasta en contratos, nóminas o amortización, no tiene comprometido",
                     "el disponible paga también el gasto de los meses que quedan: en los diez centros, "
                     f"{eur(float((disp['presupuesto_anual'] - disp['presupuesto']).sum()))} presupuestados. Si se gastan "
                     f"enteros y llegan todos los pedidos abiertos, el año acabaría con un margen de "
                     f"{eur(float(disp['margen'].sum()))}"]
    preguntas.append(sin_grupos(q4))

    # --- Pregunta 5 -----------------------------------------------------------------------------------------------------
    q5 = pregunta_base("P5")
    um = umbral_d1(rpm, UMBRAL_PCT, UMBRAL_EUR)
    pas = um[um["pasa"]]
    partes = partes_desviacion(um, T["hechos_consumos"], CUENTA_CONSUMOS)
    partes_pasan = partes[partes["pasa"]]
    # Segunda vía del umbral: las tablas de hechos, en céntimos enteros
    cerrados_pres = pres_h[(pres_h.index.get_level_values("mes") <= ULTIMO_MES_CERRADO) & (pres_h != 0)]
    r_alineado = real_h.reindex(cerrados_pres.index).fillna(0.0)
    d_c = ((r_alineado - cerrados_pres).abs() * 100).round().astype("int64")
    p_c = (cerrados_pres.abs() * 100).round().astype("int64")
    pasa_h = (d_c * 100 > UMBRAL_PCT * p_c) & (d_c > UMBRAL_EUR * 100)
    signo_h = (r_alineado - cerrados_pres)[pasa_h]
    rb = partes[partes["kilos"].notna()]
    total_rb_h = float(sum(real_h.get((c, k, m), 0.0) - pres_h.get((c, k, m), 0.0)
                           for c, k, m in zip(rb["centro_coste"], rb["cuenta"], rb["mes"])))
    d16 = correctivo_mantenimiento(partidas[(partidas["centro_coste"] == CENTRO_D16) & (partidas["cuenta"] == CUENTA_D16)],
                                   T["hechos_presupuesto_mantenimiento"], ULTIMO_MES_CERRADO)
    d16_tot = d16.groupby(level="anio")[["real", "presupuesto", "desviacion"]].sum()
    d16_602 = {y: (m_h(real_h, [CENTRO_D16], pd.Timestamp(y, 1, 1), min(pd.Timestamp(y, 12, 1), ULTIMO_MES_CERRADO), CUENTA_D16)
                   - m_h(pres_h, [CENTRO_D16], pd.Timestamp(y, 1, 1), min(pd.Timestamp(y, 12, 1), ULTIMO_MES_CERRADO), CUENTA_D16))
               for y in d16_tot.index}
    obras = obras_terminadas(T["hechos_obras"], FECHA_REF, TARIFA_HORA, REVISION_HORAS)
    corr26 = d16.loc[(ANIO_CIERRE, "correctivo")]
    # D1, segunda parte: las demás, con el mismo umbral en el acumulado del año
    acum = um.assign(anio=um["mes"].dt.year).groupby(["anio", "centro_coste", "cuenta"])[["real", "presupuesto"]].sum()
    acum["desviacion"] = acum["real"] - acum["presupuesto"]
    ad = (acum["desviacion"].abs() * 100).round().astype("int64")
    ap = (acum["presupuesto"].abs() * 100).round().astype("int64")
    acum["pasa"] = (ad * 100 > UMBRAL_PCT * ap) & (ad > UMBRAL_EUR * 100)
    acum["fd"] = [fd(x) for x in acum["desviacion"]]
    q5["poblacion"] = {"regla": "filas de centro, cuenta y mes cerrados con presupuesto distinto de cero; obras "
                                "terminadas", "periodo": "enero de 2023 a octubre de 2026", "filas": int(len(um)),
                       "unidad": "centro, cuenta y mes", "entidades": int(um[["centro_coste", "cuenta"]].drop_duplicates().shape[0])}
    q5["cifras"] = [
        cifra("filas con presupuesto", int(len(um)), "filas", int(len(um)), int(len(cerrados_pres)), "tablas de hechos"),
        cifra("filas que pasan el umbral de D1", int(len(pas)), "filas", int(len(um)), int(pasa_h.sum()), "tablas de hechos"),
        cifra("de ellas, desfavorables (D)", int((pas["fd"] == "D").sum()), "filas", int(len(pas)), int((signo_h > 0).sum()),
              "tablas de hechos"),
        cifra("de ellas, favorables (F)", int((pas["fd"] == "F").sum()), "filas", int(len(pas)), int((signo_h < 0).sum()),
              "tablas de hechos"),
        cifra("diferencia mayor entre las partes y la desviación total, en una fila", float(partes["diferencia_partes"].abs().max()),
              "€", int(len(partes)), 0.0, "cero, si las partes suman la total"),
        cifra("reactivos y bolas: actividad + precio + cantidad", float(rb["actividad"].sum() + rb["precio"].sum() + rb["cantidad"].sum()),
              "€", int(len(rb)), total_rb_h, "real − presupuesto de las tablas de hechos"),
        cifra(f"correctivo de mantenimiento en {ANIO_CIERRE} (D16)", float(corr26["desviacion"]), "€", None,
              None, None, palabra=corr26["fd"]),
        cifra("horas de más de las obras terminadas, en euros", obras["totales"]["desviacion_horas_eur"], "€",
              obras["totales"]["obras"], float(((T["hechos_obras"]["horas_reales"] - T["hechos_obras"]["horas_presupuestadas"])
                                                * T["hechos_obras"]["coste_hora"]).sum()),
              "horas de hechos_obras por su coste_hora", palabra=obras["totales"]["fd_horas_total"]),
    ]
    # La segunda vía del correctivo: real de la 602 de mantenimiento por clase con el pedido y su parada (cruce 2),
    # en lugar de la clase que dejó la transformación en las partidas
    sucesos = T["hechos_pedidos"][["pedido", "clase_d16"]].set_index("pedido")["clase_d16"]
    m602 = partidas[(partidas["centro_coste"] == CENTRO_D16) & (partidas["cuenta"] == CUENTA_D16)
                    & (partidas["mes"].dt.year == ANIO_CIERRE) & (partidas["mes"] <= ULTIMO_MES_CERRADO)]
    real_corr = float(m602.loc[m602["pedido"].map(sucesos) == "correctivo", "importe"].sum())
    pm = T["hechos_presupuesto_mantenimiento"]
    pres_corr = float(pm[(pm["clase"] == "correctivo") & (pm["mes"].dt.year == ANIO_CIERRE) & (pm["mes"] <= ULTIMO_MES_CERRADO)]["importe"].sum())
    q5["cifras"][6] = cifra(f"correctivo de mantenimiento en {ANIO_CIERRE} (D16)", float(corr26["desviacion"]), "€", None,
                            real_corr - pres_corr, "clase del pedido de cada partida (cruce 2)", palabra=corr26["fd"])
    # Reactivos y bolas: kilos por tonelada reales y estándar por año, más la cantidad que se repite (D15)
    kt = consumo_por_tonelada(rb)
    kt_anio = kt["por_anio"]
    cons = T["hechos_consumos"]
    kilos_c = dict(zip(zip(cons["centro_coste"], cons["mes"]), cons["cantidad"]))
    pe_c = dict(zip(zip(cons["centro_coste"], cons["mes"]), cons["precio_estandar"]))
    cant_h, kil_h, std_h = {}, {}, {}
    for c, mes, tr, tp in zip(rb["centro_coste"], rb["mes"], rb["toneladas_reales"], rb["toneladas_presupuestadas"]):
        std = pres_h[(c, CUENTA_CONSUMOS, mes)] / tp / pe_c[(c, mes)] * tr
        clave = (c, mes.year)
        kil_h[clave] = kil_h.get(clave, 0.0) + kilos_c[(c, mes)]
        std_h[clave] = std_h.get(clave, 0.0) + std
        cant_h[mes.year] = cant_h.get(mes.year, 0.0) + (kilos_c[(c, mes)] - std) * pe_c[(c, mes)]
    for anio in sorted(cant_h):
        total_a = float(kt_anio.xs(anio, level="anio")["cantidad"].sum())
        q5["cifras"].append(cifra(f"cantidad de reactivos y bolas de {anio}", total_a, "€", int((rb["mes"].dt.year == anio).sum()),
                                  cant_h[anio], "kilos de hechos_consumos y presupuesto de hechos_presupuesto, con numpy",
                                  palabra=fd(total_a)))
    for (c, anio), f in kt_anio.iterrows():
        q5["cifras"].append(cifra(f"kilos por tonelada de {c} frente al estándar en {anio}", float(f["diferencia_pct"]), "%",
                                  int(f["meses"]), 100 * (kil_h[(c, anio)] / std_h[(c, anio)] - 1),
                                  "kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto",
                                  tolerancia=1e-6, palabra=fd(float(f["diferencia_pct"]))))
    q5["referencia"] = {"que_es": f"el umbral de D1, una desviación sin signo mayor que el {UMBRAL_PCT} % del presupuesto "
                                  "a la vez que mayor que el importe que va entre paréntesis",
                        "valor": float(UMBRAL_EUR), "filas": int(len(um))}
    tot_pas = {col: float(partes_pasan[col].sum(min_count=1)) if partes_pasan[col].notna().any() else None
               for col in ["actividad", "global", "precio", "cantidad"]}
    q5["comprobaciones"] = {"unidad": bool(not um.duplicated(["centro_coste", "cuenta", "mes"]).any()),
                            "referencia": q5["referencia"]["valor"] is not None,
                            "cobertura": bool(len(partes) == int((um["flexibiliza"].astype(bool) & um["toneladas_reales"].notna()).sum())),
                            "periodos": bool(um["mes_cerrado"].all())}
    sin_partes = pas[~pas.set_index(["centro_coste", "cuenta", "mes"]).index.isin(
        partes.set_index(["centro_coste", "cuenta", "mes"]).index)]
    q5["tablas"] = {
        "recuento": {"filas_con_presupuesto": int(len(um)), "pasan": int(len(pas)), **recuento_fd(pas["fd"])},
        "por_combinacion": registros(pas.groupby(["centro_coste", "cuenta"])["fd"].agg(
            meses="size", D=lambda s: int((s == "D").sum()), F=lambda s: int((s == "F").sum()))),
        "partes_de_las_que_pasan": {"filas": int(len(partes_pasan)), "sumas": tot_pas,
                                    "fd": {k: fd(v) for k, v in tot_pas.items()},
                                    "sin_partes_por_no_flexibilizarse": int(len(sin_partes))},
        "filas_que_pasan": registros(partes_pasan[["centro_coste", "cuenta", "mes", "presupuesto", "real", "total", "fd_total",
                                                   "actividad", "fd_actividad", "global", "fd_global", "precio",
                                                   "fd_precio", "cantidad", "fd_cantidad", "diferencia_partes"]]),
        "filas_que_pasan_sin_partes": registros(sin_partes[["centro_coste", "cuenta", "mes", "presupuesto", "real",
                                                             "desviacion", "fd"]]),
        "reactivos_y_bolas": registros(rb[["centro_coste", "cuenta", "mes", "material", "presupuesto", "real", "kilos",
                                           "kilos_estandar", "precio_estandar", "toneladas_reales", "toneladas_presupuestadas",
                                           "total", "actividad", "fd_actividad", "precio", "fd_precio", "cantidad",
                                           "fd_cantidad", "pasa", "consumo_igual_real"]]),
        "correctivo_d16": registros(d16), "correctivo_d16_cuadre": registros(d16_tot.assign(
            desviacion_602=pd.Series(d16_602))),
        "acumulado_del_anio": {"combinaciones": int(len(acum)), "pasan": int(acum["pasa"].sum()),
                               **recuento_fd(acum.loc[acum["pasa"], "fd"])},
        "horas_obras": {"obras": obras["totales"]["obras"], "horas_presupuestadas": obras["totales"]["horas_presupuestadas"],
                        "horas_reales": obras["totales"]["horas_reales"], "euros": obras["totales"]["desviacion_horas_eur"],
                        "fd": obras["totales"]["fd_horas_total"], "obras_fd": obras["totales"]["horas_fd"]},
        "kilos_por_tonelada": registros(kt_anio), "cantidad_estructural": kt["estructural"],
        "racha_cantidad": kt["racha"],
        "responsables_d15": {"actividad": "nadie: se explica", "precio": "compras", "cantidad": "el responsable del centro",
                             "global": "el responsable del centro donde no hay cantidades"}}
    q5["comprobaciones"]["referencia"] = bool(q5["comprobaciones"]["referencia"]
                                               and all(abs(v) < CENTIMO for v in partes["diferencia_partes"]))
    q5["limites"] = [f"una desviación en cantidad es estructural si lleva {RACHA_ESTRUCTURAL} meses cerrados seguidos con el "
                     "mismo signo hasta octubre de 2026 (D15, reglas 1.21, CP-013): se busca la causa y, si es el estándar de "
                     "consumo, se corrige el estándar y el presupuesto; no se presenta como ahorro ni como exceso del centro. "
                     f"Meses seguidos de cada centro: {', '.join(f'{c} {n}' for c, n in kt['racha'].items())}",
                     "solo los reactivos (flotación) y las bolas (molienda) se separan en precio y cantidad; las demás "
                     "cuentas que se flexibilizan, en actividad y desviación global; las que no se flexibilizan (fijas, "
                     "reparaciones) se explican por su causa y no se parten",
                     "la energía se separa en actividad y global: con un solo precio, su desviación en precio es cero (D4)",
                     "las reparaciones de mantenimiento no llevan suceso: su desviación no se separa en correctivo (D16)",
                     "las horas reales de las obras salen de una fórmula (días × operarios × 8, reconocimiento de los "
                     "datos): la diferencia con las presupuestadas mide el error del presupuesto frente a esa fórmula"]
    preguntas.append(sin_grupos(q5))

    # --- Pregunta 6 -----------------------------------------------------------------------------------------------------
    q6 = pregunta_base("P6")
    ct = coste_por_tonelada(rpm, T["claves_reparto"], orden)
    men = ct["mensual"]
    # Segunda vía: el real de la planta de las tablas de hechos; el coste de cada principal con producto de matrices
    real_planta_h = m_h(real_h, planta, pd.Timestamp("2023-01-01"), ULTIMO_MES_CERRADO)
    aux = [c for c in planta if clase[c] == "auxiliar"]
    pri = ct["principales"]
    dif_mat = 0.0
    cl = T["claves_reparto"]
    for mes in sorted(men["mes"].unique()):
        K = np.zeros((len(aux), len(pri)))
        cm = cl[cl["mes"] == mes]
        for e, r, p in zip(cm["centro_emisor"], cm["centro_receptor"], cm["porcentaje"]):
            K[aux.index(e), pri.index(r)] = p
        ra = np.array([m_h(real_h, [a], mes, mes) for a in aux])
        rp = np.array([m_h(real_h, [p], mes, mes) for p in pri])
        coste = rp + ra @ K
        v = men[men["mes"] == mes].set_index("centro_coste").loc[pri, "coste"].to_numpy()
        dif_mat = max(dif_mat, float(np.abs(coste - v).max()))
    oct_ = men[men["mes"] == ULTIMO_MES_CERRADO].set_index("centro_coste")
    q6["funcion_adaptada"] = None
    q6["poblacion"] = {"regla": "centros principales en meses cerrados con toneladas; el coste propio y el recibido de "
                                "los cuatro auxiliares", "periodo": "enero de 2023 a octubre de 2026",
                       "filas": int(len(men)), "unidad": "centro principal y mes", "entidades": len(pri)}
    q6["cifras"] = [
        cifra("coste de los principales tras el reparto, 46 meses", float(men["coste"].sum()), "€", int(len(men)),
              real_planta_h, "real de los ocho centros de la planta en las partidas de gasto"),
        cifra("diferencia mayor entre el reparto y el producto de matrices, en un centro y mes", dif_mat, "€",
              int(len(men)), 0.0, "cero, si el reparto con numpy da lo mismo"),
    ] + [cifra(f"coste por tonelada de {c} en {mes_texto(ULTIMO_MES_CERRADO)}", float(oct_.loc[c, "coste_tonelada"]),
               "€/t", 1, None, None) for c in pri]
    # Segunda vía de cada coste por tonelada de octubre: coste de numpy ÷ toneladas de hechos_actividad
    K = np.zeros((len(aux), len(pri)))
    cm = cl[cl["mes"] == ULTIMO_MES_CERRADO]
    for e, r, p in zip(cm["centro_emisor"], cm["centro_receptor"], cm["porcentaje"]):
        K[aux.index(e), pri.index(r)] = p
    coste_oct = (np.array([m_h(real_h, [p], ULTIMO_MES_CERRADO, ULTIMO_MES_CERRADO) for p in pri])
                 + np.array([m_h(real_h, [a], ULTIMO_MES_CERRADO, ULTIMO_MES_CERRADO) for a in aux]) @ K)
    for i, c in enumerate(pri):
        t_c = float(act[(act["centro_coste"] == c) & (act["medida"] == med[c]) & (act["mes"] == ULTIMO_MES_CERRADO)]["cantidad"].sum())
        q6["cifras"][2 + i] = cifra(f"coste por tonelada de {c} en {mes_texto(ULTIMO_MES_CERRADO)}",
                                    float(oct_.loc[c, "coste_tonelada"]), "€/t", 1, float(coste_oct[i] / t_c),
                                    "numpy con las partidas, las claves y hechos_actividad", tolerancia=1e-9)
    # Coste de subactividad (reglas 1.24): el coste fijo tras el reparto por la parte de las toneladas presupuestadas
    # que el centro no trató. Segunda vía: el coste fijo de las partidas de gasto sin las cuentas que se flexibilizan
    # (dim_cuenta), repartido con producto de matrices; las toneladas reales, de hechos_actividad
    sa = subactividad(rpm, T["claves_reparto"], orden)
    sm = sa["mensual"]
    flex = set(T["dim_cuenta"].loc[T["dim_cuenta"]["flexibiliza"].astype(bool), "cuenta"])
    real_fijo_h = real_h[~real_h.index.get_level_values("cuenta").isin(list(flex))]
    sub_h = {}
    for mes in sorted(sm["mes"].unique()):
        K = np.zeros((len(aux), len(pri)))
        cm = cl[cl["mes"] == mes]
        for e, r, p in zip(cm["centro_emisor"], cm["centro_receptor"], cm["porcentaje"]):
            K[aux.index(e), pri.index(r)] = p
        fijo = (np.array([m_h(real_fijo_h, [p], mes, mes) for p in pri])
                + np.array([m_h(real_fijo_h, [a], mes, mes) for a in aux]) @ K)
        filas_mes = sm[sm["mes"] == mes].set_index("centro_coste")
        for i, c in enumerate(pri):
            if c not in filas_mes.index:
                continue
            t_r = float(act[(act["centro_coste"] == c) & (act["medida"] == med[c]) & (act["mes"] == mes)]["cantidad"].sum())
            t_p = float(filas_mes.loc[c, "toneladas_presupuestadas"])
            sub_h[(pd.Timestamp(mes), c)] = float(fijo[i]) * max(0.0, 1.0 - t_r / t_p)
    sub_h = pd.Series(sub_h)
    anios_sa = sorted(sm["anio"].unique())
    q6["cifras"] += [cifra("coste de subactividad de los principales, 46 meses", float(sm["subactividad"].sum()), "€",
                           int(len(sm)), float(sub_h.sum()), "coste fijo de las partidas sin las cuentas que se "
                           "flexibilizan, repartido con numpy; toneladas de hechos_actividad")]
    for y in anios_sa:
        en_y = sm["mes"].dt.year == y
        de_agosto = en_y & (sm["mes"].dt.month == 8)
        sel_y = [k for k in sub_h.index if k[0].year == y]
        sel_ago = [k for k in sel_y if k[0].month == 8]
        q6["cifras"].append(cifra(f"coste de subactividad de los principales en {y}", float(sm.loc[en_y, "subactividad"].sum()),
                                  "€", int(en_y.sum()), float(sub_h[sel_y].sum()), "la misma segunda vía, por año"))
        if de_agosto.any():
            q6["cifras"].append(cifra(f"coste de subactividad de los principales en agosto de {y}",
                                      float(sm.loc[de_agosto, "subactividad"].sum()), "€", int(de_agosto.sum()),
                                      float(sub_h[sel_ago].sum()), "la misma segunda vía, en agosto"))
    # Segunda vía del recuento: principales por meses cerrados de la planta, menos las filas que entran en la subactividad
    meses_planta = rpm.loc[rpm["mes_cerrado"] & (rpm["clase_centro"] != CLASE_SOLAR), "mes"].nunique()
    q6["cifras"].append(cifra("meses de un principal sin toneladas presupuestadas, fuera de la subactividad",
                              int(sa["meses_sin_presupuesto"]), "meses", int(len(sm) + sa["meses_sin_presupuesto"]),
                              int(meses_planta * len(pri) - len(sm)), "principales × meses cerrados − filas con subactividad"))
    q6["referencia"] = {"que_es": "real de la planta de los mismos meses, que tiene que dar la suma de los principales",
                        "valor": float(ct["conservacion"]["real_planta"].sum()), "filas": int(len(ct["conservacion"]))}
    fijo_en_coste = sm.merge(men[["mes", "centro_coste", "coste"]], on=["mes", "centro_coste"], how="left")
    q6["comprobaciones"] = {"unidad": bool(not men.duplicated(["mes", "centro_coste"]).any()
                                           and not sm.duplicated(["mes", "centro_coste"]).any()),
                            "referencia": bool((ct["conservacion"]["real_planta"] - ct["conservacion"]["principales_tras_reparto"]).abs().max() < CENTIMO
                                               and (fijo_en_coste["coste_fijo"] <= fijo_en_coste["coste"] + CENTIMO).all()),
                            "cobertura": bool(ct["meses_sin_toneladas"] == 0 and sa["meses_sin_presupuesto"] == 0),
                            "periodos": bool(men["mes"].max() <= ULTIMO_MES_CERRADO)}
    q6["tablas"] = {"mensual": registros(men), "anual": registros(ct["anual"]), "conservacion": registros(ct["conservacion"]),
                    "subactividad_mensual": registros(sm), "subactividad_anual": registros(sa["anual"])}
    q6["limites"] = ["expedición se divide entre toneladas de concentrado: su coste por tonelada no se compara con los "
                     "otros tres", "las claves solo llevan coste de un auxiliar a los principales: directo, escalonado "
                     "y recíproco dan lo mismo (D5)", "el planteamiento compara con el gasto de la planta y no con un "
                     "coste por tonelada presupuestado: este paso no lo calcula, así que no lleva F ni D",
                     "en cinco meses la clave de mantenimiento da a expedición −0,0001 en lugar de cero (reconocimiento "
                     "de los datos); se usa tal como llega y la clave suma 1",
                     "la subactividad toma como capacidad normal las toneladas presupuestadas de cada mes, que ya llevan "
                     "la parada de agosto: la parada planificada no es subactividad, solo lo que se trata por debajo del "
                     "presupuesto (reglas 1.24); es un criterio de gestión y no cambia la valoración de existencias",
                     "el coste C1 por libra de cobre pagable no se puede calcular: los datos no traen la ley del "
                     "mineral, la recuperación ni la venta del concentrado"]
    preguntas.append(sin_grupos(q6))

    # --- Pregunta 7 -----------------------------------------------------------------------------------------------------
    q7 = pregunta_base("P7")
    q7["funcion_adaptada"] = ("prevision_a_terminacion del 42.12 se aplica por elemento, con su presupuesto como "
                              "«aprobado» y lo pendiente de contratar = presupuesto − real − comprometido cuando es "
                              "positivo, que es la regla del caso (reglas de negocio §6); en un elemento de un proyecto completo, que "
                              "no admite costes nuevos, lo pendiente es cero y la previsión es su real (reglas 1.14); después "
                              "se suma por proyecto y se compara con su importe aprobado")
    pv = prevision_proyectos(T["dim_proyecto"], partidas, abiertos, TIPO_INVERSION, ORIGEN_LIQUIDACION, VIGILANCIA_PROYECTO)
    el, pr = pv["elementos"], pv["proyectos"]
    # Segunda vía: real + comprometido = lo pedido en sus pedidos + lo apuntado sin pedido (sin liquidación)
    ped = T["hechos_pedidos"]
    pedido_el = ped[ped["elemento_pep"].isin(el.index)].groupby("elemento_pep")["importe_pedido"].sum()
    sin_ped = partidas[partidas["elemento_pep"].isin(el.index) & partidas["pedido"].isna()
                       & (partidas["origen"] != ORIGEN_LIQUIDACION)].groupby("elemento_pep")["importe"].sum()
    rc_h = pedido_el.reindex(el.index).fillna(0.0) + sin_ped.reindex(el.index).fillna(0.0)
    # Un proyecto completo acaba en su real; los demás, en lo mayor entre su presupuesto y lo pedido (reglas 1.14)
    prev_h = pd.Series(np.where(el["estado"] == ESTADO_COMPLETO, rc_h, np.maximum(el["presupuesto"], rc_h)),
                       index=el.index).groupby(el["proyecto"]).sum()
    q7["poblacion"] = {"regla": "elementos de los proyectos de inversión a 31/10/2026; el real sin las partidas de "
                                "liquidación; las obras solares fuera", "periodo": "a 31/10/2026",
                       "filas": int(len(el)), "unidad": "elemento de proyecto", "entidades": int(pr.shape[0])}
    q7["cifras"] = [cifra(f"previsión a terminación de {p}", float(pr.loc[p, "prevision"]), "€", int((el["proyecto"] == p).sum()),
                          float(prev_h[p]), "importe pedido de sus pedidos + partidas sin pedido", palabra=pr.loc[p, "fd"])
                    for p in pr.index]
    q7["cifras"].append(cifra("proyectos que acaban por encima de lo aprobado (D)", int((pr["fd"] == "D").sum()), "proyectos",
                              int(len(pr)), int(sum(prev_h[p] > pr.loc[p, "importe_aprobado"] + CENTIMO for p in pr.index)),
                              "importe pedido de sus pedidos + partidas sin pedido"))
    q7["referencia"] = {"que_es": "suma de los importes aprobados de los proyectos de inversión", "valor": float(pr["importe_aprobado"].sum()),
                        "filas": int(len(pr))}
    q7["comprobaciones"] = {"unidad": bool(el.index.is_unique),
                            "referencia": bool(pr["importe_aprobado"].notna().all()),
                            "cobertura": bool((el["prevision"] + CENTIMO >= el["real"] + el["comprometido"]).all()),
                            "periodos": bool((abiertos["fecha_pedido"] <= FECHA_REF).all())}
    q7["tablas"] = {"proyectos": registros(pr), "elementos": registros(el), "recuento_fd": recuento_fd(pr["fd"])}
    q7["limites"] = ["el estado del proyecto solo consta a 31/10/2026: no se puede rehacer el aviso de cada fin de mes "
                     "con el estado que tenía entonces",
                     "un proyecto completo acaba en su real aunque sea menor que su presupuesto: no admite costes "
                     "nuevos, así que no queda nada por contratar (reglas 1.14, CP-009); si tuviera un pedido abierto, "
                     "el script para",
                     "lo pendiente de contratar sale de la regla, no de cada jefe de proyecto: los datos no lo traen"]
    preguntas.append(sin_grupos(q7))

    # --- Pregunta 8 -----------------------------------------------------------------------------------------------------
    q8 = pregunta_base("P8")
    q8["funcion_adaptada"] = ("van_tir_plazo del 42.15 tal cual; se añade el plazo con los flujos descontados, con la "
                              "misma interpolación, porque Lo esperable pide decir los dos plazos por separado")
    fl = T["hechos_flujos_proyecto"]
    inv = evaluar_inversion(fl, TASA_DESCUENTO)
    getcontext().prec = 40
    f_sorted = fl.assign(n=fl["anio"].astype(int)).sort_values("n")
    van_dec = sum(Decimal(repr(float(x))) / (Decimal(1) + Decimal(repr(TASA_DESCUENTO))) ** int(n)
                  for n, x in zip(f_sorted["n"], f_sorted["flujo"]))
    fv = fotovoltaica(T["hechos_energia"], act, MESES_FV, ANIOS_FV, CENTRO_BASE, MEDIDA_FV)
    # Segunda vía de los kWh: sumados con numpy sobre la columna entera y una máscara, sin agrupar; el importe ÷ precio
    # no sirve, porque el importe va redondeado al céntimo
    en = T["hechos_energia"]
    kwh_v, anio_v, mes_v = en["kwh"].to_numpy(), en["mes"].dt.year.to_numpy(), en["mes"].dt.month.to_numpy()
    kwh_imp = {y: float(np.sum(kwh_v[(anio_v == y) & np.isin(mes_v, MESES_FV)])) for y in ANIOS_FV}
    tri = toneladas_por_centro(rpm)
    tri = tri[(tri["centro_coste"] == CENTRO_BASE) & tri["mes"].dt.month.isin(MESES_FV)]
    ton_rpm = {y: float(tri.loc[tri["mes"].dt.year == y, "toneladas_reales"].sum()) for y in ANIOS_FV}
    fv_h = [kwh_imp[y] / ton_rpm[y] for y in ANIOS_FV]
    q8["poblacion"] = {"regla": "flujos de los años 0 a 10 del proyecto propuesto; kWh comprados por los ocho centros "
                                "de la planta y toneladas tratadas en trituración", "periodo": "años 0 a 10; abril a "
                                "octubre de 2025 y de 2026", "filas": int(len(fl) + 2 * len(MESES_FV)),
                       "unidad": "año del proyecto; mes", "entidades": int(fl["proyecto"].nunique())}
    q8["cifras"] = [
        cifra("valor actual neto al 8,20 %", inv["van"], "€", int(len(fl)), float(van_dec), "Decimal, flujo a flujo"),
        cifra("tasa interna de rentabilidad", inv["tir"], "tanto por uno", int(len(fl)),
              tir_por_raices(f_sorted["flujo"].to_numpy()), "raíces del polinomio del VAN con numpy", tolerancia=1e-9),
        cifra("plazo de recuperación sin descontar", inv["plazo"], "años", int(len(fl)), None, None),
        cifra("plazo de recuperación descontado", inv["plazo_descontado"], "años", int(len(fl)), None, None),
        cifra("suma de los flujos sin descontar (no es el VAN)", inv["suma_sin_descontar"], "€", int(len(fl)),
              float(f_sorted["flujo"].sum()), "suma directa de la tabla"),
        cifra(f"kWh comprados por tonelada, abril a octubre de {ANIOS_FV[0]}", fv["antes"], "kWh/t", len(MESES_FV),
              fv_h[0], "kWh sumados con numpy; toneladas de real_presupuesto_mes", tolerancia=1e-9),
        cifra(f"kWh comprados por tonelada, abril a octubre de {ANIOS_FV[1]}", fv["despues"], "kWh/t", len(MESES_FV),
              fv_h[1], "kWh sumados con numpy; toneladas de real_presupuesto_mes", tolerancia=1e-9),
        cifra("variación de los kWh por tonelada", fv["variacion_pct"], "%", 2 * len(MESES_FV),
              100 * (fv_h[1] - fv_h[0]) / fv_h[0], "kWh sumados con numpy; toneladas de real_presupuesto_mes",
              tolerancia=1e-6, palabra=fv["fd"]),
    ]
    # Segunda vía de los plazos: el primer año en que el acumulado, sin descontar o descontado, deja de ser negativo,
    # con la misma interpolación lineal, rehecho con Decimal
    def plazo_dec(valores):
        """Plazo con interpolación lineal dentro del año, en Decimal."""
        acc = Decimal(0)
        for i, v in enumerate(valores):
            if acc + v >= 0 and i > 0:
                return float(Decimal(i - 1) + (-acc) / v)
            acc += v
        return None
    fl_dec = [Decimal(repr(float(x))) for x in f_sorted["flujo"]]
    desc_dec = [v / (Decimal(1) + Decimal(repr(TASA_DESCUENTO))) ** i for i, v in enumerate(fl_dec)]
    q8["cifras"][2] = cifra("plazo de recuperación sin descontar", inv["plazo"], "años", int(len(fl)), plazo_dec(fl_dec),
                            "Decimal, acumulado año a año", tolerancia=1e-9)
    q8["cifras"][3] = cifra("plazo de recuperación descontado", inv["plazo_descontado"], "años", int(len(fl)),
                            plazo_dec(desc_dec), "Decimal, acumulado año a año", tolerancia=1e-9)
    # La tabla de sensibilidad de D6 (reglas 1.18, CP-007): una cifra por tasa, cada una rehecha con Decimal flujo a flujo
    sens = sensibilidad_van(fl, TASAS_SENSIBILIDAD)
    for fila_s in sens:
        van_s = sum(Decimal(repr(float(x))) / (Decimal(1) + Decimal(repr(fila_s["tasa"]))) ** int(n)
                    for n, x in zip(f_sorted["n"], f_sorted["flujo"]))
        q8["cifras"].append(cifra(f"sensibilidad del valor actual neto al {texto_tasa(fila_s['tasa'])} %", fila_s["van"], "€",
                                  int(len(fl)), float(van_s), "Decimal, flujo a flujo con la tasa de la tabla"))
    # Los tres escenarios de negocio de D6 (reglas 1.24), cada uno rehecho con Decimal flujo a flujo
    esc = escenarios_van(fl, TASA_DESCUENTO, ESCENARIOS_D6)
    for fila_e in esc:
        fi, fa = Decimal(repr(fila_e["factor_inversion"])), Decimal(repr(fila_e["factor_ahorros"]))
        van_e = sum(Decimal(repr(float(x))) * (fi if int(n) == 0 else fa) / (Decimal(1) + Decimal(repr(TASA_DESCUENTO))) ** int(n)
                    for n, x in zip(f_sorted["n"], f_sorted["flujo"]))
        q8["cifras"].append(cifra(f"valor actual neto al {texto_tasa(TASA_DESCUENTO)} % con {fila_e['escenario']}",
                                  fila_e["van"], "€", int(len(fl)), float(van_e), "Decimal, flujo a flujo con los factores del escenario"))
    # El 14,6 % de las reglas es lo que la previsión de P2 pasa de lo aprobado: si P7 da otra cifra, el escenario ha caducado
    p2_pct = float(pr.loc["P2", "sobre_aprobado_pct"]) if "P2" in pr.index else float("nan")
    q8["referencia"] = {"que_es": "tasa de descuento de D6", "valor": TASA_DESCUENTO, "filas": int(len(fl))}
    q8["comprobaciones"] = {"unidad": bool(fl["anio"].is_unique),
                            "referencia": bool(inv["tir"] is not None and ((inv["van"] > 0) == (inv["tir"] > TASA_DESCUENTO))
                                               and abs(p2_pct - 100 * (ESCENARIOS_D6[0][1] - 1)) < 0.05),
                            "cobertura": bool(all(n == len(MESES_FV) for n in fv["meses_con_dato"].values())),
                            "periodos": bool(set(fv["meses_con_dato"]) == set(ANIOS_FV))}
    q8["tablas"] = {"flujos": inv["flujos"], "cambios_de_signo": inv["cambios_de_signo"], "inversion": inv["inversion"],
                    "fotovoltaica": {k: v for k, v in fv.items()}, "sensibilidad": sens, "escenarios": esc}
    q8["limites"] = [f"la tabla de sensibilidad va del {texto_tasa(TASAS_SENSIBILIDAD[0])} al "
                     f"{texto_tasa(TASAS_SENSIBILIDAD[-1])} %, con el {texto_tasa(TASA_DESCUENTO)} % de D6 en medio y hasta más allá "
                     "de la tasa interna, para que se vea dónde el valor pasa a negativo (reglas 1.18)",
                     "la fotovoltaica lleva siete meses: es una revisión adelantada, con menos del año que piden las "
                     "políticas", "los flujos del proyecto los entrega la empresa; su horizonte y su valor residual, "
                     "también: el valor residual es cero", "los datos no dicen si los flujos son antes o después de "
                     "impuestos ni si son nominales o reales: no se puede saber (reglas 1.24)",
                     "la recomendación de aprobar queda condicionada a los escenarios de D6 (reglas 1.24). Con valor "
                     "actual neto negativo: " + ("; ".join(e["escenario"] for e in esc if e["signo"] == "negativo")
                                                 or "ninguno")]
    preguntas.append(sin_grupos(q8))

    # --- Pregunta 9 -----------------------------------------------------------------------------------------------------
    q9 = pregunta_base("P9")
    cu = cuadre_inmovilizado(activos, amort, partidas, T["hechos_balance_inmovilizado"], CUENTA_EN_CURSO)
    # Segunda vía del bruto: el primer mes y, después, mes a mes con sus altas y sus bajas
    bruto_h = cu["bruto_registro"].iloc[0] + (cu["coste_altas"] - cu["coste_bajas"]).cumsum() - (cu["coste_altas"] - cu["coste_bajas"]).iloc[0]
    cuadran = ((cu[["dif_bruto", "dif_acumulada", "dif_en_curso"]].abs() < CENTIMO).all(axis=1))
    del_anio = cu[cu["mes"].dt.year == ANIO_CIERRE]
    ultimo = cu[cu["mes"] == ULTIMO_MES_CERRADO].iloc[0]
    q9["poblacion"] = {"regla": "activos vivos a fin de cada mes (dados de alta y no de baja ese día); la cuenta 232 "
                                "aparte, con su saldo acumulado en el extracto", "periodo": "enero de 2023 a octubre de 2026",
                       "filas": int(len(cu)), "unidad": "mes", "entidades": int(activos["activo"].nunique())}
    q9["cifras"] = [
        cifra("meses que cuadran al céntimo", int(cuadran.sum()), "meses", int(len(cu)),
              int(((cu["bruto_balance"] - bruto_h).abs() < CENTIMO).mul((cu["dif_acumulada"].abs() < CENTIMO)).mul(
                  cu["dif_en_curso"].abs() < CENTIMO).sum()), "bruto rehecho con las altas y bajas de cada mes"),
        cifra("diferencia mayor en el bruto", float(cu["dif_bruto"].abs().max()), "€", int(len(cu)),
              float((cu["bruto_balance"] - bruto_h).abs().max()), "bruto rehecho con las altas y bajas de cada mes"),
        cifra(f"altas de {ANIO_CIERRE}", int(del_anio["altas"].sum()), "activos", int(len(del_anio)),
              int(((activos["fecha_alta"].dt.year == ANIO_CIERRE) & (activos["cuenta"] != CUENTA_EN_CURSO)).sum()),
              "dim_activo por año de alta"),
        cifra(f"bajas de {ANIO_CIERRE}", int(del_anio["bajas"].sum()), "activos", int(len(del_anio)),
              int(((activos["fecha_baja"].dt.year == ANIO_CIERRE) & (activos["cuenta"] != CUENTA_EN_CURSO)).sum()),
              "dim_activo por año de baja"),
    ]
    q9["referencia"] = {"que_es": "balance del inmovilizado de administración", "valor": float(cu["bruto_balance"].iloc[-1]),
                        "filas": int(len(cu))}
    q9["comprobaciones"] = {"unidad": bool(cu["mes"].is_unique), "referencia": bool(cu["bruto_balance"].notna().all()),
                            "cobertura": bool(len(cu) == T["hechos_balance_inmovilizado"].shape[0]),
                            "periodos": bool(cu["mes"].max() <= ULTIMO_MES_CERRADO)}
    q9["tablas"] = {"mensual": registros(cu), "ultimo_mes": limpio(ultimo.to_dict()),
                    "altas_y_bajas_del_anio": registros(del_anio[del_anio["altas"].gt(0) | del_anio["bajas"].gt(0)][
                        ["mes", "altas", "coste_altas", "activos_alta", "bajas", "coste_bajas", "activos_baja"]])}
    q9["limites"] = ["el inmovilizado en curso se cuadra con el saldo acumulado de la cuenta 232 del extracto: el "
                     "registro solo trae su coste final", "un activo amortizado del todo no tiene filas de "
                     "amortización: su acumulada es la inicial del registro"]
    preguntas.append(sin_grupos(q9))

    # --- Pregunta 10 ----------------------------------------------------------------------------------------------------
    q10 = pregunta_base("P10")
    q10["funcion_adaptada"] = ("amortizacion_contable_y_fiscal del 42.16 no se usa: empieza el mes de alta, que es el "
                               "caso en rojo de este planteamiento; tampoco lleva la acumulada inicial del registro. D11 se "
                               "rehace mes a mes en recalculo_d11 (mes siguiente al alta hasta el mes de baja incluido, "
                               "cuota al céntimo, el último mes con los céntimos)")
    fiscal = T["hechos_amortizacion_fiscal"]
    # Cruce 14: la partida de la 681 no lleva activo; lo lleva su contrapartida de la 281 en el mismo documento, con el
    # mismo id_origen. Se toma de ahí con dotaciones_681, sin pasar por el registro, para que el cuadre sea de verdad
    may = T["hechos_mayor"]
    m681 = may[may["cuenta"] == CUENTA_AMORTIZACION]
    pa = amortizacion_por_anio(amort, p681, m681)
    cf = contable_fiscal_por_clase(amort, fiscal, activos, ANIOS_FISCAL)
    d11 = recalculo_d11(activos, amort, fiscal, f"{ANIOS_FISCAL[0]}-01", ULTIMO_MES_CERRADO.strftime("%Y-%m"), ANIOS_FISCAL,
                        CUENTA_EN_CURSO)
    # Segunda vía del ajuste: la contable de cada clase con las partidas de la 681 en lugar del registro
    clase_a = activos.set_index("activo")["clase_activo"]
    p681a = p681[p681["mes"].dt.year.isin(ANIOS_FISCAL)]
    cont_ext = p681a.groupby(p681a["activo"].map(clase_a))["importe"].sum()
    fis_tot = fiscal[fiscal["anio"].isin(ANIOS_FISCAL)].groupby(fiscal["activo"].map(clase_a))["dotacion"].sum()
    ajuste_h = float(fis_tot.sum() - cont_ext.sum())
    pa_t = pa["por_anio"]
    q10["poblacion"] = {"regla": "dotación contable del registro (área 1) por activo y mes; fiscal (área 15) por activo y "
                                 "año cerrado", "periodo": f"contable de 2023 a octubre de 2026; fiscal de "
                                 f"{ANIOS_FISCAL[0]} a {ANIOS_FISCAL[-1]}", "filas": int(len(amort) + len(fiscal)),
                        "unidad": "activo y mes; activo y año", "entidades": int(activos["activo"].nunique())}
    q10["cifras"] = [
        cifra("diferencia mayor entre registro y extracto en un año", float(pa_t["registro_menos_extracto"].abs().max()), "€",
              int(len(pa_t)), float(pa_t["registro_menos_mayor"].abs().max()), "mayor de la financiera (cuenta 681)"),
        cifra("parejas de activo y mes en que registro y extracto no coinciden", pa["parejas_distintas"], "parejas",
              pa["parejas_activo_mes"], d11["contable_distintas"], "D11 rehecha frente al registro, mes a mes"),
        cifra(f"ajuste del impuesto de {ANIOS_FISCAL[0]} a {ANIOS_FISCAL[-1]} (fiscal − contable)", float(cf["ajuste"].sum()), "€",
              int(len(cf)), ajuste_h, "contable con las partidas de la 681 del extracto"),
        cifra("activo-años de la fiscal que no siguen la tabla (D11)", d11["fiscal_distintas"], "activo-años",
              int(len(fiscal)), len({(c["activo"], c["anio"]) for c in d11["casos_fiscal"]}),
              "activo-años distintos en la lista de casos"),
    ]
    por_clase = cf.reset_index().pivot_table(index="clase_activo", columns="anio", values="ajuste", aggfunc="sum")
    por_clase.columns = [str(c) for c in por_clase.columns]
    ajuste_total = float(cf["ajuste"].sum())
    if abs(ajuste_total) < CENTIMO:
        q10["lectura_del_ajuste"] = "La amortización fiscal y la contable de 2023 a 2025 coinciden: el ajuste es cero."
    else:
        menor = ajuste_total < 0
        q10["lectura_del_ajuste"] = (
            f"El ajuste de {eur(ajuste_total)} es la amortización fiscal menos la contable de {ANIOS_FISCAL[0]} a "
            f"{ANIOS_FISCAL[-1]}. No es una deducción: la fiscal es {'menor' if menor else 'mayor'} que la contable, así que "
            f"la base imponible de esos años {'aumenta' if menor else 'disminuye'} en {eur(abs(ajuste_total))}. "
            f"El signo del número no dice si el impuesto sube o baja.")
    q10["referencia"] = {"que_es": "mayor de la financiera, cuenta 681", "valor": float(pa_t["mayor"].sum()),
                         "filas": int(len(m681))}
    q10["comprobaciones"] = {"unidad": bool(not amort.duplicated(["activo", "mes"]).any() and not fiscal.duplicated(["activo", "anio"]).any()),
                             "referencia": bool(pa_t["registro_menos_mayor"].abs().max() < CENTIMO),
                             "cobertura": bool(d11["contable_distintas"] == 0),
                             "periodos": bool(set(fiscal["anio"]) == set(ANIOS_FISCAL))}
    q10["tablas"] = {"por_anio": registros(pa_t), "contable_fiscal_por_clase": registros(cf),
                     "ajuste_por_clase_y_anio": registros(por_clase), "d11": limpio(d11)}
    q10["limites"] = ["la fiscal de 2026 no existe hasta cerrar el año", "el ajuste del impuesto va en base: el tipo y "
                      "la cuota quedan fuera del caso", "con la fiscal menor que la contable la diferencia es temporaria y "
                      "deducible: da un activo por impuesto diferido (norma 13.ª del Plan General Contable; cuenta 4740), "
                      "sin importe porque sin el tipo no lo tiene (reglas 1.24)", "el mes de baja cuenta como mes de uso, en la contable y en la fiscal "
                      "(D11, reglas 1.19, CP-006): con esa lectura la fiscal del registro sigue la tabla en todos los "
                      "activos. No es un mandato de la ley, que no lo fija: es el criterio que Coureval mantiene y explica "
                      "en la memoria"]
    preguntas.append(sin_grupos(q10))

    # --- Pregunta 11 ----------------------------------------------------------------------------------------------------
    q11 = pregunta_base("P11")
    ob = obras["obras"]
    tot = obras["totales"]
    hob = T["hechos_obras"]
    term_mes = hob[hob["mes"].notna()]
    q11["poblacion"] = {"regla": "obras con fecha de fin a 31/10/2026 o antes", "periodo": "2023 a octubre de 2026",
                        "filas": int(len(ob)), "unidad": "obra", "entidades": int(ob["id_obra"].nunique())}
    q11["cifras"] = [
        cifra("obras terminadas", tot["obras"], "obras", tot["obras"], int(len(term_mes)), "obras con mes de fin"),
        cifra("margen directo de la división", tot["margen"], "€", tot["obras"], float(term_mes["margen_directo"].sum()),
              "columna margen_directo de la obra"),
        cifra("margen directo sobre el importe", tot["margen_pct"], "%", tot["obras"],
              100 * float(term_mes["margen_directo"].sum() / term_mes["importe"].sum()), "columna margen_directo de la obra",
              tolerancia=1e-6),
        cifra("horas de más con los totales", tot["horas_de_mas_pct"], "%", tot["obras"],
              100 * float(term_mes["horas_reales"].sum() / term_mes["horas_presupuestadas"].sum() - 1),
              "obras con mes de fin", tolerancia=1e-6, palabra=tot["fd_horas_total"]),
        cifra("obras en revisión (más del 10 % de horas de más)", tot["obras_en_revision"], "obras", tot["obras"],
              int((term_mes["horas_reales"] > term_mes["horas_presupuestadas"] * (1 + REVISION_HORAS)).sum()),
              "obras con mes de fin"),
        cifra("margen que se va en el descuento", tot["descuento_eur"], "€", tot["obras"],
              float((term_mes["precio_kw"] * term_mes["kw"] - term_mes["importe"]).sum()), "obras con mes de fin"),
        cifra("mano de obra", tot["mano_obra"], "€", tot["obras"], float(term_mes["coste_mano_obra"].sum()),
              "columna coste_mano_obra de la obra"),
    ]
    # Las nóminas de montaje (640 y 642 del centro de la división solar) frente a lo cargado a las obras por sus horas
    nom = rpm[(rpm["centro_coste"] == CENTRO_MONTAJE) & rpm["cuenta"].isin(CUENTAS_NOMINA) & rpm["mes_cerrado"]]
    nom = nom.groupby(nom["mes"].dt.year)["real"].sum()
    cargado = ob.groupby(ob["fecha_fin"].dt.year)["mano_obra"].sum()
    sin_cargar = pd.DataFrame({"nominas": nom, "cargado_a_obras": cargado}).fillna(0.0)
    sin_cargar["sin_cargar"] = sin_cargar["nominas"] - sin_cargar["cargado_a_obras"]
    sin_cargar.index.name = "anio"
    for anio in sin_cargar.index:
        nom_h = sum(m_h(real_h, [CENTRO_MONTAJE], pd.Timestamp(anio, 1, 1), min(pd.Timestamp(anio, 12, 1), ULTIMO_MES_CERRADO), cuenta=k)
                    for k in CUENTAS_NOMINA)
        carg_h = float(term_mes.loc[term_mes["mes"].dt.year == anio, "coste_mano_obra"].sum())
        q11["cifras"].append(cifra(f"mano de obra de montaje sin cargar a ninguna obra en {anio}", float(sin_cargar.loc[anio, "sin_cargar"]),
                                   "€", int((ob["fecha_fin"].dt.year == anio).sum()), nom_h - carg_h,
                                   "nóminas 640 y 642 de las tablas de hechos menos el coste de mano de obra de la obra"))
    q11["referencia"] = {"que_es": "importe de las obras terminadas", "valor": tot["importe"], "filas": tot["obras"]}
    q11["comprobaciones"] = {"unidad": bool(ob["id_obra"].is_unique), "referencia": tot["importe"] > 0,
                             "cobertura": bool(obras["sin_terminar"] == int(hob["fecha_fin"].isna().sum())),
                             "periodos": bool(ob["fecha_fin"].max() <= FECHA_REF)}
    q11["tablas"] = {"mano_obra_sin_cargar": registros(sin_cargar), "totales": limpio(tot), "sin_terminar": obras["sin_terminar"],
                     "obras": registros(ob[["id_obra", "elemento_pep", "fecha_fin", "kw", "precio_kw", "importe",
                                            "descuento_eur", "horas_presupuestadas", "horas_reales", "horas_de_mas",
                                            "horas_de_mas_pct", "fd_horas", "revision", "mano_obra", "coste_materiales",
                                            "margen", "margen_pct"]])}
    q11["limites"] = ["el margen directo no es el resultado de la división: los gastos generales de la división van a "
                      "su centro y no entran", "las horas reales salen de una fórmula (días × operarios × 8): las horas "
                      "de más miden el error del presupuesto de horas frente a esa fórmula",
                      "el margen no se compara con un margen presupuestado, que no está en los datos: no lleva F ni D"]
    preguntas.append(sin_grupos(q11))

    # --- La cifra que mide valor ----------------------------------------------------------------------------------------
    qv = pregunta_base("valor")
    pp = gasto[gasto["pedido"].notna()][["centro_coste", "mes", "importe", "avisado"]]
    cv = cifra_que_mide_valor(rpm, pp, ANIO_CIERRE, ULTIMO_MES_CERRADO)
    serie = []
    for anio in sorted(set(rpm.loc[rpm["mes_cerrado"], "mes"].dt.year)):
        for mes in sorted(rpm.loc[rpm["mes_cerrado"] & (rpm["mes"].dt.year == anio), "mes"].unique()):
            r = cifra_que_mide_valor(rpm, pp, anio, pd.Timestamp(mes))
            serie.append({"cierre": pd.Timestamp(mes), "cifra_pct": r["cifra_pct"], "falsas_alarmas_pct": r["falsas_alarmas_pct"],
                          "sobrecoste_con_pedidos": r["sobrecoste_con_pedidos"],
                          "sobrecoste_avisado": r["sobrecoste_avisado"], "sobrecoste_sin_pedidos": r["sobrecoste_sin_pedidos"]})
    # Segunda vía: el sobrecoste con las tablas de hechos y la parte avisada con las fechas de los pedidos
    pe = T["hechos_pedidos"]
    pe26 = pe[pe["fecha_recepcion"].notna() & (pe["fecha_recepcion"].dt.year == ANIO_CIERRE)
              & (pe["fecha_recepcion"] <= FECHA_REF) & pe["centro_coste"].isin(planta) & (pe["importe_recibido"] != 0)]
    av_fecha = pe26["fecha_pedido"] < pe26["fecha_recepcion"].dt.to_period("M").dt.start_time
    tot_ped = pe26.groupby("centro_coste")["importe_recibido"].sum()
    av_ped = pe26[av_fecha].groupby("centro_coste")["importe_recibido"].sum()
    num_h, den_h, aparte_h, falsas_h, avisado_h = 0.0, 0.0, 0.0, 0.0, 0.0
    for c in planta:
        s = max(m_h(real_h, [c], ini, ULTIMO_MES_CERRADO) - m_h(pres_h, [c], ini, ULTIMO_MES_CERRADO), 0.0)
        # Falsas alarmas (1.16): lo avisado en los centros de la planta que no acaban con sobrecoste, entre todo lo avisado
        avisado_h += float(av_ped.get(c, 0.0))
        if s < CENTIMO:
            falsas_h += float(av_ped.get(c, 0.0))
        if abs(tot_ped.get(c, 0.0)) >= CENTIMO:
            num_h += s * av_ped.get(c, 0.0) / tot_ped[c]
            den_h += s
        else:
            aparte_h += s
    pc = cv["por_centro"].reindex([c for c in orden if c in cv["por_centro"].index])
    # Lo que explica el sobrecoste sin pedidos de energía y administración: la amortización de las altas del año, que el
    # presupuesto aprobado antes no llevaba (reglas D17)
    sin_ped = cv["centros_sin_pedidos_con_sobrecoste"]
    altas = altas_del_anio(activos, amort, planta, ANIO_CIERRE, ULTIMO_MES_CERRADO, CUENTA_EN_CURSO)
    altas["sin_pedidos"] = altas["centro_coste"].isin(sin_ped)
    altas_sp = altas[altas["sin_pedidos"]]
    des_681_h = (m_h(real_h, sin_ped, ini, ULTIMO_MES_CERRADO, cuenta=CUENTA_AMORTIZACION)
                 - m_h(pres_h, sin_ped, ini, ULTIMO_MES_CERRADO, cuenta=CUENTA_AMORTIZACION))
    nombre_altas = [f"{r.activo} ({r.descripcion}, {r.centro_coste}), {eur(r.dotacion)}" for r in altas_sp.itertuples()]
    fechas_altas = sorted({pd.Timestamp(f).strftime("%d/%m/%Y") for f in altas_sp["fecha_alta"]})
    otras = [f"{r.activo} ({r.descripcion}, {r.centro_coste}), {eur(r.dotacion)}" for r in altas[~altas["sin_pedidos"]].itertuples()]
    texto_altas = (f"El sobrecoste de {' y '.join(sin_ped)} en {ANIO_CIERRE} lo explica la amortización de las altas del "
                   f"{' y '.join(fechas_altas)} que el presupuesto no llevaba: {'; '.join(nombre_altas)}. Suman "
                   f"{eur(float(altas_sp['dotacion'].sum()))} de enero a octubre, sin presupuestar en esos centros."
                   + (f" Las altas del año en centros con pedidos, que no entran en esa suma: {'; '.join(otras)}." if otras else ""))
    qv["poblacion"] = {"regla": "los ocho centros de la planta; sobrecoste = desviación acumulada del año cuando es "
                                "positiva; parte avisada con el real de sus pedidos", "periodo": f"enero a octubre de {ANIO_CIERRE}, "
                                "y cada cierre desde enero de 2023", "filas": int(len(pp)), "unidad": "centro de la planta",
                       "entidades": int(len(pc))}
    qv["cifras"] = [
        cifra(f"cifra que mide valor de {ANIO_CIERRE}", cv["cifra_pct"], "%", int(len(pc)),
              100 * num_h / den_h if den_h else None, "fechas de los pedidos (D17) y tablas de hechos", tolerancia=1e-6),
        cifra(f"sobrecoste de los centros con pedidos de {ANIO_CIERRE}", cv["sobrecoste_con_pedidos"], "€", int(len(pc)), den_h,
              "tablas de hechos", palabra="D"),
        cifra(f"sobrecoste avisado de {ANIO_CIERRE}", cv["sobrecoste_avisado"], "€", int(len(pc)), num_h,
              "fechas de los pedidos (D17) y tablas de hechos"),
        cifra(f"sobrecoste sin pedidos de {ANIO_CIERRE}", cv["sobrecoste_sin_pedidos"], "€", int(len(pc)), aparte_h,
              "tablas de hechos", palabra="D"),
        cifra(f"desviación neta de la planta de {ANIO_CIERRE}", float(pc["desviacion"].sum()), "€", int(len(pc)),
              sum(m_h(real_h, [c], ini, ULTIMO_MES_CERRADO) - m_h(pres_h, [c], ini, ULTIMO_MES_CERRADO) for c in planta),
              "tablas de hechos", palabra=fd(float(pc["desviacion"].sum()))),
        cifra(f"amortización de las altas de {ANIO_CIERRE} en los centros sin pedidos, sin presupuestar",
              float(altas_sp["dotacion"].sum()), "€", int(len(altas_sp)), des_681_h,
              "desviación de la 681 de esos centros en las tablas de hechos", palabra="D"),
        cifra(f"falsas alarmas de {ANIO_CIERRE}", cv["falsas_alarmas_pct"], "%", int(len(pc)),
              100 * falsas_h / avisado_h if avisado_h else None,
              "fechas de los pedidos (D17) y tablas de hechos", tolerancia=1e-6),
    ]
    causa = rpm[(rpm["mes"].dt.year == ANIO_CIERRE) & rpm["mes_cerrado"] & rpm["centro_coste"].isin(cv["centros_sin_pedidos_con_sobrecoste"])]
    causa = causa.groupby(["centro_coste", "cuenta"])[["real", "presupuesto"]].sum()
    causa["desviacion"] = causa["real"] - causa["presupuesto"]
    causa["fd"] = [fd(x) for x in causa["desviacion"]]
    qv["referencia"] = {"que_es": f"sobrecoste de los centros de la planta con pedidos en {ANIO_CIERRE}",
                        "valor": cv["sobrecoste_con_pedidos"], "filas": int(pc["con_pedidos"].sum())}
    qv["comprobaciones"] = {"unidad": bool(pc.index.is_unique),
                            "referencia": cv["sobrecoste_con_pedidos"] > 0,
                            "cobertura": bool(set(pc.index) == set(planta)),
                            "periodos": bool(pp["mes"].max() <= ULTIMO_MES_CERRADO)}
    qv["tablas"] = {"por_centro": registros(pc), "serie_de_cierres": registros(pd.DataFrame(serie)),
                    "causa_sin_pedidos": registros(causa), "altas_del_anio": registros(altas),
                    "explicacion_sin_pedidos": texto_altas}
    qv["limites"] = ["en el primer cierre del año, si no hay ningún pedido avisado, las falsas alarmas son «sin dato» y no el 100 %",
                     "la cifra solo ve el sobrecoste que pasa por pedidos; el de energía y administración, que gastan en "
                     "contratos, nóminas, seguros y amortización, va aparte (D17, CP-004)",
                     "de las tres cifras que vigilan el camino (ficha §6), la parte del comprometido en pedidos antiguos "
                     "está en la pregunta 3; la de los avisos que no acabaron en sobrecoste son las falsas alarmas de D17 "
                     "(reglas 1.16, CP-011), que se calculan aquí junto a la cifra que mide valor, en cada cierre y con el "
                     "acumulado del año; la otra no está en los planteamientos y no se calcula aquí",
                     "las falsas alarmas se miden por centro, como la cifra: un centro con sobrecoste en el periodo no "
                     "cuenta como falsa alarma aunque la mayor parte de lo suyo no acabara en sobrecoste"]
    preguntas.append(sin_grupos(qv))
    return preguntas


# =====================================================================================================================
# 5 · Validaciones y estado
# =====================================================================================================================

def validar(preguntas, reproducible, raw_intacto, processed_intacto, codigo):
    """Las nueve validaciones del método, cada una calculada con lo ejecutado, más la huella de data/processed/."""
    claves_plant = ("decision", "filas", "medida", "referencia", "rojo")
    completo = all(all(PLANTEAMIENTOS[q["id"]].get(k) for k in claves_plant) for q in preguntas)
    con_poblacion = all(q["poblacion"].get("filas") and q["poblacion"].get("periodo") for q in preguntas)
    todas = [c for q in preguntas for c in q["cifras"]]
    segunda = all(c["segunda_via"] is not None and c["coinciden"] is True for c in todas)
    minimo = all(q["comprobaciones"].get("minimo") is not False for q in preguntas)
    con_ref = all(q["referencia"].get("valor") is not None for q in preguntas)
    calculadas = all(isinstance(v, bool) or (v is None and k in q["motivos_null"])
                     for q in preguntas for k, v in q["comprobaciones"].items())
    falsas = [(q["id"], k) for q in preguntas for k, v in q["comprobaciones"].items() if v is False]
    return {"planteamiento_completo": completo, "cifras_con_poblacion": bool(con_poblacion), "segunda_via": segunda,
            "minimo_respetado": minimo, "con_referencia": con_ref, "comprobaciones_calculadas": calculadas,
            "reproducible": reproducible, "sin_resultados_escritos": buscar_si_escritos(codigo) == [],
            "raw_intacto": raw_intacto, "processed_intacto": processed_intacto,
            "_cifras_que_no_coinciden": [c["nombre"] for c in todas if c["coinciden"] is not True],
            "_comprobaciones_falsas": falsas}


def validaciones_que_fallan(validaciones):
    """Lo que termina el script en ERROR: una validación que no pasa o una comprobación de una pregunta que sale falsa.
    Una comprobación falsa no se queda solo apuntada en el JSON: si no para el script, nadie la ve."""
    fallos = [k for k, v in validaciones.items() if not k.startswith("_") and v is not True]
    fallos += [f"comprobación {q}.{k}" for q, k in validaciones.get("_comprobaciones_falsas", [])]
    return fallos


# =====================================================================================================================
# 6 · El informe para la persona (generado del diccionario)
# =====================================================================================================================

def valor_texto(c):
    """Una cifra del JSON como se enseña, por su unidad."""
    v = c["valor"]
    if v is None:
        return "sin dato"
    u = c["unidad"]
    if u == "€":
        return eur(v)
    if u == "%":
        return pct(v)
    if u in ("€/t", "kWh/t"):
        return ratio(v, " " + u)
    if u == "tanto por uno":
        return pct(100 * v)
    if u == "años":
        return mostrar(v, 2, " años")
    # Un recuento de uno va en singular: «1 proyecto», no «1 proyectos»
    return mostrar(v, 0, " " + (u[:-1] if v == 1 and u.endswith("s") else u))


# Las comprobaciones y las validaciones, con su nombre para el lector
NOMBRES_COMPROBACION = {"unidad": "la unidad", "referencia": "la referencia", "cobertura": "la cobertura",
                        "periodos": "los periodos", "hacia_adelante": "hacia adelante", "minimo": "el mínimo de casos",
                        "empates": "los empates", "azar_en_grupos": "el azar en grupos", "pesos": "los pesos"}
NOMBRES_VALIDACION = {"planteamiento_completo": "cada pregunta tiene su planteamiento completo",
                      "cifras_con_poblacion": "cada cifra dice su población, sus filas y su periodo",
                      "segunda_via": "cada cifra tiene su segunda vía y coinciden",
                      "minimo_respetado": "ninguna conclusión sale de un grupo por debajo del mínimo",
                      "con_referencia": "cada resultado lleva su referencia",
                      "comprobaciones_calculadas": "las comprobaciones tienen su resultado o su motivo",
                      "reproducible": "dos ejecuciones seguidas dan las mismas cifras",
                      "sin_resultados_escritos": "el script no lleva ningún resultado escrito a mano",
                      "raw_intacto": "data/raw/ no cambia", "processed_intacto": "data/processed/ no cambia"}


def tabla_md(columnas, filas):
    """Una tabla en Markdown."""
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join("---" for _ in columnas) + "|"]
    lineas += ["| " + " | ".join(str(x) for x in f) + " |" for f in filas]
    return "\n".join(lineas)


def informe_md(R):
    """El informe de indicadores, del mismo diccionario que el JSON ."""
    P = {q["id"]: q for q in R["preguntas"]}
    L = [f"# Indicadores del control presupuestario de Coureval", "",
         f"Datos a {R['fecha_datos']}. Estado: **{R['resultado']['estado']}**. {R['resultado']['resumen']}", "",
         "Las cifras van redondeadas para leerlas: euros con 2 decimales, porcentajes con 1, ratios por tonelada con 4 "
         "y toneladas sin decimales. El JSON guarda cada cifra con todos sus decimales. Cada comparación con el "
         "presupuesto lleva su F (favorable) o su D (desfavorable).", "",
         "## Las preguntas y su planteamiento", "",
         "Cada pregunta se calcula con el planteamiento aprobado el 28/11/2026. La última columna es el error que la "
         "prueba del script provoca a propósito y que tiene que salir en rojo.", ""]
    L += [tabla_md(["Pregunta", "Qué decide", "Medida", "Contra qué se compara", "Caso en rojo"],
                   [[q["id"], q["decision"], q["medida"], q["referencia_planteada"], q["caso_en_rojo"]]
                    for q in R["preguntas"]]), ""]
    for q in R["preguntas"]:
        titulo = "La cifra que mide valor" if q["id"] == "valor" else f"Pregunta {q['id'][1:]}"
        L += [f"## {titulo}", "", q["pregunta"], ""]
        if q["estado"] != "OK":
            L += [f"Estado de la pregunta: **{q['estado']}**.", ""]
        filas = []
        for c in q["cifras"]:
            palabra = c.get("fd") or ""
            filas.append([c["nombre"], valor_texto(c), palabra, "sí" if c["coinciden"] else "no", c["origen_segunda_via"] or ""])
        L += [tabla_md(["Cifra", "Valor", "F o D", "Segunda vía coincide", "Segunda vía"], filas), ""]
        ref = q["referencia"]
        if ref:
            rv = ref["valor"]
            rv_t = pct(100 * rv) if q["id"] == "P8" else (eur(rv) if isinstance(rv, float) else mostrar(rv, 0))
            L += [f"Referencia: {ref['que_es']} ({rv_t}).", ""]
        L += detalle_md(q)
        pasan = [NOMBRES_COMPROBACION[k] for k, v in q["comprobaciones"].items() if v is True]
        fallan = [NOMBRES_COMPROBACION[k] for k, v in q["comprobaciones"].items() if v is False]
        L += [f"Comprobaciones que pasan: {'; '.join(pasan) or 'ninguna'}. Que fallan: {'; '.join(fallan) or 'ninguna'}. "
              "Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no "
              "compara grupos con el total.", ""]
        if q["funcion_adaptada"]:
            L += [f"Función adaptada: {q['funcion_adaptada']}.", ""]
    L += ["## Lo que no saca conclusión", ""]
    sc = [(q["id"], s) for q in R["preguntas"] for s in q["sin_conclusion"]]
    L += [f"- {pid}: {s['grupo']}. {s['motivo']}." for pid, s in sc] or ["- Nada."]
    L += ["", "## Validaciones", ""]
    L += [f"- {NOMBRES_VALIDACION[k]}: {'sí' if v else 'no'}" for k, v in R["validaciones"].items() if not k.startswith("_")]
    L += ["", "## Parámetros usados", ""]
    L += [tabla_md(["Parámetro", "Valor", "Origen"],
                   [[p["nombre"], p["valor"] if p["valor"] is not None else "sin valor", p["origen"]] for p in R["parametros"]])]
    L += ["", "## Datos personales", "", R["datos_personales"]["texto"], "", "## Límites", ""]
    for q in R["preguntas"]:
        for lim in q["limites"]:
            L.append(f"- {q['id']}: {lim}.")
    L += ["", "## Pendientes de la persona responsable", ""]
    L += [f"- {p['id']}: {p['pregunta']} Opciones: {'; '.join(p['opciones'])}." for p in R["pendientes"]] or ["- Ninguno."]
    L += ["", "## Puntos abiertos que este paso solo mide", ""]
    L += [f"- {p['id']}, para {p['a_quien']}, {eur(p['importe'])}: {p['pregunta']} ({p['detalle']})" for p in R["puntos_abiertos"]]
    return "\n".join(L) + "\n"


def detalle_md(q):
    """La tabla de detalle de cada pregunta que el lector necesita para decidir."""
    t = q["tablas"]
    L = []
    if q["id"] == "P1":
        L += [tabla_md(["Centro", f"Cierre previsto {ANIO_CIERRE}", f"Presupuesto {ANIO_SIGUIENTE}",
                        "Gasto pendiente de revisar (D10)"],
                       [[f["centro_coste"], eur(f["cierre"]), eur(f["anual"]), eur(f["pendiente_de_revisar"])]
                        for f in t["por_centro"]]), "",
              f"El gasto de {ANIO_CIERRE} en un centro y una cuenta sin presupuesto (D10) no pasa a {ANIO_SIGUIENTE} hasta "
              "que se revise con su responsable: va aparte, como pendiente de revisar. Si se confirma, se añade.", "",
              tabla_md(["Centro", "Cuenta", f"Real de enero a octubre de {ANIO_CIERRE}", f"Cierre previsto {ANIO_CIERRE}"],
                       [[f["centro_coste"], f["cuenta"], eur(f["real_cerrado"]), eur(f["cierre"])]
                        for f in t["pendientes_de_revisar"]]), "",
              f"La amortización (681) de {ANIO_SIGUIENTE} sale del registro de activos: la cuota de cada activo vivo, mes a mes, "
              f"hasta que termina de amortizarse. La columna de la izquierda es lo que daría copiar el cierre previsto de {ANIO_CIERRE}.", "",
              tabla_md(["Centro", f"Cierre previsto {ANIO_CIERRE} de la 681", f"Calendario de {ANIO_SIGUIENTE}", "Diferencia", "F o D"],
                       [[f["centro_coste"], eur(f["cierre_previsto_anterior"]), eur(f["calendario_registro"]), eur(f["diferencia"]),
                         f["fd"] or ""] for f in t["amortizacion"]]), "",
              "Sin fecha de entrada en servicio, no se presupuesta: " + (
                  "; ".join(f"{f['activo']} ({f['descripcion']}, {f['centro_coste']}), coste {eur(f['coste'])}"
                            for f in t["ampliacion_aparte"]) or "ninguno") + ". No tiene vida útil ni cuota que calcular.", "",
              tabla_md(["Centro", "Rendimiento (%)", f"Toneladas {ANIO_SIGUIENTE}", f"Toneladas del cierre {ANIO_CIERRE}", "Factor"],
                       [[f["centro_coste"], pct(100 * f["rendimiento"]), toneladas(f["toneladas_siguiente"]),
                         toneladas(f["toneladas_cierre"]), mostrar(f["factor"], 4)] for f in t["toneladas"]]), ""]
    elif q["id"] == "P2":
        L += [tabla_md(["Centro", "Real de enero a octubre", "Presupuesto de noviembre y diciembre", "Cierre previsto",
                        f"Presupuesto {ANIO_CIERRE}", "Cierre − presupuesto", "F o D"],
                       [[f["centro_coste"], eur(f["real_cerrado"]), eur(f["presupuesto_sin_cerrar"]), eur(f["cierre"]),
                         eur(f["presupuesto_anual"]), eur(f["frente_al_presupuesto"]), f["fd"]] for f in t["por_centro"]]), "",
              tabla_md(["Año", "Previsto a junio", "Real", "Error (%)"],
                       [[f["anio"], eur(f["previsto"]), eur(f["real"]), pct(f["error_pct"])] for f in t["reprevision_conjunto"]]), ""]
    elif q["id"] == "P3":
        L += [tabla_md(["Quién pide", "Pedidos", "Comprometido", "Pedidos antiguos", "Comprometido antiguo", "Parte antigua"],
                       [[f["origen"], f["pedidos"], eur(f["comprometido"]), f["pedidos_antiguos"],
                         eur(f["comprometido_antiguo"]), pct(f["parte_antigua_pct"])] for f in t["por_origen"]]), "",
              tabla_md(["Pedido", "Fecha de pedido", "Centro o elemento", "Cuenta", "Comprometido"],
                       [[f["pedido"], f["fecha_pedido"], f["centro_coste"] or f["elemento_pep"], f["cuenta"],
                         eur(f["comprometido"])] for f in t["antiguos"]]), "",
              tabla_md(["Año", "Centro", "Cuenta", "Partidas", "Importe", "Calificación"],
                       [[f["anio"], f["centro_coste"], f["cuenta"], f["partidas"], eur(f["importe"]), "punto de revisión (D10)"]
                        for f in t["sin_presupuesto"]]), ""]
    elif q["id"] == "P4":
        L += [tabla_md(["Centro", "Presupuesto del año", "Comprometido", "Real ene-oct", "Disponible", "F o D", "Aviso", "Margen"],
                       [[f["centro_coste"], eur(f["presupuesto_anual"]), eur(f["comprometido"]), eur(f["real"]),
                         eur(f["disponible"]), f["fd"], "sí" if f["aviso"] else "no", eur(f["margen"])] for f in t["por_centro"]]), "",
              "El margen es lo que sobraría al acabar el año si los meses que quedan gastan su presupuesto entero y además "
              "llegan todos los pedidos abiertos.", ""]
    elif q["id"] == "P5":
        r = t["recuento"]
        s = t["partes_de_las_que_pasan"]
        L += [f"Pasan el umbral {r['pasan']} de {r['filas_con_presupuesto']} filas: {r['D']} D y {r['F']} F. "
              f"De ellas, {s['filas']} se flexibilizan y se parten; las otras {s['sin_partes_por_no_flexibilizarse']} "
              "se explican por su causa.", ""]
        L += [tabla_md(["Parte", "Suma en las filas que pasan", "F o D", "Responde (D15)"],
                       [[k, eur(v) if v is not None else "no aplica", s["fd"][k] or "", t["responsables_d15"][k]]
                        for k, v in s["sumas"].items()]), ""]
        L += [tabla_md(["Centro", "Cuenta", "Meses que pasa", "D", "F"],
                       [[f["centro_coste"], f["cuenta"], f["meses"], f["D"], f["F"]] for f in t["por_combinacion"]]), ""]
        L += [tabla_md(["Año", "Clase", "Real", "Presupuesto", "Desviación", "F o D"],
                       [[f["anio"], f["clase"], eur(f["real"]), eur(f["presupuesto"]), eur(f["desviacion"]), f["fd"]]
                        for f in t["correctivo_d16"]]), ""]
        L += ["Reactivos y bolas, kilos por tonelada reales frente al estándar (los kilos que da el presupuesto a las toneladas "
              f"reales). La parte en cantidad es de quien responde el centro (D15). Es estructural si lleva {RACHA_ESTRUCTURAL} "
              "meses cerrados seguidos con el mismo signo: entonces se busca la causa y, si es el estándar, se corrige.", "",
              tabla_md(["Centro", "Año", "kg/t reales", "kg/t estándar", "Diferencia", "Cantidad", "F o D", "Meses F", "Meses D"],
                       [[f["centro_coste"], f["anio"], ratio(f["kilos_real_t"], ""), ratio(f["kilos_estandar_t"], ""),
                         pct(f["diferencia_pct"]), eur(f["cantidad"]), f["fd"] or "", f["meses_favorables"], f["meses_desfavorables"]]
                        for f in t["kilos_por_tonelada"]]), ""]
        L += [f"{c}: {t['racha_cantidad'][c]} meses seguidos con el mismo signo; "
              + ("estructural: se revisa el estándar de consumo." if v else f"no llega a {RACHA_ESTRUCTURAL}: no es estructural.")
              for c, v in t["cantidad_estructural"].items()] + [""]
        a = t["acumulado_del_anio"]
        L += [f"Con el mismo umbral en el acumulado del año pasan {a['pasan']} de {a['combinaciones']} combinaciones de "
              f"año, centro y cuenta: {a['D']} D y {a['F']} F.", ""]
    elif q["id"] == "P6":
        L += [tabla_md(["Año", "Centro", "Coste tras el reparto", "Toneladas", "Coste por tonelada"],
                       [[f["anio"], f["centro_coste"], eur(f["coste"]), toneladas(f["toneladas"]),
                         ratio(f["coste_tonelada"], " €/t")] for f in t["anual"]]), ""]
    elif q["id"] == "P7":
        L += [tabla_md(["Proyecto", "Estado", "Aprobado", "Real", "Comprometido", "Pendiente", "Previsión", "Sobre lo aprobado",
                        "F o D", "Vigilancia", "Aviso"],
                       [[f["proyecto"], f["estado"], eur(f["importe_aprobado"]), eur(f["real"]), eur(f["comprometido"]),
                         eur(f["pendiente"]), eur(f["prevision"]), eur(f["sobre_aprobado"]), f["fd"],
                         "sí" if f["vigilancia"] else "no", "sí" if f["aviso"] else "no"] for f in t["proyectos"]]), ""]
    elif q["id"] == "P8":
        L += [f"La inversión es de {eur(t['inversion'])}; los flujos cambian de signo {t['cambios_de_signo']} vez. "
              f"Tabla de sensibilidad del valor actual neto (D6): la tasa de {texto_tasa(TASA_DESCUENTO)} % es la de la "
              "dirección financiera y la tasa interna dice dónde el valor pasa a negativo.", "",
              tabla_md(["Tasa", "Valor actual neto", "Signo"],
                       [[texto_tasa(f["tasa"]) + " %", eur(f["van"]), f["signo"]] for f in t["sensibilidad"]]), ""]
    elif q["id"] == "P9":
        u = t["ultimo_mes"]
        L += [f"En {u['mes'][:7]} el registro da {eur(u['bruto_registro'])} de bruto, {eur(u['acumulada_registro'])} de "
              f"amortización acumulada y {eur(u['en_curso_registro'])} en curso.", ""]
        L += [tabla_md(["Mes", "Altas", "Coste de las altas", "Activos", "Bajas", "Coste de las bajas", "Activos"],
                       [[f["mes"][:7], f["altas"], eur(f["coste_altas"]), f["activos_alta"], f["bajas"],
                         eur(f["coste_bajas"]), f["activos_baja"]] for f in t["altas_y_bajas_del_anio"]]), ""]
    elif q["id"] == "P10":
        L += [q["lectura_del_ajuste"], ""]
        L += [tabla_md(["Año", "Registro", "Extracto", "Mayor"],
                       [[f["anio"], eur(f["registro"]), eur(f["extracto"]), eur(f["mayor"])] for f in t["por_anio"]]), ""]
        L += [tabla_md(["Clase", "Año", "Contable", "Fiscal", "Ajuste (fiscal − contable)", "Sobre la contable"],
                       [[f["clase_activo"], f["anio"], eur(f["contable"]), eur(f["fiscal"]), eur(f["ajuste"]),
                         pct(f["ajuste_pct_contable"])] for f in t["contable_fiscal_por_clase"]]), ""]
        casos = t["d11"]["casos_fiscal"]
        if casos:
            L += [tabla_md(["Activo", "Año", "D11", "Registro"],
                           [[c["activo"], c["anio"], eur(c["d11"]), eur(c["registro"])] for c in casos]), ""]
    elif q["id"] == "P11":
        tt = t["totales"]
        L += [f"De {tt['obras']} obras terminadas, {tt['obras_en_revision']} pasan del 10 % de horas de más. Por horas, "
              f"{tt['horas_fd']['D']} D, {tt['horas_fd']['F']} F y {tt['horas_fd']['sin desviación']} sin desviación. "
              f"Sin el descuento el margen sería del {pct(tt['margen_sin_descuento_pct'])}.", ""]
    elif q["id"] == "valor":
        L += [tabla_md(["Centro", "Desviación", "F o D", "Sobrecoste", "Con pedidos", "Parte avisada", "Sobrecoste avisado",
                        "Real avisado", "Sin sobrecoste"],
                       [[f["centro_coste"], eur(f["desviacion"]), f["fd"], eur(f["sobrecoste"]),
                         "sí" if f["con_pedidos"] else "no", pct(100 * f["parte_avisada"]) if f["parte_avisada"] is not None else "no aplica",
                         eur(f["sobrecoste_avisado"]) if f["sobrecoste_avisado"] is not None else "no aplica",
                         eur(f["real_avisado"]), "sí" if f["sin_sobrecoste"] else "no"]
                        for f in t["por_centro"]]), "",
              "Las falsas alarmas son el real de los pedidos avisados de los centros sin sobrecoste entre el real de todos "
              "los pedidos avisados de la planta. Va al lado de la cifra: si se avisa de casi todo, la cifra sube sola y "
              "las falsas alarmas también.", "",
              tabla_md(["Cierre", "Cifra que mide valor", "Falsas alarmas"],
                       [[f["cierre"][:7], pct(f["cifra_pct"]) if f["cifra_pct"] is not None else "sin dato",
                         pct(f["falsas_alarmas_pct"]) if f["falsas_alarmas_pct"] is not None else "sin dato"]
                        for f in t["serie_de_cierres"][-12:]]), ""]
        L += [t["explicacion_sin_pedidos"], ""]
        L += [tabla_md(["Centro sin pedidos", "Cuenta", "Desviación", "F o D"],
                       [[f["centro_coste"], f["cuenta"], eur(f["desviacion"]), f["fd"]] for f in t["causa_sin_pedidos"]]), ""]
    return L


# =====================================================================================================================
# 7 · Ejecución
# =====================================================================================================================

def leer_todo():
    """Lee las tablas con su huella antes de leerlas."""
    entradas, T = [], {}
    for nombre in TABLAS:
        ruta = PROCESSED / f"{nombre}.parquet"
        if not ruta.exists():
            raise Parada(f"falta {ruta.relative_to(CASO)}")
        huella = sha256(ruta)
        T[nombre] = leer_tabla(ruta)
        entradas.append({"ruta": f"data/processed/{nombre}.parquet", "sha256": huella, "filas": int(len(T[nombre])),
                         "columnas": int(T[nombre].shape[1])})
    return T, entradas


def comprobar_pasos_previos(entradas):
    """El exploratorio tiene que estar en OK o AVISO y la tabla de real y presupuesto, ser la que dejó la transformación."""
    if not RUTA_EXPLORATORIO.exists() or not RUTA_TRANSFORMACION.exists():
        raise Parada("falta el JSON del exploratorio o el de la transformación")
    exp = json.loads(RUTA_EXPLORATORIO.read_text(encoding="utf-8"))
    if exp.get("resultado", {}).get("estado") not in ("OK", "AVISO"):
        raise Parada(f"el exploratorio está en {exp.get('resultado', {}).get('estado')}")
    tra = json.loads(RUTA_TRANSFORMACION.read_text(encoding="utf-8"))
    salida = {s["tabla"]: s["sha256"] for s in tra.get("salidas", [])}
    mia = {Path(e["ruta"]).stem: e["sha256"] for e in entradas}
    distintas = [t for t in mia if t in salida and salida[t] != mia[t]]
    if distintas:
        raise Parada(f"tablas con otra huella que la de la transformación: {distintas}")
    return exp.get("resultado", {}).get("estado"), tra.get("resultado", {}).get("estado")


def datos_personales():
    """El apartado de datos personales."""
    if RUTA_PROTECCION.exists():
        texto = "Existe docs/fuentes/proteccion-datos.json: ver sus columnas protegidas."
    else:
        texto = ("No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección porque "
                 "no hay datos personales (reglas de negocio §9). Clientes, proveedores y comerciales llegan con código y los "
                 "responsables de cada centro, por su cargo. Este paso no usa ni deja ninguna columna de datos "
                 "personales: el código de cliente y de comercial de las obras no sale en ninguna tabla del informe.")
    return {"proteccion_existe": RUTA_PROTECCION.exists(), "texto": texto}


def puntos_abiertos(preguntas):
    """Dos puntos que este paso solo mide y que otra persona tiene que contestar; no son cuestiones de las reglas, porque
    no falta ningún criterio de negocio: faltan datos que el análisis no trae. Cada uno con su importe."""
    P = {q["id"]: q for q in preguntas}
    restos = P["P3"]["tablas"]["restos_de_pedidos"]
    sc = P["P11"]["tablas"]["mano_obra_sin_cargar"]
    pct_r = [f["parte_recibida_pct"] for f in restos]
    return [
        {"id": "PA-1", "a_quien": "compras", "importe": float(sum(f["comprometido"] for f in restos)),
         "pregunta": f"{len(restos)} pedidos antiguos de centros se recibieron una sola vez en parte (entre el {pct(min(pct_r))} y el "
                     f"{pct(max(pct_r))} de lo pedido) y no han recibido nada después: tienen pinta de restos que no llegarán. "
                     "¿Siguen vivos o se pueden cerrar? Su comprometido entra hoy en el disponible de los centros.",
         "detalle": "tabla restos_de_pedidos de la pregunta 3"},
        {"id": "PA-2", "a_quien": "persona responsable", "importe": float(sum(f["sin_cargar"] for f in sc)),
         "pregunta": "Las nóminas de montaje (cuentas 640 y 642 del centro de montaje) pesan más que la mano de obra que se carga a las "
                     f"obras con {eur(TARIFA_HORA)} por hora. Diferencia por año: "
                     + "; ".join(f"{f['anio']}, {eur(f['sin_cargar'])}" for f in sc) + ". ¿A qué se dedica esa parte?",
         "detalle": "tabla mano_obra_sin_cargar de la pregunta 11; el año en curso es de enero a octubre"}]


def resumen_de(preguntas):
    """Una o dos frases con el estado, calculadas de las cifras."""
    P = {q["id"]: q for q in preguntas}
    v = next(c for c in P["valor"]["cifras"] if c["nombre"].startswith("cifra que mide valor"))
    fa = next(c for c in P["valor"]["cifras"] if c["nombre"].startswith("falsas alarmas"))
    u = P["P5"]["tablas"]["recuento"]
    return (f"Once preguntas y la cifra que mide valor calculadas; la cifra de {ANIO_CIERRE} es el {pct(v['valor'])}. "
            f"Las falsas alarmas de {ANIO_CIERRE} son el {pct(fa['valor'])}. "
            f"{P['valor']['tablas']['explicacion_sin_pedidos']} "
            f"Pasan el umbral de D1 {u['pasan']} de {u['filas_con_presupuesto']} filas ({u['D']} D y {u['F']} F). "
            f"{'Quedan ' + str(len(PENDIENTES)) + ' cuestiones pendientes.' if PENDIENTES else 'No queda ninguna cuestión pendiente.'}")


def principal():
    """Lee, calcula dos veces, valida, escribe el JSON y el informe. Devuelve el código de salida."""
    inicio = time.time()
    raw_antes = huellas_raw()
    R = {"metodo": METODO, "version_metodo": VERSION_METODO, "script": SCRIPT, "fecha_datos": FECHA_DATOS,
         "fecha_ejecucion": dt.datetime.now().replace(microsecond=0).isoformat(), "entradas": [],
         "resultado": {"estado": "ERROR", "riesgo": "alto", "resumen": "", "artefactos": [
             "informes/indicadores.json", "informes/indicadores.md"],
             "siguiente": "el equipo de análisis rehace las cifras por otro camino y las pasa a Power BI"},
         "pendientes": [], "entorno": {"python": Path(sys.executable).name, "version_python": platform.python_version(),
                                       "pandas": pd.__version__, "numpy": np.__version__, "pyarrow": pyarrow.__version__},
         "parametros": PARAMETROS}
    codigo = 0
    try:
        T, entradas = leer_todo()
        R["entradas"] = entradas
        R["pasos_previos"] = dict(zip(("exploratorio", "transformacion"), comprobar_pasos_previos(entradas)))
        preguntas = calcular(T)
        repetidas = calcular(T)
        reproducible = json.dumps([q["cifras"] for q in preguntas], sort_keys=True) == \
            json.dumps([q["cifras"] for q in repetidas], sort_keys=True)
        for e in entradas:
            e["sha256_despues"] = sha256(CASO / e["ruta"])
        processed_intacto = all(e["sha256"] == e["sha256_despues"] for e in entradas)
        raw_intacto = huellas_raw() == raw_antes
        R["preguntas"] = [limpio(q) for q in preguntas]
        R["validaciones"] = validar(R["preguntas"], reproducible, raw_intacto, processed_intacto,
                                    Path(__file__).read_text(encoding="utf-8"))
        R["pendientes"] = PENDIENTES
        R["puntos_abiertos"] = puntos_abiertos(R["preguntas"])
        R["datos_personales"] = datos_personales()
        R["teoria_aplicada"] = [
            {"apartado": "mapa de funciones", "por_que": "el mapa de funciones: disponible, previsión, desviación, reparto y VAN"},
            {"apartado": "disponible", "por_que": "disponible de cada centro, con la función tal cual (pregunta 4)"},
            {"apartado": "previsión a terminación", "por_que": "previsión a terminación por elemento (pregunta 7)"},
            {"apartado": "presupuesto flexible", "por_que": "precio y cantidad de reactivos y bolas con el presupuesto flexible (pregunta 5)"},
            {"apartado": "reparto de auxiliares", "por_que": "reparto directo de los auxiliares, que para si un auxiliar da a otro (pregunta 6)"},
            {"apartado": "VAN, TIR y plazo", "por_que": "VAN, TIR y plazo; la tasa en tanto por uno (pregunta 8)"},
            {"apartado": "amortización", "por_que": "leída y no usada: empieza el mes de alta, que es el rojo de la pregunta 10"},
            {"apartado": "población de cada cifra", "por_que": "cada cifra con su población, su filtro y su agregación escritos"},
            {"apartado": "porcentajes", "por_que": "porcentajes de varios meses u obras con los totales, nunca media de porcentajes"}]
        fallos = validaciones_que_fallan(R["validaciones"])
        if fallos:
            R["resultado"].update(estado="ERROR", riesgo="alto",
                                  resumen=f"validaciones que no pasan: {fallos}; cifras: {R['validaciones']['_cifras_que_no_coinciden']}")
            codigo = 1
        else:
            R["resultado"].update(estado="AVISO" if PENDIENTES else "OK", riesgo="medio" if PENDIENTES else "bajo",
                                  resumen=resumen_de(R["preguntas"]))
    except Parada as e:
        R["resultado"].update(estado="PARADO", riesgo="alto", resumen=f"para: {e}")
        codigo = 1
    except Exception:  # noqa: BLE001  (se escribe el JSON también cuando falla)
        R["resultado"].update(estado="ERROR", riesgo="alto", resumen=traceback.format_exc(limit=3))
        codigo = 1
    R["duracion_segundos"] = round(time.time() - inicio, 2)
    INFORMES.mkdir(exist_ok=True)
    RUTA_JSON.write_text(json.dumps(limpio(R), ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    if "preguntas" in R and R["resultado"]["estado"] in ("OK", "AVISO"):
        RUTA_MD.write_text(informe_md(R), encoding="utf-8")
    print(f"{R['resultado']['estado']}: {R['resultado']['resumen']}")
    return codigo


if __name__ == "__main__":
    sys.exit(principal())
