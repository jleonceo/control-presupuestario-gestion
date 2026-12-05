"""Pruebas de scripts/10_informe_final.py.

Parte A, siempre, con datos pequeños escritos aquí, sin leer informes/ ni data/:
- exigir() para con una condición falsa y deja pasar una cierta;
- una cifra que no está en el JSON para el script;
- la guardia de jerga para con una forma vetada fuera del anexo y la deja pasar dentro del anexo;
- la guardia de títulos para con un código de centro o de cuenta suelto en un título;
- el CSV de los gráficos sale con punto y coma, coma decimal y marca de UTF-8;
- el script no lleva ninguna comprobación con un sí escrito a mano.
Parte B, con --datos: el script lee informes/indicadores.json; las cifras del texto aprobado
(escrito en el script) salen en el HTML, rehechas aquí desde las tablas del JSON por otro
camino; 15 páginas sin el anexo; siete decisiones, las mismas acciones del informe ejecutivo; las tres omisiones de
las auditorías del 05/12/2026 (subactividad, escenarios de la inversión e impuesto diferido).

Uso:
    python -W error tests/probar_10_informe_final.py           # parte A
    python -W error tests/probar_10_informe_final.py --datos   # parte A y parte B
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import html as html_mod
import importlib.util
import json
import re
import sys
import tempfile
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
SCRIPT = CASO / "scripts" / "10_informe_final.py"
CON_DATOS = "--datos" in sys.argv[1:]
FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar():
    """Carga el script como módulo, sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("informe_final_bajo_prueba", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def para(m, f, *a):
    """True si la función para el script (lanza m.Parada)."""
    try:
        f(*a)
    except m.Parada:
        return True
    return False


def es(x):
    """Euros sin decimales con punto de miles, como los escribe el informe."""
    return f"{round(x):,}".replace(",", ".") + " €"


def parte_a(m):
    """Las guardias del script, cada una con su caso en rojo y su control."""
    comprobar(para(m, m.exigir, 1 > 2, "uno mayor que dos"), "A1 exigir para con una condición falsa")
    comprobar(not para(m, m.exigir, 2 > 1, "dos mayor que uno"), "A1 exigir deja pasar una condición cierta")
    P = {"P9": {"cifras": [{"nombre": "x", "valor": 1.0}]}}
    comprobar(para(m, m.cifra, P, "P9", "y"), "A2 una cifra que no está en el JSON para el script")
    comprobar(m.cifra(P, "P9", "x") == 1.0, "A2 una cifra que está se lee del JSON")
    fuera = '<section id="p2"><p>Se pide esto, y se aprueba</p></section><section id="p17"><p>a, y b</p></section>'
    comprobar(para(m, m.sin_jerga, fuera, {"p17"}), "A3 una «, y» fuera del anexo para el script")
    dentro = '<section id="p2"><p>Texto limpio.</p></section><section id="p17"><p>a, y b</p></section>'
    comprobar(not para(m, m.sin_jerga, dentro, {"p17"}), "A3 el anexo queda fuera de la guardia")
    comprobar(para(m, m.titulos_claros, ["MANT cerrará 2026 por encima"]), "A4 un código de centro en un título para")
    comprobar(para(m, m.titulos_claros, ["La cuenta 622 sube"]), "A4 un número de cuenta en un título para")
    comprobar(not para(m, m.titulos_claros, ["Mantenimiento cerrará 2026 con 394.487 € más"]), "A4 un título claro pasa")
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "g.csv"
        m.escribir_csv(ruta, [{"pagina": 2, "grafico": "g", "grupo": "a", "medida": "m", "cifra": 1.5, "unidad": "€"}])
        crudo = ruta.read_bytes()
        comprobar(crudo.startswith(b"\xef\xbb\xbf") and b";1,5;" in crudo, "A5 CSV con marca UTF-8, punto y coma y coma")
    codigo = SCRIPT.read_text(encoding="utf-8")
    comprobar(m.buscar_si_escritos('x = {"paginas_ok": True}') != [], "A6 el buscador de síes escritos encuentra uno")
    comprobar(m.buscar_si_escritos(codigo) == [], f"A6 el script no lleva síes escritos: {m.buscar_si_escritos(codigo)}")


def parte_b():
    """Las cifras del HTML, rehechas desde las tablas de indicadores.json por otro camino."""
    j = json.loads((CASO / "informes" / "indicadores.json").read_text(encoding="utf-8"))
    P = {q["id"]: q for q in j["preguntas"]}
    crudo = (CASO / "informes" / "informe_final.html").read_text(encoding="utf-8")
    html = html_mod.unescape(re.sub(r"<[^>]+>", " ", crudo)).replace(" ", " ")
    html = re.sub(r"\s+", " ", html)
    sal = json.loads((CASO / "informes" / "informe_final.json").read_text(encoding="utf-8"))
    comprobar(sal.get("fecha_datos") == j["fecha_datos"], "B0 la misma fecha_datos que indicadores.json")
    # B1 · La ampliación: lo que pasa de lo aprobado y el pedido sin recibir, por la tabla de elementos
    el = [f for f in P["P7"]["tablas"]["elementos"] if f["prevision"] > f["presupuesto"] + 0.005]
    comprobar(len(el) == 1 and es(el[0]["prevision"] - el[0]["presupuesto"]) in html and es(el[0]["comprometido"]) in html,
              "B1 los 350.000 € de la ampliación y el pedido de 700.000 € salen en el HTML")
    # B2 · Mantenimiento: sobrecoste por la pregunta 2 (cierre menos presupuesto) y disponible por la 4
    p2 = {f["centro_coste"]: f for f in P["P2"]["tablas"]["por_centro"]}
    p4 = {f["centro_coste"]: f for f in P["P4"]["tablas"]["por_centro"]}
    comprobar(es(p2["MANT"]["frente_al_presupuesto"]) in html and es(p4["MANT"]["disponible"]).replace("-", "−") in html,
              "B2 el sobrecoste y el disponible de mantenimiento salen en el HTML")
    # B3 · Correctivo de 2026 por su tabla de clases
    corr = [f for f in P["P5"]["tablas"]["correctivo_d16"] if f["anio"] == 2026 and f["clase"] == "correctivo"][0]
    comprobar(es(corr["real"] - corr["presupuesto"]) in html, "B3 el correctivo de 2026 sale en el HTML")
    # B4 · Presupuesto de 2027 de la planta: suma de los centros de la planta en la tabla por centro
    planta = {f["centro_coste"] for f in P["valor"]["tablas"]["por_centro"]}
    pres27 = sum(f["anual"] for f in P["P1"]["tablas"]["por_centro"] if f["centro_coste"] in planta)
    comprobar(es(pres27) in html, f"B4 el presupuesto de 2027 de la planta, {es(pres27)}, sale en el HTML")
    # B5 · VAN al 8,20 % por la tabla de sensibilidad
    van = [f["van"] for f in P["P8"]["tablas"]["sensibilidad"] if abs(f["tasa"] - 0.082) < 1e-9][0]
    comprobar(es(van) in html, "B5 el valor actual neto sale en el HTML")
    # B6 · Obras: las que pasan del 10 % contadas una a una, y la mano de obra sin cargar sumada
    revision = sum(1 for f in P["P11"]["tablas"]["obras"] if f["horas_de_mas_pct"] > 10)
    sin_cargar = sum(f["sin_cargar"] for f in P["P11"]["tablas"]["mano_obra_sin_cargar"])
    comprobar(f"{revision} de las {len(P['P11']['tablas']['obras'])} obras" in html and es(sin_cargar) in html,
              "B6 las obras en revisión y la mano de obra sin cargar salen en el HTML")
    # B7 · Molinos: contable menos fiscal de 2023 a 2025, por la tabla por clase
    mol = sum(f["contable"] - f["fiscal"] for f in P["P10"]["tablas"]["contable_fiscal_por_clase"]
              if f["clase_activo"] == "molinos")
    comprobar(es(mol) in html, "B7 la diferencia de los molinos sale en el HTML")
    # B8 · Forma: quince páginas sin el anexo, siete decisiones, CSV de los gráficos
    comprobar(sal["paginas_sin_anexo"] == 15, f"B8 quince páginas sin el anexo: {sal['paginas_sin_anexo']}")
    comprobar(sal["decisiones"] == 7 and "Siete decisiones" in html, "B8 siete decisiones")
    comprobar((CASO / "informes" / "informe_final_graficos.csv").exists(), "B8 el CSV de los gráficos existe")
    # B9 · Lo que corrigieron los lectores del 28/11/2026: el título con su condición, sin bases mezcladas ni
    # probabilidades sin cifra, siete límites con las toneladas y las horas, y la forma de unidades y fechas
    comprobar("si se confirma un pedido de 700.000 €" in html.split("Para la dirección financiera")[0],
              "B9 el título del informe lleva la condición del pedido")
    for frase in ("Casi todo", "lo más probable", "el ajuste ya se aplica", "KWh", "01/2026", "Redondeada", "cerrará"):
        comprobar(frase not in html, f"B9 el HTML no dice «{frase}»")
    ton = [f["toneladas"] for f in P["P6"]["tablas"]["anual"]
           if f["centro_coste"] == "TRIT" and f["anio"] == int(j["fecha_datos"][:4])][0]
    comprobar("Siete límites" in html and "no se fichan" in html and es(ton).replace(" €", " t") in html,
              f"B9 siete límites, con las {es(ton).replace(' €', ' t')} de 2026 y las horas que no se fichan")
    # La política de compras (empresa/05, apartado 2) en la decisión de mantenimiento, por su disponible negativo
    comprobar("cada pedido nuevo pasa por la dirección financiera" in html,
              "B9 la decisión de mantenimiento lleva la aprobación de pedidos por la dirección financiera")
    sin_partir = P["P5"]["tablas"]["recuento"]["pasan"] - P["P5"]["tablas"]["partes_de_las_que_pasan"]["filas"]
    comprobar(f"otras {sin_partir}" in html, f"B9 la página 8 explica las otras {sin_partir} desviaciones")
    # B10 · El CSV lleva cada barra del histograma de las obras, que suman todas las obras, y ningún cero con signo
    filas_csv = (CASO / "informes" / "informe_final_graficos.csv").read_text(encoding="utf-8-sig").splitlines()[1:]
    barras = [int(f.split(";")[4]) for f in filas_csv if f.split(";")[1] == "obras según sus horas de más"]
    comprobar(sum(barras) == len(P["P11"]["tablas"]["obras"]) and len(barras) > 1,
              f"B10 las barras del histograma suman las {len(P['P11']['tablas']['obras'])} obras: {barras}")
    comprobar(not any(f.split(";")[4] == "-0" for f in filas_csv), "B10 el CSV no lleva ningún «-0»")
    # B11 · El cierre previsto se explica con la amortización del registro de activos (reglas 1.22), en sus dos frases
    comprobar("y el presupuesto de noviembre y diciembre. " not in html and "noviembre y diciembre presupuestados;" not in html
              and html.count("la amortización que queda, del registro de activos") == 2,
              "B11 el cierre previsto se explica con la amortización de noviembre y diciembre del registro de activos")
    # B12 · La página 6 dice por qué el error de la reprevisión crece con la amortización del registro (revisión del 30/11)
    def pct1(nombre):
        """Una cifra de la pregunta 2 del JSON, sin signo y con un decimal, como la escribe el informe."""
        v = next(x["valor"] for x in P["P2"]["cifras"] if x["nombre"] == nombre)
        return f"{abs(v):.1f}".replace(".", ",") + " %"
    e681 = "error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el "
    # La frase se lee de una vez: sin la forma comprimida «A junio de 2023 a 2025 erró» (revisión de densidad del 30/11)
    comprobar(f"que falla un {pct1(e681 + 'registro de activos')}; el presupuesto se quedaba un "
              f"{pct1(e681 + 'presupuesto')} corto y tapaba el menor gasto del resto." in html
              and f"en la planta y un {pct1('error máximo de la reprevisión de un centro, sin signo')} en un centro." in html
              and "A junio de" not in html,
              "B12 la página 6 da el error por centro y el de la amortización con el registro y con el presupuesto")
    # B14 · Los resúmenes de las páginas 1 y 8, una idea por frase (revisión de densidad del 30/11)
    comprobar("por debajo de su presupuesto (favorable), pero no es un ahorro." in html
              and "se separan en actividad, cantidad y precio." in html,
              "B14 la página 1 dice que no es un ahorro y la 8 cómo se separan las desviaciones de las toneladas")
    comprobar("es estructural: se busca su causa;" not in html and "es estructural y hay que buscar su causa" in html,
              "B14 la página 7 explica qué es una desviación estructural sin encadenar dos signos")

    # B13 · Fuera de las tablas, favorable y desfavorable se escriben enteras: el lector no tiene que saber qué es F o D
    # (reglas de negocio, apartado 6, versión 1.23)
    sin_tablas = re.sub(r"<table.*?</table>|<svg.*?</svg>|<style.*?</style>|<script.*?</script>", " ", crudo, flags=re.S)
    texto_fd = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin_tablas))
    letras = re.findall(r"\((?:F|D)\)|\d+ D y \d+ F", texto_fd)
    comprobar(not letras, f"B13 sin F ni D sueltas fuera de las tablas: {letras[:5]}")

    # B15 · Las tres omisiones de las auditorías del 05/12/2026 (reglas 1.24). La subactividad de 2026 y la de agosto,
    # sumadas desde su tabla mensual; el escenario de los dos a la vez, rehecho con los flujos de la tabla de P8
    anio = int(j["fecha_datos"][:4])
    sm = P["P6"]["tablas"]["subactividad_mensual"]
    sub = sum(f["subactividad"] for f in sm if f["mes"].startswith(str(anio)))
    sub_ago = sum(f["subactividad"] for f in sm if f["mes"].startswith(f"{anio}-08"))
    comprobar(f"pagaron {es(sub)} de coste fijo por toneladas presupuestadas que no trataron, {es(sub_ago)} de ellos en "
              "agosto, aparte de su parada presupuestada." in html and "Coste de subactividad" in html,
              f"B15 la página 10 da la subactividad de 2026 ({es(sub)}) y la de agosto ({es(sub_ago)}), con su término")
    from decimal import Decimal
    flujos = P["P8"]["tablas"]["flujos"]
    dos = sum(Decimal(repr(f["flujo"])) * (Decimal("1.146") if f["anio"] == 0 else Decimal("0.9"))
              / Decimal("1.082") ** f["anio"] for f in flujos)
    comprobar("La inversión deja de ser rentable si cuesta un 14,6 % más y ahorra un 10 % menos a la vez" in html
              and f"con las dos cosas a la vez baja a {es(float(dos)).replace('-', '−')}" in html,
              f"B15 la página 11 lleva los escenarios: los dos a la vez, {es(float(dos))}")
    comprobar("sin valor residual" in html and "llevan impuestos" in html and "después de confirmar su coste y sus ahorros" in html,
              "B15 los límites de los flujos y la decisión condicionada")
    comprobar(html.count("activo por impuesto diferido") >= 2 and "coste por libra de cobre" in html,
              "B15 el activo por impuesto diferido en la página 12 y en el anexo; el coste por libra en los límites")

    # B16 · Revisión sin memoria del 05/12/2026: lo recibido de los equipos de flotación no lleva la fecha del pedido
    # pendiente. Lo recibido va con la fecha de los datos y el pedido sin recibir, con la suya, de la tabla de P3
    def dma(iso):
        """Una fecha ISO como la escribe el informe, dd/mm/aaaa."""
        return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"
    p700 = [f for f in P["P3"]["tablas"]["antiguos"] if f["elemento_pep"] == el[0]["elemento_pep"]][0]
    comprobar(f"Recibido a {dma(j['fecha_datos'])}" in html
              and f"Pedido el {dma(p700['fecha_pedido'])}, sin recibir" in html
              and f"Recibido el {dma(p700['fecha_pedido'])}" not in html,
              "B16 la tabla de la página 2 no da por recibido en la fecha del pedido pendiente")


if __name__ == "__main__":
    if not SCRIPT.exists():
        print("FALLA: no existe", SCRIPT)
        sys.exit(1)
    mod = cargar()
    parte_a(mod)
    if CON_DATOS:
        parte_b()
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
