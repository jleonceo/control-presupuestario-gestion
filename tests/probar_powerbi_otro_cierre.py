"""Prueba de que las medidas de Power BI siguen al mes de cierre y no llevan la fecha escrita.

Qué prueba: con el mes de cierre cambiado a otro mes (la medida «Mes de cierre» cambiada en memoria en el modelo
abierto, sin guardar), las medidas tienen que dar lo mismo que Python calcula para ese cierre. Si una medida llevara su fecha escrita, daría la
cifra de octubre de 2026 y no la del otro cierre: la prueba sale en rojo. Lo mismo con los textos de las páginas
(carpeta «05 Textos de las páginas»): cada título y cada nota tiene que llevar el periodo, la fecha y las cifras que
Python calcula para ese cierre. Si un texto conservara las conclusiones de octubre, la prueba sale en rojo.

De dónde parte cada vía:
- Power BI: `powerbi/comprobacion_otro_cierre.json`, con lo que devolvieron las medidas y cómo se lanzó (su clave
  «como_se_lanza»). Lo guarda quien lanza la consulta; este script no habla con Power BI.
- Python: las tablas de `data/processed/` y las funciones de `scripts/07_indicadores.py`, con el mismo cierre.

Uso: python -W error tests/probar_powerbi_otro_cierre.py
Sale con 0 si todo coincide y con 1 si falla algo, y dice qué.
"""
import importlib.util
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

CASO = Path(__file__).resolve().parents[1]
RUTA_DAX = CASO / "powerbi" / "comprobacion_otro_cierre.json"
CIERRE_DE_LOS_DATOS = pd.Timestamp("2026-10-01")
CENTIMO = 0.005
FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_07():
    """Las funciones del script 07, sin ejecutarlo (su trabajo va dentro de __main__)."""
    spec = importlib.util.spec_from_file_location("indicadores_otro_cierre", CASO / "scripts" / "07_indicadores.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def esperado_python(m, T, mes_cierre):
    """Las cifras de Python para un cierre en `mes_cierre` (primer día del mes), con las reglas del caso."""
    fin = mes_cierre + pd.offsets.MonthEnd(0)
    anio = mes_cierre.year
    rpm = T["real_presupuesto_mes"].copy()
    del_anio = rpm["mes"].dt.year == anio
    clase = T["dim_centro_coste"].set_index("centro_coste")["clase_centro"]
    planta = [c for c in clase.index if clase[c] != "division_solar"]
    # El mismo cierre en la tabla de trabajo: cerrado hasta el mes de cierre y sin real después (D8)
    rpm["mes_cerrado"] = rpm["mes"] <= mes_cierre
    rpm.loc[rpm["mes"] > mes_cierre, "real"] = float("nan")
    que_queda = m.amortizacion_que_queda(T["dim_activo"], T["hechos_amortizacion_contable"], anio, mes_cierre, "232")
    cierre = m.cierre_previsto(rpm, anio, que_queda)
    ped = T["hechos_pedidos"]
    act = T["dim_activo"]
    obras = T["hechos_obras"]
    return {
        "Real hasta el cierre €": float(rpm.loc[del_anio & (rpm["mes"] <= mes_cierre), "real"].sum()),
        "Presupuesto de los meses abiertos €": float(rpm.loc[del_anio & (rpm["mes"] > mes_cierre), "presupuesto"].sum()),
        "Pedidos antiguos": int(((ped["importe_recibido"] < ped["importe_pedido"])
                                 & (ped["fecha_pedido"] <= m.fecha_pedido_antiguo(fin))).sum()),
        "Altas del año": int(((act["cuenta"] != "232") & act["fecha_alta"].notna()
                              & (act["fecha_alta"] >= pd.Timestamp(anio, 1, 1)) & (act["fecha_alta"] <= fin)).sum()),
        "Obras terminadas": int((obras["fecha_fin"].notna() & (obras["fecha_fin"] <= fin)).sum()),
        "Amortización de los meses abiertos planta €": float(que_queda.reindex(planta).fillna(0.0).sum()),
        "Cierre previsto planta €": float(cierre.loc[cierre.index.get_level_values("centro_coste").isin(planta), "cierre"].sum()),
    }


NUMEROS = ["ninguno", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"]
TOTALES = ["", "un", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
         "diciembre"]


def euros(x):
    """Un importe en euros enteros con punto de miles, redondeado como Excel (error 9), con el menos tipográfico."""
    n = int(Decimal(str(abs(x))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return ("−" if x < 0 else "") + f"{n:,}".replace(",", ".")


def esperado_textos(m, T, mes_cierre):
    """Lo que tiene que llevar cada texto de las páginas con el cierre en `mes_cierre`: (medida, fragmento, de dónde sale).
    Cada fragmento sale de las tablas y de las funciones del script 07 con el mismo cierre, no de la consulta DAX."""
    fin = mes_cierre + pd.offsets.MonthEnd(0)
    anio, mes = mes_cierre.year, mes_cierre.month
    periodo = "enero" if mes == 1 else f"enero a {MESES[mes - 1]}"
    rpm = T["real_presupuesto_mes"].copy()
    rpm["mes_cerrado"] = rpm["mes"] <= mes_cierre
    rpm.loc[rpm["mes"] > mes_cierre, "real"] = float("nan")
    clase = T["dim_centro_coste"].set_index("centro_coste")["clase_centro"]
    del_anio = rpm[(rpm["mes"].dt.year == anio) & rpm["mes_cerrado"]]
    # Desviación de la planta: real menos presupuesto, sumados por separado para no perder las filas sin presupuesto
    planta = del_anio[del_anio["centro_coste"].map(clase) != "division_solar"]
    neta = planta["real"].sum() - planta["presupuesto"].sum()
    # Meses por debajo, en los diez centros
    por_mes = del_anio.groupby("mes").agg(real=("real", "sum"), pres=("presupuesto", "sum"))
    debajo = int((por_mes["real"] < por_mes["pres"]).sum())
    # Desviaciones sobre el umbral de D1 y meses en que pasan más favorables que desfavorables
    um = m.umbral_d1(rpm, m.UMBRAL_PCT, m.UMBRAL_EUR)
    um = um[um["pasa"] & (um["mes"].dt.year == anio)]
    desf = int((um["desviacion"] > 0).sum())
    cuenta = um.assign(fav=um["desviacion"] < 0, des=um["desviacion"] > 0).groupby("mes")[["fav", "des"]].sum()
    mas_fav = int((cuenta["fav"] > cuenta["des"]).sum())
    # Disponible por centro y pedidos antiguos
    antiguo = m.fecha_pedido_antiguo(fin)
    abiertos = m.pedidos_abiertos(T["hechos_pedidos"], antiguo)
    disp = m.disponible_centros(rpm, abiertos, anio, mes_texto(mes_cierre), m.AVISO_DISPONIBLE_PCT)
    disp = disp[disp.index.notna()]
    negativos = int((disp["disponible"] < 0).sum())
    peor = float(disp["disponible"].min())
    n_antiguos = int(abiertos["antiguo"].sum())
    meses_cuadre = (anio - 2023) * 12 + mes
    f = fin.strftime("%d/%m/%Y")
    return [
        ("Título resumen del mes", f"gasta {euros(abs(neta))} € {'menos' if neta < 0 else 'más'} de lo presupuestado de {periodo} de {anio}",
         "desviación de la planta"),
        ("Texto encabezado de las tarjetas", f"Planta, {periodo} de {anio} ·", "periodo"),
        ("Título meses por debajo", f"en {NUMEROS[debajo]} de los {TOTALES[mes]} meses cerrados de {anio}", "meses por debajo"),
        ("Título disponible", {0: "Ningún centro tiene", 1: "Un centro tiene"}.get(
            negativos, f"{NUMEROS[negativos].capitalize()} centros tienen") + " el disponible en negativo", "centros en negativo"),
        ("Título disponible", f"de {euros(peor)} €" if negativos else "en negativo", "el disponible más bajo"),
        ("Texto nota del disponible", f"A {f}. Disponible = presupuesto de {anio} − real de {periodo} −", "fecha y periodo"),
        ("Texto alternativo del disponible", f"disponible de cada centro a {f},", "fecha"),
        ("Título desviaciones del año", f"En {anio} pasan el umbral {len(um)} desviaciones, {desf} de ellas desfavorables",
         "desviaciones sobre el umbral"),
        ("Título favorables y desfavorables por mes", f"en {NUMEROS[mas_fav]} de los {TOTALES[mes]} meses", "meses con más favorables"),
        ("Título pedidos y proyectos", f"y {n_antiguos} pedidos llevan más de seis meses abiertos", "pedidos antiguos"),
        ("Texto nota de los pedidos", f"A {f}. Un pedido antiguo es uno abierto con fecha de pedido del {antiguo.strftime('%d/%m/%Y')} o anterior.",
         "fecha del pedido antiguo"),
        ("Título tabla de pedidos antiguos", f"Los {n_antiguos} pedidos antiguos", "pedidos antiguos"),
        ("Texto nota de los cuadres", f"Cuadres de 2023 a {anio}, {meses_cuadre} meses", "meses de cuadre"),
        ("Texto alternativo de la tabla del disponible", f"presupuesto de {anio}, real de {periodo}, comprometido", "periodo"),
    ]


def mes_texto(m):
    """Un mes como AAAA-MM, como lo pide disponible_centros."""
    return pd.Timestamp(m).strftime("%Y-%m")


def principal():
    """Compara lo que guardó la consulta DAX con lo que calcula Python para el mismo cierre."""
    if not RUTA_DAX.exists():
        comprobar(False, f"no existe {RUTA_DAX.relative_to(CASO)}: lanza antes la consulta que describe su clave «como_se_lanza»")
        return
    dax = json.loads(RUTA_DAX.read_text(encoding="utf-8"))
    mes_cierre = pd.Timestamp(dax["mes_cierre"])
    # Si el otro cierre fuera el de los datos, la prueba no distinguiría una fecha escrita de una calculada
    comprobar(mes_cierre != CIERRE_DE_LOS_DATOS, f"el otro cierre tiene que ser distinto de {CIERRE_DE_LOS_DATOS.date()}")
    m = cargar_07()
    T, _ = m.leer_todo()
    esperado = esperado_python(m, T, mes_cierre)
    for nombre, valor in esperado.items():
        v = dax["medidas"].get(nombre)
        comprobar(v is not None and abs(float(v) - valor) < CENTIMO,
                  f"{nombre} con cierre en {mes_cierre.date()}: Power BI {v}, Python {valor}")
    textos = dax.get("textos", {})
    comprobar(len(textos) > 0, "el JSON no trae los textos de las páginas con el otro cierre (clave «textos»)")
    for nombre, fragmento, que in esperado_textos(m, T, mes_cierre):
        v = textos.get(nombre)
        comprobar(v is not None and fragmento in v,
                  f"{nombre} ({que}) con cierre en {mes_cierre.date()}: Power BI «{v}», Python espera «{fragmento}»")


if __name__ == "__main__":
    principal()
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
