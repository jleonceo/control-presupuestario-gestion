"""Informe final de Coureval: quince páginas y el anexo para la dirección financiera, en HTML.

Sigue assets/05_patron_informe_final.md, por resultados. El texto es el aprobado por la persona responsable el
28/11/2026 (escrito en el propio script); aquí solo se ponen sus cifras, leídas de
informes/indicadores.json, y se comprueba cada frase que nombra un sentido o un grupo con exigir(). El informe no
calcula cifras nuevas: suma filas de las tablas del JSON cuando el texto lo pide (los molinos de 2023 a 2025, el
comprometido reciente) y lee de data/processed/ la desviación de reparaciones de mantenimiento por dos vías que tienen
que coincidir, como el informe ejecutivo.

Depende de: informes/indicadores.json (scripts/07_indicadores.py), que tiene que ser más nuevo que el script 07; las
piezas assets/informe.py y assets/graficos.py, usadas desde assets/ sin copiarlas.
Deja: informes/informe_final.html, informes/informe_final_graficos.csv e informes/informe_final.json.

Uso:
    python -W error scripts/10_informe_final.py
Sale con 0 si todo cuadra y con 1 si para.
"""

import csv
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

# =====================================================================================================================
# 0 · Configuración
# =====================================================================================================================

CASO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CASO / "assets"))
import graficos as g  # noqa: E402  (pieza común: gráficos y número a la española)
from informe import Informe  # noqa: E402  (pieza común: páginas, panel y cuenta de alto)

INFORMES = CASO / "informes"
PROCESSED = CASO / "data" / "processed"
RUTA_IND = INFORMES / "indicadores.json"
SCRIPT_07 = CASO / "scripts" / "07_indicadores.py"
RUTA_HTML = INFORMES / "informe_final.html"
RUTA_CSV = INFORMES / "informe_final_graficos.csv"
RUTA_JSON = INFORMES / "informe_final.json"
ENTORNO = "control_presupuestario"  # el entorno de conda de environment.yml

# El título del informe lleva la condición del pedido, como el del ejecutivo: sin él, la ampliación acaba en lo aprobado
TITULO = "La ampliación del área de flotación costará {sobre} más de lo aprobado si se confirma un pedido de {pedido}"
LECTOR = ("Para la dirección financiera. Datos de enero de 2023 a octubre de 2026; el mes que se cierra es octubre de "
          "2026. Preparado por control de gestión. En las tablas, F es favorable y D, desfavorable.")

# Orden fijo de las páginas que no son anexo: de él salen los números de página que citan otras páginas
CLAVES = ["resumen", "ampliacion", "mantenimiento", "avisos", "antiguos", "cierre", "reactivos", "desviaciones",
          "presupuesto", "tonelada", "inversion", "inmovilizado", "obras", "limites", "decision"]

CENTROS = ["TRIT", "MOLI", "FLOT", "EXPE", "MANT", "ENER", "LABO", "ADMI", "MONT", "GGSO"]
LETRA = {5: "cinco", 6: "seis", 7: "siete"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
         "diciembre"]

# Formas y nombres que no salen fuera del anexo (reglas de escritura del caso; patrón 05, §4)
JERGA = [r", y ", r"\bsino\b", "—", "–", r"\beficiencia\b", r"\bmensualiz", r"\bsuceso\b"]
JERGA += [rf"\b{c}\b" for c in CENTROS]
# Términos fijados con sus sinónimos prohibidos (patrón 05, §4)
SINONIMOS = [r"\bahorro de la planta\b", r"\bpedidos viejos\b", r"\bpendiente de recibir\b", r"\bsaldo disponible\b"]
# Lo que no va en un título: un código de centro, un número de cuenta, una regla del caso
TERMINOS_INTERNOS = [rf"\b{c}\b" for c in CENTROS] + [r"\bcuenta \d{3}\b", r"\bD\d{1,2}\b",
                                                      r"\bCP-\d+"]


class Parada(Exception):
    """El script para a propósito: una cifra no cuadra, una frase dice más que su cifra o una guardia salta."""


# =====================================================================================================================
# 1 · Guardias
# =====================================================================================================================

def exigir(condicion, frase):
    """Para si la frase del informe no la sostiene la cifra."""
    if not condicion:
        raise Parada(f"la frase «{frase}» no la sostienen las cifras")


def sin_jerga(texto_html, excluir):
    """Para si el texto visible fuera del anexo lleva una forma vetada, un código o un sinónimo prohibido.

    `excluir` son los id de las páginas del anexo. Se mira lo que se ve, sin estilos, scripts ni comentarios.
    """
    limpio = re.sub(r"<(script|style)\b.*?</\1>", " ", texto_html, flags=re.S)
    limpio = re.sub(r"<!--.*?-->", " ", limpio, flags=re.S)
    encontrados = []
    for ident, cuerpo in re.findall(r'<section id="([^"]+)"[^>]*>(.*?)</section>', limpio, flags=re.S):
        if ident in excluir:
            continue
        visible = html.unescape(re.sub(r"<[^>]+>", " ", cuerpo))
        for patron in JERGA + SINONIMOS:
            for m in re.finditer(patron, visible, flags=re.I if patron not in JERGA[-len(CENTROS):] else 0):
                encontrados.append(f"{ident}: «{m.group(0)}»")
    if encontrados:
        raise Parada("jerga o sinónimo fuera del anexo: " + "; ".join(sorted(set(encontrados))))


def titulos_claros(titulos):
    """Para si un título lleva un código de centro, un número de cuenta o una regla del caso."""
    malos = []
    for t in titulos:
        sin_cifras = re.sub(r"\d[\d.,]*\s?(€|%|años|meses|t\b)", " ", t)
        hallados = [m.group(0) for p in TERMINOS_INTERNOS for m in re.finditer(p, sin_cifras)]
        hallados = [h for h in hallados if not re.fullmatch(r"20\d\d", h)]
        if hallados:
            malos.append(f"«{t}»: {', '.join(hallados)}")
    if malos:
        raise Parada("título que no entiende un lector sin contexto: " + "; ".join(malos))


def buscar_si_escritos(codigo):
    """Líneas que escriben una comprobación con su sí puesto a mano."""
    patron = re.compile(r"[\"'][a-z_]+_ok[\"']\s*:\s*True\b")
    return [linea.strip() for linea in codigo.splitlines() if patron.search(linea)]


# =====================================================================================================================
# 2 · Lectura y formato
# =====================================================================================================================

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


def cifra(P, pid, nombre):
    """El valor de una cifra del JSON por su nombre; para si no está."""
    for c in P[pid]["cifras"]:
        if c["nombre"] == nombre:
            return c["valor"]
    raise Parada(f"{pid} no trae la cifra «{nombre}»")


def eur(x):
    """Euros sin decimales, como se enseñan los importes grandes a la dirección (reglas de negocio §6)."""
    return g.numero(x, 0, " €")


def pct(x, d=1):
    """Porcentaje con un decimal; el espacio antes de la unidad no se parte."""
    return g.numero(x, d, " %")


def porcentaje_corto(x):
    """Un porcentaje de las reglas tal como se escribe: 14,6 % o 10 %, sin el decimal cuando es entero."""
    return g.numero(x, 0 if abs(x - round(x)) < 1e-9 else 1, " %")


def fecha_es(iso):
    """Una fecha ISO en día/mes/año."""
    return dt.date.fromisoformat(str(iso)[:10]).strftime("%d/%m/%Y")


def nombres_centros():
    """El nombre de cada centro, en minúscula, de la dimensión de centros."""
    import pandas as pd
    d = pd.read_parquet(PROCESSED / "dim_centro_coste.parquet")
    return {r.centro_coste: r.nombre[:1].lower() + r.nombre[1:] for r in d.itertuples()}


def mant_622(anio):
    """Desviación de mantenimiento en reparaciones y conservación, enero a octubre, por dos vías que coinciden."""
    import pandas as pd
    rpm = pd.read_parquet(PROCESSED / "real_presupuesto_mes.parquet")
    m = rpm[(rpm["centro_coste"] == "MANT") & (rpm["cuenta"] == "622") & rpm["mes_cerrado"]
            & (pd.to_datetime(rpm["mes"]).dt.year == anio)]
    via1 = float(m["real"].sum() - m["presupuesto"].sum())
    pa = pd.read_parquet(PROCESSED / "hechos_partidas.parquet")
    pr = pd.read_parquet(PROCESSED / "hechos_presupuesto.parquet")
    fp = pd.to_datetime(pa["fecha_contabilizacion"])
    real = pa[(pa["centro_coste"] == "MANT") & (pa["cuenta"] == "622") & (fp.dt.year == anio)
              & (fp.dt.month <= 10)]["importe"].sum()
    pres = pr[(pr["centro_coste"] == "MANT") & (pr["cuenta"] == "622") & (pr["ejercicio"].astype(int) == anio)
              & (pr["periodo"].astype(int) <= 10)]["importe"].sum()
    if abs(via1 - float(real - pres)) >= 0.005:
        raise Parada(f"reparaciones de mantenimiento: {via1} por una vía y {float(real - pres)} por otra")
    return via1


def mant_por_anio():
    """Desviación de mantenimiento de cada año, en meses cerrados, por dos vías que coinciden."""
    import pandas as pd
    rpm = pd.read_parquet(PROCESSED / "real_presupuesto_mes.parquet")
    m = rpm[(rpm["centro_coste"] == "MANT") & rpm["mes_cerrado"]].copy()
    m["anio"] = pd.to_datetime(m["mes"]).dt.year
    via1 = (m.groupby("anio")["real"].sum() - m.groupby("anio")["presupuesto"].sum()).to_dict()
    pa = pd.read_parquet(PROCESSED / "hechos_partidas.parquet")
    pa = pa[(pa["centro_coste"] == "MANT") & pa["cuenta"].astype(str).str.startswith("6")]
    real = pa.groupby(pd.to_datetime(pa["fecha_contabilizacion"]).dt.year)["importe"].sum()
    pr = pd.read_parquet(PROCESSED / "hechos_presupuesto.parquet")
    pr = pr[pr["centro_coste"] == "MANT"].copy()
    ultimo = m["anio"].max(), int(pd.to_datetime(m["mes"]).max().month)
    pr = pr[(pr["ejercicio"].astype(int) < ultimo[0]) | (pr["periodo"].astype(int) <= ultimo[1])]
    pres = pr.groupby(pr["ejercicio"].astype(int))["importe"].sum()
    for a, v in via1.items():
        if abs(v - float(real[a] - pres[a])) >= 0.005:
            raise Parada(f"mantenimiento en {a}: {v} por una vía y {float(real[a] - pres[a])} por otra")
    return {int(a): float(v) for a, v in via1.items()}


def compra_en_gasto():
    """Importe de la factura de inmovilizado que la contabilidad financiera cargó a reparaciones (D14)."""
    import pandas as pd
    m = pd.read_parquet(PROCESSED / "hechos_mayor.parquet")
    f = m[m["texto"].str.contains("bomba de pulpa nueva", na=False)]
    if len(f) != 1 or str(f["cuenta"].iloc[0]) != "622":
        raise Parada("la factura directa a reparaciones no es una sola")
    return float(f["importe"].iloc[0])


def fecha_proyecto(proyecto, columna):
    """Una fecha de un proyecto en dim_proyecto; para si no hay una sola."""
    import pandas as pd
    d = pd.read_parquet(PROCESSED / "dim_proyecto.parquet")
    f = pd.to_datetime(d.loc[d["proyecto"] == proyecto, columna]).dropna().unique()
    if len(f) != 1:
        raise Parada(f"{proyecto} no tiene una sola {columna}")
    return pd.Timestamp(f[0])


# =====================================================================================================================
# 3 · Cifras de los gráficos (F3)
# =====================================================================================================================

def apuntar(filas, pagina, grafico, grupo, medida, valor, unidad):
    """Apunta una cifra de un gráfico para el CSV."""
    filas.append({"pagina": pagina, "grafico": grafico, "grupo": grupo, "medida": medida, "cifra": valor,
                  "unidad": unidad})


def escribir_csv(ruta, filas):
    """CSV de las cifras de los gráficos: punto y coma, coma decimal y UTF-8 con marca (patrón 05, §6)."""
    with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["pagina", "grafico", "grupo", "medida", "cifra", "unidad"])
        for fila in filas:
            # Sumar 0.0 tras redondear quita el signo a un cero («-0»)
            valor = f"{round(float(fila['cifra']), 4) + 0.0:.4f}".rstrip("0").rstrip(".").replace(".", ",")
            w.writerow([fila["pagina"], fila["grafico"], fila["grupo"], fila["medida"], valor, fila["unidad"]])


# =====================================================================================================================
# 4 · Las cifras que usan varias páginas, con sus comprobaciones
# =====================================================================================================================

def cifras(j, P):
    """Saca de indicadores.json lo que usan las páginas y comprueba cada sentido que el texto afirma."""
    c = {"j": j, "P": P, "nombre": nombres_centros(), "anio": int(j["fecha_datos"][:4])}
    # La ampliación: un solo proyecto se pasa y todo su exceso es un pedido sin recibir
    pr = {f["proyecto"]: f for f in P["P7"]["tablas"]["proyectos"]}
    sobre = [f for f in pr.values() if f["fd"] == "D"]
    exigir(len(sobre) == 1 and len(pr) == 3, "un proyecto se pasa y los otros dos no")
    amp = sobre[0]
    els = [f for f in P["P7"]["tablas"]["elementos"] if f["proyecto"] == amp["proyecto"]]
    exceso = [f for f in els if f["prevision"] - f["presupuesto"] > 0.005]
    exigir(len(exceso) == 1 and len(els) == 4, "las otras tres partidas de la ampliación acaban en su presupuesto")
    e = exceso[0]
    ped = [f for f in P["P3"]["tablas"]["antiguos"] if f["elemento_pep"] == e["elemento_pep"]]
    exigir(len(ped) == 1 and abs(ped[0]["comprometido"] - e["comprometido"]) < 0.005
           and abs(ped[0]["importe_recibido"]) < 0.005, "el comprometido de la partida es un pedido sin recibir")
    exigir(abs(amp["prevision"] - (e["prevision"] - e["presupuesto"]) - amp["importe_aprobado"]) < 0.005,
           "sin ese pedido, la ampliación acaba en lo aprobado")
    c.update(pr=pr, amp=amp, e=e, p700=ped[0])
    # Mantenimiento: el único centro con pedidos que acaba con sobrecoste
    vc = {f["centro_coste"]: f for f in P["valor"]["tablas"]["por_centro"]}
    sob = cifra(P, "valor", "sobrecoste de los centros con pedidos de 2026")
    exigir(abs(vc["MANT"]["sobrecoste"] - sob) < 0.005
           and [k for k, f in vc.items() if f["con_pedidos"] and f["sobrecoste"] > 0] == ["MANT"],
           "mantenimiento es el único centro con pedidos que acaba con sobrecoste")
    c.update(vc=vc, sob=sob, planta=set(vc), rep=mant_622(c["anio"]))
    exigir(c["rep"] > 0, "reparaciones y conservación por encima del presupuesto (D)")
    c["sob_cierre"] = next(f["frente_al_presupuesto"] for f in P["P2"]["tablas"]["por_centro"]
                           if f["centro_coste"] == "MANT")
    c.update(mant_anios=mant_por_anio(), bomba=compra_en_gasto())
    exigir(abs(c["mant_anios"][c["anio"]] - sob) < 0.005 and all(v > 0 for v in c["mant_anios"].values()),
           "mantenimiento pasa de su presupuesto los cuatro años")
    corr = {(f["anio"], f["clase"]): f for f in P["P5"]["tablas"]["correctivo_d16"]}
    anios = sorted({a for a, _ in corr})
    exigir(all(corr[(a, "correctivo")]["fd"] == "D" for a in anios), "el correctivo pasa de su presupuesto los cuatro años")
    hist = [corr[(a, "correctivo")]["desviacion"] for a in anios if a < c["anio"]]
    exigir(all(x > y for x, y in zip(hist, hist[1:])), "de 2023 a 2025 el exceso bajó cada año")
    exigir(corr[(c["anio"], "preventivo")]["fd"] == "F", "el preventivo de 2026 va por debajo (F)")
    c.update(corr=corr, anios=anios)
    # Reactivos y bolas de 2026: cantidad F, precio D; flotación y molienda, estructurales
    rb = [f for f in P["P5"]["tablas"]["reactivos_y_bolas"] if f["mes"].startswith(str(c["anio"]))]
    c["cant"] = sum(f["cantidad"] for f in rb)
    c["precio"] = sum(f["precio"] for f in rb)
    exigir(c["cant"] < 0 and c["precio"] > 0, "la cantidad es F y el precio es D")
    exigir(all(P["P5"]["tablas"]["cantidad_estructural"].values()), "flotación y molienda son estructurales")
    c["racha"] = P["P5"]["tablas"]["racha_cantidad"]
    # Cierre de 2026 y presupuesto de 2027
    c["cierre"] = cifra(P, "P2", "cierre previsto de 2026 de la planta")
    c["pres26"] = P["P2"]["referencia"]["valor"]
    exigir(c["cierre"] < c["pres26"], "la planta cierra por debajo de su presupuesto (F)")
    c["pres27"] = cifra(P, "P1", "presupuesto de 2027 de la planta")
    c["am"] = cifra(P, "P1", "amortización (681) de 2027 de la planta menos el cierre previsto de 2026")
    anual = [f for f in P["P1"]["tablas"]["anual"] if f["centro_coste"] in c["planta"]]
    c["flex"] = sum(f["anual"] - f["cierre"] for f in anual if f["cuenta"] != "681" and f["se_flexibiliza"])
    resto = sum(f["anual"] - f["cierre"] for f in anual if f["cuenta"] != "681" and not f["se_flexibiliza"])
    pend_planta = sum(f["cierre"] for f in P["P1"]["tablas"]["pendientes_de_revisar"] if f["centro_coste"] in c["planta"])
    exigir(abs(c["am"] + c["flex"] + resto - pend_planta - (c["pres27"] - c["cierre"])) < 0.01 and abs(resto) < 0.005,
           "la bajada del presupuesto de 2027 es amortización, toneladas y el gasto aparte")
    exigir(c["pres27"] < c["cierre"] and c["am"] < 0, "el presupuesto de 2027 baja porque baja la amortización")
    c["pend"] = cifra(P, "P1", "gasto de 2026 pendiente de revisar, fuera del presupuesto de 2027 (D10)")
    c["ton27"] = [f for f in P["P1"]["tablas"]["toneladas"] if f["centro_coste"] == "TRIT"][0]["toneladas_siguiente"]
    c["ton_hist"] = [f["toneladas"] for f in P["P6"]["tablas"]["anual"] if f["centro_coste"] == "TRIT" and f["anio"] < c["anio"]]
    exigir(len(c["ton_hist"]) == 3 and max(c["ton_hist"]) < c["ton27"], "las toneladas de 2027 pasan de las de 2023 a 2025")
    c["ton26"] = [f["toneladas"] for f in P["P6"]["tablas"]["anual"]
                  if f["centro_coste"] == "TRIT" and f["anio"] == c["anio"]][0]
    c["en_curso"] = P["P1"]["tablas"]["ampliacion_aparte"][0]["coste"]
    # Inversión
    c["van"] = cifra(P, "P8", "valor actual neto al 8,20 %")
    c["tir"] = cifra(P, "P8", "tasa interna de rentabilidad")
    sens = {round(f["tasa"], 3): f["van"] for f in P["P8"]["tablas"]["sensibilidad"]}
    exigir(c["tir"] < 0.12 and sens[0.12] < 0 and round(100 * c["tir"], 1) == 12.0,
           "la tasa interna queda justo por debajo del 12 % y al 12 % el valor es negativo")
    c["sens"] = sens
    # Los escenarios de D6 (reglas 1.24): el primero mueve la inversión, el segundo los ahorros y el tercero los dos
    esc = P["P8"]["tablas"]["escenarios"]
    exigir(len(esc) == 3 and esc[0]["factor_ahorros"] == 1 and esc[1]["factor_inversion"] == 1
           and esc[2]["factor_inversion"] == esc[0]["factor_inversion"] and esc[2]["factor_ahorros"] == esc[1]["factor_ahorros"],
           "los tres escenarios de D6: inversión, ahorros y los dos")
    exigir(esc[0]["van"] > 0 and esc[1]["van"] > 0 and esc[2]["van"] < 0,
           "cada escenario solo deja el valor positivo; los dos a la vez, negativo")
    c["esc"] = esc
    c["mas_inv"] = porcentaje_corto(100 * (esc[0]["factor_inversion"] - 1))
    c["menos_aho"] = porcentaje_corto(100 * (1 - esc[1]["factor_ahorros"]))
    # Subactividad de 2026 (reglas 1.24): lo que pagan los principales por las toneladas presupuestadas que no trataron
    c["sub"] = cifra(P, "P6", f"coste de subactividad de los principales en {c['anio']}")
    c["sub_ago"] = cifra(P, "P6", f"coste de subactividad de los principales en agosto de {c['anio']}")
    exigir(0 < c["sub_ago"] < c["sub"], "la subactividad de agosto es parte de la del año")
    prop = [f for f in c["pr"].values() if f["estado"] == "creado"]
    exigir(len(prop) == 1, "la inversión propuesta es el proyecto sin empezar")
    c["inicio"] = fecha_proyecto(prop[0]["proyecto"], "fecha_inicio").strftime("%d/%m/%Y")
    c["fin_amp"] = fecha_proyecto(amp["proyecto"], "fecha_fin_prevista").strftime("%d/%m/%Y")
    # Obras
    c["obras"] = P["P11"]["tablas"]["totales"]
    c["sin_cargar"] = sum(f["sin_cargar"] for f in P["P11"]["tablas"]["mano_obra_sin_cargar"])
    exigir(c["sin_cargar"] > 0, "las nóminas de montaje superan la mano de obra cargada a las obras")
    # Molinos: la contable pasa de la fiscal un 16 % cada año de 2023 a 2025
    cf = [f for f in P["P10"]["tablas"]["contable_fiscal_por_clase"] if f["clase_activo"] == "molinos"]
    exigir(len(cf) == 3 and all(round(f["ajuste_pct_contable"]) == -16 for f in cf), "molinos, un 16 % menos")
    c["molinos"] = sum(f["contable"] - f["fiscal"] for f in cf)
    c["ajuste"] = cifra(P, "P10", "ajuste del impuesto de 2023 a 2025 (fiscal − contable)")
    exigir(c["ajuste"] < 0, "la base imponible aumenta")
    # Pedidos antiguos
    org = {f["origen"]: f for f in P["P3"]["tablas"]["por_origen"]}
    c["org"] = org
    c["restos"] = P["P3"]["tablas"]["restos_de_pedidos"]
    c["r_mant"] = [f for f in c["restos"] if f["centro_coste"] == "MANT"]
    exigir(org["proyectos"]["pedidos_antiguos"] == 1 and len(c["restos"]) == org["centros de coste"]["pedidos_antiguos"],
           "uno de los antiguos es de un proyecto y los demás son restos de los centros")
    return c


def decisiones(c, pos):
    """Las siete decisiones, en el orden del informe ejecutivo, con la página que sostiene cada una."""
    # Un plazo que no consta va como «pendiente de» quien lo fija (patrón 05, §5)
    pendiente = "Pendiente de la dirección financiera"
    return [
        [f"Comprobar el pedido de {eur(c['p700']['comprometido'])} de la ampliación; si no hace falta, anularlo; si "
         "hace falta, ampliar lo aprobado o recortar alcance", "Dirección financiera; lo comprueba compras",
         "Este mes",
         f"{eur(c['amp']['sobre_aprobado'])} por encima de lo aprobado (pág. {pos['ampliacion']})"],
        # La aprobación de los pedidos es la política de compras de la empresa (empresa/05, apartado 2), no una regla
        # nueva: un pedido que deja el disponible en negativo necesita además a la dirección financiera
        ["Explicar el sobrecoste de mantenimiento, sobre todo en reparaciones; mientras su disponible sea negativo, "
         "cada pedido nuevo pasa por la dirección financiera", "Responsable de mantenimiento",
         pendiente, f"{eur(c['sob'])} de sobrecoste (pág. {pos['mantenimiento']})"],
        ["Aprobar el presupuesto de 2027", "Dirección financiera", "Antes del 01/01/2027",
         f"{eur(c['pres27'])} para la planta (pág. {pos['presupuesto']})"],
        ["Decidir la inversión propuesta", "Dirección financiera", f"Antes del {c['inicio']}",
         f"Valor actual neto de {eur(c['van'])}; negativo si cuesta más y ahorra menos (pág. {pos['inversion']})"],
        ["Revisar los pedidos antiguos de los centros", "Compras", pendiente,
         f"{eur(c['org']['centros de coste']['comprometido_antiguo'])} que restan del disponible y pueden no llegar "
         f"(pág. {pos['antiguos']})"],
        ["Revisar el consumo estándar de reactivos y bolas", "Control de gestión", pendiente,
         f"{eur(-c['cant'])} por debajo del estándar en 2026 (pág. {pos['reactivos']})"],
        ["Revisar las horas presupuestadas de montaje y explicar la mano de obra sin cargar a las obras",
         "Jefe de montaje", pendiente,
         f"{c['obras']['obras_en_revision']} de {c['obras']['obras']} obras superan en más de un 10 % sus horas; "
         f"{eur(c['sin_cargar'])} de nóminas sin cargar (pág. {pos['obras']})"],
    ]


# =====================================================================================================================
# 5 · Páginas
# =====================================================================================================================

def pagina_resumen(inf, c, pos, filas):
    """Página 1: lo que se decide y el dinero en juego; deja montada la tabla de las once preguntas para el anexo."""
    P = c["P"]
    bajo = 100 * (c["pres26"] - c["cierre"]) / c["pres26"]
    p6 = {(f["anio"], f["centro_coste"]): f["coste_tonelada"] for f in P["P6"]["tablas"]["anual"]}
    fv = P["P8"]["tablas"]["fotovoltaica"]
    exigir(fv["fd"] == "F", "la fotovoltaica baja los kWh comprados por tonelada (F)")
    # «Este mes» es el plazo de la primera decisión; la de mantenimiento no tiene plazo y va como explicación
    p = inf.pagina("Un pedido de 700.000 € requiere decisión este mes y mantenimiento tiene que explicar su sobrecoste",
                   "resumen", panel="Resumen")
    exigir(round(c["p700"]["comprometido"]) == 700000 and c["decisiones"][0][2] == "Este mes",
           "el título nombra el pedido de 700.000 € y su plazo es este mes")
    p.cifra_clave(eur(c["amp"]["sobre_aprobado"]), "por encima de lo aprobado en la ampliación del área de flotación (desfavorable)",
                  f"Si se confirma un pedido de {eur(c['p700']['comprometido'])}")
    p.cifra_clave(eur(c["sob"]), "sobrecoste de mantenimiento (desfavorable)", "De enero a octubre")
    p.cifra_clave(eur(c["pres27"]), "presupuesto de 2027 para la planta",
                  f"Con {g.numero(c['ton27'] / 1e6, 1)} millones de toneladas")
    p.cifra_clave(eur(c["van"]), f"valor actual neto de la inversión propuesta de {eur(P['P8']['tablas']['inversion'])}",
                  "Con una tasa del 8,20 %; negativo si cuesta más y ahorra menos a la vez")
    p.apartado("Análisis ejecutivo",
               f"El cierre previsto de la planta para 2026 queda un {pct(bajo)} por debajo de su presupuesto (favorable), pero no "
               "es un ahorro. "
               f"El consumo de reactivos y bolas va {eur(-c['cant'])} por debajo de su estándar, que lleva años sin "
               "cumplirse y hay que revisar. El dinero en riesgo está en dos sitios: un pedido de la ampliación y las "
               "reparaciones de mantenimiento.")
    p.apartado("Próximo paso", f"Dirección financiera: aprueba este mes las {LETRA[len(c['decisiones'])]} decisiones de "
                               f"la página {pos['decision']}. La primera es comprobar ese pedido.")
    disp = {f["centro_coste"]: f for f in P["P4"]["tablas"]["por_centro"]}
    rec = P["P5"]["tablas"]["recuento"]
    filas_t = [
        ["1. Presupuesto de 2027", f"{eur(c['pres27'])} para la planta, {eur(c['cierre'] - c['pres27'])} menos que el "
                                   "cierre previsto de 2026", "Aprobar el presupuesto de 2027"],
        ["2. Cierre de 2026", f"{eur(c['cierre'])} en la planta, {eur(c['pres26'] - c['cierre'])} por debajo del "
                              "presupuesto (favorable)", "Usar este cierre como base del presupuesto de 2027"],
        ["3. Pedidos antiguos y gasto sin presupuesto",
         f"{cifra(P, 'P3', 'pedidos antiguos (más de seis meses)')} pedidos con "
         f"{eur(cifra(P, 'P3', 'comprometido de los pedidos antiguos'))}; "
         f"{eur(cifra(P, 'P3', 'gasto sin presupuesto en su centro y cuenta (D10)'))} de gasto sin presupuesto de 2023 "
         "a 2026", "Revisar los pedidos antiguos y el gasto sin presupuesto con su responsable"],
        ["4. Disponible de cada centro", f"{eur(cifra(P, 'P4', 'disponible de los diez centros'))} del presupuesto del año en los diez centros; "
                                         f"mantenimiento, {eur(disp['MANT']['disponible'])} (desfavorable)",
         "Explicar el sobrecoste de mantenimiento"],
        ["5. Desviaciones que superan el umbral", f"{rec['pasan']} de {g.numero(rec['filas_con_presupuesto'], 0)}; en "
                                                  f"reactivos y bolas, la cantidad va {eur(-c['cant'])} por debajo (favorable) "
                                                  "en 2026", "Revisar el consumo estándar de reactivos y bolas"],
        ["6. Coste por tonelada", f"De {g.numero(p6[(c['anio'], 'TRIT')], 4, ' €')} en trituración a "
                                  f"{g.numero(p6[(c['anio'], 'MOLI')], 4, ' €')} en molienda en 2026",
         "Ninguna decisión: sirve de referencia"],
        ["7. Proyecto por encima de lo aprobado", f"La ampliación del área de flotación, {eur(c['amp']['sobre_aprobado'])} "
                                                  "(desfavorable)", f"Comprobar el pedido de {eur(c['p700']['comprometido'])}"],
        ["8. Inversión propuesta y fotovoltaica", f"Valor actual neto de {eur(c['van'])}, tasa interna del "
                                                  f"{pct(100 * c['tir'])}; {pct(-fv['variacion_pct'])} menos kWh "
                                                  "comprados por tonelada (favorable)", "Decidir la inversión tras confirmar su coste y sus ahorros"],
        ["9. Cuadre del inmovilizado", f"Cuadra al céntimo los {cifra(P, 'P9', 'meses que cuadran al céntimo')} meses; "
                                       f"falta una bomba de {eur(c['bomba'])} cargada a gasto",
         "Pasar la bomba al inmovilizado"],
        ["10. Amortización contable y fiscal", "La amortización cuadra con la contabilidad; la base del impuesto de 2023 a 2025 sube "
                                               f"{eur(-c['ajuste'])}, que da un activo por impuesto diferido",
         "Ninguna decisión: el ajuste de 2026 se calcula al cerrar el año"],
        ["11. Obras solares", f"Margen directo del {pct(c['obras']['margen_pct'])}; {c['obras']['obras_en_revision']} de "
                              f"{c['obras']['obras']} obras superan en más de un 10 % sus horas presupuestadas",
         "Revisar las horas presupuestadas de montaje y explicar la mano de obra sin cargar a las obras"],
    ]
    # La tabla de las once preguntas no cabe con el resto (S3): va al anexo, como en el modelo aprobado
    c["once_preguntas"] = filas_t


def pagina_ampliacion(inf, c, pos, filas):
    """Página 2: el pedido de la ampliación."""
    e, amp = c["e"], c["amp"]
    p = inf.pagina(f"Un pedido de {eur(c['p700']['comprometido'])} sin recibir deja la ampliación "
                   f"{eur(amp['sobre_aprobado'])} por encima de lo aprobado", "resultado", panel="La ampliación")
    nombres = {"completo": "Instalación fotovoltaica", "liberado": "Ampliación del área de flotación",
               "creado": "Inversión propuesta"}
    proy = sorted(c["pr"].values(), key=lambda f: f["proyecto"])
    exigir([f["estado"] for f in proy] == ["completo", "liberado", "creado"], "los tres proyectos y su estado")
    etiquetas = [nombres[f["estado"]] for f in proy]
    valores = [f["sobre_aprobado"] for f in proy]
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["ampliacion"], "previsión menos lo aprobado", et, "previsión a terminación − aprobado", v, "€")
    svg = g.barra_divergente(etiquetas, valores, decimales=0, unidad=" €", ancho=480,
                             destacar=["Ampliación del área de flotación"], medida="sobre lo aprobado")
    p.apartado("Métricas clave")
    # Las cifras van como número, alineadas a la derecha (TB2); la F o la D, en el rótulo de la fila.
    # Lo recibido va con la fecha de los datos: la del pedido pendiente no es la de su recepción (revisión del 05/12)
    p.tabla_con_grafico(["Equipos de flotación", "Euros"], [
        ["Presupuesto", e["presupuesto"]],
        [f"Recibido a {fecha_es(c['j']['fecha_datos'])}", e["real"]],
        [f"Pedido el {fecha_es(c['p700']['fecha_pedido'])}, sin recibir", c["p700"]["comprometido"]],
        ["Previsión a terminación (D)", e["prevision"]]], c["fuente"], svg, "",
        f"Previsión a terminación menos lo aprobado de cada proyecto, en euros, a 31/10/2026. Fuente: {c['fuente']}",
        decimales=[0, 0])
    p.apartado("Análisis ejecutivo",
               "El área de flotación es la etapa que separa el cobre del mineral. Las otras tres partidas de la "
               f"ampliación acaban en su presupuesto. Si ese pedido no hace falta o "
               f"está duplicado, la ampliación acaba en lo aprobado, {eur(amp['importe_aprobado'])}.")
    p.apartado("Próximo paso", "Comprueba con compras si ese pedido sigue vivo antes de que llegue el material.")


def pagina_mantenimiento(inf, c, pos, filas):
    """Página 3: el sobrecoste de mantenimiento."""
    P = c["P"]
    disp = {f["centro_coste"]: f for f in P["P4"]["tablas"]["por_centro"]}
    corr, a = c["corr"], c["anio"]
    p = inf.pagina(f"El cierre previsto de mantenimiento para 2026 supera su presupuesto en {eur(c['sob_cierre'])}", "resultado",
                   panel="Mantenimiento")
    p.cifra_clave(eur(disp["MANT"]["disponible"]), "disponible a 31/10/2026 (desfavorable)",
                  "El presupuesto del año menos lo gastado y lo comprometido")
    p.cifra_clave(eur(c["rep"]), "por encima del presupuesto en reparaciones y conservación (desfavorable)", "De enero a octubre")
    # El correctivo es de la cuenta de repuestos y las reparaciones, de otra: las dos cifras se suman, no se solapan
    p.cifra_clave(eur(corr[(a, "correctivo")]["desviacion"]),
                  "por encima en repuestos del mantenimiento correctivo, el de averías (desfavorable)", "De enero a octubre")
    etiquetas = [str(x) if x < a else f"{x}, enero a octubre" for x in c["anios"]]
    valores = [corr[(x, "correctivo")]["desviacion"] for x in c["anios"]]
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["mantenimiento"], "correctivo frente a su presupuesto", et, "desviación (D)", v, "€")
    p.grafico(g.barras_ordenadas(etiquetas, valores, decimales=0, unidad=" €", ordenar=False, medida="desviación"), "",
              f"Desviación de los repuestos del mantenimiento correctivo frente a su presupuesto, en euros (desfavorable). {a} lleva diez meses y no "
              f"se compara con los años completos. Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               f"No es de este año: mantenimiento se pasó {eur(c['mant_anios'][a - 3])} en {a - 3}, "
               f"{eur(c['mant_anios'][a - 2])} en {a - 2} y {eur(c['mant_anios'][a - 1])} en {a - 1}. Su presupuesto "
               "se queda corto todos los años. Reparaciones y repuestos son cuentas distintas. El "
               f"preventivo de 2026 va {eur(-corr[(a, 'preventivo')]['desviacion'])} por debajo (favorable). Mantenimiento es el "
               "único centro con pedidos que acaba con sobrecoste.")
    p.apartado("Próximo paso", "Pide al responsable de mantenimiento que explique el sobrecoste, empezando por las "
                               "reparaciones. Revisa también su presupuesto.")


def pagina_avisos(inf, c, pos, filas):
    """Página 4: la parte avisada del sobrecoste y las falsas alarmas."""
    P = c["P"]
    valor = cifra(P, "valor", "cifra que mide valor de 2026")
    avisado = cifra(P, "valor", "sobrecoste avisado de 2026")
    falsas = cifra(P, "valor", "falsas alarmas de 2026")
    sin_ped = cifra(P, "valor", "sobrecoste sin pedidos de 2026")
    altas = cifra(P, "valor", "amortización de las altas de 2026 en los centros sin pedidos, sin presupuestar")
    exigir(round(valor) == 39, "de cada 100 €, 39 estaban avisados")
    exigir(altas > sin_ped > 0, "la amortización de las altas pasa del sobrecoste neto: el resto lo compensa en parte")
    # Los cierres del año en curso, seguidos y sin hueco en el eje: el primero sin sobrecoste no tiene cifra (0 entre 0)
    del_anio = [f for f in P["valor"]["tablas"]["serie_de_cierres"] if f["cierre"].startswith(str(c["anio"]))]
    huecos = [f for f in del_anio if f["cifra_pct"] is None]
    exigir(len(huecos) == 1 and huecos[0] is del_anio[0] and huecos[0]["sobrecoste_con_pedidos"] == 0,
           "solo el primer cierre del año va sin cifra, porque no hubo sobrecoste con pedidos")
    meses = del_anio[1:]
    rango = [f["cifra_pct"] for f in meses]
    # Las falsas alarmas en euros: lo avisado en centros sin sobrecoste frente a todo lo avisado en la planta
    avisado_real = sum(f["real_avisado"] for f in c["vc"].values())
    sin_sobre = sum(f["real_avisado"] for f in c["vc"].values() if f["sin_sobrecoste"])
    exigir(abs(100 * sin_sobre / avisado_real - falsas) < 1e-6, "las falsas alarmas en euros dan el mismo porcentaje")
    meses_es = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    etiquetas = [f"{meses_es[int(f['cierre'][5:7]) - 1]} {f['cierre'][2:4]}" for f in meses]
    for et, v in zip(etiquetas, rango):
        apuntar(filas, pos["avisos"], "parte avisada en cada cierre", et, "parte avisada del sobrecoste", v, "%")
    hueco = huecos[0]["cierre"]
    p = inf.pagina("De cada 100 € de sobrecoste de mantenimiento, 39 estaban avisados antes de llegar", "resultado",
                   panel="Los avisos")
    p.cifra_clave(pct(valor), "del sobrecoste de 2026 estaba avisado", f"{eur(avisado)} de {eur(c['sob'])}")
    p.cifra_clave(pct(falsas), "falsas alarmas: lo avisado en centros que acabaron sin sobrecoste",
                  f"{eur(sin_sobre)} de {eur(avisado_real)} avisados en la planta")
    p.grafico(g.columnas_tiempo(etiquetas, rango, decimales=1, unidad=" %", alto=300, medida="parte avisada"), "",
              f"Parte avisada del sobrecoste en cada cierre de {c['anio']}, en %. Empieza en febrero porque en "
              f"{MESES[int(hueco[5:7]) - 1]} de {hueco[:4]} no hubo sobrecoste. Va del {pct(min(rango))} al {pct(max(rango))}. "
              f"Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               "Es una estimación: aplica al sobrecoste la parte de las compras que se pidió antes del mes en que llegó. Ese pedido se pudo "
               "parar o recortar con el disponible a la vista. Energía y administración no compran con pedidos y van "
               f"aparte. Su sobrecoste neto es de {eur(sin_ped)} (desfavorable). Lo empujan {eur(altas)} de amortización de "
               "activos dados de alta en marzo, que el presupuesto no llevaba; el resto de sus cuentas va por debajo y "
               "lo compensa en parte.")
    p.apartado("Próximo paso", "Revisa el disponible de mantenimiento antes de aprobar cada pedido nuevo.")


def pagina_antiguos(inf, c, pos, filas):
    """Página 5: los pedidos antiguos."""
    P, org = c["P"], c["org"]
    parte = cifra(P, "P3", "parte del comprometido en pedidos antiguos")
    recibido = [f["parte_recibida_pct"] for f in c["restos"]]
    p = inf.pagina(f"El {pct(parte)} de lo comprometido está en pedidos de más de seis meses", "resultado",
                   panel="Los pedidos antiguos")
    p.cifra_clave(str(cifra(P, "P3", "pedidos antiguos (más de seis meses)")), "pedidos antiguos",
                  f"Con {eur(cifra(P, 'P3', 'comprometido de los pedidos antiguos'))}, de "
                  f"{cifra(P, 'P3', 'pedidos abiertos')} pedidos abiertos con {eur(cifra(P, 'P3', 'comprometido total'))}")
    p.cifra_clave(eur(org["proyectos"]["comprometido_antiguo"]), "son el pedido de la ampliación")
    p.cifra_clave(eur(org["centros de coste"]["comprometido_antiguo"]),
                  f"en {len(c['restos'])} pedidos de centros recibidos en parte una sola vez y sin nada después",
                  f"De ellos, {len(c['r_mant'])} son de mantenimiento, con {eur(sum(f['comprometido'] for f in c['r_mant']))}")
    grupos = [("Proyectos, antiguos", org["proyectos"]["comprometido_antiguo"]),
              ("Proyectos, recientes", org["proyectos"]["comprometido"] - org["proyectos"]["comprometido_antiguo"]),
              ("Centros, antiguos", org["centros de coste"]["comprometido_antiguo"]),
              ("Centros, recientes", org["centros de coste"]["comprometido"] - org["centros de coste"]["comprometido_antiguo"])]
    for et, v in grupos:
        apuntar(filas, pos["antiguos"], "comprometido de los pedidos abiertos", et, "comprometido", v, "€")
    p.grafico(g.barras_ordenadas([x for x, _ in grupos], [v for _, v in grupos], decimales=0, unidad=" €", ordenar=False,
                                 destacar=["Proyectos, antiguos", "Centros, antiguos"], medida="comprometido"), "",
              f"Comprometido de los pedidos abiertos, en euros, a 31/10/2026. Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               "Comprometido es lo pedido y todavía sin recibir; un pedido antiguo lleva más de seis meses. Los "
               f"{len(c['restos'])} pedidos recibidos en parte llegaron a recibir entre el {pct(min(recibido))} y el "
               f"{pct(max(recibido))} de lo pedido. Su comprometido resta hoy del disponible de los centros, aunque "
               "puede que no llegue nunca. Los de mantenimiento están dentro de su disponible negativo de la página "
               f"{pos['mantenimiento']}.")
    p.apartado("Próximo paso", f"Pide a compras que confirme con cada proveedor si esos {len(c['restos'])} pedidos siguen "
                               "vivos o se cierran.")


def pagina_cierre(inf, c, pos, filas):
    """Página 6: el cierre de 2026."""
    P = c["P"]
    bajo = 100 * (c["pres26"] - c["cierre"]) / c["pres26"]
    p2 = [f for f in P["P2"]["tablas"]["por_centro"] if f["centro_coste"] in c["planta"]]
    err_planta = cifra(P, "P2", "error máximo de la reprevisión de la planta, sin signo")
    err_centro = cifra(P, "P2", "error máximo de la reprevisión de un centro, sin signo")
    # Por qué crece el error de la reprevisión: la amortización de julio a diciembre con el presupuesto y con el registro
    e681 = "error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el "
    e_pres, e_reg = (abs(cifra(P, "P2", e681 + via)) for via in ("presupuesto", "registro de activos"))
    p = inf.pagina(f"El cierre previsto de 2026 deja la planta un {pct(bajo)} por debajo del presupuesto", "resultado",
                   panel="El cierre de 2026")
    # El gráfico lleva los cuatro centros que más se separan: con los ocho no cabe en la página (S3)
    cuatro = sorted(p2, key=lambda f: -abs(f["frente_al_presupuesto"]))[:4]
    etiquetas = [c["nombre"][f["centro_coste"]].capitalize() for f in cuatro]
    valores = [f["frente_al_presupuesto"] for f in cuatro]
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["cierre"], "cierre previsto menos presupuesto", et, "cierre − presupuesto", v, "€")
    mayor = max(p2, key=lambda f: f["frente_al_presupuesto"])
    exigir(mayor["centro_coste"] == "MANT", "mantenimiento es el que más se pasa")
    svg = g.barra_divergente(etiquetas, valores, decimales=0, unidad=" €", ancho=640,
                             destacar=[c["nombre"]["MANT"].capitalize()], medida="cierre − presupuesto")
    p.apartado("Métricas clave")
    p.tabla_con_grafico(["Planta", "Euros"], [
        ["Presupuesto de 2026", c["pres26"]], ["Cierre previsto de 2026", c["cierre"]],
        ["Diferencia (F)", c["cierre"] - c["pres26"]]], c["fuente"], svg, "",
        f"Cierre previsto menos presupuesto de 2026 de los cuatro centros que más se separan, en euros. Fuente: {c['fuente']}",
        decimales=[0, 0])
    p.apartado("Análisis ejecutivo",
               "Suma lo gastado hasta octubre y lo presupuestado para noviembre y diciembre. Hecha en junio de cada año "
               f"de 2023 a 2025, habría fallado como mucho un {pct(err_planta)} en la planta y un {pct(err_centro)} en un "
               f"centro. La amortización sale del registro de activos, que falla un {pct(e_reg)}; el presupuesto se "
               f"quedaba un {pct(e_pres)} corto y tapaba el menor gasto del resto.")
    p.apartado("Próximo paso", "Usa este cierre como base del presupuesto de 2027.")


def pagina_reactivos(inf, c, pos, filas):
    """Página 7: reactivos y bolas, y el consumo estándar."""
    P = c["P"]
    kt = {(f["centro_coste"], f["anio"]): f for f in P["P5"]["tablas"]["kilos_por_tonelada"]}
    a = c["anio"]
    p = inf.pagina(f"Flotación lleva {c['racha']['FLOT']} meses seguidos consumiendo menos reactivos que su estándar",
                   "resultado", panel="Reactivos y bolas")
    p.cifra_clave(eur(-c["cant"]), "por debajo del estándar en cantidad de reactivos y bolas en 2026 (favorable)",
                  "De enero a octubre")
    p.cifra_clave(eur(c["precio"]), "por encima del estándar en precio en 2026 (desfavorable)", "De enero a octubre")
    p.cifra_clave(pct(kt[("FLOT", a)]["diferencia_pct"]), "kilos por tonelada en flotación frente al estándar en 2026 (favorable)",
                  f"En molienda, {pct(kt[('MOLI', a)]['diferencia_pct'])} (favorable)")
    anios = sorted({x for _, x in kt})
    series = {"Flotación, real": [kt[("FLOT", x)]["kilos_real_t"] for x in anios],
              "Flotación, estándar": [kt[("FLOT", x)]["kilos_estandar_t"] for x in anios],
              "Molienda, real": [kt[("MOLI", x)]["kilos_real_t"] for x in anios],
              "Molienda, estándar": [kt[("MOLI", x)]["kilos_estandar_t"] for x in anios]}
    for nombre, vals in series.items():
        for x, v in zip(anios, vals):
            apuntar(filas, pos["reactivos"], "kilos por tonelada", f"{nombre}, {x}", "kilos por tonelada", v, "kg/t")
    p.grafico(g.linea_tiempo([str(x) if x < a else f"{x}, ene a oct" for x in anios], series, decimales=4,
                             unidad=" kg/t", alto=240,
                             medida="kilos por tonelada"),
              "", f"Kilos por tonelada reales y estándar de flotación y molienda; 2026, de enero a octubre. "
                  f"Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               "El consumo estándar son los kilos de reactivos y bolas que el presupuesto asigna a las toneladas "
               f"tratadas de verdad. Flotación lleva {c['racha']['FLOT']} meses seguidos por debajo y molienda, "
               f"{c['racha']['MOLI']}. Cuando una desviación mantiene el mismo signo ocho meses seguidos, es estructural "
               "y hay que buscar su causa, que puede ser el propio estándar. Ese menor consumo no es un ahorro que se "
               "pueda atribuir a los centros.")
    p.apartado("Próximo paso", "Revisa el consumo estándar de flotación y de molienda antes de aprobar el presupuesto "
                               "de 2027.")


def pagina_desviaciones(inf, c, pos, filas):
    """Página 8: las partes de las desviaciones que superan el umbral."""
    P = c["P"]
    partes = P["P5"]["tablas"]["partes_de_las_que_pasan"]["sumas"]
    rec = P["P5"]["tablas"]["recuento"]
    exigir(abs(partes["actividad"]) == max(abs(v) for v in partes.values()), "la mayor parte se debe a la actividad")
    comb = sorted(P["P5"]["tablas"]["por_combinacion"], key=lambda f: -f["meses"])[:2]
    exigir({(f["centro_coste"], f["cuenta"]) for f in comb} == {("MANT", "622"), ("MANT", "602")},
           "las que más se repiten son las de mantenimiento en reparaciones y en aprovisionamientos")
    p = inf.pagina(f"{rec['pasan']} desviaciones mensuales superan el umbral y la mayor parte se debe a la actividad",
                   "resultado", panel="Las desviaciones")
    # Las partes son solo de las desviaciones que se parten; las demás se explican por su causa (D4)
    partidas = P["P5"]["tablas"]["partes_de_las_que_pasan"]["filas"]
    sin_partir = P["P5"]["tablas"]["partes_de_las_que_pasan"]["sin_partes_por_no_flexibilizarse"]
    exigir(partidas < rec["pasan"] and partidas + sin_partir == rec["pasan"],
           "las partes son de una parte de las desviaciones que superan el umbral; las otras se explican por su causa")
    # Las cifras van como número, alineadas a la derecha (TB2); la F o la D, en el rótulo de la fila
    filas_t = [["Actividad, más o menos toneladas (F)", partes["actividad"], "Nadie: es efecto del volumen"],
               ["Cantidad (F)", partes["cantidad"], "El responsable del centro"],
               ["Precio (D)", partes["precio"], "Compras"],
               ["Global, cuentas sin cantidades (D)", partes["global"], "El responsable del centro"]]
    exigir(partes["actividad"] < 0 and partes["cantidad"] < 0 and partes["precio"] > 0 and partes["global"] > 0,
           "actividad y cantidad F; precio y global D")
    p.apartado("Métricas clave")
    # Sin gráfico: dibujaría las mismas cuatro cifras de la tabla (D3), y a 640 px la pieza no cabe con la tabla
    p.tabla(["Parte de la desviación", f"Euros, {partidas} desviaciones de enero de 2023 a octubre de 2026",
             "Quién responde"], filas_t, c["fuente"], totales=["", "suma", ""], decimales=[0, 0, 0])
    p.apartado("Análisis ejecutivo",
               "Una desviación supera el umbral si pasa a la vez del 5 % de su presupuesto y de 5.000 €. Lo superan "
               f"{rec['pasan']} de {g.numero(rec['filas_con_presupuesto'], 0)} combinaciones de centro, cuenta y mes: "
               f"{rec['D']} desfavorables y {rec['F']} favorables. Las de cuentas que dependen de las toneladas se separan en "
               f"actividad, cantidad y precio. Las otras {sin_partir} se explican una a una. Las que más se repiten son las "
               "de mantenimiento en reparaciones y en aprovisionamientos.")
    p.apartado("Próximo paso", "Pide a cada responsable que explique sus desviaciones en cantidad y global; a compras, "
                               "las de precio.")


def pagina_presupuesto(inf, c, pos, filas):
    """Página 9: el presupuesto de 2027."""
    P = c["P"]
    pc = [f for f in P["P1"]["tablas"]["por_centro"] if f["centro_coste"] in c["planta"]]
    # Los cuatro centros que más cambian: con los ocho no cabe en la página (S3)
    pc = sorted(pc, key=lambda f: -abs(f["anual"] - f["cierre"]))[:4]
    etiquetas = [c["nombre"][f["centro_coste"]].capitalize() for f in pc]
    valores = [f["anual"] - f["cierre"] for f in pc]
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["presupuesto"], "presupuesto de 2027 menos cierre previsto", et, "2027 − cierre 2026", v, "€")
    svg = g.barra_divergente(etiquetas, valores, decimales=0, unidad=" €", ancho=600, medida="2027 − cierre 2026")
    p = inf.pagina(f"El presupuesto de 2027 baja {eur(c['cierre'] - c['pres27'])} porque baja la amortización",
                   "resultado", panel="El presupuesto de 2027")
    # El puente del cierre previsto de 2026 al presupuesto de 2027, fila a fila; cuadra al céntimo (exigir de cifras())
    pend_planta = sum(f["cierre"] for f in P["P1"]["tablas"]["pendientes_de_revisar"] if f["centro_coste"] in c["planta"])
    exigir(abs(c["cierre"] + c["am"] + c["flex"] - pend_planta - c["pres27"]) < 0.01, "el puente cuadra")
    p.apartado("Métricas clave")
    p.tabla_con_grafico(["De 2026 a 2027, planta", "Euros"], [
        ["Cierre previsto de 2026", c["cierre"]], ["Amortización (F)", c["am"]],
        ["Cuentas por toneladas (D)", c["flex"]], ["Gasto sin presupuesto, aparte", -pend_planta],
        ["Presupuesto de 2027", c["pres27"]]], c["fuente"], svg, "",
        f"Presupuesto de 2027 menos cierre previsto de 2026 de los cuatro centros que más cambian, en euros. Fuente: {c['fuente']}",
        decimales=[0, 0])
    p.apartado("Análisis ejecutivo",
               f"El presupuesto supone {g.numero(c['ton27'] / 1e6, 1)} millones de toneladas; de 2023 a 2025 la planta "
               f"trató entre {g.numero(min(c['ton_hist']) / 1e6, 2)} y {g.numero(max(c['ton_hist']) / 1e6, 2)} millones. "
               "No incluye subida de precios. La amortización sale del registro de activos, activo a activo. El gasto de "
               "2026 sin presupuesto queda aparte. Tampoco entra la amortización de la "
               f"ampliación, que lleva {eur(c['en_curso'])} en curso.")
    p.apartado("Próximo paso", "Aprueba el presupuesto antes del 01/01/2027, después de revisar el consumo estándar.")


def pagina_tonelada(inf, c, pos, filas):
    """Página 10: el coste por tonelada."""
    P = c["P"]
    p6 = {(f["anio"], f["centro_coste"]): f["coste_tonelada"] for f in P["P6"]["tablas"]["anual"]}
    a = c["anio"]
    exigir(p6[(a, "MOLI")] > 2 * p6[(a, "TRIT")] and p6[(a, "MOLI")] == max(p6[(a, k)] for k in ("TRIT", "MOLI", "FLOT")),
           "la molienda cuesta más del doble que la trituración y es la más cara de las tres")
    # Los ratios por tonelada van con cuatro decimales (reglas, apartado 6, versión 1.12)
    p = inf.pagina(f"La molienda cuesta {g.numero(p6[(a, 'MOLI')], 4, ' €')} por tonelada, más del doble que la "
                   "trituración", "resultado", panel="El coste por tonelada")
    # Las cifras van como número, alineadas a la derecha (TB2); la unidad, en la cabecera
    filas_t = [[c["nombre"][k].capitalize(), p6[(a - 1, k)], p6[(a, k)]] for k in ("TRIT", "MOLI", "FLOT")]
    filas_t.append(["Expedición, por tonelada de concentrado", p6[(a - 1, "EXPE")], p6[(a, "EXPE")]])
    anios = sorted({x for x, _ in p6})
    marcas = [str(x) if x < a else f"{x}, ene a oct" for x in anios]
    series = {c["nombre"][k].capitalize(): [p6[(x, k)] for x in anios] for k in ("TRIT", "MOLI", "FLOT")}
    for nombre, vals in series.items():
        for x, v in zip(anios, vals):
            apuntar(filas, pos["tonelada"], "coste por tonelada", f"{nombre}, {x}", "coste por tonelada", v, "€/t")
    p.apartado("Métricas clave")
    # El gráfico, de 165 px de alto: la página lleva además la subactividad (reglas 1.24) y cabe en 650 px
    p.tabla_con_grafico(["Centro", f"{a - 1}, €/t", f"{a}, enero a octubre, €/t"], filas_t, c["fuente"],
              g.linea_tiempo(marcas, series, decimales=4, unidad=" €/t", ancho=480, alto=165,
                             medida="coste por tonelada"),
              "", f"Coste por tonelada tras el reparto de trituración, molienda y flotación, en euros; 2026, de enero a "
                  f"octubre. Fuente: {c['fuente']}", decimales=[0, 4, 4])
    p.apartado("Análisis ejecutivo",
               "Incluye lo que reparten los auxiliares. Expedición va por tonelada de concentrado. De enero a octubre, "
               f"los cuatro centros pagaron {eur(c['sub'])} de coste fijo por toneladas presupuestadas que no trataron, "
               f"{eur(c['sub_ago'])} de ellos en agosto, aparte de su parada presupuestada.")
    p.apartado("Próximo paso", "Usa estas cifras como referencia del coste por tonelada en el presupuesto de 2027.")


def pagina_inversion(inf, c, pos, filas):
    """Página 11: la inversión propuesta y la fotovoltaica."""
    P = c["P"]
    fv = P["P8"]["tablas"]["fotovoltaica"]
    anios = len(P["P8"]["tablas"]["flujos"]) - 1
    p = inf.pagina(f"La inversión deja de ser rentable si cuesta un {c['mas_inv']} más y ahorra un {c['menos_aho']} "
                   "menos a la vez", "resultado", panel="La inversión")
    p.cifra_clave(eur(c["van"]), "valor actual neto", "Con una tasa del 8,20 %")
    p.cifra_clave(pct(100 * c["tir"]), f"tasa interna de rentabilidad sobre {anios} años",
                  f"Sin redondear, {pct(100 * c['tir'], 2)}")
    p.cifra_clave(g.numero(cifra(P, "P8", "plazo de recuperación descontado"), 2, " años"),
                  "para recuperar la inversión con los flujos descontados",
                  f"{g.numero(cifra(P, 'P8', 'plazo de recuperación sin descontar'), 2)} sin descontar")
    # La pieza pone en mayúscula la primera letra de la etiqueta: no puede empezar por «kWh»
    p.cifra_clave(pct(fv["variacion_pct"]), "energía comprada por tonelada, en kWh, tras la fotovoltaica (favorable)",
                  "De abril a octubre de 2026 frente a los mismos meses de 2025")
    # Solo las tasas enteras: el eje de la pieza es de categorías, y el 8,20 % entre el 8 y el 9 deformaría la curva
    tasas = [t for t in sorted(c["sens"]) if abs(100 * t - round(100 * t)) < 1e-9]
    exigir(len(tasas) == len(c["sens"]) - 1, "todas las tasas de la tabla son enteras menos la de la empresa")
    etiquetas = [g.numero(100 * t, 0, " %") for t in tasas]
    valores = [c["sens"][t] for t in tasas]
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["inversion"], "valor actual neto según la tasa", et, "valor actual neto", v, "€")
    p.grafico(g.linea_tiempo(etiquetas, {"Valor actual neto": valores}, decimales=0, unidad=" €", alto=200,
                             medida="valor actual neto"), "",
              f"Valor actual neto de la inversión propuesta según la tasa, en euros, del 6 % al 14 %. "
              f"Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               f"Al 12 % el valor actual neto ya es negativo. Sigue positivo con la inversión un {c['mas_inv']} más "
               "cara, lo que se pasa hoy la ampliación, o con los ahorros un "
               f"{c['menos_aho']} más bajos; con las dos cosas a la vez baja a {eur(c['esc'][2]['van'])}. Los flujos "
               "los ha facilitado la empresa, sin valor residual y sin decir si llevan impuestos. La fotovoltaica lleva "
               "siete meses, menos del año que piden las políticas para revisarla.")
    p.apartado("Próximo paso", f"Decide la inversión antes del {c['inicio']}, después de confirmar su coste y sus "
                               "ahorros.")


def pagina_inmovilizado(inf, c, pos, filas):
    """Página 12: el inmovilizado y la amortización."""
    P = c["P"]
    meses = cifra(P, "P9", "meses que cuadran al céntimo")
    exigir(meses == len(P["P9"]["tablas"]["mensual"]) and cifra(P, "P10", "diferencia mayor entre registro y extracto en un año") == 0,
           "cuadra todos los meses y todos los años")
    p = inf.pagina(f"El registro de activos cuadra con el balance, pero falta una bomba de {eur(c['bomba'])} cargada a gasto", "resultado",
                   panel="El inmovilizado")
    p.cifra_clave(f"{meses} meses", f"de {len(P['P9']['tablas']['mensual'])} cuadran al céntimo con el balance")
    p.cifra_clave("0 €", "diferencia entre la amortización del registro y la contabilidad", "De 2023 a 2026")
    p.cifra_clave(eur(-c["ajuste"]), "más de base imponible de 2023 a 2025",
                  "Por la diferencia entre amortización fiscal y contable")
    por_clase = {}
    for f in P["P10"]["tablas"]["contable_fiscal_por_clase"]:
        por_clase[f["clase_activo"]] = por_clase.get(f["clase_activo"], 0) + f["contable"] - f["fiscal"]
    etiquetas = [k[:1].upper() + k[1:] for k in por_clase]
    # Sumar 0.0 quita el signo al cero que deja el redondeo («-0» en el CSV)
    valores = [round(v, 2) + 0.0 for v in por_clase.values()]
    exigir(abs(por_clase["molinos"] - c["molinos"]) < 0.005, "los molinos, por las dos sumas")
    for et, v in zip(etiquetas, valores):
        apuntar(filas, pos["inmovilizado"], "contable menos fiscal por clase", et, "contable − fiscal, 2023 a 2025", v, "€")
    p.grafico(g.barras_ordenadas(etiquetas, valores, decimales=0, unidad=" €",
                                 medida="contable − fiscal"), "",
              f"Amortización contable menos fiscal de cada clase de activo, de 2023 a 2025, en euros. Fuente: {c['fuente']}")
    p.apartado("Análisis ejecutivo",
               f"La contabilidad cargó a reparaciones una bomba nueva para flotación, de {eur(c['bomba'])}, sin pedido. Es "
               "inmovilizado: no está en el registro ni en el balance. "
               "La amortización fiscal de los molinos es un 16 % menor que la contable. Por eso aumenta la base imponible "
               "del impuesto sobre sociedades. La diferencia es temporaria: da un activo por impuesto diferido y la base "
               "bajará cuando la fiscal alcance a la contable. Su importe pide el tipo del impuesto, que no está en los "
               "datos. El ajuste de 2026 no se puede calcular hasta cerrar el año.")
    p.apartado("Próximo paso", "Pide a administración que pase la bomba al inmovilizado antes de cerrar el año.")


def pagina_obras(inf, c, pos, filas):
    """Página 13: las obras solares."""
    o = c["obras"]
    exigir(sum(1 for f in c["P"]["P11"]["tablas"]["obras"] if f["revision"]) == o["obras_en_revision"],
           "las obras en revisión, contadas obra a obra")
    p = inf.pagina(f"{o['obras_en_revision']} de las {o['obras']} obras terminadas superan en más de un 10 % sus horas "
                   "presupuestadas", "resultado", panel="Las obras solares")
    p.cifra_clave(eur(o["margen"]), "margen directo de las obras terminadas", f"El {pct(o['margen_pct'])} de su importe")
    p.cifra_clave(pct(o["horas_de_mas_pct"]), "horas de más sobre las presupuestadas (desfavorable)",
                  f"{eur(o['desviacion_horas_eur'])} de sobrecoste en horas, a 22,58 € la hora")
    p.cifra_clave(eur(o["descuento_eur"]), "margen que se cede en descuentos",
                  f"Sin ellos, el margen sería del {pct(o['margen_sin_descuento_pct'])}")
    valores = [f["horas_de_mas_pct"] for f in c["P"]["P11"]["tablas"]["obras"]]
    # Tramos de 10 en 10 para que el 10 % de la revisión sea un borde; ninguna obra cae justo en él, y el tramo que
    # empieza en el 10 % no cuenta ninguna obra sin revisión
    exigir(not any(v == 10 for v in valores) and sum(1 for v in valores if v >= 10) == o["obras_en_revision"],
           "las obras desde el borde del 10 % son las que están en revisión")
    import math
    bordes = list(range(10 * math.floor(min(valores) / 10), 10 * math.ceil(max(valores) / 10) + 1, 10))
    p.grafico(g.histograma(valores, decimales=0, unidad=" %", etiqueta_x="Horas de más sobre las "
                           "presupuestadas, en %", bordes=bordes, medida="obras"), "",
              f"Obras terminadas según sus horas de más, en %; las que pasan del 10 % se revisan. Fuente: {c['fuente']}")
    # Cada barra del histograma va al CSV, contada con numpy y los mismos bordes que usa la pieza (F3)
    import numpy as np
    cuentas, _ = np.histogram(valores, bins=np.array(bordes, dtype=float))
    exigir(int(cuentas.sum()) == len(valores), "las barras del histograma cuentan todas las obras")
    for b, n in zip(bordes, cuentas):
        apuntar(filas, pos["obras"], "obras según sus horas de más", f"de {b} a {b + 10} %", "obras", int(n), "obras")
    p.apartado("Análisis ejecutivo",
               "Las horas reales salen de los días, los operarios y ocho horas por día. Las horas de más miden lo que "
               "el presupuesto se queda corto frente a esa cuenta. Además, las nóminas de montaje superan en "
               f"{eur(c['sin_cargar'])} a la mano de obra cargada a las obras de 2023 a 2026. El margen no las "
               "incluye.")
    p.apartado("Próximo paso", "Pide al jefe de montaje que revise las horas presupuestadas y explique la mano de obra "
                               "sin cargar.")


def pagina_limites(inf, c, pos, filas):
    """Página 14: los límites que pueden cambiar las decisiones."""
    err_centro = cifra(c["P"], "P2", "error máximo de la reprevisión de un centro, sin signo")
    filas_t = [
        # Siete filas en 650 px: cada decisión, con su nombre corto, y cada límite, en una frase
        [f"Pedido de {eur(c['p700']['comprometido'])} y pedidos antiguos",
         "Ningún pedido indica si está anulado; lo sabrá compras con cada proveedor"],
        ["Sobrecoste de mantenimiento", "Las reparaciones no indican si son por avería"],
        ["Presupuesto de 2027: amortización",
         f"No lleva la de la ampliación, que acaba el {c['fin_amp']}: falta fijar su vida útil"],
        ["Presupuesto de 2027: punto de partida",
         f"El cierre previsto lleva noviembre y diciembre presupuestados, salvo la amortización; en un centro se "
         f"desvió hasta un {pct(err_centro)}"],
        # Las toneladas de 2027 son la actividad de la petición (reglas, apartado 7), no una previsión de control de gestión
        ["Presupuesto de 2027: toneladas",
         f"Supone {g.numero(c['ton27'] / 1e6, 1)} millones, las del briefing; en 2026 lleva "
         f"{g.numero(c['ton26'], 0, ' t')} de enero a octubre"],
        ["Inversión propuesta", "Los flujos los facilita la empresa, sin valor residual; no dicen si llevan impuestos "
                                "ni inflación"],
        ["Horas de montaje", "Las horas reales no se fichan: son días por operarios por ocho horas"],
    ]
    p = inf.pagina(f"{LETRA[len(filas_t)].capitalize()} límites pueden cambiar estas decisiones", "limites",
                   panel="Límites")
    p.tabla(["Decisión", "Límite"], filas_t, c["fuente"])
    p.apartado("Análisis ejecutivo", "El estado de cada proyecto solo consta a 31/10/2026. El coste por libra de "
                                     "cobre no se puede calcular con estos datos.")
    p.apartado("Próximo paso", "Fija la vida útil de la ampliación para el presupuesto de 2027.")


def pagina_decision(inf, c, pos, filas):
    """Página 15: las decisiones propuestas."""
    n = LETRA[len(c["decisiones"])]
    p = inf.pagina(f"{n.capitalize()} decisiones para la dirección financiera", "decision", panel="Decisiones")
    p.texto(f"La dirección financiera aprueba estas {n} decisiones, por este orden.")
    p.tabla(["Decisión", "Quién", "Plazo", "Por qué"], c["decisiones"], c["fuente"], texto=False)


def paginas_anexo(inf, c, pos, filas):
    """El anexo: periodos, términos, método, origen de cada cifra y datos personales."""
    q = inf.pagina("Anexo", "anexo", panel="Las once preguntas")
    q.apartado("A · Las once preguntas y su respuesta")
    q.tabla(["Pregunta", "Respuesta", "Qué se recomienda"], c["once_preguntas"][:6], c["fuente"], texto=False)
    q = inf.pagina("Anexo", "anexo", panel="Las once preguntas, sigue")
    q.apartado("A · Las once preguntas y su respuesta, sigue")
    q.tabla(["Pregunta", "Respuesta", "Qué se recomienda"], c["once_preguntas"][6:], c["fuente"], texto=False)
    # Los términos van en tabla, uno por fila: en párrafo había que buscar dónde empezaba cada uno
    a = inf.pagina("Anexo", "anexo", panel="Periodos y términos")
    a.apartado("B · Periodos y términos", "De enero de 2023 a octubre de 2026. 2026 lleva diez meses cerrados.")
    a.tabla(["Término", "Definición"], [
        ["Comprometido", "Lo pedido y todavía sin recibir"],
        ["Pedido antiguo", "El que lleva más de seis meses abierto"],
        ["Disponible", "Presupuesto del año menos lo gastado y lo comprometido; paga también los meses que quedan"],
        ["Cierre previsto", "Lo gastado más el presupuesto de los meses que quedan; la amortización que queda, del "
                            "registro de activos"],
        ["Umbral", "Más del 5 % del presupuesto y más de 5.000 € a la vez"],
        ["Desviación estructural", "Ocho meses cerrados seguidos con el mismo signo"],
        ["Sobrecoste avisado", "El que viene de un pedido hecho antes del mes en que llegó"],
        ["Coste de subactividad", "Coste fijo que pagan las toneladas presupuestadas que no se trataron; la parada de "
                                  "agosto está presupuestada y no cuenta"]],
        "reglas de negocio del caso")
    # El método de cada pregunta en palabras de la dirección, sin los códigos de las reglas (D1, D7…), que el lector
    # no tiene delante; sale del cuadro de planteamientos de indicadores.md y de las reglas de negocio
    metodo = [
        ["1. Presupuesto de 2027", "El cierre previsto de 2026 de cada centro y cuenta; las cuentas que dependen de las "
                                   "toneladas, movidas por las de 2027; cada mes, con su peso en el real de 2023 a 2025; "
                                   "la amortización, del registro de activos"],
        ["2. Cierre de 2026", "Real de los meses cerrados más el presupuesto de los que quedan; la amortización que queda, del registro de activos"],
        ["3. Pedidos antiguos", "Pedidos abiertos hechos el 30/04/2026 o antes; gasto sin presupuesto: real en un centro y "
                                "una cuenta sin presupuesto ese año"],
        ["4. Disponible", "Presupuesto del año menos lo comprometido en todos sus pedidos abiertos menos lo "
                          "gastado"],
        ["5. Desviaciones", "Las que superan el umbral se parten en actividad, precio, cantidad y global, cada parte con "
                            "quien responde; el correctivo de mantenimiento, por la clase de su pedido"],
        ["6. Coste por tonelada", "Coste de cada centro principal con lo que le reparten los auxiliares, con la clave de "
                                  "cada mes, entre sus toneladas; la subactividad, su coste fijo por la parte de las "
                                  "toneladas presupuestadas que no trató"],
        ["7. Proyectos", "Previsión a terminación: lo gastado, lo comprometido y lo que queda por contratar de cada "
                         "partida; frente a lo aprobado"],
        ["8. Inversión y fotovoltaica", "Valor actual neto al 8,20 % con su tabla de sensibilidad y tres escenarios, "
                                        "tasa interna y plazo de recuperación; kWh comprados por tonelada tratada"],
        ["9. Inmovilizado", "Registro de activos frente al balance, mes a mes"],
        ["10. Amortización", "Contable y fiscal por separado, mes a mes desde el mes siguiente al alta"],
        ["11. Obras solares", "Margen directo: importe menos materiales y mano de obra a 22,58 € la hora; horas reales "
                              "frente a las presupuestadas"],
    ]
    # Las once filas no caben en 650 px con su rótulo (S3): van en dos páginas
    a = inf.pagina("Anexo", "anexo", panel="Método")
    a.apartado("C · Cómo se calcula cada pregunta")
    a.tabla(["Pregunta", "Cómo se calcula"], metodo[:6], "planteamientos y reglas de negocio del caso")
    a = inf.pagina("Anexo", "anexo", panel="Método, sigue")
    a.apartado("C · Cómo se calcula cada pregunta, sigue")
    a.tabla(["Pregunta", "Cómo se calcula"], metodo[6:], "planteamientos y reglas de negocio del caso")
    o = inf.pagina("Anexo", "anexo", panel="Origen y comprobación")
    o.apartado("D · Origen de cada cifra")
    f = fecha_es(c["j"]["fecha_datos"])
    # Cada fichero con su ruta desde la carpeta del caso
    o.tabla(["Páginas", "Cifra", "Fichero", "Fecha de los datos"], [
        ["pág. 1 a 13", "Cada cifra de las once preguntas y la cifra que mide valor",
         RUTA_IND.relative_to(CASO).as_posix(), f],
        [f"pág. {pos['mantenimiento']}", "Reparaciones y conservación de mantenimiento",
         "data/processed/, por dos vías", f],
        ["Gráficos", "Cada cifra de cada gráfico", RUTA_CSV.relative_to(CASO).as_posix(), f]],
        "informes de trabajo del caso", texto=True)
    o.apartado("E · Comprobación y datos personales",
               "Cada cifra se calculó en Python y se comprobó por una segunda vía en Power Query y Power BI; la de "
               "pedidos, también en Access.",
               "No hay datos personales. Clientes, proveedores y comerciales llegan con código; los responsables, por su "
               "cargo. Los datos del caso son ficticios.")


# =====================================================================================================================
# 6 · Montaje y ejecución
# =====================================================================================================================

def construir(j, P):
    """Monta el informe y pasa las guardias: devuelve (HTML, filas del CSV, informe, cifras)."""
    c = cifras(j, P)
    c["fuente"] = f"control presupuestario de Coureval, datos a {fecha_es(j['fecha_datos'])}"
    pos = {k: i + 1 for i, k in enumerate(CLAVES)}
    c["decisiones"] = decisiones(c, pos)
    titulo = TITULO.format(sobre=eur(c["amp"]["sobre_aprobado"]), pedido=eur(c["p700"]["comprometido"]))
    inf = Informe(titulo, LECTOR)
    filas = []
    for funcion in (pagina_resumen, pagina_ampliacion, pagina_mantenimiento, pagina_avisos, pagina_antiguos,
                    pagina_cierre, pagina_reactivos, pagina_desviaciones, pagina_presupuesto, pagina_tonelada,
                    pagina_inversion, pagina_inmovilizado, pagina_obras, pagina_limites, pagina_decision, paginas_anexo):
        funcion(inf, c, pos, filas)
    reales = [p for p in inf.paginas if p.tipo != "anexo"]
    exigir(len(reales) == len(CLAVES), "las páginas citadas salen de su posición real")
    try:
        texto = inf.html()
    except ValueError as e:
        raise Parada(str(e)) from e
    sin_jerga(texto, {p.id for p in inf.paginas if p.tipo == "anexo"})
    titulos_claros([titulo] + [p.titulo for p in reales])
    return texto, filas, inf, c


def principal():
    """Comprueba el intérprete, monta, escribe y dice cada página con su alto. Devuelve el código de salida."""
    if Path(sys.prefix).name != ENTORNO:
        print(f"PARADO: lanza con el Python del entorno {ENTORNO} (environment.yml); este es {Path(sys.prefix).name}")
        return 1
    try:
        j, P = leer()
        texto, filas, inf, c = construir(j, P)
    except (Parada, ValueError) as e:
        print(f"PARADO: {e}")
        return 1
    RUTA_HTML.write_text(texto, encoding="utf-8")
    escribir_csv(RUTA_CSV, filas)
    sin_anexo = sum(1 for p in inf.paginas if p.tipo != "anexo")
    salida = {"fecha_datos": j["fecha_datos"], "fecha_ejecucion": dt.datetime.now().replace(microsecond=0).isoformat(),
              "paginas_sin_anexo": sin_anexo, "paginas_anexo": len(inf.paginas) - sin_anexo,
              "decisiones": len(c["decisiones"]), "cifras_de_graficos": len(filas),
              "altos": {p.panel: p.alto() for p in inf.paginas},
              "artefactos": ["informes/informe_final.html", "informes/informe_final_graficos.csv"], "estado": "OK"}
    RUTA_JSON.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    for i, p in enumerate(inf.paginas, 1):
        print(f"{i:>2}. {p.tipo:<9} {p.alto():>4} px  {p.titulo}")
    print(f"OK: {sin_anexo} páginas sin el anexo, {len(filas)} cifras en el CSV")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
