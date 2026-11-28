"""Pruebas de scripts/08_access_pregunta3.ps1: la pregunta 3 del caso hecha en Access 2007 (motor ACE 12, de 32 bits).

Parte A, siempre: unos CSV pequeños escritos aquí, con su schema.ini, en tests/tmp_access/ (que se crea y se borra).
Se ejecuta el .ps1 sobre ellos con la PowerShell de 32 bits y se leen los CSV que exporta. Los casos:
- D3: un pedido del 30/04/2026 abierto que SÍ es antiguo y otro del 01/05/2026 que NO lo es (el caso que tiene que
  salir en ROJO con un script mal hecho); un pedido recibido del todo que no es abierto; un pedido abierto sin centro
  (con elemento de proyecto); un pedido recibido en parte, que se queda con lo que falta;
- D10: una partida de un centro y una cuenta con presupuesto cero, otra con presupuesto solo en otro año, otra sin
  ninguna fila de presupuesto; una partida del 31/12 y otra del 01/01 que cambian de año; y las que no cuentan:
  una cuenta de balance, una partida sin centro y las que sí tienen presupuesto en su año;
- los importes salen con punto decimal y la base lleva las dos consultas guardadas.
Después, la misma comprobación sobre una copia del .ps1 con la fecha de pedido antiguo mal puesta (01/05/2026 en lugar
de 30/04/2026): la prueba tiene que detectar el fallo. Si el mutante pasa, la prueba no prueba nada.

Parte B, solo con --datos: se ejecuta el .ps1 sobre data/raw/ y se compara con informes/indicadores.json (pregunta P3,
que Python calcula con las tablas corregidas de data/processed/): recuentos exactos e importes con |dif| < 0,005.
Segunda vía: una parte de los CSV en bruto leídos por Access, y la otra de las tablas
corregidas leídas por pandas; los dos cálculos son distintos (SQL de Access frente a pandas).

Uso:
    python -W error tests/probar_08_access_pregunta3.py            # parte A
    python -W error tests/probar_08_access_pregunta3.py --datos    # parte A y parte B
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import csv
import json
import os
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_access"
PS1 = CASO / "scripts" / "08_access_pregunta3.ps1"
PS32 = Path(os.environ.get("SystemRoot", "")) / "SysWOW64" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
CON_DATOS = "--datos" in sys.argv[1:]
CENTIMO = Decimal("0.005")

FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


# =====================================================================================================================
# 1 · Utilidades
# =====================================================================================================================

def ejecutar_ps1(ps1, datos, base):
    """Ejecuta el .ps1 con la PowerShell de 32 bits. Devuelve (código de salida, texto de salida)."""
    r = subprocess.run([str(PS32), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1),
                        "-Datos", str(datos), "-Base", str(base)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def leer_csv(ruta):
    """Lee un CSV exportado como lista de diccionarios, en UTF-8."""
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def dec(texto):
    """Pasa un texto con punto decimal a Decimal; un vacío es 0."""
    return Decimal(texto) if texto not in ("", None) else Decimal(0)


def escribir(ruta, cabecera, filas):
    """Escribe un CSV pequeño en UTF-8."""
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(cabecera)
        w.writerows(filas)


def schema(secciones):
    """Texto de un schema.ini: cada sección es (fichero, [(columna, tipo)])."""
    t = []
    for fichero, columnas in secciones:
        t += [f"[{fichero}]", "ColNameHeader=True", "Format=CSVDelimited", "CharacterSet=65001", "DecimalSymbol=.",
              "NumberDigits=4", "DateTimeFormat=yyyy-mm-dd"]
        t += [f"Col{i}={c} {tipo}" for i, (c, tipo) in enumerate(columnas, 1)]
        t.append("")
    return "\r\n".join(t)


# =====================================================================================================================
# 2 · Parte A: datos pequeños
# =====================================================================================================================

def escribir_datos_pequenos(carpeta):
    """Escribe los CSV de la parte A (con las columnas que usa el .ps1) y su schema.ini."""
    carpeta.mkdir(parents=True, exist_ok=True)
    col_ped = [("pedido", "Text Width 255"), ("fecha_pedido", "DateTime"), ("centro_coste", "Text Width 255"),
               ("elemento_pep", "Text Width 255"), ("cuenta", "Text Width 255"), ("importe_pedido", "Double"),
               ("importe_recibido", "Double")]
    col_ext = [("id_apunte", "Long"), ("fecha_contabilizacion", "DateTime"), ("cuenta", "Text Width 255"),
               ("centro_coste", "Text Width 255"), ("importe", "Double")]
    col_pre = [("id_presupuesto", "Long"), ("ejercicio", "Long"), ("centro_coste", "Text Width 255"),
               ("cuenta", "Text Width 255"), ("importe", "Double")]
    col_cue = [("cuenta", "Text Width 255"), ("naturaleza", "Text Width 255")]
    (carpeta / "schema.ini").write_text(schema([("pedidos.csv", col_ped), ("extracto_sap.csv", col_ext),
                                                ("presupuesto.csv", col_pre), ("cuentas.csv", col_cue)]),
                                        encoding="utf-8")
    escribir(carpeta / "pedidos.csv", [c for c, _ in col_ped], [
        ["PA1", "2026-04-30", "MANT", "", "602", "1000.00", "400.00"],     # abierto, antiguo (30/04), le faltan 600
        ["PA2", "2026-05-01", "MANT", "", "602", "2000.00", "0.00"],       # abierto, NO antiguo (01/05)
        ["PA3", "2026-01-10", "TRIT", "", "602", "500.00", "500.00"],      # recibido del todo: no está abierto
        ["PA4", "2025-12-31", "MOLI", "", "622", "300.50", "100.25"],      # abierto, antiguo, le faltan 200,25
        ["PA5", "2026-10-30", "", "PEP1", "232", "5000.00", "0.00"],       # abierto, sin centro, no antiguo
    ])
    escribir(carpeta / "cuentas.csv", [c for c, _ in col_cue], [
        ["602", "gasto"], ["622", "gasto"], ["681", "gasto"], ["232", "balance"], ["705", "ingreso"]])
    escribir(carpeta / "presupuesto.csv", [c for c, _ in col_pre], [
        [1, 2026, "TRIT", "602", "100.00"], [2, 2026, "TRIT", "602", "50.00"],   # TRIT 602 de 2026: 150
        [3, 2026, "MOLI", "622", "0.00"],                                        # presupuesto cero
        [4, 2025, "FLOT", "622", "500.00"],                                      # FLOT 622 solo en 2025
        [5, 2026, "MANT", "602", "1000.00"],
    ])
    escribir(carpeta / "extracto_sap.csv", [c for c, _ in col_ext], [
        [1, "2026-03-05", "602", "TRIT", "80.00"],      # con presupuesto
        [2, "2026-03-06", "602", "TRIT", "20.00"],      # con presupuesto
        [3, "2026-04-02", "622", "MOLI", "111.11"],     # SIN: presupuesto cero
        [4, "2026-02-02", "622", "FLOT", "70.00"],      # SIN: FLOT 622 no tiene presupuesto en 2026
        [5, "2025-02-02", "622", "FLOT", "30.00"],      # con presupuesto en 2025
        [6, "2026-05-05", "681", "MONT", "40.00"],      # SIN: ninguna fila de presupuesto
        [7, "2026-06-01", "232", "TRIT", "999.00"],     # cuenta de balance: no es gasto
        [8, "2026-06-02", "602", "", "55.00"],          # sin centro: no cuenta
        [9, "2026-07-01", "602", "MANT", "10.00"],      # con presupuesto
        [10, "2026-08-01", "622", "FLOT", "5.00"],      # SIN, mismo grupo que la 4
        [11, "2026-01-01", "622", "MOLI", "1.50"],      # SIN: 01/01 es 2026
        [12, "2025-12-31", "622", "MOLI", "2.00"],      # SIN: 31/12 es 2025, otra combinación
    ])


def verificar_salidas(salidas):
    """Comprueba las salidas de la parte A y devuelve la lista de lo que falla (vacía si todo está bien)."""
    malos = []
    ped = leer_csv(salidas / "q_pedidos_antiguos.csv")
    por_id = {f["pedido"]: f for f in ped}
    if set(por_id) != {"PA1", "PA2", "PA4", "PA5"}:
        malos.append(f"pedidos abiertos: salen {sorted(por_id)} y tienen que salir PA1, PA2, PA4 y PA5")
    marca = {k: f.get("antiguo") for k, f in por_id.items()}
    if marca.get("PA1") != "1":
        malos.append("el pedido del 30/04/2026 tiene que ser antiguo")
    if marca.get("PA2") != "0":
        malos.append("el pedido del 01/05/2026 no puede ser antiguo")
    if marca.get("PA4") != "1" or marca.get("PA5") != "0":
        malos.append("PA4 (31/12/2025) es antiguo y PA5 (30/10/2026) no")
    comp = {k: dec(f.get("comprometido")) for k, f in por_id.items()}
    esperado = {"PA1": Decimal("600.00"), "PA2": Decimal("2000.00"), "PA4": Decimal("200.25"), "PA5": Decimal("5000.00")}
    for k, v in esperado.items():
        if k in comp and abs(comp[k] - v) > CENTIMO:
            malos.append(f"comprometido de {k}: sale {comp[k]} y tiene que salir {v}")
    if "PA5" in por_id and por_id["PA5"].get("centro_coste") not in ("", None):
        malos.append("PA5 no tiene centro y tiene que salir con el centro vacío")
    antiguos = [k for k, f in por_id.items() if f.get("antiguo") == "1"]
    if abs(sum((comp[k] for k in antiguos), Decimal(0)) - Decimal("800.25")) > CENTIMO:
        malos.append("el comprometido de los antiguos tiene que ser 800,25")

    gas = leer_csv(salidas / "q_gasto_sin_presupuesto.csv")
    ids = sorted(int(f["id_apunte"]) for f in gas)
    if ids != [3, 4, 6, 10, 11, 12]:
        malos.append(f"partidas sin presupuesto: salen {ids} y tienen que salir [3, 4, 6, 10, 11, 12]")
    if abs(sum((dec(f["importe"]) for f in gas), Decimal(0)) - Decimal("229.61")) > CENTIMO:
        malos.append("el gasto sin presupuesto tiene que sumar 229,61")
    combos = {(f["anio"], f["centro_coste"], f["cuenta"]) for f in gas}
    if combos != {("2026", "MOLI", "622"), ("2026", "FLOT", "622"), ("2026", "MONT", "681"), ("2025", "MOLI", "622")}:
        malos.append(f"combinaciones de año, centro y cuenta: salen {sorted(combos)}")
    return malos


def parte_a():
    """Ejecuta el .ps1 sobre los datos pequeños, comprueba el resultado y luego enseña que un mutante se detecta."""
    datos = TMP / "datos"
    escribir_datos_pequenos(datos)

    # --- A1 · el script bueno --------------------------------------------------------------------------------------
    base = TMP / "bueno" / "caso.accdb"
    base.parent.mkdir(parents=True, exist_ok=True)
    codigo, salida = ejecutar_ps1(PS1, datos, base)
    comprobar(codigo == 0, f"A1 el script termina con 0 y termina con {codigo}: {salida[-600:]}")
    salidas = base.parent / "salidas"
    comprobar((salidas / "q_pedidos_antiguos.csv").exists() and (salidas / "q_gasto_sin_presupuesto.csv").exists(),
              "A1 el script deja los dos CSV en salidas/")
    if codigo == 0 and (salidas / "q_pedidos_antiguos.csv").exists() and (salidas / "q_gasto_sin_presupuesto.csv").exists():
        for m in verificar_salidas(salidas):
            comprobar(False, "A2 " + m)
        # los importes salen con punto decimal y sin separador de miles
        texto = (salidas / "q_pedidos_antiguos.csv").read_text(encoding="utf-8")
        comprobar("200.25" in texto and "200,25" not in texto and "1,000" not in texto,
                  "A3 los importes salen con punto decimal")
        # las dos consultas guardadas existen en la base
        r = subprocess.run([str(PS32), "-NoProfile", "-Command",
                            "$c=New-Object -ComObject ADOX.Catalog;"
                            f"$c.ActiveConnection='Provider=Microsoft.ACE.OLEDB.12.0;Data Source={base}';"
                            "($c.Views | ForEach-Object { $_.Name }) -join ';'"],
                           capture_output=True, text=True, timeout=120)
        vistas = r.stdout.strip().split(";")
        comprobar("q_pedidos_antiguos" in vistas and "q_gasto_sin_presupuesto" in vistas,
                  f"A4 las consultas guardadas q_pedidos_antiguos y q_gasto_sin_presupuesto están en la base: {vistas}")
    # --- A5 · el mismo script con el limpio de datos: la base se rehace, no se acumula ---------------------------------
    codigo2, _ = ejecutar_ps1(PS1, datos, base)
    comprobar(codigo2 == 0 and not verificar_salidas(salidas), "A5 una segunda ejecución sobre la misma base da lo mismo")

    # --- A6 · el mutante: la fecha de pedido antiguo mal puesta (01/05/2026 en lugar de 30/04/2026) -----------------
    texto = PS1.read_text(encoding="utf-8-sig")
    mutante = TMP / "mutante.ps1"
    comprobar("2026-04-30" in texto, "A6 el .ps1 lleva la fecha 2026-04-30 como parámetro, para poder hacer el mutante")
    mutante.write_text(texto.replace("2026-04-30", "2026-05-01"), encoding="utf-8-sig")
    base_m = TMP / "mutante" / "caso.accdb"
    base_m.parent.mkdir(parents=True, exist_ok=True)
    codigo_m, salida_m = ejecutar_ps1(mutante, datos, base_m)
    sal_m = base_m.parent / "salidas"
    if codigo_m == 0 and (sal_m / "q_pedidos_antiguos.csv").exists():
        malos = verificar_salidas(sal_m)
        print("ROJO del mutante (fecha 01/05/2026 en lugar de 30/04/2026), lo que la prueba detecta:")
        for m in malos:
            print("   -", m)
        comprobar(any("01/05/2026" in m for m in malos), "A6 la prueba detecta el pedido del 01/05/2026 contado como antiguo")
    else:
        comprobar(False, f"A6 el mutante no se pudo ejecutar: {codigo_m} {salida_m[-300:]}")


# =====================================================================================================================
# 3 · Parte B: data/raw frente a informes/indicadores.json
# =====================================================================================================================

def parte_b():
    """Ejecuta el .ps1 sobre data/raw/ y compara con la pregunta P3 de informes/indicadores.json."""
    base = CASO / "access" / "control_presupuestario_pregunta3.accdb"
    codigo, salida = ejecutar_ps1(PS1, CASO / "data" / "raw", base)
    comprobar(codigo == 0, f"B0 el script termina con 0 sobre data/raw y termina con {codigo}: {salida[-600:]}")
    salidas = CASO / "access" / "salidas"
    if codigo != 0 or not (salidas / "q_pedidos_antiguos.csv").exists():
        return
    js = json.loads((CASO / "informes" / "indicadores.json").read_text(encoding="utf-8"))
    p3 = next(q for q in js["preguntas"] if q["id"] == "P3")
    c = {x["nombre"]: x["valor"] for x in p3["cifras"]}

    def cifra(prefijo):
        """Valor de la cifra de P3 cuyo nombre empieza por el prefijo (tiene que haber una sola)."""
        hay = [v for n, v in c.items() if n.startswith(prefijo)]
        comprobar(len(hay) == 1, f"B la cifra '{prefijo}' está una vez en P3 del JSON")
        return hay[0] if hay else None

    ped = leer_csv(salidas / "q_pedidos_antiguos.csv")
    ant = [f for f in ped if f["antiguo"] == "1"]
    gas = leer_csv(salidas / "q_gasto_sin_presupuesto.csv")
    combos = {(f["anio"], f["centro_coste"], f["cuenta"]) for f in gas}
    pares = [
        ("pedidos abiertos", len(ped), True),
        ("pedidos antiguos", len(ant), True),
        ("comprometido de los pedidos antiguos", sum((dec(f["comprometido"]) for f in ant), Decimal(0)), False),
        ("comprometido total", sum((dec(f["comprometido"]) for f in ped), Decimal(0)), False),
        ("partidas sin presupuesto", len(gas), True),
        ("gasto sin presupuesto", sum((dec(f["importe"]) for f in gas), Decimal(0)), False),
        ("combinaciones de año, centro y cuenta", len(combos), True),
    ]
    for prefijo, access, exacto in pares:
        python = cifra(prefijo)
        if python is None:
            continue
        if exacto:
            comprobar(access == python, f"B {prefijo}: Access {access}, Python {python}")
        else:
            comprobar(abs(Decimal(str(python)) - access) < CENTIMO, f"B {prefijo}: Access {access}, Python {python}")
        print(f"   B {prefijo}: Access {access} | Python {python}")
    # los mismos pedidos antiguos, uno a uno
    ids_py = {f["pedido"] for f in p3["tablas"]["antiguos"]}
    ids_ac = {f["pedido"] for f in ant}
    comprobar(ids_py == ids_ac, f"B los pedidos antiguos son los mismos: solo Python {sorted(ids_py - ids_ac)}, solo Access {sorted(ids_ac - ids_py)}")


# =====================================================================================================================
# Ejecución
# =====================================================================================================================

if __name__ == "__main__":
    if not PS1.exists():
        print("FALLA: no existe el script", PS1)
        print("1 casos fallan")
        sys.exit(1)
    try:
        parte_a()
        if CON_DATOS:
            parte_b()
    finally:
        if TMP.exists():
            shutil.rmtree(TMP, ignore_errors=True)
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
