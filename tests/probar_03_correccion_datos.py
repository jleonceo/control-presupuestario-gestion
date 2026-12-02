"""Pruebas de scripts/03_correccion_datos.py.

Parte A: pruebas con datos pequeños escritos aquí, en tests/tmp_correccion/, que se crea y se borra. Cada caso que
tiene que fallar está escrito a propósito: un número en formato europeo que no se puede convertir, una celda cambiada
en la tabla de salida, un céntimo de diferencia en una suma, un cero que no es el código y un correo en una columna de
texto. Si la función los deja pasar, la prueba sale en rojo.

Parte B: la comprobación por otro camino. Lee los CSV de data/raw/ con el módulo csv y
Decimal, sin pandas, y los Parquet de data/processed/ con pyarrow, sin pandas. Compara lo que rehace aquí con el JSON
del script y con las cifras de control de tests/cifras_de_referencia.json (claves "tablas" y "correccion").

Uso:
    python -W error tests/probar_03_correccion_datos.py              # prueba el script del caso
    python -W error tests/probar_03_correccion_datos.py ruta.py      # prueba otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import csv
import datetime as dt
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from decimal import Decimal
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_correccion"
RAW = CASO / "data" / "raw"
PROCESSED = CASO / "data" / "processed"
SCRIPT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else CASO / "scripts" / "03_correccion_datos.py"

FALLOS = []

# Apartados de la plantilla del informe, en su orden
APARTADOS = ["Fuente", "Correcciones aplicadas", "Decisiones del usuario", "Elementos mantenidos sin cambios",
             "Decisiones pendientes", "Validación", "Datos personales", "Límites"]

# Los quince pendientes de calidad que decide la petición 07
DECISIONES = [f"RC-{i:02d}" for i in range(1, 13)] + ["PQ-C-12", "PQ-C-13", "PQ-C-26"]


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("correccion_bajo_prueba", ruta)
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

    # --- A1 · Destino de cada columna por su rol --------------------------------------------------------------
    comprobar(m.destino_de("t", "x", "identificador", "entero") == "texto", "A1 un identificador entero va a texto")
    comprobar(m.destino_de("t", "x", "codigo", "entero") == "texto", "A1 un código va a texto")
    comprobar(m.destino_de("t", "x", "clave", "entero") == "texto", "A1 una clave va a texto")
    comprobar(m.destino_de("t", "x", "magnitud", "entero") == "entero", "A1 una magnitud entera va a entero")
    comprobar(m.destino_de("t", "x", "magnitud", "decimal2") == "decimal", "A1 una magnitud decimal va a decimal")
    comprobar(m.destino_de("t", "x", "fecha", "fecha") == "fecha", "A1 una fecha va a fecha sin hora")
    comprobar(m.destino_de("sucesos_mantenimiento", "fecha_inicio", "fecha", "fecha_hora") == "fecha_hora",
              "A1 sucesos_mantenimiento.fecha_inicio conserva la hora")

    # --- A2 · Censo de formatos: el número europeo y la fecha con barras tienen que salir como «otros» ----------
    c = m.censar_formato(pd.Series(["1234.50", "", "-3.1", "1.234,50"], dtype="str"), "decimal")
    comprobar(c == {"vacios": 1, "validos": 2, "otros": 1}, f"A2 censo decimal mal: {c}")
    c = m.censar_formato(pd.Series(["2026-10-31", "31/10/2026", "9999-12-31"], dtype="str"), "fecha")
    comprobar(c == {"vacios": 0, "validos": 2, "otros": 1}, f"A2 censo de fechas mal: {c}")
    try:
        m.convertir_columna(pd.Series(["1.234,50"], dtype="str"), "decimal")
        comprobar(False, "A2 un valor que no tiene el formato demostrado no se puede convertir en silencio")
    except ValueError:
        pass

    # --- A3 · Conversión: ceros a la izquierda, vacío a nulo, 9999-12-31 entra, la hora se conserva -------------
    t = m.convertir_columna(pd.Series(["0000005731", "", "602"], dtype="str"), "texto")
    comprobar(t.iloc[0] == "0000005731" and pd.isna(t.iloc[1]), "A3 el texto conserva los ceros y el vacío es nulo")
    d = m.convertir_columna(pd.Series(["9999-12-31", "", "2024-02-29"], dtype="str"), "fecha")
    comprobar(d.iloc[0] == dt.date(9999, 12, 31) and pd.isna(d.iloc[1]) and d.iloc[2] == dt.date(2024, 2, 29),
              "A3 la fecha 9999-12-31 tiene que caber y seguir siendo esa fecha")
    comprobar(str(d.dtype) == "date32[day][pyarrow]", f"A3 la fecha tiene que ser fecha sin hora, es {d.dtype}")
    h = m.convertir_columna(pd.Series(["2023-01-09 17:00:00"], dtype="str"), "fecha_hora")
    comprobar(h.iloc[0] == pd.Timestamp("2023-01-09 17:00:00"), "A3 la fecha con hora conserva la hora")
    n = m.convertir_columna(pd.Series(["1346.38", "", "-0.0001"], dtype="str"), "decimal")
    comprobar(n.iloc[0] == 1346.38 and pd.isna(n.iloc[1]) and n.iloc[2] == -0.0001, "A3 decimal mal convertido")
    e = m.convertir_columna(pd.Series(["50", "0"], dtype="str"), "entero")
    comprobar(str(e.dtype) == "Int64" and e.tolist() == [50, 0], "A3 el entero mal convertido o el cero perdido")

    # --- A4 · Código de ausencia: solo el «0» exacto pasa a vacío; «10» y «540» se quedan -----------------------
    s, cambiadas = m.codigo_a_nulo(pd.Series(["0", "10", "0", "540", "00"], dtype="str"), "0")
    comprobar(cambiadas == 2, f"A4 tenían que cambiar 2 celdas y cambian {cambiadas}")
    comprobar(s.isna().tolist() == [True, False, True, False, False], "A4 solo el «0» exacto pasa a vacío")
    comprobar(s.iloc[1] == "10" and s.iloc[3] == "540", "A4 los demás valores no cambian")

    # --- A5 · Celdas distintas: una celda cambiada en la salida tiene que aparecer -----------------------------
    origen = pd.DataFrame({"a": ["1.50", "", "x"], "f": ["2026-01-01", "", "2026-02-01"]}, dtype="str")
    salida = pd.DataFrame({"a": m.convertir_columna(origen["a"].where(origen["a"] != "x", "2.0"), "decimal"),
                           "f": m.convertir_columna(origen["f"], "fecha")})
    salida.loc[0, "a"] = 1.51
    distintas = m.celdas_distintas(origen.assign(a=origen["a"].replace("x", "2.0")), salida)
    comprobar(distintas == {"a": 1, "f": 0}, f"A5 una celda cambiada en la salida tiene que contarse: {distintas}")

    # --- A6 · Sumas por dos vías: un céntimo de diferencia tiene que verse ---------------------------------------
    texto = pd.Series(["0.10", "0.20", ""], dtype="str")
    comprobar(m.suma_texto(texto) == Decimal("0.30"), "A6 la suma con Decimal sobre el texto")
    comprobar(m.suma_tipada(pd.Series([0.1, 0.2, None])) == Decimal("0.3"), "A6 la suma de los decimales tipados")
    comprobar(m.suma_tipada(pd.Series([0.1, 0.21, None])) != m.suma_texto(texto), "A6 un céntimo de más tiene que verse")

    # --- A7 · Datos personales: un correo en una columna de texto tiene que salir; un código no ------------------
    hallados = m.buscar_datos_personales(pd.DataFrame({"t": ["pago", "ana@ejemplo.es"], "c": ["PC0004173", "602"]},
                                                      dtype="str"))
    comprobar([(h["columna"], h["patron"], h["filas"]) for h in hallados] == [("t", "correo", 1)],
              f"A7 el correo tiene que salir y el código no: {hallados}")

    # --- A8 · ninguna validación del script lleva su resultado escrito a mano ------------------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:coincide|pasa|iguales|completitud|consistencia|utilidad|datos_personales)"\s*:\s*'
                         r'(?:True|"pasa")', fuente)
    comprobar(not puestas, f"A8 el script no puede llevar comprobaciones con su resultado puesto: {puestas}")
    comprobar("4242" not in fuente and "4.242" not in fuente, "A8 el script no puede llevar cifras observadas fijas")

    # --- A9 · Las huellas se buscan por la ruta dentro de data/raw/, también en una subcarpeta --------------------
    # Rojo: hasta el 02/12/2026 se guardaban con su subcarpeta y se buscaban solo por el nombre del fichero
    clave = getattr(m, "clave_raw", None)
    comprobar(clave is not None and clave("data/raw/sub/tabla.csv") == "sub/tabla.csv"
              and clave("data/raw/tabla.csv") == "tabla.csv",
              "A9 la clave de una huella es la ruta dentro de data/raw/, con su subcarpeta")
    comprobar(not re.search(r'\[Path\(e\["ruta"\]\)\.name\]|get\(Path\(e\["ruta"\]\)\.name\)|RAW / Path\(e\["ruta"\]\)\.name',
                            fuente), "A9 ninguna huella ni tabla se busca solo por el nombre del fichero")

    # --- A10 · Las decisiones llevan la fecha en que se tomaron, no la del día en que se ejecuta --------------------
    comprobar(getattr(m, "FECHA_DECISIONES", None) == "2026-11-27", "A10 las decisiones se tomaron el 27/11/2026")
    comprobar("date.today()" not in fuente, "A10 ninguna fecha del JSON sale del día en que se ejecuta el script")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre las salidas reales
# =====================================================================================================================

def leer_csv(tabla):
    """Lee una tabla de data/raw/ con el módulo csv: cabecera y filas como diccionarios de texto."""
    with open(RAW / f"{tabla}.csv", encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        return lector.fieldnames, list(lector)


def a_texto(valor):
    """Lleva un valor leído del Parquet con pyarrow a una forma comparable con el texto del CSV."""
    if valor is None:
        return None
    if isinstance(valor, dt.datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(valor, dt.date):
        return valor.isoformat()
    if isinstance(valor, (int, float)):
        return Decimal(repr(valor))
    return valor


def del_csv(valor, tipo):
    """Lleva el texto del CSV al mismo tipo que a_texto, según el tipo de la columna en el Parquet."""
    if valor == "":
        return None
    if pa.types.is_integer(tipo) or pa.types.is_floating(tipo):
        return Decimal(valor)
    return valor


def parte_b():
    """Compara el JSON y los Parquet del script con lo que rehace esta prueba y con las cifras de control."""
    ruta_json = CASO / "informes" / "correccion-datos.json"
    ruta_md = CASO / "informes" / "correccion-datos.md"
    if not ruta_json.exists() or not ruta_md.exists():
        comprobar(False, "B no existen el JSON o el informe de corrección: el script no se ha ejecutado")
        return
    r = json.loads(ruta_json.read_text(encoding="utf-8"))
    referencia = json.loads((CASO / "tests" / "cifras_de_referencia.json").read_text(encoding="utf-8"))
    comprobar("correccion" in referencia, "B cifras_de_referencia.json tiene que traer la clave correccion")
    ref = referencia.get("correccion", {})
    comprobar(r["resultado"]["estado"] in ("OK", "AVISO"), f"B el estado del JSON es {r['resultado']['estado']}")
    comprobar(r.get("fecha_datos") == referencia["fecha_datos"], "B fecha_datos tiene que ser 2026-10-31")

    # Huellas de data/raw/: las de control, las del JSON y las del fichero leído en bytes aquí
    entradas = {Path(e["ruta"]).stem: e for e in r["entradas"]}
    salidas = {s["tabla"]: s for s in r.get("salidas", [])}
    comprobar(set(salidas) == set(referencia["tablas"]), "B el JSON tiene que traer una salida por cada una de las 22")
    total, distintas, sumas = 0, {}, {}
    for nombre, t in referencia["tablas"].items():
        huella = hashlib.sha256((RAW / f"{nombre}.csv").read_bytes()).hexdigest()
        comprobar(entradas.get(nombre, {}).get("sha256") == t["sha256"] == huella, f"B {nombre}: huella de raw distinta")

        # Filas, columnas y nombres del Parquet frente al CSV y a las cifras de control
        ruta_pq = PROCESSED / f"{nombre}_corregido.parquet"
        if not ruta_pq.exists():
            comprobar(False, f"B falta {ruta_pq.name}")
            continue
        tabla_pq = pq.read_table(ruta_pq)
        cabecera, filas = leer_csv(nombre)
        total += tabla_pq.num_rows
        comprobar(tabla_pq.num_rows == len(filas) == t["filas"], f"B {nombre}: filas distintas")
        comprobar(tabla_pq.column_names == cabecera and len(cabecera) == t["columnas"], f"B {nombre}: columnas distintas")
        s = salidas.get(nombre, {})
        comprobar(s.get("sha256") == hashlib.sha256(ruta_pq.read_bytes()).hexdigest(), f"B {nombre}: huella de salida")
        comprobar([c["columna"] for c in s.get("campos_salida", [])] == cabecera, f"B {nombre}: campos_salida incompleto")

        # Cada celda del Parquet frente a su CSV, llevadas las dos al mismo tipo
        for col in cabecera:
            tipo = tabla_pq.schema.field(col).type
            valores = tabla_pq.column(col).to_pylist()
            n = sum(1 for v, f in zip(valores, filas) if a_texto(v) != del_csv(f[col], tipo))
            if n:
                distintas[f"{nombre}.{col}"] = n
            if pa.types.is_floating(tipo) or pa.types.is_integer(tipo):
                sumas[f"{nombre}.{col}"] = (sum((Decimal(f[col]) for f in filas if f[col] != ""), Decimal(0)),
                                            sum((Decimal(repr(v)) for v in valores if v is not None), Decimal(0)))

        # Tipos: fechas sin hora salvo una, texto para identificadores, códigos y claves
        for col in cabecera:
            tipo = tabla_pq.schema.field(col).type
            if (nombre, col) == ("sucesos_mantenimiento", "fecha_inicio"):
                comprobar(pa.types.is_timestamp(tipo), "B sucesos_mantenimiento.fecha_inicio tiene que llevar hora")
            elif col in ("periodo", "valido_desde", "valido_hasta") or col.startswith("fecha"):
                if not (nombre in ("extracto_sap", "presupuesto", "presupuesto_mantenimiento", "mayor_contable")
                        and col == "periodo"):
                    comprobar(pa.types.is_date32(tipo), f"B {nombre}.{col} tiene que ser fecha sin hora, es {tipo}")
            if col in ("documento", "cuenta", "pedido", "id_suceso", "ejercicio") or col.startswith("id_"):
                comprobar(pa.types.is_string(tipo) or pa.types.is_large_string(tipo),
                          f"B {nombre}.{col} tiene que ser texto, es {tipo}")

    comprobar(total == ref.get("total_filas") == referencia["total_filas"], f"B total de filas {total}")

    # Solo cambian las celdas de pedidos.id_suceso, tantas como ceros tenía
    _, pedidos = leer_csv("pedidos")
    ceros = sum(1 for f in pedidos if f["id_suceso"] == "0")
    id_pq = pq.read_table(PROCESSED / "pedidos_corregido.parquet").column("id_suceso").to_pylist()
    comprobar(distintas == {"pedidos.id_suceso": ref.get("celdas_distintas")}, f"B celdas distintas: {distintas}")
    comprobar(sum(1 for f in pedidos if f["id_suceso"] == "") == ref.get("id_suceso_vacios_antes"),
              "B vacíos de id_suceso antes")
    comprobar(sum(1 for v in id_pq if v is None) == ceros == ref.get("id_suceso_vacios_despues"),
              "B vacíos de id_suceso después")
    con = [(f["id_suceso"], v) for f, v in zip(pedidos, id_pq) if f["id_suceso"] != "0"]
    comprobar(len(con) == ref.get("id_suceso_con_suceso") and all(a == b for a, b in con),
              "B los pedidos con suceso conservan su valor")
    comprobar(sum(1 for c in r.get("correcciones", []) if c.get("columna") == "id_suceso") == 1,
              "B la corrección de id_suceso tiene que estar en correcciones")

    # Sumas al céntimo: CSV con Decimal, Parquet con pyarrow, cifras de control y JSON
    json_sumas = {s["columna"]: s for s in r.get("sumas_control", [])}
    for clave, (antes, despues) in sumas.items():
        comprobar(antes == despues, f"B suma de {clave}: {antes} frente a {despues}")
        js = json_sumas.get(clave, {})
        comprobar(js.get("coincide") is True and Decimal(str(js.get("antes"))) == antes,
                  f"B suma de {clave} en el JSON")
    for clave, valor in ref.get("sumas", {}).items():
        comprobar(sumas.get(clave, (None, None)) == (Decimal(valor), Decimal(valor)), f"B suma de control {clave}")

    # Los 35 problemas, cada uno una vez entre correcciones y sin_cambios; los 15 pendientes, decididos
    calidad = json.loads((CASO / "informes" / "calidad-datos.json").read_text(encoding="utf-8"))
    ids = [p["id"] for p in calidad["problemas"]]
    vistos = [c["problema_calidad"] for c in r.get("correcciones", []) if c.get("problema_calidad")]
    vistos += [s["problema_calidad"] for s in r.get("sin_cambios", [])]
    comprobar(sorted(vistos) == sorted(ids) and len(ids) == ref.get("problemas_calidad"),
              "B cada problema de calidad tiene que estar una vez en correcciones o en sin_cambios")
    decididas = [d["pendiente"] for d in r.get("decisiones_usuario", [])]
    comprobar(sorted(decididas) == sorted(DECISIONES) and len(decididas) == ref.get("decisiones_usuario"),
              f"B las 15 cuestiones tienen que estar en decisiones_usuario: {decididas}")
    opciones = {p["id"]: p["opciones"] for p in calidad["pendientes"]}
    comprobar(all(d.get("fecha") == "2026-11-27" for d in r.get("decisiones_usuario", [])),
              "B las decisiones llevan la fecha en que se tomaron, el 27/11/2026")
    comprobar(all(d["decision"] in opciones.get(d["pendiente"], []) for d in r.get("decisiones_usuario", [])),
              "B cada decisión tiene que ser una de las opciones de calidad, copiada tal cual")
    comprobar(not any(p.get("id") in DECISIONES for p in r.get("pendientes", [])), "B ninguna decidida en pendientes")

    # Informe: los apartados de la plantilla, en su orden, sin «, y»
    md = ruta_md.read_text(encoding="utf-8")
    titulos = re.findall(r"^## (.+)$", md, flags=re.M)
    comprobar(titulos == APARTADOS, f"B el informe tiene que traer los apartados de la plantilla en su orden: {titulos}")
    comprobar(", y " not in md, "B el informe no puede unir dos partes con «, y»")

    # Registro de transformaciones: R-001 a R-003, con sus nueve campos
    registro = CASO / "docs" / "modelo" / "registro-transformaciones.md"
    texto = registro.read_text(encoding="utf-8") if registro.exists() else ""
    for ficha in ("R-001", "R-002", "R-003"):
        bloque = re.search(rf"^## {ficha}\b(.*?)(?=^## R-|\Z)", texto, flags=re.M | re.S)
        campos = re.findall(r"^\*\*\d\. ", bloque.group(1), flags=re.M) if bloque else []
        comprobar(len(campos) == 9, f"B la ficha {ficha} tiene que llevar nueve campos (lleva {len(campos)})")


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
