"""Pruebas de scripts/09_informe_ejecutivo.py.

Parte A, siempre, con datos pequeños escritos aquí, sin leer informes/ ni data/:
- el contador de palabras para si un apartado pasa de su tope (patrón 07, §1) y no para si cabe;
- la guardia de jerga para con una palabra del método o con «, y», y deja pasar un texto limpio;
- exigir() para cuando una frase dice algo que la cifra no sostiene;
- buscar una cifra que no está en el JSON para el script;
- el HTML lleva el anexo en página nueva, la hoja A4 y ninguna lista sin marca;
- la comprobación del PDF da rojo con cuatro páginas y con el anexo en la página 2, y verde con tres y el anexo en la 3;
- el script no lleva ninguna comprobación con un sí escrito a mano.
Parte B, con --datos: el script lee informes/indicadores.json; cada cifra del texto aprobado
(escrito en el script) sale en el HTML con la misma forma, rehecha aquí desde el JSON por otro camino
(las tablas de las preguntas en lugar de sus cifras resumidas).

Uso:
    python -W error tests/probar_09_informe_ejecutivo.py           # parte A
    python -W error tests/probar_09_informe_ejecutivo.py --datos   # parte A y parte B
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
SCRIPT = CASO / "scripts" / "09_informe_ejecutivo.py"
CON_DATOS = "--datos" in sys.argv[1:]
FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar():
    """Carga el script como módulo, sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("informe_ejecutivo_bajo_prueba", SCRIPT)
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


def parte_a(m):
    """Las guardias del script, cada una con su caso en rojo y su control."""
    # Topes de palabras: 3 palabras con tope 2 para; con tope 3 pasa
    comprobar(para(m, m.contar_y_topar, {"resumen": "<p>uno dos tres</p>"}, {"resumen": 2}),
              "A1 un apartado que pasa de su tope para el script")
    comprobar(not para(m, m.contar_y_topar, {"resumen": "<p>uno <b>dos</b> tres</p>"}, {"resumen": 3}),
              "A1 un apartado que cabe no para; las etiquetas no cuentan como palabras")
    # Jerga
    comprobar(para(m, m.sin_jerga, "Cada suceso se cuenta"), "A2 una palabra del método para el script")
    comprobar(para(m, m.sin_jerga, "Se pide esto, y se aprueba"), "A2 una «, y» para el script")
    comprobar(not para(m, m.sin_jerga, "La planta cierra por debajo de su presupuesto (F)."), "A2 un texto limpio no para")
    # exigir
    comprobar(para(m, m.exigir, 1 > 2, "uno mayor que dos"), "A3 exigir para con una condición falsa")
    comprobar(not para(m, m.exigir, 2 > 1, "dos mayor que uno"), "A3 exigir deja pasar una condición cierta")
    # Una cifra que no está
    P = {"P9": {"cifras": [{"nombre": "x", "valor": 1.0}]}}
    comprobar(para(m, m.cifra, P, "P9", "y"), "A4 una cifra que no está en el JSON para el script")
    comprobar(m.cifra(P, "P9", "x") == 1.0, "A4 una cifra que está se lee del JSON")
    # HTML
    html = m.montar_html({"titulo": "<h1>T</h1>", "anexo": "<h2>Anexo: trabajo realizado</h2><ul><li>a</li></ul>"})
    comprobar("size: A4" in html and "break-before: page" in html and "list-style: none" not in html,
              "A5 el HTML es A4, el anexo va en página nueva y las listas llevan marca")
    # PDF: páginas y sitio del anexo
    comprobar(para(m, m.comprobar_paginas, ["a", "b", "c", "Anexo: trabajo realizado"]),
              "A6 cuatro páginas paran el script")
    comprobar(para(m, m.comprobar_paginas, ["a", "Anexo: trabajo realizado", "c"]),
              "A6 el anexo en la página 2 para el script")
    comprobar(not para(m, m.comprobar_paginas, ["a", "b", "Anexo: trabajo realizado"]),
              "A6 tres páginas con el anexo en la tercera pasan")
    # Error 24
    codigo = SCRIPT.read_text(encoding="utf-8")
    comprobar(m.buscar_si_escritos('x = {"paginas_ok": True}') != [], "A7 el buscador de síes escritos encuentra uno")
    comprobar(m.buscar_si_escritos(codigo) == [], f"A7 el script no lleva síes escritos: {m.buscar_si_escritos(codigo)}")


def parte_b():
    """Las cifras del HTML, rehechas desde las tablas de indicadores.json."""
    j = json.loads((CASO / "informes" / "indicadores.json").read_text(encoding="utf-8"))
    P = {q["id"]: q for q in j["preguntas"]}
    # El HTML pone un espacio que no se parte antes de la unidad; aquí se compara con un espacio normal
    html = (CASO / "informes" / "informe_ejecutivo.html").read_text(encoding="utf-8").replace(" ", " ")
    sal = json.loads((CASO / "informes" / "informe_ejecutivo.json").read_text(encoding="utf-8"))
    comprobar(sal.get("fecha_datos") == j["fecha_datos"], "B0 la misma fecha_datos que indicadores.json")
    pr = {f["proyecto"]: f for f in P["P7"]["tablas"]["proyectos"]}
    sobre = [f for f in pr.values() if f["fd"] == "D"]
    comprobar(len(sobre) == 1, "B1 un solo proyecto acaba por encima de lo aprobado")
    s = sobre[0]
    esperado = f"{round(s['sobre_aprobado']):,}".replace(",", ".") + " €"
    comprobar(esperado in html, f"B1 lo que pasa de lo aprobado, {esperado}, sale en el HTML")
    vc = {f["centro_coste"]: f for f in P["valor"]["tablas"]["por_centro"]}
    mant = round(vc["MANT"]["sobrecoste"])
    comprobar(f"{mant:,}".replace(",", ".") + " €" in html, f"B2 el sobrecoste de mantenimiento, {mant}, sale en el HTML")
    pas = P["P5"]["tablas"]["recuento"]
    comprobar(f"{pas['pasan']} de {pas['filas_con_presupuesto']:,}".replace(",", ".") in html,
              "B3 el recuento del umbral sale en el anexo")
    # Reactivos y bolas de 2026, por la pregunta 5 en lugar de las cifras anuales: cantidad (F) y precio (D)
    rb = [f for f in P["P5"]["tablas"]["reactivos_y_bolas"] if f["mes"].startswith(j["fecha_datos"][:4])]
    cant = round(-sum(f["cantidad"] for f in rb))
    precio = round(sum(f["precio"] for f in rb))
    comprobar(f"{cant:,}".replace(",", ".") + " €" in html and f"{precio:,}".replace(",", ".") + " €" in html,
              f"B4 reactivos y bolas de 2026, cantidad {cant} y precio {precio}, salen en el HTML")
    # El pedido de la ampliación: el comprometido de la partida que se pasa, desde la tabla de elementos
    el = [f for f in P["P7"]["tablas"]["elementos"] if f["proyecto"] == s["proyecto"] and f["prevision"] > f["presupuesto"] + 0.005]
    comprobar(len(el) == 1 and f"{round(el[0]['comprometido']):,}".replace(",", ".") + " €" in html,
              "B7 el pedido sin recibir de la partida que se pasa sale en el HTML")
    # La séptima acción, la de las obras solares: las obras en revisión y la mano de obra sin cargar, desde sus tablas
    tot = P["P11"]["tablas"]["totales"]
    sin_cargar = round(sum(f["sin_cargar"] for f in P["P11"]["tablas"]["mano_obra_sin_cargar"]))
    comprobar("siete acciones" in html and f"{tot['obras_en_revision']} de {tot['obras']} obras" in html
              and f"{sin_cargar:,}".replace(",", ".") + " €" in html,
              f"B8 la séptima acción, con {tot['obras_en_revision']} de {tot['obras']} obras y {sin_cargar} € sin cargar")
    # B9 · El menor consumo de reactivos no se presenta como parte del menor gasto de la planta: se miden contra
    # presupuestos distintos (ajustado a las toneladas y fijo); lo cazó el auditor del informe final el 28/11/2026
    neta = round(-[c["valor"] for c in P["valor"]["cifras"] if c["nombre"] == "desviación neta de la planta de 2026"][0])
    comprobar(f"de los {neta:,}".replace(",", ".") + " €" not in html and "Por el cierre previsto" not in html,
              "B9 sin «de los … € de menor gasto» ni la decisión 3 justificada por el cierre previsto")
    comprobar("cada pedido nuevo pasa por la dirección financiera" in html,
              "B10 la recomendación de mantenimiento lleva la aprobación de pedidos por la dirección financiera")
    # B11 · Los límites dicen que la amortización de noviembre y diciembre sale del registro de activos (reglas 1.22)
    comprobar("noviembre y diciembre van con su presupuesto." not in html and "registro de activos" in html,
              "B11 los límites dicen que la amortización que queda sale del registro de activos")
    crudo = (CASO / "informes" / "informe_ejecutivo.html").read_text(encoding="utf-8")

    # B12 · Fuera de las tablas, favorable y desfavorable se escriben enteras: el lector no tiene que saber qué es F o D
    # (reglas de negocio, apartado 6, versión 1.23)
    sin_tablas = re.sub(r"<table.*?</table>|<svg.*?</svg>|<style.*?</style>|<script.*?</script>", " ", crudo, flags=re.S)
    texto_fd = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin_tablas))
    letras = re.findall(r"\((?:F|D)\)|\d+ D y \d+ F", texto_fd)
    comprobar(not letras, f"B12 sin F ni D sueltas fuera de las tablas: {letras[:5]}")
    comprobar("F es favorable" not in texto_fd, "B12 sin la definición de F y D, que ya no hace falta")
    # B13 · Ninguna frase comprimida: los límites en frases enteras y cada recomendación dice de qué hallazgo sale
    # (revisión de densidad del 30/11)
    for comprimida in ("lleva diez meses:", "; la amortización, con", "Casi todo lo antiguo", ". Por los ", ". Por su "):
        comprobar(comprimida not in texto_fd, f"B13 el texto no dice «{comprimida}»")
    comprobar("salvo la amortización, que sale del registro de activos" in texto_fd,
              "B13 los límites dicen en una frase de dónde sale la amortización de noviembre y diciembre")
    comprobar(sal["paginas"] <= 3 and sal["pagina_del_anexo"] == 3, f"B5 páginas: {sal['paginas']}, anexo en {sal['pagina_del_anexo']}")
    comprobar(all(v <= sal["topes"][k] for k, v in sal["palabras"].items()), f"B6 palabras dentro de sus topes: {sal['palabras']}")
    # B14 · La inversión con los escenarios de las reglas 1.24: el de los dos a la vez, rehecho con los flujos de P8, y
    # la recomendación condicionada; los límites de los flujos
    from decimal import Decimal
    dos = sum(Decimal(repr(f["flujo"])) * (Decimal("1.146") if f["anio"] == 0 else Decimal("0.9"))
              / Decimal("1.082") ** f["anio"] for f in P["P8"]["tablas"]["flujos"])
    dos_txt = f"{round(float(dos)):,}".replace(",", ".").replace("-", "−") + " €"
    comprobar(dos_txt in texto_fd and "14,6 %" in texto_fd and "tras confirmar su coste y sus ahorros" in texto_fd,
              f"B14 la inversión con el escenario de los dos a la vez ({round(float(dos))} €) y la recomendación condicionada")
    comprobar("sin valor residual" in texto_fd, "B14 los límites de los flujos de la inversión")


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
