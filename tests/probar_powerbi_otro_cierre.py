"""Prueba de que las medidas de Power BI siguen al mes de cierre y no llevan la fecha escrita.

Qué prueba: con el mes de cierre cambiado a otro mes (la medida «Mes de cierre» cambiada en memoria en el modelo
abierto, sin guardar), las medidas tienen que dar lo mismo que Python calcula para ese cierre. Si una medida llevara su fecha escrita, daría la
cifra de octubre de 2026 y no la del otro cierre: la prueba sale en rojo.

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


if __name__ == "__main__":
    principal()
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
