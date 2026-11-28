"""Pruebas de scripts/06_analisis_exploratorio.py.

Parte A, siempre: tablas pequeñas escritas aquí, en tests/tmp_exploratorio/, que se crea y se borra. No lee ningún
informe ni documento vivo del caso. Cada regla tiene su caso que tiene que fallar si el script se equivoca:
- una fila de un mes sin cerrar que entra en un cálculo, salvo su recuento y su presupuesto;
- una desviación de 5.000 € justos o del 5 % justo que se cuenta como que pasa el umbral de D1;
- una fila sin presupuesto o con presupuesto cero que entra en el umbral;
- unas toneladas sumadas entre las cuentas de un centro;
- un peso mensual calculado con un año que no es de 2023 a 2025.
Y los controles que no deben disparar: una desviación favorable que sí pasa; unas toneladas iguales entre las cuentas de
un centro, que no paran el script.
- A9, reglas de negocio §6 «Favorable o desfavorable, siempre» (versión 1.11): con MANT 622 favorable en agosto y desfavorable
  en septiembre, toda comparación entre presupuesto y real del informe lleva su F o su D. Falla si la tabla de la
  pareja agosto-septiembre, un recuento del umbral (en total, por mes o por combinación), la ejecución, las toneladas,
  una tabla con real y presupuesto o una fila de «Lo esperable» que compara con el presupuesto sale sin ella.

Parte B, solo con --datos: la comprobación por otro camino.
- Vía 1: informes/analisis-exploratorio__real_presupuesto_mes.json, que deja el script con pandas.
- Vía 2: data/processed/real_presupuesto_mes.parquet leído con pyarrow a numpy, sin pandas: una matriz de 50
  combinaciones por 46 meses y el umbral de D1 en céntimos enteros, sin groupby.
Compara las filas que pasan por mes, los meses que pasa cada combinación y el total. Rehace con hashlib las huellas de
las cuatro tablas de entrada, que tienen que ser las de la petición del paso.

Uso:
    python -W error tests/probar_06_analisis_exploratorio.py                  # parte A
    python -W error tests/probar_06_analisis_exploratorio.py --datos          # parte A y parte B
    python -W error tests/probar_06_analisis_exploratorio.py ruta.py          # parte A sobre otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import hashlib
import html
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_exploratorio"
PROCESSED = CASO / "data" / "processed"
ARGS = [a for a in sys.argv[1:] if a != "--datos"]
CON_DATOS = "--datos" in sys.argv[1:]
SCRIPT = Path(ARGS[0]).resolve() if ARGS else CASO / "scripts" / "06_analisis_exploratorio.py"

# Huellas de las cuatro tablas de entrada, copiadas de la petición del paso (criterio de éxito)
HUELLAS_ENTRADA = {
    "real_presupuesto_mes.parquet": "83218735cd144a82e8eee45d0e375fb9ba04d291a544e737772a076a0ce49b4c",
    "dim_centro_coste.parquet": "633234c69c6d5c884aa3bad0428d056df8f28c209757adcb67541fcb0a37eaa3",
    "dim_cuenta.parquet": "c739bb176a639106d1cba1576cfa7571d6c30cf531770472f0de913da22a163b",
    "calendario.parquet": "efdd5f432108b7c837ac9a2cd9485510f865429d14bfe38422dd0c6b3892d297",
}

FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("exploratorio_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def para(m, funcion, *args):
    """True si la función para el script (lanza m.Parada)."""
    try:
        funcion(*args)
    except m.Parada:
        return True
    return False


# =====================================================================================================================
# Datos pequeños
# =====================================================================================================================

def tabla_pequena(pd):
    """Tabla con la forma de real_presupuesto_mes: dos centros de la planta y uno de la división solar, 2023 a 2026.

    TRIT 640 tiene 1.000 € de real y de presupuesto cada mes, salvo agosto (500) y los meses de 2026, que valen 1,5 veces
    más: un peso mensual que use 2026 se nota. Noviembre y diciembre de 2026 no tienen real y llevan un presupuesto
    enorme (1.000.000 €): si entra en algún cálculo, se nota.
    """
    filas = []
    meses = pd.date_range("2023-01-01", "2026-12-01", freq="MS")
    for mes in meses:
        cerrado = mes <= pd.Timestamp("2026-10-01")
        base = 500.0 if mes.month == 8 else 1000.0
        if mes.year == 2026:
            base *= 1.5
        # TRIT 640: real igual al presupuesto (no pasa nunca el umbral)
        filas.append({"centro_coste": "TRIT", "cuenta": "640", "mes": mes,
                      "presupuesto": base if cerrado else 1_000_000.0, "real": base if cerrado else None,
                      "mes_cerrado": bool(cerrado), "clase_centro": "principal", "medida_actividad": "toneladas_tratadas",
                      "naturaleza": "gasto", "comportamiento": "fijo", "flexibiliza": False,
                      "toneladas_reales": 90.0 if cerrado else None, "toneladas_presupuestadas": 100.0})
        # TRIT 628: la misma tonelada que la 640 (una por centro y mes)
        filas.append({"centro_coste": "TRIT", "cuenta": "628", "mes": mes,
                      "presupuesto": 200.0 if cerrado else 1_000_000.0, "real": 200.0 if cerrado else None,
                      "mes_cerrado": bool(cerrado), "clase_centro": "principal", "medida_actividad": "toneladas_tratadas",
                      "naturaleza": "gasto", "comportamiento": "semivariable", "flexibiliza": True,
                      "toneladas_reales": 90.0 if cerrado else None, "toneladas_presupuestadas": 100.0})
        # MONT 640, división solar: 100 € al mes, sin toneladas
        filas.append({"centro_coste": "MONT", "cuenta": "640", "mes": mes,
                      "presupuesto": 100.0 if cerrado else 1_000_000.0, "real": 100.0 if cerrado else None,
                      "mes_cerrado": bool(cerrado), "clase_centro": "division_solar", "medida_actividad": None,
                      "naturaleza": "gasto", "comportamiento": "fijo", "flexibiliza": False,
                      "toneladas_reales": None, "toneladas_presupuestadas": None})
    df = pd.DataFrame(filas)
    df["mes"] = df["mes"].astype("datetime64[us]")
    return df


def tabla_fd(pd):
    """La tabla pequeña con MANT 622, auxiliar: 50.000 € de presupuesto cada mes cerrado; en agosto el real queda
    10.000 € por debajo (favorable) y en septiembre 12.000 € por encima (desfavorable). Sus toneladas son las de TRIT:
    90 reales frente a 100 presupuestadas (desfavorable). En cada año, MANT ejecuta por encima del 100 % (desfavorable)."""
    filas = []
    for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS"):
        cerrado = mes <= pd.Timestamp("2026-10-01")
        real = 50000.0 + (-10000.0 if mes.month == 8 else 12000.0 if mes.month == 9 else 0.0)
        filas.append({"centro_coste": "MANT", "cuenta": "622", "mes": mes,
                      "presupuesto": 50000.0 if cerrado else 1_000_000.0, "real": real if cerrado else None,
                      "mes_cerrado": bool(cerrado), "clase_centro": "auxiliar", "medida_actividad": "toneladas_tratadas",
                      "naturaleza": "gasto", "comportamiento": "mixto", "flexibiliza": False,
                      "toneladas_reales": 90.0 if cerrado else None, "toneladas_presupuestadas": 100.0})
    extra = pd.DataFrame(filas)
    extra["mes"] = extra["mes"].astype("datetime64[us]")
    return pd.concat([tabla_pequena(pd), extra], ignore_index=True)


def tablas_html(texto, columnas):
    """Cabecera y filas (texto de cada celda) de las tablas del HTML cuya cabecera tiene todas esas columnas."""
    salida = []
    for t in re.findall(r"<table>(.*?)</table>", texto, flags=re.S):
        cab = [html.unescape(x) for x in re.findall(r"<th(?:\s[^>]*)?>(.*?)</th>", t)]
        if all(c in cab for c in columnas):
            filas = [[html.unescape(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", f)]
                     for f in re.findall(r"<tr>(.*?)</tr>", t)]
            salida.append((cab, [f for f in filas if f]))
    return salida


def tabla_umbral(pd):
    """Filas de un mismo mes cerrado con desviaciones en el borde del umbral de D1 (5 % y 5.000 € a la vez)."""
    mes = pd.Timestamp("2024-03-01")
    casos = [  # (cuenta, presupuesto, real)
        ("601", 100000.00, 105000.00),   # 5.000 € justos y 5 % justo: no pasa
        ("602", 200000.00, 210000.00),   # 10.000 €, 5 % justo: no pasa
        ("603", 50000.00, 55000.00),     # 5.000 € justos, 10 %: no pasa
        ("604", 100000.00, 105000.01),   # 5.000,01 € y algo más del 5 %: pasa
        ("605", 100000.00, 94000.00),    # −6.000 €, favorable: pasa (el umbral es sin signo)
        ("606", 10000.00, 14999.00),     # 49,99 % pero 4.999 €: no pasa
        ("607", None, 80000.00),         # sin presupuesto: no entra (D10)
        ("608", 0.0, 80000.00),          # presupuesto cero: no entra (D10)
    ]
    filas = [{"centro_coste": "MANT", "cuenta": c, "mes": mes, "presupuesto": p, "real": r, "mes_cerrado": True,
              "clase_centro": "auxiliar", "medida_actividad": "toneladas_tratadas", "naturaleza": "gasto",
              "comportamiento": "fijo", "flexibiliza": False, "toneladas_reales": 90.0,
              "toneladas_presupuestadas": 100.0} for c, p, r in casos]
    df = pd.DataFrame(filas)
    df["mes"] = df["mes"].astype("datetime64[us]")
    return df


# =====================================================================================================================
# Parte A · pruebas con datos pequeños
# =====================================================================================================================

def parte_a(m):
    """Prueba las funciones del script con datos pequeños escritos aquí."""
    TMP.mkdir(parents=True, exist_ok=True)
    pd = m.pd
    df = tabla_pequena(pd)
    ruta = TMP / "real_presupuesto_mes.parquet"
    df.to_parquet(ruta, index=False)
    df = m.cargar(ruta)

    # --- A1 · Población: los meses sin cerrar solo dan su recuento y su presupuesto ------------------------------
    cerr, sin = m.separar_poblacion(df)
    comprobar(len(cerr) == 3 * 46 and len(sin) == 3 * 2, f"A1 filas cerradas y sin cerrar: {len(cerr)}, {len(sin)}")
    rs = m.resumen_sin_cerrar(sin)
    comprobar(rs["filas"] == 6 and abs(rs["presupuesto"] - 6_000_000.0) < 0.01, f"A1 recuento sin cerrar: {rs}")
    rep = m.reparto(cerr)
    pres_esperado = float(cerr["presupuesto"].sum())
    comprobar(abs(rep["presupuesto_total"] - pres_esperado) < 0.01,
              f"A1 el presupuesto del reparto no puede llevar noviembre ni diciembre: {rep['presupuesto_total']}")
    um = m.umbral(cerr)
    meses_umbral = [p["mes"] for p in um["por_mes"]]
    comprobar("2026-11" not in meses_umbral and "2026-12" not in meses_umbral and len(meses_umbral) == 46,
              f"A1 el umbral no puede contar meses sin cerrar: {meses_umbral[-3:]}")
    serie = m.serie_mensual(cerr, "planta")
    comprobar(len(serie["meses"]) == 46 and max(serie["presupuesto"]) < 1_000_000,
              "A1 la serie mensual no puede llevar los meses sin cerrar")
    # Un mes posterior a octubre de 2026 marcado como cerrado contradice D8: para
    roto = df.copy()
    roto.loc[roto["mes"] == pd.Timestamp("2026-11-01"), "mes_cerrado"] = True
    comprobar(para(m, m.separar_poblacion, roto), "A1 noviembre de 2026 marcado como cerrado tiene que parar (D8)")
    # Un real en un mes sin cerrar contradice las reglas de negocio §5: para
    roto = df.copy()
    roto.loc[roto["mes"] == pd.Timestamp("2026-12-01"), "real"] = 5.0
    comprobar(para(m, m.separar_poblacion, roto), "A1 un real en un mes sin cerrar tiene que parar (reglas de negocio §5)")

    # --- A2 · Umbral de D1: estricto en los dos lados, sin signo, sin las filas sin presupuesto -----------------
    u = m.umbral(tabla_umbral(pd))
    pasan = sorted(u["filas_que_pasan"])
    comprobar(pasan == ["MANT|604|2024-03", "MANT|605|2024-03"],
              f"A2 solo pasan la de 5.000,01 € y la favorable de −6.000 €: {pasan}")
    comprobar(u["total"]["filas_con_presupuesto"] == 6 and u["total"]["pasan"] == 2,
              f"A2 la base del umbral son las 6 filas con presupuesto distinto de cero: {u['total']}")
    comprobar(u["sin_presupuesto"]["filas"] == 2 and abs(u["sin_presupuesto"]["real"] - 160000.0) < 0.01,
              f"A2 las filas sin presupuesto o con cero van a D10, con su recuento: {u['sin_presupuesto']}")
    desv = m.desviaciones(tabla_umbral(pd))
    palabras = dict(zip(desv["cuenta"], desv["palabra"]))
    comprobar(palabras.get("604") == "desfavorable" and palabras.get("605") == "favorable",
              f"A2 la palabra de la desviación (reglas de negocio §6): {palabras}")

    # --- A3 · Toneladas: una sola por centro y mes, nunca sumadas entre cuentas ----------------------------------
    t = pd.DataFrame({"centro_coste": ["MOLI"] * 4, "cuenta": ["602", "622", "640", "640"],
                      "mes": pd.to_datetime(["2024-01-01"] * 3 + ["2024-02-01"]).astype("datetime64[us]"),
                      "clase_centro": ["principal"] * 4, "toneladas_reales": [100.0, 100.0, 100.0, 300.0],
                      "toneladas_presupuestadas": [100.0, 100.0, 100.0, 100.0]})
    # Control que no debe disparar: toneladas iguales entre las cuentas de un centro y un mes no paran
    control = not para(m, m.toneladas_centro_mes, t)
    comprobar(control, "A3 control: toneladas iguales entre cuentas no paran")
    if control:
        tcm = m.toneladas_centro_mes(t)
        comprobar(len(tcm) == 2, f"A3 una fila por centro y mes: {len(tcm)}")
        r = m.toneladas_ratio(t)
        comprobar(abs(r["MOLI"]["real_sobre_presupuesto_pct"] - 200.0) < 1e-9,
                  f"A3 (100 + 300) / (100 + 100) = 200 %, sin sumar cuentas: {r['MOLI']}")
        comprobar(abs(r["MOLI"]["toneladas_reales"] - 400.0) < 1e-9, f"A3 las toneladas reales del centro: {r['MOLI']}")
    distinta = t.assign(toneladas_reales=[100.0, 101.0, 100.0, 300.0])
    comprobar(para(m, m.toneladas_centro_mes, distinta),
              "A3 dos toneladas distintas en las cuentas de un centro y un mes tienen que parar")

    # --- A4 · Peso mensual: solo 2023 a 2025, aunque 2026 esté en la tabla ---------------------------------------
    pesos = m.pesos_mensuales(cerr, ["centro_coste", "cuenta"], "real")
    p = pesos["TRIT|640"]
    # 11 meses de 1.000 € y agosto de 500 € en cada año: agosto pesa 500 / 11.500
    comprobar(abs(p["8"] - 500 / 11500 * 100) < 1e-9, f"A4 peso de agosto con 2023 a 2025: {p['8']}")
    comprobar(abs(sum(p.values()) - 100.0) < 1e-9, f"A4 los doce pesos suman 100: {sum(p.values())}")
    planta = m.pesos_mensuales(cerr, [], "real")["planta"]
    comprobar(abs(planta["1"] - 1200 / (11 * 1200 + 700) * 100) < 1e-9,
              f"A4 el peso de enero de la planta no puede llevar 2026: {planta['1']}")
    sin_2024 = cerr.loc[cerr["mes"].dt.year != 2024]
    comprobar(para(m, m.pesos_mensuales, sin_2024, [], "real"),
              "A4 un año de 2023 a 2025 incompleto tiene que parar el peso mensual")

    # --- A5 · Pareto y ABC: de mayor a menor, A hasta el 80 %, B hasta el 95 % --------------------
    pa = m.pareto({"d": 5.0, "b": 30.0, "a": 50.0, "c": 15.0})
    comprobar([e["id"] for e in pa["elementos"]] == ["a", "b", "c", "d"], f"A5 orden: {pa['elementos']}")
    comprobar([e["clase"] for e in pa["elementos"]] == ["A", "A", "B", "C"], f"A5 clases: {pa['elementos']}")
    comprobar(pa["elementos_hasta_80"] == 2 and abs(pa["pct_elementos_hasta_80"] - 50.0) < 1e-9,
              f"A5 elementos que suman el 80 %: {pa['elementos_hasta_80']}")
    neg = m.pareto({"a": 10.0, "b": -2.0})
    comprobar(neg["negativos"] == 1 and neg["curva"] is False, f"A5 con negativos no hay curva: {neg}")

    # --- A6 · Pareja agosto y septiembre de un centro y una cuenta ------------------------------------------------
    par = m.pareja_ago_sep(cerr, "TRIT", "640")
    comprobar([x["anio"] for x in par] == [2023, 2024, 2025, 2026] and all(x["agosto"] == 0.0 for x in par),
              f"A6 la pareja agosto-septiembre de cada año cerrado: {par}")

    # --- A7 · Ejecución de punta a punta en tests/tmp_exploratorio, con observaciones de una ejecución anterior ----
    ruta_json = TMP / "salida.json"
    ruta_html = TMP / "salida.html"
    anterior = {"observaciones": [{"bloque": "umbral", "tipo": "duda", "columnas": ["real"], "texto": "prueba",
                                   "fecha": "2026-11-28", "responde_a": "ejecución del presupuesto"}]}
    ruta_json.write_text(json.dumps(anterior, ensure_ascii=False), encoding="utf-8")
    huella_antes = hashlib.sha256(ruta.read_bytes()).hexdigest()
    res = m.ejecutar(ruta, ruta_json, ruta_html, entradas_extra=[], ruta_calidad=None, ruta_correccion=None,
                     ruta_reglas=None)
    comprobar(hashlib.sha256(ruta.read_bytes()).hexdigest() == huella_antes, "A7 la tabla de entrada no cambia")
    comprobar(ruta_json.exists() and ruta_html.exists(), "A7 deja el JSON y el HTML")
    if ruta_json.exists() and ruta_html.exists():
        j = json.loads(ruta_json.read_text(encoding="utf-8"))
        comprobar(j.get("fecha_datos") == "2026-10-31", "A7 fecha_datos es 2026-10-31")
        comprobar(j.get("observaciones") == anterior["observaciones"], "A7 las observaciones anteriores se conservan")
        contestado = [pe for pe in j.get("pendientes", []) if pe.get("id") == "ejecución del presupuesto"]
        comprobar(not contestado or contestado[0].get("respuesta") is not None,
                  "A7 un pendiente contestado lleva su respuesta")
        comprobar(j.get("resultado", {}).get("estado") in ("OK", "AVISO"), f"A7 estado {j.get('resultado')}")
        comprobar(j.get("frente_al_objetivo") is None, "A7 sin modelo: frente_al_objetivo es null")
        nombres = [c["comprobacion"] for c in j.get("comprobaciones", [])]
        comprobar(len(nombres) == 18 and all(c["estado"] in ("aplicada_con_resultado", "aplicada_sin_nada_relevante",
                                                                "no_aplica") for c in j["comprobaciones"]),
                  f"A7 las 18 comprobaciones con un estado válido: {nombres}")
        siguientes = j.get("para_pasos_siguientes", {})
        for clave in ("filas_umbral_por_mes", "meses_por_combinacion", "mant_622_agosto_septiembre",
                      "peso_mes_real_por_combinacion", "toneladas_real_sobre_presupuesto_por_centro", "real_por_centro"):
            comprobar(clave in siguientes, f"A7 el JSON lleva {clave} para los pasos siguientes")
        texto = ruta_html.read_text(encoding="utf-8")
        titulos = re.findall(r"<h2[^>]*>(.*?)</h2>", texto)
        orden = ["Resumen ejecutivo", "Contexto", "Visión general", "Variables numéricas", "Variables categóricas",
                 "Análisis temporal", "Hallazgos principales", "Alertas y limitaciones", "Hipótesis y preguntas abiertas",
                 "Observaciones de la persona", "Comprobaciones aplicadas", "Parámetros usados", "Datos personales",
                 "Siguiente paso"]
        principales = [x for x in titulos if x in orden]
        comprobar(principales == orden, f"A7 los apartados de la plantilla, en su orden: {principales}")
        visible = re.sub(r"<svg.*?</svg>", "", re.sub(r"<style.*?</style>", "", texto, flags=re.S), flags=re.S)
        comprobar(", y " not in visible, "A7 el informe no une dos partes con «, y»")
        comprobar("—" not in visible and "–" not in visible, "A7 el informe no lleva raya ni semirraya")
        comprobar("NaN" not in ruta_json.read_text(encoding="utf-8"), "A7 el JSON no lleva NaN")
        comprobar(res.get("resultado", {}).get("estado") == j.get("resultado", {}).get("estado"),
                  "A7 lo que devuelve la ejecución es lo que escribe")

    # --- A8 · ninguna comprobación con su resultado puesto ni cifras observadas fijas -------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:coincide|cuadra|iguales|huellas_iguales\w*|dentro)"\s*:\s*True', fuente)
    puestas += re.findall(r'"resultado"\s*:\s*"pasa"', fuente)
    comprobar(not puestas, f"A8 el script no puede llevar comprobaciones con su resultado puesto: {puestas}")
    fijas = [x for x in ("67993228", "68807579", "65988712", "2004516", "2189", "2336", "2240", "91673", "104715")
             if x in fuente]
    comprobar(not fijas, f"A8 el script no puede llevar cifras observadas fijas: {fijas}")

    # --- A9 · Reglas de negocio §6 (1.11): F o D en toda comparación entre presupuesto y real ------------------------------
    # Las dos palabras nuevas: la ejecución (más del 100 % es D) y las toneladas (por debajo de lo presupuestado es D)
    for nombre, casos in (("palabra_ejecucion", [((104.0,), "desfavorable"), ((96.0,), "favorable"),
                                                 ((100.0,), "sin desviación"), ((None,), None)]),
                          ("palabra_toneladas", [((90.0, 100.0), "desfavorable"), ((110.0, 100.0), "favorable"),
                                                 ((100.0, 100.0), "sin desviación"), ((None, 100.0), None)])):
        f = getattr(m, nombre, None)
        comprobar(f is not None, f"A9 el script tiene que traer {nombre} (reglas de negocio §6)")
        if f is not None:
            for args, esperada in casos:
                comprobar(f(*args) == esperada, f"A9 {nombre}{args} tiene que dar {esperada}: {f(*args)}")
    ruta_fd = TMP / "fd.parquet"
    tabla_fd(pd).to_parquet(ruta_fd, index=False)
    json_fd, html_fd = TMP / "fd.json", TMP / "fd.html"
    m.ejecutar(ruta_fd, json_fd, html_fd, entradas_extra=[], ruta_calidad=None, ruta_correccion=None, ruta_reglas=None)
    comprobar(json_fd.exists() and html_fd.exists(), "A9 deja el JSON y el HTML")
    if json_fd.exists() and html_fd.exists():
        j = json.loads(json_fd.read_text(encoding="utf-8"))
        comprobar(j.get("resultado", {}).get("estado") in ("OK", "AVISO"), f"A9 estado {j.get('resultado')}")
        texto = re.sub(r"<svg.*?</svg>", "", html_fd.read_text(encoding="utf-8"), flags=re.S)
        # Aquí sí hay filas que pasan, con sus gráficos y sus textos: el estilo se mira también sobre ellos
        visible = re.sub(r"<style.*?</style>", "", texto, flags=re.S)
        comprobar(", y " not in visible, "A9 el informe con desviaciones no une dos partes con «, y»")
        comprobar(" sino " not in visible, "A9 el informe con desviaciones no usa «sino»")
        comprobar("—" not in visible and "–" not in visible, "A9 el informe con desviaciones no lleva raya ni semirraya")
        # Tabla de la pareja agosto-septiembre: cada año con su F (agosto) y su D (septiembre)
        anios = {}
        for _, filas in tablas_html(texto, []):
            for f in filas:
                if f[0] in ("2023", "2024", "2025", "2026") and "F" in f and "D" in f:
                    anios[f[0]] = f
        comprobar(sorted(anios) == ["2023", "2024", "2025", "2026"],
                  f"A9 la tabla de la pareja agosto-septiembre lleva F y D en cada año: {sorted(anios)}")
        # Toda tabla con real y presupuesto lleva su columna «F o D»
        for cab, _ in tablas_html(texto, []):
            if any(c.startswith("Real") for c in cab) and any(c.startswith("Presupuesto") for c in cab):
                comprobar("F o D" in cab, f"A9 una tabla con real y presupuesto sin su columna F o D: {cab}")
        # Recuento por mes del umbral, partido en F y D
        t = tablas_html(texto, ["Mes", "Pasan", "F", "D"])
        comprobar(bool(t), "A9 la tabla de las filas que pasan el umbral por mes lleva sus columnas F y D")
        if t:
            cab, filas = t[0]
            por_mes = {f[0]: f for f in filas}
            ago, sep = por_mes.get("agosto de 2023"), por_mes.get("septiembre de 2023")
            comprobar(ago is not None and ago[cab.index("F")] == "1" and ago[cab.index("D")] == "0",
                      f"A9 agosto de 2023: 1 F y 0 D: {ago}")
            comprobar(sep is not None and sep[cab.index("F")] == "0" and sep[cab.index("D")] == "1",
                      f"A9 septiembre de 2023: 0 F y 1 D: {sep}")
            comprobar(len(filas) == 46, f"A9 la tabla por mes lleva los 46 meses cerrados: {len(filas)}")
        # Meses que pasa cada combinación, partidos en F y D
        t = tablas_html(texto, ["Combinación", "Meses que pasa", "F", "D"])
        comprobar(bool(t), "A9 la tabla de los meses que pasa cada combinación lleva sus columnas F y D")
        if t:
            cab, filas = t[0]
            mant = [f for f in filas if f[0].startswith("MANT 622")]
            comprobar(bool(mant) and mant[0][cab.index("F")] == "4" and mant[0][cab.index("D")] == "4",
                      f"A9 MANT 622 pasa 4 meses F y 4 D: {mant}")
        # Ejecución por centro y año, con su F o su D
        t = tablas_html(texto, ["Centro", "Año", "Ejecución (%)", "F o D"])
        comprobar(bool(t), "A9 la ejecución por centro y año lleva su columna F o D")
        if t:
            cab, filas = t[0]
            mant = [f for f in filas if f[0].startswith("MANT") and f[1] == "2023"]
            trit = [f for f in filas if f[0].startswith("TRIT") and f[1] == "2023"]
            comprobar(bool(mant) and mant[0][cab.index("F o D")] == "D", f"A9 MANT 2023 ejecuta por encima: D: {mant}")
            comprobar(bool(trit) and trit[0][cab.index("F o D")] == "sin desviación",
                      f"A9 TRIT 2023 ejecuta el 100 %: sin desviación: {trit}")
        eje = j.get("ejecucion", {}).get("palabra_por_centro", {})
        comprobar(eje.get("MANT", {}).get("2023") == "desfavorable", f"A9 la palabra de la ejecución en el JSON: {eje}")
        # Toneladas reales frente a presupuestadas: por debajo es D
        t = tablas_html(texto, ["Centro", "Reales sobre presupuestadas (%)", "F o D"])
        comprobar(bool(t) and any(f[0].startswith("MANT") and f[t[0][0].index("F o D")] == "D" for f in t[0][1]),
                  "A9 la tabla de las toneladas lleva su F o D, y MANT queda en D")
        ton = j.get("toneladas", {}).get("por_centro", {}).get("MANT", {})
        comprobar(ton.get("palabra") == "desfavorable", f"A9 la palabra de las toneladas en el JSON: {ton}")
        hal = {x["id"]: x["texto"] for x in j.get("hallazgos", [])}
        comprobar("desfavorable" in hal.get("H-08", ""), f"A9 H-08, toneladas, con su palabra: {hal.get('H-08')}")
        # Recuentos partidos en los textos
        comprobar("4 favorables y 4 desfavorables" in hal.get("H-05", ""),
                  f"A9 H-05, las filas que pasan el umbral, partidas: {hal.get('H-05')}")
        comprobar("favorables" in j.get("resultado", {}).get("resumen", ""),
                  f"A9 el resumen del resultado, partido: {j.get('resultado', {}).get('resumen')}")
        h07 = hal.get("H-07", "")
        comprobar(bool(re.search(r"−10\.000,00 €[^;.]*favorable", h07)) and
                  bool(re.search(r"12\.000,00 €[^;.]*desfavorable", h07)),
                  f"A9 H-07, la pareja de MANT 622, con la palabra de agosto y de septiembre: {h07}")
        # Reparto por mes y por combinación en el JSON
        um = j.get("umbral", {})
        pm = {x["mes"]: x for x in um.get("por_mes", [])}
        comprobar(pm.get("2023-08", {}).get("favorables") == 1 and pm.get("2023-09", {}).get("desfavorables") == 1,
                  f"A9 umbral por mes, partido en el JSON: {pm.get('2023-08')}")
        sig = j.get("para_pasos_siguientes", {})
        comprobar(all("favorables" in x and "desfavorables" in x for x in sig.get("filas_umbral_por_mes", [{}])),
                  "A9 filas_umbral_por_mes lleva favorables y desfavorables")
        comprobar(all("favorables" in x and "desfavorables" in x for x in sig.get("meses_por_combinacion", [{}])),
                  "A9 meses_por_combinacion lleva favorables y desfavorables")
        # «Lo esperable»: las filas que comparan con el presupuesto, partidas
        esp = {f["fila"]: f for f in j.get("lo_esperable", {}).get("filas", [])}
        for fila in ("desviación mensual de un centro y una cuenta", "desviaciones que pasan del umbral en un mes",
                     "ejecución del presupuesto"):
            comprobar(esp.get(fila, {}).get("f_y_d") is not None, f"A9 «{fila}» lleva su F y su D: {esp.get(fila)}")
        zona = {z["fila"]: z["cifra"] for z in j.get("lo_esperable", {}).get("zona_gris", [])}
        cifra = zona.get("desviación mensual de un centro y una cuenta", "")
        comprobar("4 favorables y 4 desfavorables" in cifra, f"A9 la zona gris de la desviación, partida: {cifra}")
        comprobar(bool(tablas_html(texto, ["Fila", "Resultado", "F y D"])),
                  "A9 la tabla de «Lo esperable» lleva su columna F y D")

        # --- A10 · Reglas de negocio §6 (1.12), «Redondeo y decimales»: lo que se enseña lleva sus decimales, el JSON ninguno
        # perdido. Euros con 2 decimales, porcentajes con 1 y toneladas sin decimales, en el texto del HTML.
        visible = re.sub(r"<[^>]+>", " ", re.sub(r"<(svg|style).*?</\1>", "", html_fd.read_text(encoding="utf-8"), flags=re.S))
        # Los parámetros usados traen los umbrales y rangos tal como los escriben las reglas, no cifras medidas
        visible = visible.rpartition("Parámetros usados")[0] or visible
        for e_ in m.ESPERABLE.values():     # la fuente de cada fila cita el rango de las reglas, no una cifra medida
            visible = visible.replace(e_.get("fuente", "@@"), "")
        euros_ = re.findall(r"(?<![\d.,])\d{1,3}(?:\.\d{3})*(?:,\d+)?(?= €)|(?<![\d.,])\d+(?:,\d+)?(?= €)", visible)
        mal_e = sorted({x for x in euros_ if not re.search(r",\d{2}$", x)})[:6]
        comprobar(bool(euros_) and not mal_e, f"A10 los euros del HTML llevan 2 decimales; sin ellos: {mal_e}")
        pcts = re.findall(r"(?<![\d.,])\d{1,3}(?:\.\d{3})*,\d+(?= %)", visible)
        mal_p = sorted({x for x in pcts if not re.search(r",\d$", x)})[:6]
        comprobar(bool(pcts) and not mal_p, f"A10 los porcentajes del HTML llevan 1 decimal; con otro: {mal_p}")
        tons = re.findall(r"(?<![\d.,])\d{1,3}(?:\.\d{3})*,\d+(?= t\b)", visible)
        comprobar(not tons, f"A10 las toneladas del HTML van sin decimales: {tons[:6]}")
        # El JSON guarda la cifra entera: el porcentaje de un centro no está redondeado a 1 decimal
        rep_ = j["reparto"]
        enteras = [c["pct_real_total"] for c in rep_["por_centro"] if c["real"]]
        comprobar(all(abs(c["pct_real_total"] - 100 * c["real"] / rep_["real_total"]) < 1e-9 for c in rep_["por_centro"])
                  and any(abs(x * 10 - round(x * 10)) > 1e-6 for x in enteras),
                  f"A10 el JSON guarda los porcentajes sin redondear: {enteras[:4]}")

    # --- A11 · Reglas de negocio §7 (1.17), CP-005: la 607 entra en aprovisionamientos, con la 602 ----------------------------
    # Rojo: sin la 607 en la clase, el peso de aprovisionamientos sería solo el de la 602 y la 607 quedaría «sin clase»
    # (y CP-005 abierta). Control que no debe disparar: una cuenta que de verdad no está en ninguna clase (la 699) sigue
    # saliendo sin clase.
    base = tabla_pequena(pd)
    extra = []
    for cuenta, importe in (("602", 100.0), ("607", 50.0), ("699", 7.0)):
        for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS"):
            cerrado = mes <= pd.Timestamp("2026-10-01")
            extra.append({"centro_coste": "TRIT", "cuenta": cuenta, "mes": mes, "presupuesto": importe,
                          "real": importe if cerrado else None, "mes_cerrado": bool(cerrado), "clase_centro": "principal",
                          "medida_actividad": "toneladas_tratadas", "naturaleza": "gasto", "comportamiento": "fijo",
                          "flexibiliza": False, "toneladas_reales": 90.0 if cerrado else None,
                          "toneladas_presupuestadas": 100.0})
    t11 = pd.concat([base, pd.DataFrame(extra).assign(mes=lambda d: d["mes"].astype("datetime64[us]"))], ignore_index=True)
    for k in (False, True):
        ruta_11 = TMP / f"cp005_{k}.parquet"
        (t11 if k else t11[t11["cuenta"] != "699"]).to_parquet(ruta_11, index=False)
        json_11, html_11 = TMP / f"cp005_{k}.json", TMP / f"cp005_{k}.html"
        m.ejecutar(ruta_11, json_11, html_11, entradas_extra=[], ruta_calidad=None, ruta_correccion=None, ruta_reglas=None)
        j11 = json.loads(json_11.read_text(encoding="utf-8"))
        med = j11["lo_esperable"]["filas"][1]["medida"]
        cer = (t11 if k else t11[t11["cuenta"] != "699"])
        cer = cer[cer["mes_cerrado"] & (cer["clase_centro"] != "division_solar")]
        total_11 = float(cer["real"].sum())
        apro = float(cer.loc[cer["cuenta"].isin(["602", "607"]), "real"].sum())
        clase_apro = next(x for x in med["clases"] if x["clase"] == "aprovisionamientos")
        comprobar(abs(clase_apro["pct"] - 100 * apro / total_11) < 1e-9,
                  f"A11 aprovisionamientos pesa la 602 y la 607 juntas ({100 * apro / total_11}): {clase_apro['pct']}")
        sin_clase = [x["cuenta"] for x in med["cuentas_sin_clase"]]
        comprobar(sin_clase == (["699"] if k else []), f"A11 cuentas sin clase (con la 699: {k}): {sin_clase}")
        ids = [p["id"] for p in j11["pendientes"]]
        comprobar(("CP-005" in ids) == k, f"A11 CP-005 solo queda abierta si hay una cuenta sin clase (con la 699: {k}): {ids}")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre los datos reales (solo con --datos)
# =====================================================================================================================

def parte_b():
    """Rehace con numpy, sin pandas, las filas que pasan el umbral de D1 y las compara con el JSON del script."""
    import numpy as np
    import pyarrow.parquet as pq

    # Huellas de las cuatro entradas, frente a las de la petición del paso
    for nombre, esperada in HUELLAS_ENTRADA.items():
        h = hashlib.sha256((PROCESSED / nombre).read_bytes()).hexdigest()
        comprobar(h == esperada, f"B la huella de {nombre} tiene que ser la de la petición")

    ruta_json = CASO / "informes" / "analisis-exploratorio__real_presupuesto_mes.json"
    ruta_html = CASO / "informes" / "analisis-exploratorio__real_presupuesto_mes.html"
    comprobar(ruta_json.exists() and ruta_html.exists(), "B el script tiene que dejar el JSON y el HTML")
    if not ruta_json.exists():
        return
    j = json.loads(ruta_json.read_text(encoding="utf-8"))
    comprobar(j.get("fecha_datos") == "2026-10-31", "B fecha_datos tiene que ser 2026-10-31")
    for e in j.get("entradas", []):
        nombre = Path(e["ruta"]).name
        if nombre in HUELLAS_ENTRADA:
            comprobar(e["sha256"] == HUELLAS_ENTRADA[nombre], f"B la huella de {nombre} en el JSON")

    # Vía 2 · numpy sobre la matriz de combinaciones por mes
    t = pq.read_table(PROCESSED / "real_presupuesto_mes.parquet",
                      columns=["centro_coste", "cuenta", "mes", "presupuesto", "real", "mes_cerrado"])
    centro = np.array(t.column("centro_coste").to_pylist(), dtype=object)
    cuenta = np.array(t.column("cuenta").to_pylist(), dtype=object)
    mes = np.array([f"{d.year:04d}-{d.month:02d}" for d in t.column("mes").to_pylist()], dtype=object)
    pres = np.array([np.nan if x is None else x for x in t.column("presupuesto").to_pylist()], dtype=float)
    real = np.array([np.nan if x is None else x for x in t.column("real").to_pylist()], dtype=float)
    cerrado = np.array(t.column("mes_cerrado").to_pylist(), dtype=bool)
    combo = np.array([f"{c}|{k}" for c, k in zip(centro, cuenta)], dtype=object)
    combos, i_combo = np.unique(combo[cerrado], return_inverse=True)
    meses, i_mes = np.unique(mes[cerrado], return_inverse=True)
    comprobar(len(combos) == 50 and len(meses) == 46, f"B 50 combinaciones y 46 meses: {len(combos)}, {len(meses)}")
    P = np.full((len(combos), len(meses)), np.nan)
    R = np.full((len(combos), len(meses)), np.nan)
    P[i_combo, i_mes] = pres[cerrado]
    R[i_combo, i_mes] = real[cerrado]
    con_pres = ~np.isnan(P) & (P != 0)
    pc = np.where(con_pres, np.round(P * 100), 0).astype(np.int64)
    rc = np.where(np.isnan(R), 0, np.round(R * 100)).astype(np.int64)
    d = np.abs(rc - pc)
    pasa = con_pres & (d * 100 > 5 * pc) & (d > 500000)
    por_mes = {m_: (int(pasa[:, k].sum()), int(con_pres[:, k].sum())) for k, m_ in enumerate(meses)}
    por_combo = {c: int(pasa[i, :].sum()) for i, c in enumerate(combos)}

    # Vía 1 · lo que dejó el script
    sig = j.get("para_pasos_siguientes", {})
    v1_mes = {x["mes"]: (x["pasan"], x["filas_con_presupuesto"]) for x in sig.get("filas_umbral_por_mes", [])}
    comprobar(v1_mes == por_mes, f"B filas que pasan por mes: las dos vías no coinciden "
                                 f"{[k for k in por_mes if v1_mes.get(k) != por_mes[k]][:5]}")
    v1_combo = {x["combinacion"]: x["meses_que_pasa"] for x in sig.get("meses_por_combinacion", [])}
    comprobar(v1_combo == por_combo, f"B meses que pasa cada combinación: las dos vías no coinciden "
                                     f"{[k for k in por_combo if v1_combo.get(k) != por_combo[k]][:5]}")
    total = j.get("umbral", {}).get("total", {})
    comprobar(total.get("pasan") == int(pasa.sum()) and total.get("filas_con_presupuesto") == int(con_pres.sum()),
              f"B total del umbral: JSON {total}, numpy {int(pasa.sum())} de {int(con_pres.sum())}")
    sin = j.get("poblacion", {}).get("sin_cerrar", {})
    comprobar(sin.get("filas") == int((~cerrado).sum()), f"B filas sin cerrar: {sin.get('filas')}")
    comprobar(abs(sin.get("presupuesto", 0) - float(np.nansum(pres[~cerrado]))) < 0.005,
              f"B presupuesto sin cerrar: {sin.get('presupuesto')}")


# =====================================================================================================================
# Ejecución
# =====================================================================================================================

if __name__ == "__main__":
    if not SCRIPT.exists():
        print("FALLA: no existe el script", SCRIPT)
        sys.exit(1)
    try:
        parte_a(cargar_modulo(SCRIPT))
        if CON_DATOS:
            parte_b()
    finally:
        if TMP.exists():
            shutil.rmtree(TMP)
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
