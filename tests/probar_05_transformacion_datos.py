"""Pruebas de scripts/05_transformacion_datos.py.

Parte A, siempre: pruebas con datos pequeños escritos aquí, en tests/tmp_transformacion/, que se crea y se borra. Cada
regla con condición tiene su caso que tiene que fallar: un nodo de centro sin regla, un suceso que no existe, un pedido
repetido en el maestro del cruce 3, una partida de balance o sin centro, un mes sin cerrar, una fila del área 15, un
real que no suma lo que sus partidas. Si la función lo deja pasar, la prueba sale en rojo.

Parte B, solo con --datos: la comprobación por otro camino sobre las salidas reales.
- Vía 1: lo que deja el script, data/processed/real_presupuesto_mes.parquet, hechos_pedidos.parquet y
  informes/transformacion-datos.json.
- Vía 2: las tablas corregidas de data/processed/<tabla>_corregido.parquet, leídas aquí, sin ningún merge: el
  presupuesto y el real por centro y mes con groupby, la clase D16 con un diccionario del suceso a su tipo y el pedido
  avisado con fechas de Python.
Compara además el JSON con la clave «transformacion» de tests/cifras_de_referencia.json, que copia las cifras de
control de la petición 09, y rehace con hashlib las huellas de las tablas de entrada y del Calendario.

Uso:
    python -W error tests/probar_05_transformacion_datos.py                  # parte A
    python -W error tests/probar_05_transformacion_datos.py --datos          # parte A y parte B
    python -W error tests/probar_05_transformacion_datos.py ruta.py          # parte A sobre otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import datetime as dt
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_transformacion"
PROCESSED = CASO / "data" / "processed"
ARGS = [a for a in sys.argv[1:] if a != "--datos"]
CON_DATOS = "--datos" in sys.argv[1:]
SCRIPT = Path(ARGS[0]).resolve() if ARGS else CASO / "scripts" / "05_transformacion_datos.py"

FALLOS = []
ANUAL = 1200000.0       # toneladas del año de D4, punto 3 (briefing)
PESO = 0.73             # el de los datos de datos_de_actividad(), escrito aquí para calcular lo esperado a mano


def casi(a, b, tol=1e-6):
    """True si dos números difieren menos que tol."""
    return abs(a - b) <= tol


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("transformacion_bajo_prueba", ruta)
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
# Parte A · pruebas con datos pequeños
# =====================================================================================================================

def datos_de_actividad(pd, agosto_trit=730.0, con_2026=True, sin_mes_moli=False, solar_fija=True):
    """Presupuesto y actividad pequeños: peso de agosto 0,73 en la planta, MOLI 0,9, FLOT 0,8 y EXPE 0,015 de TRIT.

    La división solar presupuesta 1.000 € al mes también en agosto: si entrase en el peso, saldría otro.
    """
    filas = []
    for anio in (2024, 2025):
        for mes in range(1, 13):
            f = pd.Timestamp(anio, mes, 1)
            filas += [("TRIT", "628", f, agosto_trit if mes == 8 else 1000.0),
                      ("MANT", "628", f, 730.0 if mes == 8 else 1000.0), ("TRIT", "602", f, 555.55)]
            if solar_fija:
                filas.append(("MONT", "628", f, 1000.0))
    hp = pd.DataFrame(filas, columns=["centro_coste", "cuenta", "mes", "importe"])
    act = []
    for anio in (2023, 2024, 2025):
        for mes in range(1, 13):
            f = pd.Timestamp(anio, mes, 1)
            act += [("TRIT", "toneladas_tratadas", f, 100000.0), ("MOLI", "toneladas_tratadas", f, 90000.0),
                    ("FLOT", "toneladas_tratadas", f, 80000.0), ("FLOT", "ley_cabeza", f, 50.0),
                    ("EXPE", "toneladas_concentrado", f, 1500.0)]
    if con_2026:
        act.append(("MOLI", "toneladas_tratadas", pd.Timestamp(2026, 1, 1), 999999.0))
    if sin_mes_moli:
        act = [a for a in act if not (a[0] == "MOLI" and a[2] == pd.Timestamp(2024, 5, 1))]
    return hp, pd.DataFrame(act, columns=["centro_coste", "medida", "mes", "cantidad"])


def parte_a_fuente():
    """Busca en el texto del script lo que no puede llevar: comprobaciones con el resultado puesto y cifras fijas."""
    # --- A11 · ninguna comprobación con su resultado puesto ni cifras observadas fijas -------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:coincide|hecho|clave_unica|iguales|huellas_iguales\w*|cuadra)"\s*:\s*True', fuente)
    puestas += re.findall(r'"resultado"\s*:\s*"pasa"', fuente)
    comprobar(not puestas, f"A11 el script no puede llevar comprobaciones con su resultado puesto: {puestas}")
    fijas = [x for x in ("11067", "11.067", "7380", "2336", "67993228", "71965509", "66245899", "4782", "1844",
                         "2826", "4247") if x in fuente]
    # Reglas 1.12: ninguna cifra de toneladas escrita a mano; el peso, el rendimiento y las toneladas se calculan
    viejas = [x for x in ("102293", "74766", "1496.9", "1094.08", "95245", "69614", "89008", "65056", "1117315",
                          "1044153", "17560") if x in fuente]
    comprobar(not viejas, f"A11 el script no puede llevar toneladas presupuestadas escritas a mano: {viejas}")
    comprobar(not fijas, f"A11 el script no puede llevar cifras observadas fijas: {fijas}")


def parte_a(m):
    """Prueba las funciones del script con datos pequeños escritos aquí."""
    TMP.mkdir(parents=True, exist_ok=True)
    pd = m.pd

    # --- A1 · Clase del centro: los tres nodos de las reglas y uno que no está, que para el script -----------------
    cc = pd.DataFrame({"centro_coste": ["TRIT", "EXPE", "MANT", "MONT", "GGSO"],
                       "nodo_jerarquia": ["Coureval/planta/produccion", "Coureval/planta/produccion",
                                          "Coureval/planta/servicios", "Coureval/solar/obras",
                                          "Coureval/solar/estructura"]})
    d = m.construir_dim_centro(cc)
    comprobar(d["clase_centro"].tolist() == ["principal", "principal", "auxiliar", "division_solar", "division_solar"],
              f"A1 clase de centro: {d['clase_centro'].tolist()}")
    medidas = d["medida_actividad"].tolist()
    comprobar(medidas[:3] == ["toneladas_tratadas", "toneladas_concentrado", "toneladas_tratadas"]
              and pd.isna(medidas[3]) and pd.isna(medidas[4]), f"A1 medida de actividad: {medidas}")
    raro = pd.DataFrame({"centro_coste": ["XXXX"], "nodo_jerarquia": ["Coureval/planta/almacen"]})
    comprobar(para(m, m.construir_dim_centro, raro), "A1 un nodo_jerarquia sin regla tiene que parar el script")

    # --- A2 · Cuentas que se flexibilizan: gasto variable y la 628; el ingreso variable no ------------------------
    cu = pd.DataFrame({"cuenta": ["602", "628", "640", "705", "213"],
                       "naturaleza": ["gasto", "gasto", "gasto", "ingreso", "balance"],
                       "comportamiento": ["variable", "semivariable", "fijo", "variable", None]})
    f = m.construir_dim_cuenta(cu)["flexibiliza"].tolist()
    comprobar(f == [True, True, False, False, False], f"A2 flexibiliza: {f}")

    # --- A3 · Clase D16: avería, mantenimiento, otro tipo y sin suceso; un suceso que no existe para -------------
    suc = pd.DataFrame({"id_suceso": ["1", "2", "3"], "tipo": ["avería", "mantenimiento", "incidencia ambiental"]})
    ped = pd.DataFrame({"pedido": ["A", "B", "C", "D"], "id_suceso": ["1", "2", "3", None],
                        "importe_pedido": [1.0, 2.0, 3.0, 4.0], "importe_recibido": [1.0, 2.0, 3.0, 4.0],
                        "importe_facturado": [1.0, 2.0, 3.0, 4.0]})
    clase, cruce = m.clase_d16_de_pedidos(ped, suc)
    comprobar(clase.tolist() == ["correctivo", "preventivo", "resto", "resto"], f"A3 clase D16: {clase.tolist()}")
    comprobar(cruce["filas_antes"] == cruce["filas_despues"] == 4, f"A3 el cruce 2 no cambia filas: {cruce}")
    huerfano = ped.assign(id_suceso=["1", "2", "3", "99"])
    comprobar(para(m, m.clase_d16_de_pedidos, huerfano, suc), "A3 un id_suceso sin parada tiene que dar SIN_REGLA y parar")

    # --- A4 · Pedido avisado: pedido el 31/03 y recibido el 02/04 sí; el 01/04 y el 20/04 no; sin recibir, vacío ----
    fp = pd.Series([dt.date(2026, 3, 31), dt.date(2026, 4, 1), dt.date(2026, 4, 1)])
    fr = pd.Series([dt.date(2026, 4, 2), dt.date(2026, 4, 20), None])
    av = m.calcular_avisado(fp, fr)
    comprobar(av.iloc[0] is True or av.iloc[0] == True, f"A4 pedido el 31/03, recibido el 02/04: {av.tolist()}")
    comprobar(bool(av.iloc[1] == False), f"A4 pedido y recibido en abril no está avisado: {av.tolist()}")
    comprobar(pd.isna(av.iloc[2]), f"A4 un pedido sin recibir deja avisado vacío: {av.tolist()}")

    # --- A5 · Cruce 3: un pedido repetido en el maestro hace crecer las filas y para --------------------------------
    partidas = pd.DataFrame({"id_apunte": ["1", "2", "3"], "pedido": ["A", "B", None], "importe": [10.0, 20.0, 5.0]})
    pedidos = pd.DataFrame({"pedido": ["A", "B"], "fecha_pedido": [dt.date(2026, 1, 1)] * 2,
                            "clase_d16": ["resto", "resto"], "avisado": pd.array([True, False], dtype="boolean")})
    bien = m.pedido_de_partidas(partidas, pedidos)[0]
    comprobar(len(bien) == 3 and pd.isna(bien["clase_d16"].iloc[2]), "A5 la partida sin pedido queda sin columnas de pedido")
    repetido = pd.concat([pedidos, pedidos.iloc[[0]]], ignore_index=True)
    try:
        m.pedido_de_partidas(partidas, repetido)
        comprobar(False, "A5 un pedido repetido en el maestro tiene que parar el cruce 3")
    except m.Parada as e:
        info = e.info or {}
        comprobar(info.get("hecho") is False and info.get("filas_despues", 0) > info.get("filas_antes", 0),
                  f"A5 el cruce 3 parado tiene que medir las filas que crecen: {info}")

    # --- A6 · Real y presupuesto: sin presupuesto, vacío; mes cerrado sin partidas, cero; sin cerrar, vacío;
    #          la partida de balance o sin centro no entra; las toneladas de agosto y de un mes normal --------------
    M = lambda s: pd.Timestamp(s)
    dcu = m.construir_dim_cuenta(cu)
    dcc = m.construir_dim_centro(cc)
    hp = pd.DataFrame({"centro_coste": ["TRIT", "TRIT", "EXPE", "TRIT"],
                       "cuenta": ["640", "640", "628", "628"],
                       "mes": [M("2026-08-01"), M("2026-09-01"), M("2026-09-01"), M("2026-11-01")],
                       "importe": [100.0, 50.0, 30.0, 70.0]})
    hpart = pd.DataFrame({"centro_coste": ["TRIT", "TRIT", "MANT", None, "TRIT"],
                          "cuenta": ["640", "602", "602", "640", "213"],
                          "mes": [M("2026-08-01"), M("2026-08-01"), M("2026-09-01"), M("2026-08-01"), M("2026-08-01")],
                          "importe": [90.25, 12.10, 7.00, 1000.0, 5000.0]})
    hact = pd.DataFrame({"centro_coste": ["TRIT", "TRIT", "EXPE"],
                         "medida": ["toneladas_tratadas", "toneladas_tratadas", "toneladas_concentrado"],
                         "mes": [M("2026-08-01"), M("2026-09-01"), M("2026-09-01")],
                         "cantidad": [70000.0, 100000.0, 1500.0]})
    cal = m.construir_calendario_mensual(pd.DataFrame({
        "inicio_mes": pd.to_datetime(["2026-08-01", "2026-09-01", "2026-11-01"]).astype("datetime64[us]"),
        "mes_cerrado": [True, True, False]}))
    hp_act, hact_act = datos_de_actividad(pd)
    actividad = m.calcular_actividad(hp_act, hact_act, dcc)
    rpm, cruces, control = m.construir_real_presupuesto(hp, hpart, dcu, dcc, hact, cal, actividad)
    fila = lambda c, cu_, mes: rpm.loc[(rpm["centro_coste"] == c) & (rpm["cuenta"] == cu_) & (rpm["mes"] == M(mes))]
    sin_pres = fila("TRIT", "602", "2026-08-01")
    comprobar(len(sin_pres) == 1 and pd.isna(sin_pres["presupuesto"].iloc[0]) and sin_pres["real"].iloc[0] == 12.10,
              f"A6 partidas sin presupuesto dejan el presupuesto vacío, no cero: {sin_pres.to_dict('records')}")
    cerrado = fila("TRIT", "640", "2026-09-01")
    comprobar(len(cerrado) == 1 and cerrado["real"].iloc[0] == 0, f"A6 mes cerrado sin partidas, real cero: {cerrado.to_dict('records')}")
    abierto = fila("TRIT", "628", "2026-11-01")
    comprobar(len(abierto) == 1 and pd.isna(abierto["real"].iloc[0]) and pd.isna(abierto["toneladas_reales"].iloc[0]),
              f"A6 mes sin cerrar, real y toneladas vacíos: {abierto.to_dict('records')}")
    comprobar(fila("TRIT", "213", "2026-08-01").empty and round(rpm["real"].sum(), 2) == 109.35,
              f"A6 una partida de balance o sin centro no entra en el real: {rpm['real'].sum()}")
    agosto = fila("TRIT", "640", "2026-08-01")
    normal_trit = ANUAL / (11 + PESO)          # cálculo propio de la prueba, sin pasar por el script
    comprobar(len(agosto) == 1 and casi(agosto["toneladas_presupuestadas"].iloc[0], normal_trit * PESO)
              and agosto["toneladas_reales"].iloc[0] == 70000.0, f"A6 agosto en trituración: {agosto.to_dict('records')}")
    comprobar(casi(abierto["toneladas_presupuestadas"].iloc[0], normal_trit), "A6 un mes normal en trituración")
    expe = fila("EXPE", "628", "2026-09-01")
    comprobar(len(expe) == 1 and casi(expe["toneladas_presupuestadas"].iloc[0], ANUAL * 0.015 / (11 + PESO))
              and expe["toneladas_reales"].iloc[0] == 1500.0, f"A6 un mes normal en expedición: {expe.to_dict('records')}")
    comprobar(casi(m.toneladas_presupuestadas(pd.Series(["toneladas_concentrado"]), pd.Series([M("2025-08-01")]),
                                              pd.Series(["EXPE"]), actividad).iloc[0], ANUAL * 0.015 / (11 + PESO) * PESO),
              "A6 agosto en expedición")
    # Reglas 1.8 (28/11/2026): molienda y flotación con su propio rendimiento; trituración y los auxiliares, 1,2 millones
    ton = m.toneladas_presupuestadas(
        pd.Series(["toneladas_tratadas"] * 6),
        pd.Series([M("2026-09-01"), M("2026-08-01"), M("2026-09-01"), M("2026-08-01"), M("2026-09-01"), M("2026-09-01")]),
        pd.Series(["MOLI", "MOLI", "FLOT", "FLOT", "TRIT", "MANT"]), actividad).tolist()
    n = lambda r: ANUAL * r / (11 + PESO)
    esperado = [n(0.9), n(0.9) * PESO, n(0.8), n(0.8) * PESO, n(1.0), n(1.0)]
    comprobar(all(casi(a, b) for a, b in zip(ton, esperado)),
              f"A6 molienda y flotación con su rendimiento; trituración y los auxiliares con 1,2 millones: {ton}")
    mant = fila("MANT", "602", "2026-09-01")
    comprobar(len(mant) == 1 and mant["toneladas_reales"].iloc[0] == 100000.0,
              f"A6 un auxiliar toma las toneladas de trituración: {mant.to_dict('records')}")
    comprobar([c["orden"] for c in cruces] == [4, 5, 6, 7] and all(c["hecho"] for c in cruces),
              f"A6 los cruces 4 a 7 hechos y en su orden: {[(c['orden'], c['hecho']) for c in cruces]}")
    comprobar(len(rpm) == 6, f"A6 seis combinaciones por los dos lados: {len(rpm)}")

    # --- A7 · Si el real no suma lo que sus partidas, el script para ---------------------------------------------
    roto = rpm.copy()
    roto.loc[roto.index[0], "real"] = (roto["real"].iloc[0] if pd.notna(roto["real"].iloc[0]) else 0) + 0.01
    comprobar(para(m, m.comprobar_cuadre_real, roto, control), "A7 un real que no suma lo que sus partidas tiene que parar")
    comprobar(not para(m, m.comprobar_cuadre_real, rpm, control), "A7 el real que cuadra no para")

    # --- A8 · Amortización: el área 15 no entra en la contable; el área 1 no entra en la fiscal ------------------
    am = pd.DataFrame({"id_amortizacion": ["1", "2", "3"], "activo": ["A", "A", "A"],
                       "periodo": [dt.date(2025, 11, 1), dt.date(2025, 12, 1), dt.date(2025, 12, 1)],
                       "area_amortizacion": ["1", "1", "15"], "dotacion": [10.0, 10.0, 25.0],
                       "acumulada": [10.0, 20.0, 25.0]})
    contable, fiscal = m.separar_amortizacion(am)
    comprobar(contable["area_amortizacion"].tolist() == ["1", "1"] and "mes" in contable.columns,
              f"A8 una fila del área 15 no entra en la contable: {contable['area_amortizacion'].tolist()}")
    comprobar(fiscal["area_amortizacion"].tolist() == ["15"] and fiscal["anio"].tolist() == [2025],
              f"A8 la fiscal con su año: {fiscal.to_dict('records')}")
    otra = am.assign(area_amortizacion=["1", "15", "7"])
    comprobar(para(m, m.separar_amortizacion, otra), "A8 un área que no es la 1 ni la 15 tiene que parar")

    # --- A9 · Importes con más de dos decimales: no se pasan a céntimos en silencio -----------------------------
    comprobar(m.en_centimos(pd.Series([1.10, 2.25, None])).tolist()[:2] == [110, 225], "A9 céntimos enteros")
    comprobar(para(m, m.en_centimos, pd.Series([1.001])), "A9 un importe con tres decimales tiene que parar")

    # --- A10 · Registro de transformaciones: la primera vez añade la ficha; sin cambiar la regla, no ---------------
    reg = TMP / "registro.md"
    reg.write_text("# Registro\n\n## R-003 · Una ficha anterior\n\ntexto\n", encoding="utf-8")
    ficha = {"clave": "prueba", "regla": {"a": 1}, "titulo": "Una regla de prueba",
             "campos": [f"campo {i}" for i in range(1, 10)]}
    primera = m.escribir_fichas(reg, [ficha])
    segunda = m.escribir_fichas(reg, [ficha])
    texto = reg.read_text(encoding="utf-8")
    comprobar(primera == ["R-004"] and segunda == [] and texto.count("## R-004") == 1,
              f"A10 una ficha nueva la primera vez y ninguna al repetir: {primera}, {segunda}")
    cambiada = m.escribir_fichas(reg, [{**ficha, "regla": {"a": 2}}])
    comprobar(cambiada == ["R-005"], f"A10 una regla que cambia añade una ficha nueva: {cambiada}")

    # --- A12 · Actividad presupuestada con los datos (reglas 1.12): peso de agosto, rendimientos y toneladas ---------
    cc12 = pd.DataFrame({"centro_coste": ["TRIT", "MANT", "MONT"],
                         "nodo_jerarquia": ["Coureval/planta/produccion", "Coureval/planta/servicios",
                                            "Coureval/solar/obras"]})
    dcc12 = m.construir_dim_centro(cc12)
    hp12, ha12 = datos_de_actividad(pd)
    a = m.calcular_actividad(hp12, ha12, dcc12)
    comprobar(casi(a["peso_agosto"], 0.73, 1e-12),
              f"A12 el peso de agosto sale de la planta, sin la división solar: {a['peso_agosto']}")
    t_ = a["toneladas"]
    comprobar(casi(t_["MOLI"]["normal"], ANUAL * 0.9 / 11.73) and casi(t_["EXPE"]["agosto"], ANUAL * 0.015 / 11.73 * 0.73)
              and casi(t_["TRIT"]["normal"], ANUAL / 11.73), f"A12 un mes normal y agosto por centro: {t_}")
    comprobar(all(casi(11 * v["normal"] + v["agosto"], v["anual"]) and casi(v["anual"], ANUAL * a["rendimiento"][c])
                  for c, v in t_.items()), "A12 el año sumado da 1,2 millones por el rendimiento de cada centro")
    comprobar(casi(a["rendimiento"]["MOLI"], 0.9, 1e-12) and casi(a["rendimiento"]["EXPE"], 0.015, 1e-12),
              f"A12 el rendimiento usa solo 2023 a 2025 y solo la medida del centro: {a['rendimiento']}")
    # Con la división solar dentro, el peso sería otro: el caso que un peso de agosto con la solar no distinguía
    p628 = hp12.loc[hp12["cuenta"].eq("628")]
    ag = p628["mes"].dt.month.eq(8)
    peso_con_solar = 11 * p628.loc[ag, "importe"].sum() / p628.loc[~ag, "importe"].sum()
    comprobar(not casi(peso_con_solar, 0.73, 1e-3), f"A12 el caso es útil: con la solar dentro el peso sería {peso_con_solar}")
    # Un mes normal con otro peso: el perfil no es igual en todos los meses y el script para
    raro = hp12.copy()
    marca = (raro["centro_coste"] == "TRIT") & (raro["cuenta"] == "628") & (raro["mes"] == pd.Timestamp(2025, 3, 1))
    raro.loc[marca, "importe"] = 1100.0
    comprobar(para(m, m.calcular_actividad, raro, ha12, dcc12), "A12 un mes normal con otro peso tiene que parar el script")
    comprobar(para(m, m.calcular_actividad, hp12, datos_de_actividad(pd, sin_mes_moli=True)[1], dcc12),
              "A12 un mes de 2023 a 2025 sin toneladas reales en un centro tiene que parar el script")



# =====================================================================================================================
# Parte B · comprobación por otro camino sobre las salidas reales (solo con --datos)
# =====================================================================================================================

def leer(nombre, columnas=None):
    """Lee un Parquet de data/processed/ como lista de diccionarios, con pyarrow."""
    import pyarrow.parquet as pq
    return pq.read_table(PROCESSED / nombre, columns=columnas).to_pylist()


def parte_b():
    """Rehace por otro camino las cifras de la transformación y las compara con el JSON y con las de referencia."""
    import pandas as pd
    ruta_json = CASO / "informes" / "transformacion-datos.json"
    ruta_md = CASO / "informes" / "transformacion-datos.md"
    comprobar(ruta_json.exists() and ruta_md.exists(), "B el script tiene que dejar el JSON y el informe")
    if not ruta_json.exists():
        return
    r = json.loads(ruta_json.read_text(encoding="utf-8"))
    referencia = json.loads((CASO / "tests" / "cifras_de_referencia.json").read_text(encoding="utf-8"))
    comprobar("transformacion" in referencia, "B cifras_de_referencia.json tiene que traer la clave transformacion")
    ref = referencia.get("transformacion", {})

    # Bloque común
    comprobar(r.get("fecha_datos") == "2026-10-31", "B fecha_datos tiene que ser 2026-10-31")
    comprobar(r.get("resultado", {}).get("estado") == "OK", f"B estado {r.get('resultado', {}).get('estado')}")
    comprobar(r.get("particion") is None and r.get("pendiente_modelo") == [], "B sin modelo: particion null y lista vacía")
    comprobar(len(r.get("cruces", [])) == 7 and [c["orden"] for c in r["cruces"]] == list(range(1, 8)),
              "B los siete cruces, en su orden")
    comprobar(all(v["resultado"] == "pasa" for v in r.get("validaciones", [])) and r.get("validaciones"),
              "B todas las validaciones pasan")

    # Cifras de control de la petición frente al JSON, clave a clave
    controles = r.get("controles", {})
    for clave, esperado in ref.get("controles", {}).items():
        comprobar(controles.get(clave) == esperado, f"B control {clave}: JSON {controles.get(clave)}, petición {esperado}")

    # Salidas: las 23, con sus filas y su huella
    salidas = {s["tabla"]: s for s in r.get("salidas", [])}
    comprobar(sorted(salidas) == sorted(ref.get("tablas_salida", [])), f"B las 23 tablas de salida: {sorted(salidas)}")
    for t, s in salidas.items():
        ruta = CASO / s["ruta"]
        h = hashlib.sha256(ruta.read_bytes()).hexdigest() if ruta.exists() else None
        comprobar(h == s["sha256"], f"B la huella de {t} tiene que ser la del JSON")
        comprobar(bool(s.get("que_es_una_fila")), f"B {t} dice qué es una fila")

    # Exclusiones: las mismas filas e importe que el diseño del modelo
    modelado = {e["id"]: e for e in json.loads((CASO / "informes" / "modelado-datos.json").read_text(encoding="utf-8"))["exclusiones"]}
    for e in r.get("exclusiones", []):
        d = modelado.get(e["id"], {})
        comprobar(e.get("filas") == d.get("filas") and e.get("importe") == d.get("importe"),
                  f"B exclusión {e['id']}: {e.get('filas')} y {e.get('importe')} frente a {d.get('filas')} y {d.get('importe')}")
    comprobar(len(r.get("exclusiones", [])) == 10, "B diez clases de exclusión")

    # Vía 2 · presupuesto y real por centro y mes, con groupby sobre las tablas corregidas, sin merge
    cu = pd.read_parquet(PROCESSED / "cuentas_corregido.parquet")
    gasto = set(cu.loc[cu["naturaleza"] == "gasto", "cuenta"])
    pr = pd.read_parquet(PROCESSED / "presupuesto_corregido.parquet")
    pr["cent"] = (pr["importe"] * 100).round().astype("int64")
    pres2 = pr.groupby(["centro_coste", pr["ejercicio"].astype(int), pr["periodo"].astype(int)])["cent"].sum()
    ex = pd.read_parquet(PROCESSED / "extracto_sap_corregido.parquet")
    ex = ex.loc[ex["centro_coste"].notna() & ex["cuenta"].isin(gasto)].copy()
    fc = pd.to_datetime(ex["fecha_contabilizacion"].astype("object"))
    ex = ex.loc[(fc >= "2023-01-01") & (fc <= "2026-10-31")]
    fc = fc.loc[ex.index]
    ex["cent"] = (ex["importe"] * 100).round().astype("int64")
    real2 = ex.groupby(["centro_coste", fc.dt.year, fc.dt.month])["cent"].sum()
    # Vía 1 · lo que dejó el script
    rpm = pd.read_parquet(PROCESSED / "real_presupuesto_mes.parquet")
    rpm["anio"], rpm["m"] = rpm["mes"].dt.year, rpm["mes"].dt.month
    rpm["pc"] = (rpm["presupuesto"] * 100).round().astype("Int64")
    rpm["rc"] = (rpm["real"] * 100).round().astype("Int64")
    pres1 = rpm.groupby(["centro_coste", "anio", "m"])["pc"].sum()
    real1 = rpm.loc[rpm["mes_cerrado"]].groupby(["centro_coste", "anio", "m"])["rc"].sum()
    pres1 = {k: int(v) for k, v in pres1.items() if k in set(pres2.index) or v != 0}
    comprobar(pres1 == {k: int(v) for k, v in pres2.items()}, "B presupuesto por centro y mes: las dos vías no coinciden")
    claves = set(real1.index) | set(real2.index)
    distintas = [k for k in claves if int(real1.get(k, 0)) != int(real2.get(k, 0))]
    comprobar(not distintas, f"B real por centro y mes: las dos vías no coinciden en {sorted(distintas)[:5]}")
    comprobar(rpm.loc[~rpm["mes_cerrado"], "real"].isna().all(), "B el real de los meses sin cerrar queda vacío")
    comprobar(rpm.duplicated(["centro_coste", "cuenta", "mes"]).sum() == 0, "B la clave de real_presupuesto_mes no se repite")

    # Vía 2 · clase D16 y avisado con Python puro sobre las tablas corregidas
    tipo = {s["id_suceso"]: s["tipo"] for s in leer("sucesos_mantenimiento_corregido.parquet", ["id_suceso", "tipo"])}
    clases, avisos = {}, {}
    for p in leer("pedidos_corregido.parquet", ["id_suceso", "fecha_pedido", "fecha_recepcion"]):
        t = tipo.get(p["id_suceso"]) if p["id_suceso"] is not None else None
        c = "correctivo" if t == "avería" else "preventivo" if t == "mantenimiento" else "resto"
        clases[c] = clases.get(c, 0) + 1
        r_ = p["fecha_recepcion"]
        a = None if r_ is None else p["fecha_pedido"] < dt.date(r_.year, r_.month, 1)
        avisos[a] = avisos.get(a, 0) + 1
    hp = pd.read_parquet(PROCESSED / "hechos_pedidos.parquet")
    clases1 = hp["clase_d16"].value_counts().to_dict()
    avisos1 = {True: int((hp["avisado"] == True).sum()), False: int((hp["avisado"] == False).sum()),
               None: int(hp["avisado"].isna().sum())}
    comprobar(clases1 == clases, f"B clase D16: script {clases1}, segunda vía {clases}")
    comprobar(avisos1 == avisos, f"B avisado: script {avisos1}, segunda vía {avisos}")
    comprobar(clases == ref.get("controles", {}).get("pedidos_por_clase"), f"B clase D16 frente a la petición: {clases}")
    comprobar([avisos.get(True), avisos.get(False), avisos.get(None)] ==
              [ref.get("controles", {}).get(k) for k in ("pedidos_avisados", "pedidos_sin_avisar", "pedidos_sin_recibir")],
              f"B avisado frente a la petición: {avisos}")

    # Huellas de las entradas y del Calendario, rehechas con hashlib
    correccion = json.loads((CASO / "informes" / "correccion-datos.json").read_text(encoding="utf-8"))
    for s in correccion["salidas"]:
        comprobar(hashlib.sha256((CASO / s["ruta"]).read_bytes()).hexdigest() == s["sha256"],
                  f"B la huella de {s['tabla']} tiene que ser la de la corrección")
    comprobar(hashlib.sha256((PROCESSED / "calendario.parquet").read_bytes()).hexdigest() == ref.get("calendario_sha256"),
              "B la huella del Calendario tiene que ser la de la petición")

    # Toneladas presupuestadas (reglas 1.12). Vía 2: con Decimal, desde las tablas corregidas y sin el script.
    from decimal import Decimal
    cen = pd.read_parquet(PROCESSED / "centros_coste_corregido.parquet")
    planta = set(cen.loc[~cen["nodo_jerarquia"].str.startswith("Coureval/solar/"), "centro_coste"])
    e628 = pr.loc[pr["cuenta"].eq("628") & pr["centro_coste"].isin(planta)]
    suma = {}
    for fila_ in e628.itertuples():
        clave_ = (int(fila_.ejercicio), int(fila_.periodo))
        suma[clave_] = suma.get(clave_, 0) + int(fila_.cent)
    ag_ = sum(v for (a_, m_), v in suma.items() if m_ == 8)
    no_ag = sum(v for (a_, m_), v in suma.items() if m_ != 8)
    peso2 = Decimal(11 * ag_) / Decimal(no_ag)
    act2 = pd.read_parquet(PROCESSED / "actividad_corregido.parquet")
    act2["anio"] = pd.to_datetime(act2["periodo"].astype("object")).dt.year
    act2 = act2.loc[act2["anio"].between(2023, 2025)]
    tot = {c_: sum(Decimal(str(x)) for x in act2.loc[act2["centro_coste"].eq(c_) & act2["medida"].eq(med), "cantidad"])
           for c_, med in (("TRIT", "toneladas_tratadas"), ("MOLI", "toneladas_tratadas"),
                           ("FLOT", "toneladas_tratadas"), ("EXPE", "toneladas_concentrado"))}
    esperado = ref.get("toneladas_presupuestadas", {})
    comprobar(abs(float(peso2) - esperado.get("peso_agosto", -1)) < 1e-12, f"B peso de agosto por Decimal: {peso2}")
    for c_, (normal_ref, agosto_ref) in esperado.get("mes_normal_y_agosto", {}).items():
        normal2 = Decimal(1200000) * tot[c_] / tot["TRIT"] / (11 + peso2)
        fila_n = rpm.loc[rpm["centro_coste"].eq(c_) & rpm["mes"].eq(pd.Timestamp("2025-03-01")), "toneladas_presupuestadas"]
        fila_a = rpm.loc[rpm["centro_coste"].eq(c_) & rpm["mes"].eq(pd.Timestamp("2025-08-01")), "toneladas_presupuestadas"]
        comprobar(len(fila_n) > 0 and abs(float(normal2) - float(fila_n.iloc[0])) < 1e-6
                  and abs(float(normal2 * peso2) - float(fila_a.iloc[0])) < 1e-6,
                  f"B toneladas de {c_}: la tabla y el cálculo con Decimal no coinciden")
        comprobar(round(float(fila_n.iloc[0]), 4) == normal_ref and round(float(fila_a.iloc[0]), 4) == agosto_ref,
                  f"B toneladas de {c_} frente a las medidas con Decimal: {fila_n.iloc[0]}, {fila_a.iloc[0]}")
    por_centro_mes = rpm.dropna(subset=["toneladas_presupuestadas"]).groupby(["centro_coste", "mes"])["toneladas_presupuestadas"].nunique()
    comprobar((por_centro_mes == 1).all(), "B una sola cifra de toneladas presupuestadas por centro y mes")

    # Registro: las cuatro fichas, una vez cada una
    registro = (CASO / "docs" / "modelo" / "registro-transformaciones.md").read_text(encoding="utf-8")
    for n in ("R-004", "R-005", "R-006", "R-007"):
        comprobar(registro.count(f"## {n} ·") == 1, f"B la ficha {n} tiene que estar una vez en el registro")

    # Informe: «Datos personales» y ninguna «, y»
    md = ruta_md.read_text(encoding="utf-8")
    comprobar("## Datos personales" in md, "B el informe lleva el apartado Datos personales")
    comprobar(", y " not in md, "B el informe no puede unir dos partes con «, y»")
    nuevas = registro.split("## R-004", 1)[-1] if "## R-004" in registro else ""
    comprobar(", y " not in nuevas, "B las fichas nuevas no pueden unir dos partes con «, y»")


# =====================================================================================================================
# Ejecución
# =====================================================================================================================

if __name__ == "__main__":
    if not SCRIPT.exists():
        print("FALLA: no existe el script", SCRIPT)
        sys.exit(1)
    try:
        parte_a_fuente()
        try:
            parte_a(cargar_modulo(SCRIPT))
        except AttributeError as e:
            comprobar(False, f"A el script no tiene lo que la prueba pide: {e}")
        if CON_DATOS:
            parte_b()
    finally:
        if TMP.exists():
            shutil.rmtree(TMP)
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
