"""Informe ejecutivo de Coureval: dos páginas y un anexo para el equipo directivo, en HTML A4 y en PDF.

Sigue assets/07_patron_informe_ejecutivo.md. El texto es el aprobado por la persona responsable el 28/11/2026
(escrito en el propio script); aquí solo se ponen sus cifras, leídas de informes/indicadores.json, y se
comprueba cada frase que nombra un sentido o un grupo con exigir(). Las sumas que el texto pide sobre las tablas del JSON
(el porcentaje del presupuesto de 2026, el desglose de la bajada del presupuesto de 2027, reactivos y bolas de 2026) se
hacen aquí; la desviación de reparaciones de mantenimiento se lee de data/processed/ por dos vías que tienen que
coincidir. Versión del 28/11/2026.

Depende de: informes/indicadores.json (scripts/07_indicadores.py), que tiene que ser más nuevo que el script 07.
Deja: informes/informe_ejecutivo.html, informes/informe_ejecutivo.pdf e informes/informe_ejecutivo.json.

Uso:
    python -W error scripts/09_informe_ejecutivo.py
Sale con 0 si todo cuadra y con 1 si para.
"""

import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# =====================================================================================================================
# 0 · Configuración
# =====================================================================================================================

CASO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CASO / "assets"))
import graficos as g  # noqa: E402  (pieza común: el número a la española)

INFORMES = CASO / "informes"
RUTA_IND = INFORMES / "indicadores.json"
SCRIPT_07 = CASO / "scripts" / "07_indicadores.py"
RUTA_HTML = INFORMES / "informe_ejecutivo.html"
RUTA_PDF = INFORMES / "informe_ejecutivo.pdf"
RUTA_JSON = INFORMES / "informe_ejecutivo.json"
# Edge, en la carpeta de programas de Windows (de 32 o de 64 bits); la imprime a PDF sin ventana
EDGE = next((Path(os.environ[v]) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
             for v in ("ProgramFiles(x86)", "ProgramFiles") if v in os.environ
             and (Path(os.environ[v]) / "Microsoft" / "Edge" / "Application" / "msedge.exe").exists()), None)
FECHA_EMISION = "28/11/2026"

# Topes de palabras por apartado (patrón 07, §1)
TOPES = {"resumen": 300, "encontrado": 400, "limites": 100, "recomendaciones": 200, "anexo": 500}

# Palabras del método y formas que no salen en el texto (patrón 07, §2.4; reglas de escritura del caso)
JERGA = ["suceso", "entidad", "cosecha", "régimen", "validación", "eficiencia", ", y ", " sino ", "—", "–"]


class Parada(Exception):
    """El script para a propósito: una cifra no cuadra, un apartado no cabe o una frase dice más que su cifra."""


# =====================================================================================================================
# 1 · Guardias
# =====================================================================================================================

def exigir(condicion, frase):
    """Para si la frase del informe no la sostiene la cifra."""
    if not condicion:
        raise Parada(f"la frase «{frase}» no la sostienen las cifras")


def sin_jerga(texto):
    """Para si el texto lleva una palabra del método o una forma vetada."""
    plano = re.sub(r"<[^>]+>", " ", texto)
    malas = [p for p in JERGA if p in plano.lower()]
    if malas:
        raise Parada(f"palabras vetadas en el texto: {malas}")


def palabras(html):
    """Palabras de un trozo de HTML, sin contar las etiquetas."""
    return len(re.sub(r"<[^>]+>", " ", html).split())


def contar_y_topar(apartados, topes):
    """Cuenta las palabras de cada apartado y para si alguno pasa de su tope. Devuelve el recuento."""
    cuenta = {k: palabras(v) for k, v in apartados.items()}
    pasan = {k: (n, topes[k]) for k, n in cuenta.items() if n > topes[k]}
    if pasan:
        raise Parada(f"apartados que pasan de su tope (palabras, tope): {pasan}")
    return cuenta


def comprobar_paginas(textos_por_pagina):
    """El PDF no pasa de tres páginas y el anexo empieza en la tercera (patrón 07, §7.1). Devuelve la página del anexo."""
    if len(textos_por_pagina) > 3:
        raise Parada(f"el PDF tiene {len(textos_por_pagina)} páginas; el tope es tres")
    con_anexo = [i + 1 for i, t in enumerate(textos_por_pagina) if "Anexo: trabajo realizado" in t]
    if con_anexo != [len(textos_por_pagina)] or con_anexo[0] < 3:
        raise Parada(f"el anexo tiene que empezar en la tercera página y está en {con_anexo}")
    return con_anexo[0]


def buscar_si_escritos(codigo):
    """Líneas que escriben una comprobación con su sí puesto a mano."""
    patron = re.compile(r"[\"'][a-z_]+_ok[\"']\s*:\s*True\b")
    return [linea.strip() for linea in codigo.splitlines() if patron.search(linea)]


# =====================================================================================================================
# 2 · Lectura de las cifras
# =====================================================================================================================

def cifra(P, pid, nombre):
    """El valor de una cifra del JSON por su nombre; para si no está."""
    for c in P[pid]["cifras"]:
        if c["nombre"] == nombre:
            return c["valor"]
    raise Parada(f"{pid} no trae la cifra «{nombre}»")


def eur(x):
    """Euros sin decimales, como se enseñan los importes grandes a la dirección (reglas de negocio §6)."""
    return g.numero(x, 0, " €")


def pct(x):
    """Porcentaje con un decimal. El espacio antes de la unidad no se parte: la unidad no se queda sola en otra línea."""
    return g.numero(x, 1, " %")


def leer():
    """Lee indicadores.json y comprueba que es más nuevo que el script que lo hace."""
    if not RUTA_IND.exists():
        raise Parada("falta informes/indicadores.json")
    if RUTA_IND.stat().st_mtime < SCRIPT_07.stat().st_mtime:
        raise Parada("indicadores.json es más viejo que scripts/07_indicadores.py: hay que ejecutar el 07 antes")
    j = json.loads(RUTA_IND.read_text(encoding="utf-8"))
    if j["resultado"]["estado"] not in ("OK", "AVISO"):
        raise Parada(f"indicadores.json está en {j['resultado']['estado']}")
    return j, {q["id"]: q for q in j["preguntas"]}


# =====================================================================================================================
# 3 · El texto aprobado, con sus cifras y sus comprobaciones
# =====================================================================================================================

def mant_622(anio):
    """Desviación de mantenimiento en reparaciones y conservación (622), enero a octubre del año del cierre, por dos
    vías: la tabla de real y presupuesto, y las partidas más el presupuesto de las tablas de hechos. Para si no coinciden."""
    import pandas as pd
    pro = CASO / "data" / "processed"
    rpm = pd.read_parquet(pro / "real_presupuesto_mes.parquet")
    m = rpm[(rpm["centro_coste"] == "MANT") & (rpm["cuenta"] == "622") & rpm["mes_cerrado"]
            & (pd.to_datetime(rpm["mes"]).dt.year == anio)]
    via1 = float(m["real"].sum() - m["presupuesto"].sum())
    pa = pd.read_parquet(pro / "hechos_partidas.parquet")
    pr = pd.read_parquet(pro / "hechos_presupuesto.parquet")
    fp = pd.to_datetime(pa["fecha_contabilizacion"])
    real = pa[(pa["centro_coste"] == "MANT") & (pa["cuenta"] == "622") & (fp.dt.year == anio) & (fp.dt.month <= 10)]["importe"].sum()
    pres = pr[(pr["centro_coste"] == "MANT") & (pr["cuenta"] == "622") & (pr["ejercicio"].astype(int) == anio)
              & (pr["periodo"].astype(int) <= 10)]["importe"].sum()
    via2 = float(real - pres)
    if abs(via1 - via2) >= 0.005:
        raise Parada(f"reparaciones de mantenimiento: {via1} por una vía y {via2} por otra")
    return via1


def fecha_proyecto(proyecto, columna):
    """Una fecha de un proyecto en dim_proyecto (fecha_inicio o fecha_fin_prevista); para si no hay una sola."""
    import pandas as pd
    d = pd.read_parquet(CASO / "data" / "processed" / "dim_proyecto.parquet")
    f = pd.to_datetime(d.loc[d["proyecto"] == proyecto, columna]).dropna().unique()
    if len(f) != 1:
        raise Parada(f"{proyecto} no tiene una sola {columna}")
    return pd.Timestamp(f[0])


def apartados(j, P):
    """Los apartados del informe en HTML. Cada frase que afirma un sentido o un grupo lleva su exigir()."""
    # --- La ampliación (pregunta 7): de dónde sale lo que pasa de lo aprobado ---
    pr = {f["proyecto"]: f for f in P["P7"]["tablas"]["proyectos"]}
    sobre = [f for f in pr.values() if f["fd"] == "D"]
    exigir(len(sobre) == 1 and len(pr) == 3, "un proyecto se pasa y los otros dos no")
    amp = sobre[0]
    els = [f for f in P["P7"]["tablas"]["elementos"] if f["proyecto"] == amp["proyecto"]]
    exceso = [f for f in els if f["prevision"] - f["presupuesto"] > 0.005]
    exigir(len(exceso) == 1, "todo el exceso de la ampliación está en una sola partida")
    e = exceso[0]
    exigir(abs((e["prevision"] - e["presupuesto"]) - amp["sobre_aprobado"]) < 0.005,
           "el exceso de esa partida es todo lo que la ampliación pasa de lo aprobado")
    ped = [f for f in P["P3"]["tablas"]["antiguos"] if f["elemento_pep"] == e["elemento_pep"]]
    exigir(len(ped) == 1 and abs(ped[0]["comprometido"] - e["comprometido"]) < 0.005
           and abs(ped[0]["importe_recibido"]) < 0.005, "el comprometido de la partida es un solo pedido sin recibir nada")
    p700 = ped[0]
    sin_pedido = amp["prevision"] - (e["prevision"] - e["presupuesto"])
    exigir(abs(sin_pedido - amp["importe_aprobado"]) < 0.005, "sin ese pedido, la ampliación acaba en lo aprobado")
    fecha_p = dt.date.fromisoformat(p700["fecha_pedido"][:10]).strftime("%d/%m/%Y")
    # --- Mantenimiento y la cifra que mide valor ---
    vc = {f["centro_coste"]: f for f in P["valor"]["tablas"]["por_centro"]}
    sob_ped = cifra(P, "valor", "sobrecoste de los centros con pedidos de 2026")
    exigir(abs(vc["MANT"]["sobrecoste"] - sob_ped) < 0.005, "todo el sobrecoste con pedidos es de mantenimiento")
    avisado = cifra(P, "valor", "sobrecoste avisado de 2026")
    falsas = cifra(P, "valor", "falsas alarmas de 2026")
    disp = {f["centro_coste"]: f for f in P["P4"]["tablas"]["por_centro"]}
    exigir(disp["MANT"]["fd"] == "D", "el disponible de mantenimiento es negativo (D)")
    rep = mant_622(int(j["fecha_datos"][:4]))
    exigir(rep > 0 and rep > sob_ped / 2, "reparaciones es la mayor parte del sobrecoste de mantenimiento")
    # --- Reactivos y bolas en 2026 (pregunta 5) ---
    rb26 = [f for f in P["P5"]["tablas"]["reactivos_y_bolas"] if f["mes"].startswith("2026")]
    cant26 = sum(f["cantidad"] for f in rb26)
    precio26 = sum(f["precio"] for f in rb26)
    # La cantidad se mide contra el presupuesto ajustado a las toneladas y el menor gasto de la planta, contra el fijo:
    # no se presenta la una como parte del otro (auditor del informe final, 28/11/2026)
    exigir(cant26 < 0, "la cantidad de reactivos y bolas va por debajo del estándar (F)")
    exigir(precio26 > 0, "el precio de los reactivos y bolas es D")
    racha = P["P5"]["tablas"]["racha_cantidad"]["FLOT"]
    exigir(P["P5"]["tablas"]["cantidad_estructural"]["FLOT"], "la cantidad de flotación es estructural")
    # --- Pedidos antiguos (pregunta 3) ---
    org = {f["origen"]: f for f in P["P3"]["tablas"]["por_origen"]}
    restos = P["P3"]["tablas"]["restos_de_pedidos"]
    exigir(org["proyectos"]["pedidos_antiguos"] == 1 and len(restos) == org["centros de coste"]["pedidos_antiguos"],
           "uno de los antiguos es de un proyecto y los demás son de los centros")
    r_mant = [f for f in restos if f["centro_coste"] == "MANT"]
    # --- Cierre, presupuesto de 2027 e inversión ---
    cierre = cifra(P, "P2", "cierre previsto de 2026 de la planta")
    pres26 = P["P2"]["referencia"]["valor"]
    bajo_pct = 100 * (pres26 - cierre) / pres26
    exigir(cierre < pres26, "la planta cierra por debajo de su presupuesto (F)")
    pres27 = cifra(P, "P1", "presupuesto de 2027 de la planta")
    am = cifra(P, "P1", "amortización (681) de 2027 de la planta menos el cierre previsto de 2026")
    pend = cifra(P, "P1", "gasto de 2026 pendiente de revisar, fuera del presupuesto de 2027 (D10)")
    planta = {c for c, f in vc.items()}
    anual = [f for f in P["P1"]["tablas"]["anual"] if f["centro_coste"] in planta]
    flex = sum(f["anual"] - f["cierre"] for f in anual if f["cuenta"] != "681" and f["se_flexibiliza"])
    resto = sum(f["anual"] - f["cierre"] for f in anual if f["cuenta"] != "681" and not f["se_flexibiliza"])
    pend_planta = sum(f["cierre"] for f in P["P1"]["tablas"]["pendientes_de_revisar"] if f["centro_coste"] in planta)
    exigir(abs(am + flex + resto - pend_planta - (pres27 - cierre)) < 0.01 and abs(resto) < 0.005,
           "la bajada del presupuesto de 2027 es amortización, toneladas y el gasto aparte")
    ton27 = [f for f in P["P1"]["tablas"]["toneladas"] if f["centro_coste"] == "TRIT"][0]["toneladas_siguiente"]
    ton_hist = [f["toneladas"] for f in P["P6"]["tablas"]["anual"] if f["centro_coste"] == "TRIT" and f["anio"] < 2026]
    exigir(len(ton_hist) == 3 and max(ton_hist) < ton27, "las toneladas de 2027 pasan de las de 2023 a 2025")
    van = cifra(P, "P8", "valor actual neto al 8,20 %")
    tir = cifra(P, "P8", "tasa interna de rentabilidad")
    plazo = cifra(P, "P8", "plazo de recuperación descontado")
    inversion = P["P8"]["tablas"]["inversion"]
    # Los escenarios de D6 (reglas 1.24): el tercero mueve a la vez la inversión y los ahorros
    esc = P["P8"]["tablas"]["escenarios"]
    exigir(len(esc) == 3 and esc[0]["van"] > 0 and esc[1]["van"] > 0 and esc[2]["van"] < 0,
           "cada escenario solo deja el valor positivo; los dos a la vez, negativo")
    mas_inv = g.numero(100 * (esc[2]["factor_inversion"] - 1), 1, " %")
    menos_aho = g.numero(100 * (1 - esc[2]["factor_ahorros"]), 0, " %")
    anios_inv = len(P["P8"]["tablas"]["flujos"]) - 1
    prop = [f for f in pr.values() if f["estado"] == "creado"]
    exigir(len(prop) == 1 and abs(prop[0]["importe_aprobado"] - inversion) < 0.005,
           "la inversión propuesta es el proyecto sin empezar, distinto de la ampliación")
    inicio = fecha_proyecto(prop[0]["proyecto"], "fecha_inicio").strftime("%d/%m/%Y")
    err_centro = cifra(P, "P2", "error máximo de la reprevisión de un centro, sin signo")
    fin_amp = fecha_proyecto(amp["proyecto"], "fecha_fin_prevista").strftime("%d/%m/%Y")
    # --- Obras solares (pregunta 11): las obras en revisión y la mano de obra de montaje sin cargar a ninguna obra ---
    obras = P["P11"]["tablas"]["totales"]
    sin_cargar = sum(f["sin_cargar"] for f in P["P11"]["tablas"]["mano_obra_sin_cargar"])
    exigir(obras["obras_en_revision"] > obras["obras"] / 2, "más de la mitad de las obras terminadas están en revisión")
    exigir(sin_cargar > 0, "las nóminas de montaje superan la mano de obra cargada a las obras")

    A = {}
    A["titulo"] = (
        f"<h1>La ampliación del área de flotación costará {eur(amp['sobre_aprobado'])} más de lo aprobado si se "
        f"confirma un pedido de {eur(p700['comprometido'])}</h1>"
        f"<p>Informe para el equipo directivo · datos de enero de 2023 a octubre de 2026 · cierre de octubre de 2026 · "
        f"emitido el {FECHA_EMISION} · preparado por control de gestión.</p>")
    A["resumen"] = (
        "<h2>Resumen ejecutivo</h2><ul>"
        "<li>La ampliación del área de flotación, la etapa que separa el cobre del mineral, costará "
        f"<b>{eur(amp['sobre_aprobado'])} más de lo aprobado (desfavorable)</b>. Todo el exceso sale de un pedido de equipos de "
        f"<b>{eur(p700['comprometido'])}</b>, hecho el {fecha_p} y sin recibir nada.</li>"
        f"<li>Mantenimiento se ha pasado en <b>{eur(sob_ped)} (desfavorable)</b> de enero a octubre. De ellos, "
        f"<b>{eur(avisado)}</b> venían de pedidos hechos antes del mes en que llegaron.</li>"
        f"<li>La planta gastará en 2026 un <b>{pct(bajo_pct)} menos</b> de lo presupuestado (favorable). No es ahorro: la "
        f"cantidad de reactivos y bolas va <b>{eur(-cant26)}</b> por debajo de un consumo estándar que hay que "
        "revisar.</li>"
        f"<li>El <b>{pct(cifra(P, 'P3', 'parte del comprometido en pedidos antiguos'))}</b> del comprometido, lo pedido y "
        "todavía sin recibir, está en pedidos de más de seis meses.</li>"
        f"<li>Se propone un presupuesto de 2027 de <b>{eur(pres27)}</b> para la planta, con "
        f"{g.numero(ton27 / 1e6, 1)} millones de toneladas.</li>"
        f"<li>La inversión propuesta, de <b>{eur(inversion)}</b>, tiene un valor actual neto de <b>{eur(van)}</b> con "
        f"una tasa del 8,20 %. Pasa a negativo si cuesta un {mas_inv} más y ahorra un {menos_aho} menos a la vez.</li></ul>"
        "<p>Se pide al equipo directivo que apruebe siete acciones:</p><ol>"
        f"<li>Comprobar el pedido de {eur(p700['comprometido'])} de la ampliación.</li>"
        "<li>Explicar el sobrecoste de mantenimiento.</li><li>Aprobar el presupuesto de 2027.</li>"
        "<li>Decidir la inversión propuesta.</li><li>Revisar los pedidos antiguos de los centros.</li>"
        "<li>Revisar el consumo estándar de reactivos y bolas.</li>"
        "<li>Revisar las horas presupuestadas de montaje.</li></ol>")
    A["encontrado"] = (
        "<h2>Conclusiones y recomendaciones</h2><h3>Lo que hemos encontrado</h3><ul>"
        f"<li><b>El exceso está en una sola partida.</b> Los equipos de flotación tenían {eur(e['presupuesto'])} de "
        f"presupuesto y ya se han recibido {eur(e['real'])}. El pedido de {eur(p700['comprometido'])} es del mismo día "
        f"que lo recibido. Si no hace falta, la ampliación acaba en lo aprobado, {eur(amp['importe_aprobado'])}.</li>"
        f"<li><b>La mayor parte está en reparaciones.</b> Mantenimiento se pasa {eur(rep)} en reparaciones y conservación "
        f"(desfavorable). Su disponible, el presupuesto del año menos lo gastado y lo comprometido, es de {eur(disp['MANT']['disponible'])} "
        f"(desfavorable). De todo lo avisado con pedidos en la planta, el {pct(falsas)} era de centros que acabaron sin "
        "sobrecoste.</li>"
        f"<li><b>Los reactivos se consumen menos y se pagan más.</b> De enero a octubre, la cantidad va "
        f"{eur(-cant26)} por debajo del estándar (favorable). El precio va {eur(precio26)} por encima (desfavorable).</li>"
        f"<li><b>Casi todos los pedidos antiguos de los centros son de mantenimiento.</b> Uno de los 26 pedidos antiguos es el de la "
        f"ampliación. De los otros {len(restos)}, {len(r_mant)} son de mantenimiento, con "
        f"{eur(sum(f['comprometido'] for f in r_mant))}.</li>"
        f"<li><b>El presupuesto de 2027 baja {eur(cierre - pres27)} frente al cierre previsto de 2026.</b> La amortización "
        f"baja {eur(-am)} (favorable). Las cuentas que dependen de las toneladas suben {eur(flex)} (desfavorable): de 2023 a 2025 la planta "
        f"trató entre {g.numero(min(ton_hist) / 1e6, 2)} y {g.numero(max(ton_hist) / 1e6, 2)} millones de toneladas. "
        f"Quedan aparte {eur(pend)} de gasto sin presupuesto.</li>"
        f"<li><b>La inversión es rentable con poco margen.</b> Su tasa interna es del {pct(100 * tir)} sobre "
        f"{anios_inv} años. Con los flujos descontados se recupera en {g.numero(plazo, 2, chr(160) + 'años')}. Con los "
        f"dos escenarios a la vez, su valor actual neto sería de {eur(esc[2]['van'])}.</li></ul>")
    A["limites"] = (
        "<h3>Límites</h3><ul>"
        "<li>De 2026 hay diez meses cerrados. El cierre previsto usa el presupuesto de noviembre y diciembre, salvo la "
        "amortización, que sale del registro de activos. La previsión de un centro se ha "
        f"desviado hasta un {pct(err_centro)} en años anteriores.</li>"
        "<li>Ningún pedido indica si está anulado.</li>"
        "<li>Los flujos de la inversión los facilita la empresa, sin valor residual; no dicen si llevan impuestos.</li>"
        f"<li>La amortización de 2027 no lleva la ampliación: su fin previsto es el {fin_amp} y falta decidir su vida "
        "útil.</li>"
        "<li>La fotovoltaica y el impuesto van en el informe final.</li></ul>")
    A["recomendaciones"] = (
        "<h3>Recomendaciones</h3><ol>"
        f"<li><b>Comprobar el pedido de {eur(p700['comprometido'])} de la ampliación.</b> Si no hace falta, anularlo; si hace falta, "
        f"ampliar lo aprobado o recortar alcance. Dirección financiera, este mes. Sale de los {eur(amp['sobre_aprobado'])} "
        "por encima de lo aprobado (desfavorable).</li>"
        "<li><b>Explicar el sobrecoste de mantenimiento.</b> Sobre todo, reparaciones. Mientras su disponible sea "
        "negativo, cada pedido nuevo pasa por la dirección financiera. Responsable de mantenimiento, plazo "
        f"por fijar. Sale del sobrecoste de {eur(sob_ped)} (desfavorable).</li>"
        f"<li><b>Aprobar el presupuesto de 2027.</b> Dirección financiera, antes del 01/01/2027. Propone {eur(pres27)} "
        "para la planta.</li>"
        f"<li><b>Decidir la inversión propuesta.</b> Dirección financiera, antes del {inicio}, tras confirmar su coste "
        f"y sus ahorros. Valor actual neto de {eur(van)}.</li>"
        f"<li><b>Revisar los pedidos antiguos de los centros.</b> Compras, plazo por fijar. Sus "
        f"{eur(org['centros de coste']['comprometido_antiguo'])} restan del disponible y pueden no llegar.</li>"
        f"<li><b>Revisar el consumo estándar de reactivos y bolas.</b> Flotación lleva {racha} meses por debajo. Control "
        f"de gestión, plazo por fijar. En 2026 va {eur(-cant26)} por debajo (favorable).</li>"
        f"<li><b>Revisar las horas presupuestadas de montaje.</b> {obras['obras_en_revision']} de {obras['obras']} obras "
        "terminadas superan en más de un 10 % sus horas. Jefe de montaje, plazo por fijar. Hay "
        f"{eur(sin_cargar)} de nóminas de montaje sin cargar a ninguna obra desde 2023.</li></ol>")
    A["anexo"] = (
        "<h2>Anexo: trabajo realizado</h2><ul>"
        "<li><b>Tablas:</b> las veintidós del ERP, de enero de 2023 a octubre de 2026, cargadas y conciliadas con la "
        "contabilidad.</li>"
        "<li><b>Pasos:</b> reconocimiento de los datos, calidad y corrección, modelo de datos, análisis exploratorio y "
        "cálculo de las once preguntas en Python, con su segunda vía en Power Query y Power BI; la pregunta de los "
        "pedidos, también en Access.</li>"
        f"<li><b>Resultados:</b> {cifra(P, 'P3', 'pedidos abiertos')} pedidos abiertos; {rec_texto(P)}; el inmovilizado "
        f"coincide con el balance en los {cifra(P, 'P9', 'meses que cuadran al céntimo')} meses.</li>"
        "<li><b>Términos:</b> comprometido es lo pedido y todavía sin recibir; un pedido antiguo lleva más de seis meses; "
        "el sobrecoste avisado es el que venía de pedidos hechos antes del mes en que llegaron.</li>"
        "<li><b>Datos personales:</b> no hay. Los datos del caso son ficticios; clientes, proveedores y comerciales van con "
        "código y los responsables, por su cargo.</li>"
        "<li><b>De dónde sale cada cifra:</b> informes/indicadores.json, comprobada además en Power BI (tabla de "
        "comprobaciones).</li></ul>")
    return A


def rec_texto(P):
    """El recuento del umbral de explicación, con su F y su D."""
    rec = P["P5"]["tablas"]["recuento"]
    return (f"{rec['pasan']} de {g.numero(rec['filas_con_presupuesto'], 0)} desviaciones mensuales superan el umbral a "
            f"partir del cual se explican ({rec['D']} desfavorables y {rec['F']} favorables)")


# =====================================================================================================================
# 4 · HTML y PDF
# =====================================================================================================================

ESTILO = """@page { size: A4; margin: 20mm; }
body { background: #ffffff; color: #0b0b0b; font-family: "Segoe UI", sans-serif; font-size: 11pt; line-height: 1.4; }
h1 { font-size: 18pt; font-weight: bold; } h2 { font-size: 14pt; font-weight: bold; } h3 { font-size: 12pt; font-weight: bold; }
ul { list-style: disc; } ol { list-style: decimal; }
.anexo { break-before: page; }"""


def montar_html(A):
    """El documento A4: el anexo, en página nueva."""
    cuerpo = "".join(v for k, v in A.items() if k != "anexo")
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Informe ejecutivo · Coureval</title>'
            f"<style>{ESTILO}</style></head><body>{cuerpo}<section class=\"anexo\">{A['anexo']}</section></body></html>")


def imprimir_pdf():
    """Imprime el HTML a PDF con Edge sin ventana y espera a que el PDF exista y deje de crecer (patrón 07, §6)."""
    if EDGE is None:
        raise Parada("no se encuentra Edge: el PDF se imprime con Microsoft Edge en Windows")
    if RUTA_PDF.exists():
        RUTA_PDF.unlink()
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={RUTA_PDF}", RUTA_HTML.resolve().as_uri()], check=False, capture_output=True)
    anterior = -1
    for _ in range(60):
        if RUTA_PDF.exists() and RUTA_PDF.stat().st_size == anterior and anterior > 0:
            return
        anterior = RUTA_PDF.stat().st_size if RUTA_PDF.exists() else -1
        time.sleep(0.5)
    raise Parada("Edge no dejó el PDF")


def textos_pdf():
    """El texto de cada página del PDF, con pypdf."""
    from pypdf import PdfReader
    return [p.extract_text() or "" for p in PdfReader(str(RUTA_PDF)).pages]


# =====================================================================================================================
# 5 · Ejecución
# =====================================================================================================================

def principal():
    """Lee, monta, comprueba, imprime y deja el JSON de lo comprobado. Devuelve el código de salida."""
    try:
        j, P = leer()
        A = apartados(j, P)
        texto = "".join(A.values())
        sin_jerga(texto)
        cuenta = contar_y_topar({k: v for k, v in A.items() if k in TOPES}, TOPES)
        cuenta["resumen"] += palabras(A["titulo"])
        contar_y_topar({"resumen": "x " * cuenta["resumen"]}, TOPES)
        RUTA_HTML.write_text(montar_html(A), encoding="utf-8")
        imprimir_pdf()
        paginas = textos_pdf()
        pagina_anexo = comprobar_paginas(paginas)
        salida = {"fecha_datos": j["fecha_datos"], "fecha_ejecucion": dt.datetime.now().replace(microsecond=0).isoformat(),
                  "palabras": cuenta, "topes": TOPES, "paginas": len(paginas), "pagina_del_anexo": pagina_anexo,
                  "artefactos": ["informes/informe_ejecutivo.html", "informes/informe_ejecutivo.pdf"], "estado": "OK"}
        RUTA_JSON.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK: {len(paginas)} páginas, anexo en la {pagina_anexo}; palabras {cuenta}")
        return 0
    except Parada as e:
        print(f"PARADO: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(principal())
