"""Pruebas de scripts/04_modelado_datos.py.

Parte A: pruebas con datos pequeños escritos aquí, en tests/tmp_modelado/, que se crea y se borra. Cada caso que tiene
que fallar está escrito a propósito: una clave de grano repetida, una clave vacía, una columna sin clasificar, dos
claves de tipo distinto, un periodo 13, una aprobación copiada de la plantilla o escrita fuera de su apartado, un activo
dado de baja dentro del mes y un mes sin toneladas. Si la función los deja pasar, la prueba sale en rojo.

Parte B: la comprobación por otro camino. Lee los Parquet de data/processed/ con pyarrow y
Python puro, sin pandas, y rehace las filas, la unicidad de cada clave de grano y los recuentos del registro de
exclusiones. Compara lo que rehace con informes/modelado-datos.json y con las cifras de control de
tests/cifras_de_referencia.json (clave "modelado"), que salen de la petición 08 y de una medición hecha antes de escribir
el script. La huella de cada tabla se rehace con hashlib y se compara con informes/correccion-datos.json.

Uso:
    python -W error tests/probar_04_modelado_datos.py              # prueba el script del caso
    python -W error tests/probar_04_modelado_datos.py ruta.py      # prueba otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import calendar
import datetime as dt
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_modelado"
PROCESSED = CASO / "data" / "processed"
SCRIPT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else CASO / "scripts" / "04_modelado_datos.py"

FALLOS = []

# Los diez apartados de modelo-datos.md que fija el método de modelado, en su orden
APARTADOS_DISENO = ["Fuentes consultadas", "Preguntas y lo que necesitan", "Tablas", "Relaciones",
                    "Hechos con grano distinto", "Fechas y calendario", "Forma de entrega al análisis",
                    "Plan de cruces", "Decisiones de modelado", "Observaciones y pendientes"]


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("modelado_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# =====================================================================================================================
# Parte A · pruebas con datos pequeños
# =====================================================================================================================

def parte_a(m):
    """Prueba las funciones del script con datos pequeños escritos aquí."""
    TMP.mkdir(parents=True, exist_ok=True)
    pd = m.pd

    # --- A1 · Clave de grano: una clave repetida tiene que salir, con sus filas -------------------------------------
    repetida = pd.DataFrame({"ejercicio": ["2026", "2026", "2026"], "periodo": ["1", "1", "2"],
                             "centro_coste": ["TRIT", "TRIT", "TRIT"], "cuenta": ["602", "602", "602"]})
    g = m.comprobar_grano(repetida, ["ejercicio", "periodo", "centro_coste", "cuenta"])
    comprobar(g["clave_unica"] is False, f"A1 una clave de grano repetida tiene que dar clave_unica False: {g}")
    comprobar(g["filas_repetidas"] == 2, f"A1 la clave repetida afecta a 2 filas: {g}")
    unica = m.comprobar_grano(repetida.iloc[[0, 2]], ["ejercicio", "periodo", "centro_coste", "cuenta"])
    comprobar(unica["clave_unica"] is True and unica["filas_repetidas"] == 0, f"A1 una clave única es única: {unica}")
    nula = m.comprobar_grano(pd.DataFrame({"pedido": ["PC1", None]}), ["pedido"])
    comprobar(nula["claves_nulas"] == 1 and nula["clave_unica"] is False,
              f"A1 una clave de grano vacía no identifica su fila: {nula}")

    # --- A2 · Columnas: la que falta y la que nadie clasificó tienen que salir ---------------------------------------
    c = m.comprobar_columnas(pd.DataFrame({"a": [1], "b": [2], "x": [3]}), {"claves": ["a"], "medidas": ["b", "c"]})
    comprobar(c == {"faltan": ["c"], "sin_clasificar": ["x"]}, f"A2 la columna que falta y la sin clasificar: {c}")

    # --- A3 · Tipos de una relación: texto frente a entero tiene que dar distinto -----------------------------------
    pq.write_table(pa.table({"cuenta": pa.array(["602"], pa.large_string())}), TMP / "hechos.parquet")
    pq.write_table(pa.table({"cuenta": pa.array([602], pa.int64())}), TMP / "maestro.parquet")
    pq.write_table(pa.table({"cuenta": pa.array(["602"], pa.large_string())}), TMP / "maestro_bien.parquet")
    comprobar(m.tipo_columna(TMP / "hechos.parquet", "cuenta") != m.tipo_columna(TMP / "maestro.parquet", "cuenta"),
              "A3 una clave de texto y otra entera no tienen el mismo tipo")
    comprobar(m.tipo_columna(TMP / "hechos.parquet", "cuenta") == m.tipo_columna(TMP / "maestro_bien.parquet", "cuenta"),
              "A3 dos claves de texto tienen el mismo tipo")

    # --- A4 · Fecha de un mes desde el ejercicio y el periodo en texto: el periodo 13 no puede pasar ----------------
    f = m.fecha_de_mes(pd.Series(["2026", "2023"]), pd.Series(["10", "1"]))
    comprobar([x.date() for x in f] == [dt.date(2026, 10, 1), dt.date(2023, 1, 1)], f"A4 fecha del mes mal: {list(f)}")
    try:
        m.fecha_de_mes(pd.Series(["2026"]), pd.Series(["13"]))
        comprobar(False, "A4 un periodo 13 no puede convertirse en una fecha en silencio")
    except ValueError:
        pass

    # --- A5 · Calendario: por días, continuo, con su marca de mes cerrado -----------------------------------------
    cal = m.construir_calendario("2026-10-30", "2026-11-02", "2026-10")
    comprobar(list(cal.columns) == ["fecha", "anio", "mes", "inicio_mes", "mes_cerrado"],
              f"A5 columnas del calendario: {list(cal.columns)}")
    comprobar(len(cal) == 4 and cal["mes_cerrado"].tolist() == [True, True, False, False],
              f"A5 noviembre no está cerrado: {cal['mes_cerrado'].tolist()}")
    comprobar(cal["inicio_mes"].iloc[3] == pd.Timestamp("2026-11-01"), "A5 el primer día del mes de noviembre")

    # --- A6 · Aprobación: solo la línea fija dentro de «Decisiones de modelado» -----------------------------------
    plantilla = "## 9. Decisiones de modelado\n\nAprobado: sí · <nombre> · AAAA-MM-DD\n\n## 10. Observaciones\n"
    comprobar(m.leer_aprobacion(plantilla)["aprobado"] is False, "A6 la línea de la plantilla no es una aprobación")
    fuera = "## 2. Preguntas\n\nAprobado: sí · dirección financiera · 2026-11-28\n\n## 9. Decisiones de modelado\n\nnada\n"
    comprobar(m.leer_aprobacion(fuera)["aprobado"] is False, "A6 una aprobación fuera de su apartado no vale")
    buena = "## 9. Decisiones de modelado\n\nAprobado: sí · dirección financiera · 2026-11-28\n\n## 10. Observaciones\n"
    a = m.leer_aprobacion(buena)
    comprobar(a == {"aprobado": True, "fecha": "2026-11-28", "quien": "dirección financiera"}, f"A6 la aprobación buena: {a}")

    # --- A7 · Activos vivos a fin de mes: el dado de baja dentro del mes ya no está --------------------------------
    activos = pd.DataFrame({"activo": ["A", "B", "C", "E"], "cuenta": ["213", "213", "213", "232"],
                            "fecha_alta": pd.to_datetime(["2022-05-31", "2026-10-15", "2020-01-31", "2025-01-31"]),
                            "fecha_baja": pd.to_datetime(["2026-10-31", None, "2026-09-30", None])})
    v = m.activos_por_mes(activos, pd.date_range("2026-09-01", "2026-10-01", freq="MS"))
    comprobar(v == {"pares": 8, "vivos": 2, "antes_del_alta": 1, "despues_de_la_baja": 3, "en_curso": 2},
              f"A7 vivos a fin de mes: {v}")

    # --- A8 · Meses sin toneladas: un mes sin fila y un mes a cero cuentan -----------------------------------------
    act = pd.DataFrame({"periodo": pd.to_datetime(["2026-09-01", "2026-09-01", "2026-10-01"]),
                        "centro_coste": ["TRIT", "EXPE", "TRIT"],
                        "medida": ["toneladas_tratadas", "toneladas_concentrado", "toneladas_tratadas"],
                        "cantidad": [100.0, 2.0, 0.0]})
    n = m.meses_sin_medida(act, {"TRIT": "toneladas_tratadas", "EXPE": "toneladas_concentrado"},
                           pd.date_range("2026-09-01", "2026-10-01", freq="MS"))
    comprobar(n == {"TRIT": 1, "EXPE": 1}, f"A8 un mes a cero y un mes sin fila: {n}")

    # --- A9 · ninguna comprobación con su resultado puesto ni cifras observadas fijas ---------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:clave_unica|mismo_tipo|iguales|coincide|aprobado)"\s*:\s*True', fuente)
    comprobar(not puestas, f"A9 el script no puede llevar comprobaciones con su resultado puesto: {puestas}")
    fijas = [x for x in ("11067", "11.067", "2114", "3687", "25254", "3157930") if x in fuente]
    comprobar(not fijas, f"A9 el script no puede llevar cifras observadas fijas: {fijas}")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre las salidas reales
# =====================================================================================================================

def columna(tabla, nombre):
    """Lee una columna de un Parquet de data/processed/ como lista de Python, sin pandas."""
    return pq.read_table(PROCESSED / f"{tabla}_corregido.parquet", columns=[nombre]).column(nombre).to_pylist()


def filas_de(tabla, columnas):
    """Lee varias columnas de un Parquet como lista de tuplas."""
    t = pq.read_table(PROCESSED / f"{tabla}_corregido.parquet", columns=columnas)
    return list(zip(*[t.column(c).to_pylist() for c in columnas]))


def fin_de_mes(fecha):
    """Último día del mes de una fecha."""
    return dt.date(fecha.year, fecha.month, calendar.monthrange(fecha.year, fecha.month)[1])


def parte_b():
    """Rehace por otro camino las cifras del diseño y las compara con el JSON y con las de referencia."""
    ruta_json = CASO / "informes" / "modelado-datos.json"
    ruta_md = CASO / "informes" / "modelado-datos.md"
    ruta_diseno = CASO / "docs" / "modelo" / "modelo-datos.md"
    comprobar(ruta_json.exists() and ruta_md.exists(), "B el script tiene que dejar el JSON y el informe")
    comprobar(ruta_diseno.exists(), "B tiene que existir docs/modelo/modelo-datos.md")
    if not (ruta_json.exists() and ruta_diseno.exists()):
        return
    r = json.loads(ruta_json.read_text(encoding="utf-8"))
    referencia = json.loads((CASO / "tests" / "cifras_de_referencia.json").read_text(encoding="utf-8"))
    comprobar("modelado" in referencia, "B cifras_de_referencia.json tiene que traer la clave modelado")
    ref = referencia.get("modelado", {})

    # Bloque común y aprobación: leída del diseño, nunca puesta; sin ella el estado es PARADO
    comprobar(r.get("fecha_datos") == "2026-10-31", "B fecha_datos tiene que ser 2026-10-31")
    comprobar(r.get("metodo") == "modelado-datos" and r.get("script") == "scripts/04_modelado_datos.py",
              "B método y script del bloque común")
    m = cargar_modulo(SCRIPT)
    aprobacion = m.leer_aprobacion(ruta_diseno.read_text(encoding="utf-8"))
    comprobar(r.get("aprobado") == aprobacion, f"B la aprobación del JSON tiene que ser la del diseño: {r.get('aprobado')}")
    estado = r.get("resultado", {}).get("estado")
    if not aprobacion["aprobado"]:
        comprobar(estado == "PARADO", f"B sin aprobación el estado es PARADO, es {estado}")
        comprobar(not (PROCESSED / "calendario.parquet").exists(), "B sin aprobación no se construye el calendario")

    # Cuestiones de negocio: una resuelta en cuestiones-pendientes.md ya no puede seguir en pendientes del JSON
    ruta_cuestiones = CASO / "docs" / "negocio" / "cuestiones-pendientes.md"
    if ruta_cuestiones.exists():
        texto = ruta_cuestiones.read_text(encoding="utf-8")
        bloques = re.split(r"^## (CP-\d{3})", texto, flags=re.M)
        resueltas = {bloques[i] for i in range(1, len(bloques), 2)
                     if re.search(r"^- \*\*Estado:\*\* resuelta", bloques[i + 1], flags=re.M)}
        siguen = sorted(resueltas & {p.get("id") for p in r.get("pendientes", [])})
        comprobar(not siguen, f"B una cuestión resuelta no puede seguir en pendientes del JSON: {siguen}")

    # Tablas: las 22, con sus filas y su clave de grano, rehechas con pyarrow y sets de Python
    tablas = {t["tabla"]: t for t in r.get("tablas", [])}
    comprobar(len(tablas) == 22, f"B el diseño tiene que traer las 22 tablas, trae {len(tablas)}")
    total = 0
    for nombre, t in tablas.items():
        n = pq.read_metadata(PROCESSED / f"{nombre}_corregido.parquet").num_rows
        total += n
        claves = filas_de(nombre, t["clave_grano"])
        unica = len(set(claves)) == n and not any(None in k for k in claves)
        comprobar(t["filas"] == n == ref.get("filas", {}).get(nombre),
                  f"B filas de {nombre}: JSON {t['filas']}, Parquet {n}, referencia {ref.get('filas', {}).get(nombre)}")
        comprobar(t["clave_unica"] == unica is True, f"B la clave de grano de {nombre} tiene que ser única")
        comprobar(t["nombre_modelo"].startswith(("hechos_", "dim_")) or t["tipo"] == "auxiliar",
                  f"B {nombre} lleva hechos_ o dim_ delante: {t['nombre_modelo']}")
    comprobar(total == ref.get("total_filas") == r.get("total_filas"), f"B total de filas {total}")
    for extra in r.get("claves_unicas_extra", []):
        claves = filas_de(extra["tabla"], extra["clave"])
        comprobar(extra["clave_unica"] == (len(set(claves)) == len(claves)) is True,
                  f"B la clave {extra['clave']} de {extra['tabla']} tiene que ser única")

    # Fechas de la petición
    fechas = columna("extracto_sap", "fecha_contabilizacion")
    fe = r.get("fechas", {}).get("extracto_sap.fecha_contabilizacion", {})
    comprobar(fe.get("min") == min(fechas).isoformat() == ref.get("extracto_desde"), f"B primera partida {fe.get('min')}")
    comprobar(fe.get("max") == max(fechas).isoformat() == ref.get("extracto_hasta"), f"B última partida {fe.get('max')}")
    ejercicios = sorted(set(columna("presupuesto", "ejercicio")))
    comprobar(ejercicios == r.get("presupuesto_ejercicios") == ref.get("presupuesto_ejercicios"),
              f"B ejercicios del presupuesto {ejercicios}")

    # Registro de exclusiones, rehecho en Python puro
    ex = {e["id"]: e for e in r.get("exclusiones", [])}
    sin_cerrar = sum(1 for e, p in filas_de("presupuesto", ["ejercicio", "periodo"]) if e == "2026" and p in ("11", "12"))
    comprobar(ex.get("EX-02", {}).get("filas") == sin_cerrar == ref.get("presupuesto_meses_sin_cerrar"),
              f"B meses sin cerrar del presupuesto: {sin_cerrar}")
    obras = sum(1 for x in columna("obras_solares", "fecha_fin") if x is None)
    comprobar(ex.get("EX-07", {}).get("filas") == obras == ref.get("obras_sin_terminar"), f"B obras sin terminar {obras}")
    gasto = {c for c, n in filas_de("cuentas", ["cuenta", "naturaleza"]) if n == "gasto"}
    partidas = filas_de("extracto_sap", ["centro_coste", "cuenta", "ejercicio", "importe"])
    no_gasto = sum(1 for c, cu, _, _ in partidas if c is None or cu not in gasto)
    comprobar(ex.get("EX-03", {}).get("filas") == no_gasto == ref.get("partidas_no_gasto_de_centro"),
              f"B partidas que no son gasto de un centro: {no_gasto}")
    presup = {}
    for e, c, cu, imp in filas_de("presupuesto", ["ejercicio", "centro_coste", "cuenta", "importe"]):
        presup[(e, c, cu)] = presup.get((e, c, cu), 0.0) + imp
    d10 = sum(1 for c, cu, e, _ in partidas if c is not None and cu in gasto and presup.get((e, c, cu), 0.0) == 0.0)
    comprobar(ex.get("EX-04", {}).get("filas") == d10 == ref.get("d10_partidas"), f"B partidas sin presupuesto (D10) {d10}")
    vivos = antes = despues = 0
    meses = [dt.date(a, mm, 1) for a in range(2023, 2027) for mm in range(1, 13) if (a, mm) <= (2026, 10)]
    for _, cu, alta, baja in filas_de("activos_fijos", ["activo", "cuenta", "fecha_alta", "fecha_baja"]):
        if cu == "232":
            continue
        for mes in meses:
            fin = fin_de_mes(mes)
            if alta > fin:
                antes += 1
            elif baja is not None and baja <= fin:
                despues += 1
            else:
                vivos += 1
    act = ex.get("EX-10", {})
    comprobar((act.get("vivos"), act.get("antes_del_alta"), act.get("despues_de_la_baja")) == (vivos, antes, despues)
              and vivos == ref.get("activos_pares_vivos"), f"B activos vivos por mes: {vivos}, {antes}, {despues}")

    # Huellas de data/processed/, rehechas con hashlib, iguales a las de la corrección
    correccion = json.loads((CASO / "informes" / "correccion-datos.json").read_text(encoding="utf-8"))
    for s in correccion["salidas"]:
        h = hashlib.sha256((CASO / s["ruta"]).read_bytes()).hexdigest()
        comprobar(h == s["sha256"], f"B la huella de {s['tabla']} tiene que ser la de la corrección")
    comprobar(r.get("huellas_iguales_al_final") is True, "B el script tiene que ver sus huellas iguales al final")

    # Relaciones y plan de cruces: procedencia escrita; ningún par de hechos de grano distinto fila a fila
    for rel in r.get("relaciones", []):
        comprobar(bool(rel.get("procedencia")) and "datos" != rel.get("procedencia"),
                  f"B la cardinalidad de {rel.get('desde')}→{rel.get('hacia')} no puede salir solo de los datos")
        comprobar(rel.get("mismo_tipo") is True, f"B tipos distintos en {rel.get('desde')}→{rel.get('hacia')}")
    tipo = {t["nombre_modelo"]: (t["tipo"], t["clave_modelo"]) for t in r.get("tablas", [])}
    comprobar(len(r.get("plan_cruces", [])) > 0, "B el plan de cruces no puede estar vacío")
    for c in r.get("plan_cruces", []):
        a, b = tipo.get(c["partida"]), tipo.get(c["se_une"])
        if a and b and a[0] == "hechos" and b[0] == "hechos":
            busca = c["clave_une"] == b[1] and c["cardinalidad"] == "N:1"
            comprobar(c.get("agregar_antes") or busca,
                      f"B el cruce {c['orden']} une dos hechos de grano distinto fila a fila")

    # Informe y diseño: los apartados, «Datos personales» y ninguna «, y»
    md = ruta_md.read_text(encoding="utf-8")
    comprobar("## Datos personales" in md, "B el informe lleva el apartado Datos personales")
    diseno = ruta_diseno.read_text(encoding="utf-8")
    titulos = [re.sub(r"^\d+\.\s*", "", t) for t in re.findall(r"^## (.+)$", diseno, flags=re.M)]
    comprobar(titulos == APARTADOS_DISENO, f"B modelo-datos.md con los diez apartados del método: {titulos}")
    for nombre, texto in (("informe", md), ("diseño", diseno)):
        comprobar(", y " not in texto, f"B el {nombre} no puede unir dos partes con «, y»")


# =====================================================================================================================
# Ejecución
# =====================================================================================================================

if __name__ == "__main__":
    if not SCRIPT.exists():
        print("FALLA: no existe el script", SCRIPT)
        sys.exit(1)
    try:
        parte_a(cargar_modulo(SCRIPT))
        parte_b()
    finally:
        if TMP.exists():
            shutil.rmtree(TMP)
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
