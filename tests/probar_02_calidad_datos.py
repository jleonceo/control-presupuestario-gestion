"""Pruebas de scripts/02_calidad_datos.py.

Parte A: pruebas con datos pequeños escritos aquí, en tests/tmp_calidad/, que se crea y se borra. Cada caso que tiene
que fallar está escrito a propósito: si la función lo deja pasar, la prueba sale en rojo. Incluye las cuatro
comprobaciones de la validación de calidad-datos que van en el script (6, 7, 9 y 10): un resultado roto tiene que
hacerlas saltar y el script tiene que parar con ERROR.

Parte B: la comprobación por otro camino. Lee el JSON y el informe que deja el script y
rehace las cifras de control leyendo data/raw/ con el módulo csv y Decimal, sin pandas. Compara tres cosas: lo que
rehace aquí, lo que dice el JSON y las cifras de control guardadas en tests/cifras_de_referencia.json (clave
"calidad"). Solo lee data/raw/.

Uso:
    python -W error tests/probar_02_calidad_datos.py              # prueba el script del caso
    python -W error tests/probar_02_calidad_datos.py ruta.py      # prueba otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import csv
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_calidad"
RAW = CASO / "data" / "raw"
SCRIPT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else CASO / "scripts" / "02_calidad_datos.py"

FALLOS = []

APARTADOS = ["Fuente analizada", "Resumen", "Inspección general", "Estructura", "Tipos y formatos",
             "Valores ausentes", "Duplicados", "Claves y granularidad", "Categóricas y texto",
             "Numéricas y outliers", "Fechas", "Reglas lógicas e integridad", "Cruces entre tablas",
             "Reglas candidatas para aprobar", "Resumen de problemas detectados", "Posibles acciones",
             "Parámetros usados", "Datos personales", "Límites de esta revisión"]


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("calidad_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# =====================================================================================================================
# Parte A · pruebas con datos pequeños
# =====================================================================================================================

def resultado_minimo():
    """Un resultado pequeño que cumple las cuatro comprobaciones de la validación."""
    return {
        "nulos_por_segmento": [{"tabla": "t", "columna": "a", "veredicto": "repartidos"}],
        "cruces": [{"izquierda": "t.k", "derecha": "m.k", "sin_pareja_izquierda": 0, "sin_pareja_derecha": 2}],
        "escala": [{"tabla": "t", "columna": "x", "unidad": None}],
        "colas": [{"tabla": "t", "columna": "x", "unidad": None}],
        "parametros": [{"nombre": n, "valor": 1, "origen": "por defecto"} for n in ("p1", "p2")],
    }


def parte_a(m):
    """Prueba las funciones del script con datos pequeños escritos aquí."""
    TMP.mkdir(parents=True, exist_ok=True)
    pd = m.pd

    # --- A1 · Reparto de vacíos: los cuatro veredictos, con un caso concentrado que tiene que salir -------------
    df = pd.DataFrame({"a": [""] * 20 + ["x"] * 20 + ["x"] * 40, "seg": ["S1"] * 40 + ["S2"] * 40})
    r = m.reparto_vacios(df, "a", ["seg"], m.PARAMETROS)
    comprobar(r["veredicto"] == "concentrados",
              f"A1 un segmento de 40 filas con el 50 % frente al 25 % global tiene que salir concentrado (da {r['veredicto']})")
    comprobar(abs(r["global_pct"] - 25.0) < 1e-9, f"A1 el porcentaje global es 25 (da {r['global_pct']})")
    df = pd.DataFrame({"a": ([""] * 10 + ["x"] * 30) * 2, "seg": ["S1"] * 40 + ["S2"] * 40})
    comprobar(m.reparto_vacios(df, "a", ["seg"], m.PARAMETROS)["veredicto"] == "repartidos",
              "A1 el mismo porcentaje en los dos segmentos tiene que salir repartido")
    df = pd.DataFrame({"a": ["", "x"] * 10, "seg": ["S1", "S2"] * 10})
    comprobar(m.reparto_vacios(df, "a", ["seg"], m.PARAMETROS)["veredicto"] == "no_se_puede_saber",
              "A1 sin ningún segmento de 30 filas no se puede saber")
    comprobar(m.reparto_vacios(df, "a", [], m.PARAMETROS)["veredicto"] == "no_se_puede_saber",
              "A1 sin dimensión con que segmentar no se puede saber")
    df = pd.DataFrame({"a": ["x"] * 40, "seg": ["S1"] * 40})
    comprobar(m.reparto_vacios(df, "a", ["seg"], m.PARAMETROS)["veredicto"] == "sin_nulos",
              "A1 una columna sin vacíos sale sin nulos")

    # --- A2 · Atípicos: rango intercuartílico y z robusto; dispersión cero no marca y se registra ---------------
    s = pd.Series([float(v) for v in range(1, 21)] + [1000.0])
    a = m.atipicos(s, m.PARAMETROS)
    comprobar(a["iqr"] == 1 and a["z_robusto"] == 1 and a["los_dos"] == 1,
              f"A2 el 1000 entre 1 y 20 lo marcan los dos métodos (da {a})")
    a = m.atipicos(pd.Series([5.0] * 30), m.PARAMETROS)
    comprobar(a["dispersion_cero"] and a["iqr"] == 0 and a["z_robusto"] == 0,
              f"A2 con dispersión cero no se marca nada y se registra (da {a})")

    # --- A3 · Escala: el caso de banco del método §3 tiene que salir marcado con factor 1.000 ----------
    euribor = pd.Series([1.3, 4.8, 4.9, 4.95, 4856.0, 4857.0, 4859.0, 4961.0, 5045.0])
    e = m.escala(euribor)
    comprobar(e["salto"] and e["factor"] == 1000 and e["factor_uniforme"],
              f"A3 un euribor de 1 a 5.045 tiene que salir con salto de factor 1.000 (da {e})")
    e = m.escala(pd.Series([12.5, 150.0, 1800.0, 25000.0]))
    comprobar(not e["salto"], f"A3 cifras seguidas sin hueco no son un salto (da {e})")

    # --- A4 · Colas: diez por lado con su recuento y el mayor salto entre valores seguidos -----------------------
    c = m.colas(pd.Series([1.0, 1.0, 2.0, 3.0, 50.0]), 10)
    comprobar(c["bajos"][0] == {"valor": 1.0, "filas": 2}, f"A4 el valor más bajo lleva su recuento (da {c['bajos'][:1]})")
    comprobar(c["mayor_salto"] == {"desde": 3.0, "hasta": 50.0}, f"A4 el mayor salto va de 3 a 50 (da {c['mayor_salto']})")

    # --- A5 · Nombres: normalizado y colisión ----------------------------------------------------------------------
    n = m.nombres_de_columna("t", ["Importe Neto", "importe_neto", "cuenta"])
    choques = [x for x in n if x["colision_con"]]
    comprobar(len(choques) == 2, f"A5 'Importe Neto' e 'importe_neto' chocan al normalizar (da {n})")
    comprobar(m.normalizar_nombre("Categoría.Nº") == "categoria_no", "A5 tildes, puntos y símbolos se normalizan")

    # --- A6 · Códigos numéricos de ausencia: un valor en un extremo con el 5 % o más ----------------------------
    cod = m.codigos_numericos(pd.Series([999.0] * 60 + [float(v) for v in range(40)]), m.PARAMETROS)
    comprobar([c["codigo"] for c in cod] == [999.0], f"A6 el 999 en el 60 % de las filas es candidato (da {cod})")
    cod = m.codigos_numericos(pd.Series([float(v) for v in range(100)]), m.PARAMETROS)
    comprobar(cod == [], f"A6 sin ningún valor repetido en un extremo no hay candidato (da {cod})")
    cod = m.codigos_numericos(pd.Series([2.0] * 60 + [3.0] * 40), m.PARAMETROS)
    comprobar(cod == [], f"A6 una magnitud con dos niveles (2 y 3 operarios) no es un código (da {cod})")
    cod = m.codigos_numericos(pd.Series([0.0] * 30 + [float(v) for v in range(100, 170)]), m.PARAMETROS)
    comprobar([c["codigo"] for c in cod] == [0.0], f"A6 un cero repetido en el extremo es candidato (da {cod})")

    # --- A7 · Claves sin pareja en los dos lados, con filas e importe ----------------------------------------------
    izq = pd.DataFrame({"k": ["A", "B", "B", "Z", ""], "imp": [1.0, 2.0, 3.0, 4.0, 5.0]})
    der = pd.DataFrame({"k": ["A", "B", "C"]})
    p = m.sin_pareja(izq, "k", der, "k", "imp")
    comprobar(p["sin_pareja_izquierda"] == 1 and p["filas_sin_pareja_izquierda"] == 1
              and p["importe_sin_pareja_izquierda"] == 4.0,
              f"A7 la Z no tiene pareja: 1 clave, 1 fila, 4 euros; el vacío no cuenta (da {p})")
    comprobar(p["sin_pareja_derecha"] == 1, f"A7 la C del maestro no tiene pareja (da {p['sin_pareja_derecha']})")
    comprobar(p["unica_en_maestro"], "A7 la clave del maestro es única")
    p = m.sin_pareja(izq, "k", pd.DataFrame({"k": ["A", "A"]}), "k", "imp")
    comprobar(not p["unica_en_maestro"], "A7 una clave repetida en el maestro tiene que salir")

    # --- A8 · Validación 6, 7, 9 y 10: cada una tiene que saltar con su caso roto -------------------------------
    huellas = {"t": "aaa"}
    bien = resultado_minimo()
    fallos = m.validar(bien, huellas, dict(huellas), [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(fallos == [], f"A8 un resultado completo no tiene que fallar (da {fallos})")

    roto = resultado_minimo()
    roto["nulos_por_segmento"] = []
    fallos = m.validar(roto, huellas, dict(huellas), [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(any("reparto" in f for f in fallos), "A8 (6) una variable con vacíos sin veredicto tiene que fallar")

    roto = resultado_minimo()
    roto["cruces"][0]["sin_pareja_derecha"] = None
    fallos = m.validar(roto, huellas, dict(huellas), [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(any("pareja" in f for f in fallos), "A8 (7) un cruce sin recuento en un lado tiene que fallar")

    fallos = m.validar(resultado_minimo(), huellas, {"t": "bbb"}, [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(any("huella" in f for f in fallos), "A8 (9) una huella que cambia tiene que fallar")

    roto = resultado_minimo()
    roto["colas"] = []
    fallos = m.validar(roto, huellas, dict(huellas), [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(any("colas" in f for f in fallos), "A8 (10) una magnitud sin colas tiene que fallar")
    roto = resultado_minimo()
    roto["parametros"] = roto["parametros"][:1]
    fallos = m.validar(roto, huellas, dict(huellas), [("t", "a")], [("t", "x", None)], ["p1", "p2"])
    comprobar(any("parámetro" in f for f in fallos), "A8 (10) un parámetro que falta en el JSON tiene que fallar")

    # --- A9 · El script para con ERROR y escribe el JSON cuando la validación falla ------------------------------
    salida = TMP / "calidad.json"
    codigo = m.cerrar_con_error({"resultado": {}}, ["prueba: fallo provocado"], salida)
    escrito = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else {}
    comprobar(codigo == 1 and escrito.get("resultado", {}).get("estado") == "ERROR",
              "A9 un fallo de validación tiene que dejar el JSON con estado ERROR y salir con 1")

    # --- A10 · ninguna validación del script lleva su resultado escrito a mano -----------------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:cuadra|coincide|valida|ok|completo|iguales|demostrada)"\s*:\s*True', fuente)
    comprobar(not puestas, f"A10 el script no puede llevar comprobaciones con True puesto: {puestas}")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre las salidas reales
# =====================================================================================================================

def leer_csv(tabla):
    """Lee una tabla de data/raw/ con el módulo csv, como lista de diccionarios de texto."""
    with open(RAW / f"{tabla}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rehacer_controles():
    """Rehace las cifras de control desde data/raw/ sin pandas, con Decimal."""
    ex, my, pe, ob = leer_csv("extracto_sap"), leer_csv("mayor_contable"), leer_csv("pedidos"), leer_csv("obras_solares")
    a, b = defaultdict(Decimal), defaultdict(Decimal)
    for f in ex:
        a[(int(f["ejercicio"]), f["cuenta"])] += Decimal(f["importe"])
    for f in my:
        b[(int(f["ejercicio"]), f["cuenta"])] += Decimal(f["importe"])
    claves = set(a) | set(b)
    difs = {k: a[k] - b[k] for k in claves if a[k] - b[k] != 0}
    abiertos = [f for f in pe if f["estado"] == "abierto"]
    antiguos = [f for f in abiertos if f["fecha_pedido"] <= "2026-04-30"]
    return {
        "total_filas": sum(len(leer_csv(t)) for t in json.loads((CASO / "tests" / "cifras_de_referencia.json")
                                                                 .read_text(encoding="utf-8"))["tablas"]),
        "d14_combinaciones": len(claves),
        "d14_con_diferencia": len(difs),
        "d14_suma_diferencias": float(sum(difs.values())),
        "d14_diferencias": sorted([{"ejercicio": k[0], "cuenta": k[1], "diferencia": float(v)} for k, v in difs.items()],
                                  key=lambda d: (d["cuenta"], d["ejercicio"])),
        "mayor_662_lineas": sum(1 for f in my if f["cuenta"] == "662"),
        "mayor_662_importe": float(sum(Decimal(f["importe"]) for f in my if f["cuenta"] == "662")),
        "mayor_lineas_por_origen": dict(Counter(f["origen"] for f in my)),
        "pedidos_abiertos": len(abiertos),
        "pedidos_antiguos": len(antiguos),
        "comprometido_antiguos": float(sum(Decimal(f["importe_pedido"]) - Decimal(f["importe_recibido"])
                                           for f in antiguos)),
        "obras_sin_fecha_fin": sum(1 for f in ob if f["fecha_fin"] == ""),
        "partidas_moneda_no_eur": sum(1 for f in ex if f["moneda"] != "EUR"),
        "partidas_despues_corte": sum(1 for f in ex if f["fecha_contabilizacion"] > "2026-10-31"),
        "mayor_nov_dic_2026": sum(1 for f in my if f["ejercicio"] == "2026" and int(f["periodo"]) > 10),
    }


def parte_b():
    """Compara el JSON del script con lo que rehace esta prueba y con las cifras de control."""
    ruta_json = CASO / "informes" / "calidad-datos.json"
    ruta_md = CASO / "informes" / "calidad-datos.md"
    if not ruta_json.exists() or not ruta_md.exists():
        comprobar(False, "B no existen el JSON o el informe de calidad: el script no se ha ejecutado")
        return
    r = json.loads(ruta_json.read_text(encoding="utf-8"))
    referencia = json.loads((CASO / "tests" / "cifras_de_referencia.json").read_text(encoding="utf-8"))
    comprobar("calidad" in referencia, "B cifras_de_referencia.json tiene que traer la clave calidad")
    ref = referencia.get("calidad", {})
    comprobar(r["resultado"]["estado"] in ("OK", "AVISO"), f"B el estado del JSON es {r['resultado']['estado']}")
    comprobar(r.get("fecha_datos") == referencia["fecha_datos"], "B fecha_datos tiene que ser la de las reglas de negocio §5")
    comprobar(r.get("plan_aprobado", {}).get("fecha") == "2026-11-27", "B plan_aprobado tiene que llevar la fecha")
    comprobar(len(r.get("parametros", [])) == 9, "B el JSON tiene que traer los nueve parámetros del método")

    # Huellas: las del JSON, las de control y las del fichero leído en bytes aquí
    entradas = {Path(e["ruta"]).stem: e for e in r["entradas"]}
    for nombre, t in referencia["tablas"].items():
        huella = hashlib.sha256((RAW / f"{nombre}.csv").read_bytes()).hexdigest()
        e = entradas.get(nombre, {})
        comprobar(e.get("sha256") == t["sha256"] == huella, f"B {nombre}: huella distinta entre JSON, control y fichero")
        comprobar(e.get("filas") == t["filas"], f"B {nombre}: filas del JSON {e.get('filas')} frente a {t['filas']}")

    # Cifras de control: lo que rehace esta prueba, el JSON y la referencia tienen que coincidir
    rehechas = rehacer_controles()
    json_c = r.get("cifras_de_control", {})
    for clave, valor in rehechas.items():
        comprobar(json_c.get(clave) == valor, f"B {clave}: JSON {json_c.get(clave)} frente a {valor} rehecho aquí")
        comprobar(ref.get(clave) == valor, f"B {clave}: referencia {ref.get(clave)} frente a {valor} rehecho aquí")
    for clave in ref:
        if clave != "origen" and clave not in rehechas:
            comprobar(json_c.get(clave) == ref[clave], f"B {clave}: JSON {json_c.get(clave)} frente a referencia {ref[clave]}")

    # Informe: los 19 apartados de la plantilla, en su orden, sin tablas Markdown
    md = ruta_md.read_text(encoding="utf-8")
    titulos = re.findall(r"^## (?:\d+\. )?(.+)$", md, flags=re.M)
    comprobar(titulos == APARTADOS, f"B el informe tiene que traer los 19 apartados en su orden (trae {titulos})")
    comprobar(not re.search(r"^\|.*\|\s*$", md, flags=re.M), "B el informe no lleva tablas Markdown")
    comprobar(", y " not in md, "B el informe no puede unir dos partes con «, y»")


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
