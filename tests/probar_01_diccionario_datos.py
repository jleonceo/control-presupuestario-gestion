"""Pruebas de scripts/01_diccionario_datos.py.

Parte A: pruebas con datos pequeños escritos aquí, en tests/tmp_diccionario/, que se crea y se borra. Cada caso que
tiene que fallar está escrito a propósito: si la función lo deja pasar, la prueba sale en rojo.

Parte B: la comprobación por otro camino. Lee el JSON que deja el script y compara sus
filas, columnas y huellas con dos fuentes que no son el script: las cifras de control de tests/cifras_de_referencia.json
y el recuento de saltos de línea de cada fichero de data/raw/, leído en bytes y sin pandas. Solo lee data/raw/.

Uso:
    python -W error tests/probar_01_diccionario_datos.py              # prueba el script del caso
    python -W error tests/probar_01_diccionario_datos.py ruta.py      # prueba otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_diccionario"
SCRIPT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else CASO / "scripts" / "01_diccionario_datos.py"

FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("diccionario_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# =====================================================================================================================
# Parte A · pruebas con datos pequeños
# =====================================================================================================================

def parte_a(m):
    """Prueba las funciones del script con ficheros y textos pequeños escritos aquí."""
    TMP.mkdir(parents=True, exist_ok=True)

    # --- A1 · Lectura: un fichero con BOM se lee como utf-8-sig y el primer nombre de columna llega limpio ----------
    con_bom = TMP / "con_bom.csv"
    con_bom.write_bytes("﻿codigo,importe\nA,1.50\n".encode("utf-8"))
    df, info = m.leer_tabla(con_bom)
    comprobar(info["codificacion"] == "utf-8-sig", "A1 un fichero con BOM tiene que leerse como utf-8-sig")
    comprobar(list(df.columns) == ["codigo", "importe"], "A1 el BOM no puede quedar pegado al primer nombre")

    # --- A2 · Lectura: un fichero en cp1252 no se lee como utf-8 y deja aviso -------------------------------------
    en_cp = TMP / "en_cp1252.csv"
    en_cp.write_bytes("nombre;importe\nTrituración;2,5\n".encode("cp1252"))
    df, info = m.leer_tabla(en_cp)
    comprobar(info["codificacion"] == "cp1252", "A2 un fichero cp1252 tiene que leerse como cp1252")
    comprobar(any("utf-8" in a for a in info["avisos"]), "A2 salir de utf-8 tiene que dejar un aviso")
    comprobar(info["separador"] == ";", "A2 el separador ; tiene que detectarse")
    comprobar(df.loc[0, "nombre"] == "Trituración", "A2 las tildes tienen que llegar enteras")

    # --- A3 · Conversión: un valor que no es del tipo declarado se cuenta; un vacío no ---------------------------
    _, no_convierten = m.convertir(m.pd.Series(["1.50", "", "abc", "2"]), "decimal2")
    comprobar(no_convierten == 1, f"A3 'abc' en un decimal tiene que contar como 1 que no convierte (da {no_convierten})")
    _, no_convierten = m.convertir(m.pd.Series(["2024-01-01", "01/02/2024", ""]), "fecha")
    comprobar(no_convierten == 1, "A3 una fecha fuera de aaaa-mm-dd tiene que contar como que no convierte")
    comprobar(m.decimales_de_mas(m.pd.Series(["1.234", "1.20", ""]), "decimal2") == 1,
              "A3 un decimal2 con tres decimales tiene que contarse")

    # --- A4 · Perfil: nulos, vacíos de espacios, espacios al borde y lista de valores -----------------------------
    s = m.pd.Series(["x", "", "  ", " y", "x"])
    f = m.perfilar_columna(s, "texto", "categorica", m.PARAMETROS)
    comprobar(f["nulos"] == 1, f"A4 la cadena vacía es el nulo del CSV: 1 (da {f['nulos']})")
    comprobar(f["vacios"] == 1, f"A4 una celda solo de espacios es un vacío aparte: 1 (da {f['vacios']})")
    comprobar(f["espacios"] == 2, f"A4 hay dos valores con espacios al borde (da {f['espacios']})")
    comprobar(f["valores"] is not None and {v["valor"] for v in f["valores"]} == {"x", "  ", " y"},
              "A4 con 15 distintos o menos se da la lista entera, sin el nulo")
    muchos = m.pd.Series([f"c{i}" for i in range(16)])
    comprobar(m.perfilar_columna(muchos, "texto", "categorica", m.PARAMETROS)["valores"] is None,
              "A4 con 16 distintos no se da la lista")
    mag = m.perfilar_columna(m.pd.Series(["3", "0", "-2.5"]), "decimal2", "magnitud", m.PARAMETROS)
    comprobar(mag["minimo"] == -2.5 and mag["maximo"] == 3 and mag["ceros"] == 1,
              "A4 una magnitud da mínimo, máximo y ceros")

    # --- A5 · Categorías raras: menos de cinco apariciones o menos del 2,5 % ------------------------------------
    raras = m.categorias_raras([{"valor": "a", "frecuencia": 200}, {"valor": "b", "frecuencia": 4}], 204, m.PARAMETROS)
    comprobar(raras == ["b"], f"A5 'b' con 4 apariciones es rara y 'a' no (da {raras})")

    # --- A6 · Clase: vacía entera, rara sin dominio documentado, cero sin significado ----------------------------
    vacia = m.perfilar_columna(m.pd.Series(["", "", ""]), "texto", "categorica", m.PARAMETROS)
    clase, _ = m.clasificar(vacia, {}, [], m.PARAMETROS)
    comprobar(clase == "no_se_puede_saber", f"A6 una columna vacía entera no se puede saber (da {clase})")

    cat = m.perfilar_columna(m.pd.Series(["a"] * 200 + ["b"] * 4), "texto", "categorica", m.PARAMETROS)
    clase, _ = m.clasificar(cat, {}, [], m.PARAMETROS)
    comprobar(clase == "decision_de_negocio", f"A6 una categoría rara sin dominio documentado es decisión (da {clase})")
    clase, _ = m.clasificar(cat, {"dominio": ["a", "b"]}, [], m.PARAMETROS)
    comprobar(clase == "resuelto", f"A6 una categoría rara dentro del dominio documentado queda resuelta (da {clase})")

    con_cero = m.perfilar_columna(m.pd.Series(["0", "5"]), "decimal2", "magnitud", m.PARAMETROS)
    clase, _ = m.clasificar(con_cero, {"sin_fila": ("no aplica", "medido")}, [], m.PARAMETROS)
    comprobar(clase == "decision_de_negocio", f"A6 un cero sin significado documentado es decisión (da {clase})")
    clase, _ = m.clasificar(con_cero, {"cero": ("no hubo", "declarado"), "sin_fila": ("no aplica", "medido")}, [],
                            m.PARAMETROS)
    comprobar(clase == "resuelto", f"A6 un cero con significado documentado queda resuelto (da {clase})")

    var = m.perfilar_columna(m.pd.Series(["Planta"] * 10 + ["planta "] * 10), "texto", "categorica", m.PARAMETROS)
    clase, _ = m.clasificar(var, {"dominio": ["Planta", "planta "]}, [], m.PARAMETROS)
    comprobar(clase == "decision_de_negocio", f"A6 dos variantes que colapsan al normalizar son decisión (da {clase})")

    contra = [{"tabla": "t", "columna": "c", "filas": 3}]
    clase, _ = m.clasificar(cat, {"dominio": ["a", "b"]}, contra, m.PARAMETROS)
    comprobar(clase == "decision_de_negocio", f"A6 una contradicción con el documento es decisión (da {clase})")

    # --- A7 · Datos personales: un correo o un DNI marcan la columna y no se dan sus valores --------------------
    pd_ = m.perfilar_columna(m.pd.Series(["ana@correo.es", "luis@correo.es"]), "texto", "categorica", m.PARAMETROS)
    comprobar(pd_["rol"] == "dato_personal" and pd_["valores"] is None,
              "A7 un correo tiene que dar rol dato_personal y ningún valor")
    dni = m.perfilar_columna(m.pd.Series(["12345678Z", "87654321X"]), "texto", "identificador", m.PARAMETROS)
    comprobar(dni["rol"] == "dato_personal", "A7 un DNI tiene que dar rol dato_personal")
    cargo = m.perfilar_columna(m.pd.Series(["jefe de molienda", "PR001"]), "texto", "texto_libre", m.PARAMETROS)
    comprobar(cargo["rol"] == "texto_libre", "A7 un cargo o un código no son dato personal")

    # --- A8 · Diccionario de la organización: se lee y se compara con los datos ---------------------------------
    texto_org = (
        "## `ventas`\n\nUna venta.\n\nClave primaria: `id`. Filas: 2.\n\n"
        "| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |\n"
        "|---|---|---|---|---|---|---|\n"
        "| `id` | entero | identificador |  |  |  |  |\n"
        "| `importe` | decimal2 | importe de la venta |  |  |  |  |\n"
        "| `canal` | texto | canal | | | | canales.canal |\n"
    )
    org = m.leer_diccionario_org(texto_org)
    comprobar(org["ventas"]["pk"] == ["id"], "A8 la clave primaria tiene que leerse")
    comprobar(org["ventas"]["columnas"]["canal"]["relacion"] == "canales.canal", "A8 la relación tiene que leerse")
    contra = m.comparar_columnas("ventas", ["id", "importe", "region"], list(org["ventas"]["columnas"]), "doc")
    textos = " ".join(c["que_dicen_los_datos"] for c in contra)
    comprobar(len(contra) == 2 and "region" in textos and "canal" in textos,
              "A8 una columna sin documentar y una documentada que no llega son dos contradicciones")

    # --- A9 · Comprobación de un dominio documentado: tiene que dar las filas que lo incumplen -------------------
    t = m.pd.DataFrame({"estado": ["abierto", "cerrado", "anulado"]})
    n = m.filas_que_incumplen(t, {"tipo": "dominio", "columna": "estado", "valores": ["abierto", "cerrado"]})
    comprobar(n == 1, f"A9 'anulado' fuera del dominio documentado es 1 fila (da {n})")
    t = m.pd.DataFrame({"a": ["", "x", ""], "b": ["0", "5", "3"]})
    n = m.filas_que_incumplen(t, {"tipo": "vacio_si", "columna": "a", "condicion": lambda d: d["b"] == "0"})
    comprobar(n == 1, f"A9 un vacío donde la condición no lo explica es 1 fila (da {n})")
    t = m.pd.DataFrame({"p": ["0.5", "-0.0001", "1.2"]})
    n = m.filas_que_incumplen(t, {"tipo": "rango", "columna": "p", "minimo": 0, "maximo": 1})
    comprobar(n == 2, f"A9 dos valores fuera de [0, 1] (da {n})")

    # --- A10 · Controles y huellas: una cifra distinta y un fichero cambiado tienen que salir ------------------
    medido = {"t": {"filas": 10, "columnas": 3, "sha256": "aa"}}
    comprobar(m.comparar_controles(medido, {"t": {"filas": 10, "columnas": 3, "sha256": "aa"}}) == [],
              "A10 controles iguales no dan fallo")
    comprobar(len(m.comparar_controles(medido, {"t": {"filas": 11, "columnas": 3, "sha256": "aa"}})) == 1,
              "A10 una fila de más en el control tiene que dar un fallo")
    comprobar(len(m.comparar_controles(medido, {"t": {"filas": 10, "columnas": 3, "sha256": "bb"}})) == 1,
              "A10 una huella distinta tiene que dar un fallo")
    comprobar(m.huellas_cambiadas({"t": "aa"}, {"t": "ab"}) == ["t"], "A10 un fichero cambiado tiene que salir")

    # --- A11 · Validación del §9: un diccionario roto tiene que dar fallos --------------------------------------
    roto = {"tablas": [{"tabla": "t", "columnas_fuente": ["a", "b"],
                        "campos": [{"columna": "a", "significado": "", "procedencia": "", "rol": "dato_personal",
                                    "valores": [{"valor": "x", "frecuencia": 1}], "clase": "resuelto"}]}],
            "contradicciones": [], "contradicciones_esperadas": 1}
    fallos = m.validar(roto)
    comprobar(any("sin ficha" in f for f in fallos), "A11 una columna sin ficha tiene que fallar")
    comprobar(any("procedencia" in f for f in fallos), "A11 un significado sin procedencia tiene que fallar")
    comprobar(any("personal" in f for f in fallos), "A11 un dato personal con valores tiene que fallar")
    comprobar(any("contradicc" in f for f in fallos), "A11 contradicciones que faltan en la lista tienen que fallar")

    # --- A12 · ninguna validación del script lleva su resultado escrito a mano -----------------------
    fuente = SCRIPT.read_text(encoding="utf-8")
    puestas = re.findall(r'"(?:cuadra|coincide|valida|ok|completo)"\s*:\s*True', fuente)
    comprobar(not puestas, f"A12 el script no puede llevar comprobaciones con True puesto: {puestas}")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre las salidas reales
# =====================================================================================================================

def parte_b():
    """Compara el JSON del script con las cifras de control y con las líneas de cada fichero leídas en bytes."""
    ruta_json = CASO / "docs" / "fuentes" / "diccionario-datos-origen.json"
    ruta_ref = CASO / "tests" / "cifras_de_referencia.json"
    if not ruta_json.exists():
        comprobar(False, "B no existe el JSON del diccionario: el script no se ha ejecutado")
        return
    resultado = json.loads(ruta_json.read_text(encoding="utf-8"))
    referencia = json.loads(ruta_ref.read_text(encoding="utf-8"))
    tablas = {t["tabla"]: t for t in resultado["tablas"]}
    comprobar(set(tablas) == set(referencia["tablas"]), "B el JSON tiene que traer las 22 tablas de las cifras de control")
    total = 0
    for nombre, ref in referencia["tablas"].items():
        if nombre not in tablas:
            continue
        ruta = CASO / "data" / "raw" / f"{nombre}.csv"
        crudo = ruta.read_bytes()
        lineas = crudo.count(b"\n") - 1  # otro camino: saltos de línea menos la cabecera, sin pandas
        huella = hashlib.sha256(crudo).hexdigest()
        t = tablas[nombre]
        total += t["filas"]
        comprobar(t["filas"] == ref["filas"] == lineas,
                  f"B {nombre}: filas JSON {t['filas']}, control {ref['filas']}, líneas {lineas}")
        comprobar(t["columnas"] == ref["columnas"] == len(t["campos"]),
                  f"B {nombre}: columnas JSON {t['columnas']}, control {ref['columnas']}, fichas {len(t['campos'])}")
        comprobar(huella == ref["sha256"], f"B {nombre}: la huella del fichero no es la de control")
    comprobar(total == referencia["total_filas"], f"B total de filas {total} frente a {referencia['total_filas']}")
    comprobar(resultado.get("fecha_datos") == referencia["fecha_datos"], "B fecha_datos tiene que ser la de las reglas de negocio §5")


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
