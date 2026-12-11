"""Pruebas de scripts/07_indicadores.py.

Parte A, siempre: tablas pequeñas escritas aquí, guardadas en tests/tmp_indicadores/ (que se crea y se borra) y leídas
con la función de lectura del script. No lee ningún informe ni documento vivo del caso. Cada fila de los planteamientos
(docs/metodo/04_planteamientos.md) tiene su caso que tiene que salir en rojo si el script se equivoca:
- P1: el presupuesto de 2027 repartido por meses con el peso del presupuesto en lugar del real;
- P2: un mes sin cerrar que entra en el cierre previsto con real cero;
- P3: un pedido del 01/05/2026 contado como antiguo; una partida sin presupuesto dada por ahorro o por error;
- P4: un disponible sin los pedidos antiguos en el comprometido;
- P5: la cantidad comparada con los kilos del presupuesto en lugar de los de las toneladas reales; y el umbral de D1
  con 5.000 € justos o el 5 % justo, que no pasan;
- P6: un auxiliar que reparte a otro auxiliar, que tiene que parar el script;
- P7: una previsión a terminación menor que real más comprometido;
- P8: unos flujos sumados sin descontar;
- P9: un activo dado de baja que sigue en el bruto;
- P10: una amortización que empieza el mes de alta;
- P11: una obra sin terminar que entra en el margen;
- cifra que mide valor: un centro sin pedidos que entra en la cifra.
Las seis decisiones de las reglas 1.14 a 1.19 (28/11/2026) tienen su caso en rojo:
- CP-009 (1.14), P7: un proyecto completo acaba en su real, no en lo mayor entre su presupuesto y su real; con un pedido
  abierto es un dato mal y para;
- CP-010 (1.15), P1: el gasto de 2026 en un centro y una cuenta sin presupuesto no pasa a 2027 y se enseña aparte;
- CP-007 (1.18), P8: la tabla de sensibilidad del valor actual neto a las diez tasas de D6, con su signo;
- reglas 1.24, P8: los tres escenarios de negocio de D6, cada uno moviendo solo su parte de los flujos;
- reglas 1.24, P6: el coste de subactividad, con el coste fijo propio y el recibido, cero si se trata el presupuesto o más;
- CP-006 (1.19), P10: una sola lectura de D11, la del mes de baja como mes de uso, en la contable y en la fiscal;
- CP-011 (1.16), cifra que mide valor: las falsas alarmas, con el real de los pedidos avisados de los centros sin
  sobrecoste;
- las cuestiones pendientes que quedaban (CP-006 y CP-007) ya no están, así que el estado es OK y no AVISO.
Y los controles que no deben disparar: un centro sin pedidos ni aviso de disponible (ENER, disponible holgado), una
desviación favorable que sí pasa el umbral, un pedido del 30/04/2026 que sí es antiguo, un centro con pedidos y sin
sobrecoste que no rompe la cifra. Además: la palabra F o D, el redondeo al enseñar y que el script no lleva ninguna
comprobación con un sí escrito a mano.

Parte B, solo con --datos: la comprobación por otro camino, sin groupby de pandas.
- Vía 1: informes/indicadores.json, que deja el script con pandas sobre real_presupuesto_mes y las tablas de hechos.
- Vía 2: las tablas de hechos leídas con pyarrow a listas de Python y sumadas con Decimal o numpy:
  el cierre previsto de 2026 de la planta (partidas + presupuesto, sin real_presupuesto_mes); el disponible de cada
  centro (presupuesto, partidas y pedidos); las tres partes de la desviación de reactivos y bolas, con las toneladas
  presupuestadas rehechas desde D4 (perfil de la energía y rendimientos); el coste por tonelada de octubre de 2026
  (partidas, claves y actividad); la cifra que mide valor de 2026 (fechas de los pedidos en lugar de la columna
  avisado de las partidas); los tres escenarios de la inversión (Decimal, flujo a flujo); el coste de subactividad de
  cada principal y mes (partidas sin las cuentas que se flexibilizan, claves y toneladas presupuestadas rehechas desde
  D4). Rehace también con hashlib las huellas de data/processed/ y las compara con las del JSON.

Uso:
    python -W error tests/probar_07_indicadores.py                  # parte A
    python -W error tests/probar_07_indicadores.py --datos          # parte A y parte B
    python -W error tests/probar_07_indicadores.py ruta.py          # parte A sobre otra copia (un mutante)
Sale con 0 si todo pasa y con 1 si algo falla.
"""

import hashlib
import importlib.util
import json
import re
import shutil
import sys
from decimal import ROUND_HALF_UP, Decimal, getcontext
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
TMP = CASO / "tests" / "tmp_indicadores"
PROCESSED = CASO / "data" / "processed"
ARGS = [a for a in sys.argv[1:] if a != "--datos"]
CON_DATOS = "--datos" in sys.argv[1:]
SCRIPT = Path(ARGS[0]).resolve() if ARGS else CASO / "scripts" / "07_indicadores.py"
CENTIMO = 0.005

FALLOS = []


def comprobar(condicion, caso):
    """Apunta un caso que falla y lo imprime."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def cargar_modulo(ruta):
    """Carga el script como módulo sin ejecutar su bloque principal."""
    spec = importlib.util.spec_from_file_location("indicadores_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def para(m, funcion, *args, **kwargs):
    """True si la función para el script (lanza m.Parada)."""
    try:
        funcion(*args, **kwargs)
    except m.Parada:
        return True
    return False


def cerca(a, b, tol=CENTIMO):
    """Dos cifras iguales al céntimo (o a la tolerancia que se pase)."""
    return a is not None and b is not None and abs(float(a) - float(b)) < tol


def intentar(caso, funcion):
    """Ejecuta una comprobación que usa algo que el script puede no tener todavía: si lanza un error, lo apunta como un
    caso que falla en lugar de romper toda la prueba."""
    try:
        funcion()
    except Exception as e:  # noqa: BLE001  (un error del script bajo prueba es un caso que falla)
        comprobar(False, f"{caso}: {type(e).__name__}: {e}")


def guardar(m, pd, nombre, df):
    """Escribe la tabla pequeña en tests/tmp_indicadores/ y la devuelve leída con la función del script."""
    TMP.mkdir(parents=True, exist_ok=True)
    ruta = TMP / f"{nombre}.parquet"
    df.to_parquet(ruta, index=False)
    return m.leer_tabla(ruta)


# =====================================================================================================================
# Datos pequeños
# =====================================================================================================================

def rpm_fila(pd, centro, cuenta, mes, presupuesto, real, clase, flexibiliza, ton_real, ton_pres):
    """Una fila con la forma de real_presupuesto_mes."""
    mes = pd.Timestamp(mes)
    cerrado = mes <= pd.Timestamp("2026-10-01")
    medida = None if clase == "division_solar" else "toneladas_tratadas"
    return {"centro_coste": centro, "cuenta": cuenta, "mes": mes, "presupuesto": presupuesto,
            "real": real if cerrado else None, "mes_cerrado": bool(cerrado), "clase_centro": clase,
            "medida_actividad": medida, "naturaleza": "gasto", "comportamiento": "variable" if flexibiliza else "fijo",
            "flexibiliza": flexibiliza, "toneladas_reales": ton_real if (cerrado and medida) else None,
            "toneladas_presupuestadas": ton_pres if medida else None}


def rpm_presupuesto_2027(pd):
    """De 2023 a 2026, cuatro combinaciones. TRIT 628 (se flexibiliza) gasta en enero el doble que el resto de meses de
    2023 a 2025, mientras su presupuesto es plano salvo agosto: el peso de enero del real (200/1.300) y el del
    presupuesto (100/1.150) son distintos, así que se nota con qué perfil reparte el script. En 2026 gasta 110 al mes.
    Toneladas: 100 al mes, reales y presupuestadas. Noviembre y diciembre de 2026 no tienen real."""
    filas = []
    for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS"):
        if mes.year < 2026:
            real_628 = 200.0 if mes.month == 1 else 100.0
        else:
            real_628 = 110.0
        pres_628 = 50.0 if mes.month == 8 else 100.0
        filas.append(rpm_fila(pd, "TRIT", "628", mes, pres_628, real_628, "principal", True, 100.0, 100.0))
        filas.append(rpm_fila(pd, "TRIT", "640", mes, 1000.0, 1000.0, "principal", False, 100.0, 100.0))
        filas.append(rpm_fila(pd, "MANT", "628", mes, 10.0, 10.0, "auxiliar", True, 100.0, 100.0))
        filas.append(rpm_fila(pd, "MONT", "640", mes, 5.0, 5.0, "division_solar", False, None, None))
    df = pd.DataFrame(filas)
    df["mes"] = df["mes"].astype("datetime64[us]")
    return df


# =====================================================================================================================
# Parte A · reglas con tablas pequeñas
# =====================================================================================================================

def parte_a(m):
    """Cada fila de los planteamientos con su caso en rojo y sus controles."""
    import numpy as np
    import pandas as pd

    # --- A0 · Forma del script --------------------------------------------------------------------------------------
    codigo = SCRIPT.read_text(encoding="utf-8")
    comprobar('if __name__ == "__main__":' in codigo, "A0 el trabajo del script va dentro de __main__")
    comprobar(hasattr(m, "FECHA_DATOS") and m.FECHA_DATOS == "2026-10-31", "A0 fecha_datos 2026-10-31 en la configuración")
    # ninguna comprobación ni validación con un sí escrito a mano
    comprobar(m.buscar_si_escritos('x = {"unidad": True, "reproducible": True}') != [],
              "A0 el buscador de síes escritos encuentra uno puesto a propósito")
    comprobar(m.buscar_si_escritos(codigo) == [], f"A0 el script no lleva síes escritos: {m.buscar_si_escritos(codigo)}")
    # CP-006 y CP-007 están resueltas (28/11/2026): ya no queda ninguna cuestión pendiente en este paso
    comprobar(m.PENDIENTES == [], f"A0 sin cuestiones pendientes: {[p['id'] for p in m.PENDIENTES]}")
    comprobar(tuple(m.TASAS_SENSIBILIDAD) == (0.06, 0.07, 0.08, 0.082, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14)
              if hasattr(m, "TASAS_SENSIBILIDAD") else False,
              "A0 las diez tasas de la sensibilidad de D6: 6, 7, 8, 8,20, 9, 10, 11, 12, 13 y 14 %")

    # --- A1 · F o D y el redondeo al enseñar (reglas de negocio §6) -----------------------------------------------------------
    comprobar(m.fd(5.0) == "D" and m.fd(-5.0) == "F", "A1 en un gasto, positiva es D y negativa F")
    comprobar(m.fd(0.0) == "sin desviación" and m.fd(0.001) == "sin desviación", "A1 una diferencia de cero, sin desviación")
    comprobar(m.fd_disponible(-1.0) == "D" and m.fd_disponible(0.0) == "F", "A1 disponible negativo D, cero F")
    # Rojo (reglas 1.13): una previsión igual a lo aprobado, o a menos de medio céntimo, es «sin desviación», nunca F ni D
    comprobar(m.fd_prevision(0.0) == "sin desviación" and m.fd_prevision(0.004) == "sin desviación",
              f"A1 previsión igual a lo aprobado es sin desviación: {m.fd_prevision(0.0)}")
    comprobar(m.fd_prevision(1.0) == "D" and m.fd_prevision(-1.0) == "F", "A1 previsión por encima D y por debajo F")
    comprobar(m.mostrar(2.675, 2) == "2,68" and m.mostrar(-2.5, 0) == "−3" and m.mostrar(1234.5, 1) == "1.234,5",
              f"A1 se redondea al enseñar con la mitad hacia arriba: {m.mostrar(2.675, 2)}, {m.mostrar(-2.5, 0)}")

    # --- A2 · Pregunta 2: el cierre previsto -----------------------------------------------------------------------
    rpm = guardar(m, pd, "rpm_2027", rpm_presupuesto_2027(pd))
    # Calendario de amortización vacío: las combinaciones de estas pruebas no llevan cuenta 681
    cal0 = pd.DataFrame({"centro_coste": pd.Series([], dtype=object), "activo": pd.Series([], dtype=object),
                         "mes": pd.Series([], dtype="datetime64[us]"), "importe": pd.Series([], dtype=float)})
    q0 = pd.Series(dtype=float)
    cierre = m.cierre_previsto(rpm, 2026, q0)
    c628 = cierre.loc[("TRIT", "628"), "cierre"]
    # Rojo: si noviembre y diciembre entran con real cero, el cierre sería 1.100 y no 1.300
    comprobar(cerca(c628, 10 * 110 + 2 * 100), f"A2 cierre previsto = real de 10 meses + presupuesto de 2: {c628}")
    comprobar(cerca(cierre["cierre"].sum(), 1300 + 12000 + 120 + 60), f"A2 cierre total: {cierre['cierre'].sum()}")
    rojo = rpm.copy()
    rojo.loc[~rojo["mes_cerrado"], "real"] = 0.0
    comprobar(para(m, m.cierre_previsto, rojo, 2026, q0), "A2 un mes sin cerrar con real (aunque sea cero) para el script")
    rep = m.reprevision(rpm, [2023], 6, ["TRIT", "MANT"], {2023: q0})
    fila = rep["por_centro"].query("anio == 2023 and centro_coste == 'TRIT'")
    comprobar(len(fila) == 1, "A2 la reprevisión da una fila por centro y año")
    # TRIT 628 en 2023: real de enero a junio 700 + presupuesto de julio a diciembre 550, frente a un real de 1.300
    rep628 = m.reprevision(rpm[rpm["cuenta"] == "628"], [2023], 6, ["TRIT"], {2023: q0})["por_centro"]
    e = rep628.iloc[0]
    comprobar(para(m, m.reprevision, rpm, [2023], 6, ["TRIT"], {}),
              "A2 una reprevisión sin la amortización que queda de su año para el script (reglas 1.22)")
    comprobar(cerca(e["previsto"], 700 + 550) and cerca(e["real"], 1300) and cerca(e["error_pct"], -50 / 1300 * 100, 1e-9),
              f"A2 reprevisión a junio de TRIT 628: {e.to_dict()}")

    # --- A3 · Pregunta 1: el presupuesto de 2027 --------------------------------------------------------------------
    sig = m.presupuesto_siguiente(rpm, 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", cal0, q0)
    anual = sig["anual"]
    comprobar(cerca(anual.loc[("TRIT", "628"), "anual"], 2600), f"A3 TRIT 628 se flexibiliza ×2: {anual.loc[('TRIT', '628')].to_dict()}")
    comprobar(cerca(anual.loc[("MANT", "628"), "anual"], 240), "A3 el auxiliar se flexibiliza con las toneladas de TRIT")
    comprobar(cerca(anual.loc[("TRIT", "640"), "anual"], 12000), "A3 una cuenta fija queda en su cierre previsto")
    comprobar(cerca(anual.loc[("MONT", "640"), "anual"], 60), "A3 la división solar queda en su cierre previsto")
    men = sig["mensual"]
    ene = men[(men["centro_coste"] == "TRIT") & (men["cuenta"] == "628") & (men["mes"].dt.month == 1)]["importe"]
    # Rojo: con el peso del presupuesto, enero saldría 2.600 × 100/1.150 = 226,09
    comprobar(len(ene) == 1 and cerca(ene.iloc[0], 2600 * 200 / 1300),
              f"A3 enero de 2027 con el peso del real (400): {list(ene)}")
    suma12 = men.groupby(["centro_coste", "cuenta"])["importe"].sum()
    comprobar(all(cerca(suma12[k], anual.loc[k, "anual"]) for k in anual.index), "A3 los doce meses suman el total anual")
    comprobar(bool(sig["comprobaciones"]["doce_meses_suman_el_anual"]), "A3 la comprobación de los doce meses sale calculada")

    # Rojo (reglas 1.15, CP-010): FLOT 622 gasta 40 al mes de 2023 a 2025 y 50 al mes en 2026 (500 hasta octubre) y no
    # tiene ningún presupuesto. Su gasto de 2026 no pasa a 2027: no entra ni en el total anual ni en los meses, y se
    # enseña aparte, con su importe. Control: las cuatro combinaciones con presupuesto no cambian.
    def pendiente_d7():
        """FLOT 622 sin presupuesto: fuera del presupuesto de 2027 y aparte, pendiente de revisar."""
        filas_p = [rpm_fila(pd, "FLOT", "622", mes, None, 50.0 if mes.year == 2026 else 40.0, "principal", False, 100.0, 100.0)
                   for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS")]
        extra_p = pd.DataFrame(filas_p)
        extra_p["mes"] = extra_p["mes"].astype("datetime64[us]")
        con_pend = guardar(m, pd, "rpm_2027_pendiente", pd.concat([rpm, extra_p], ignore_index=True))
        sig_p = m.presupuesto_siguiente(con_pend, 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", cal0, q0)
        men_p = sig_p["mensual"]
        comprobar(("FLOT", "622") not in set(zip(men_p["centro_coste"], men_p["cuenta"])),
                  "A3 el gasto de 2026 sin presupuesto no pasa a los meses de 2027 (D7, reglas 1.15)")
        comprobar(("FLOT", "622") not in set(sig_p["anual"].index), "A3 ni al total anual de 2027")
        comprobar(cerca(men_p["importe"].sum(), men["importe"].sum()),
                  f"A3 el presupuesto de 2027 no cambia con las demás combinaciones: {men_p['importe'].sum()}")
        pend = sig_p["pendientes"]
        comprobar(list(pend.index) == [("FLOT", "622")] and cerca(pend["cierre"].iloc[0], 500.0),
                  f"A3 el gasto sin presupuesto va aparte, con su importe de 500 €: {pend}")
        comprobar(cerca(sig_p["cierre"]["cierre"].sum(), cierre["cierre"].sum() + 500.0),
                  "A3 el cierre previsto de 2026 sí lo lleva: sale de la pregunta 2 sin cambios")
        comprobar(bool(sig_p["comprobaciones"]["doce_meses_suman_el_anual"]), "A3 los doce meses suman el anual sin la combinación fuera")
        # Control: un centro y una cuenta con presupuesto cero en 2026 también va aparte (D10: sin presupuesto o cero)
        cero = con_pend.copy()
        cero.loc[(cero["centro_coste"] == "FLOT") & (cero["mes"].dt.year == 2026), "presupuesto"] = 0.0
        sig_c = m.presupuesto_siguiente(guardar(m, pd, "rpm_2027_cero", cero), 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", cal0, q0)
        comprobar(list(sig_c["pendientes"].index) == [("FLOT", "622")], "A3 un presupuesto cero en el año también va aparte (D10)")
    intentar("A3 gasto sin presupuesto (CP-010)", pendiente_d7)

    # --- A4 · Pregunta 3: pedidos antiguos y gasto sin presupuesto -------------------------------------------------
    pedidos = guardar(m, pd, "pedidos", pd.DataFrame({
        "pedido": ["P1", "P2", "P3", "P4"],
        "fecha_pedido": pd.to_datetime(["2026-04-30", "2026-05-01", "2026-01-10", "2025-12-01"]),
        "centro_coste": ["MANT", "MANT", "MANT", None], "elemento_pep": [None, None, None, "E1"],
        "cuenta": ["602", "602", "602", "232"],
        "importe_pedido": [1000.0, 500.0, 300.0, 200.0], "importe_recibido": [400.0, 0.0, 300.0, 50.0],
        "fecha_recepcion": pd.to_datetime(["2026-05-10", None, "2026-01-20", "2026-01-05"])}))
    ab = m.pedidos_abiertos(pedidos, pd.Timestamp("2026-04-30"))
    comprobar(sorted(ab["pedido"]) == ["P1", "P2", "P4"], f"A4 pedidos abiertos: {sorted(ab['pedido'])}")
    antiguos = sorted(ab.loc[ab["antiguo"], "pedido"])
    # Rojo: P2, del 01/05/2026, no es antiguo; control: P1, del 30/04/2026, sí lo es
    comprobar(antiguos == ["P1", "P4"], f"A4 antiguos solo hasta el 30/04/2026: {antiguos}")
    comprobar(cerca(ab.loc[ab["antiguo"], "comprometido"].sum(), 750) and cerca(ab["comprometido"].sum(), 1250),
              "A4 comprometido = pedido − recibido")
    # Rojo (reglas de negocio §5): un pedido de proyecto (P4, elemento E1) no es una compra de un centro. Contado todo junto
    # saldrían 1.250 de comprometido y 750 de antiguo; los centros tienen 1.100 y 600, y el proyecto 150 y 150
    split = m.comprometido_por_origen(ab)
    sc, sp_ = split.loc["centros de coste"], split.loc["proyectos"]
    comprobar(cerca(sc["comprometido"], 1100) and cerca(sc["comprometido_antiguo"], 600) and sc["pedidos"] == 2
              and sc["pedidos_antiguos"] == 1, f"A4 los pedidos de centros sin el de proyecto: {sc.to_dict()}")
    comprobar(cerca(sp_["comprometido"], 150) and cerca(sp_["comprometido_antiguo"], 150) and sp_["pedidos"] == 1,
              f"A4 el pedido de proyecto va aparte: {sp_.to_dict()}")
    comprobar(cerca(sc["parte_antigua_pct"], 100 * 600 / 1100, 1e-9) and cerca(sp_["parte_antigua_pct"], 100.0, 1e-9),
              f"A4 parte antigua de cada origen: {sc['parte_antigua_pct']}, {sp_['parte_antigua_pct']}")
    comprobar(cerca(split["comprometido"].sum(), ab["comprometido"].sum()), "A4 centros más proyectos suman el comprometido total")
    ambos = ab.copy()
    ambos.loc[ambos["pedido"] == "P4", "centro_coste"] = "MANT"
    comprobar(para(m, m.comprometido_por_origen, ambos), "A4 un pedido con centro y con elemento a la vez para el script")
    ninguno = ab.copy()
    ninguno.loc[ninguno["pedido"] == "P4", "elemento_pep"] = None
    comprobar(para(m, m.comprometido_por_origen, ninguno), "A4 un pedido sin centro ni elemento para el script")
    partidas = pd.DataFrame({
        "id_apunte": ["a", "b", "c"], "centro_coste": ["FLOT", "MONT", "TRIT"], "cuenta": ["622", "681", "640"],
        "mes": pd.to_datetime(["2024-03-01", "2024-04-01", "2024-03-01"]).astype("datetime64[us]"),
        "importe": [100.0, 50.0, 70.0]})
    presu = pd.DataFrame({"centro_coste": ["MONT", "TRIT"], "cuenta": ["681", "640"],
                          "mes": pd.to_datetime(["2024-04-01", "2024-03-01"]).astype("datetime64[us]"),
                          "importe": [0.0, 70.0]})
    sp = m.gasto_sin_presupuesto(partidas, presu)
    comprobar(sorted(sp["id_apunte"]) == ["a", "b"], f"A4 sin presupuesto ese año, o con cero: {sorted(sp['id_apunte'])}")
    comprobar(set(sp["calificacion"]) == {m.SIN_CALIFICAR} and "fd" not in sp.columns,
              "A4 una partida sin presupuesto no se da por ahorro ni por error (D10): sin F ni D")

    # --- A5 · Pregunta 4: disponible --------------------------------------------------------------------------------
    filas = []
    for mes in pd.date_range("2026-01-01", "2026-12-01", freq="MS"):
        filas.append(rpm_fila(pd, "MANT", "602", mes, 1000.0, 1050.0, "auxiliar", True, 100.0, 100.0))
        filas.append(rpm_fila(pd, "ENER", "628", mes, 1000.0, 900.0, "auxiliar", True, 100.0, 100.0))
        filas.append(rpm_fila(pd, "TRIT", "602", mes, 1000.0, 1300.0, "principal", True, 100.0, 100.0))
    rpm4 = pd.DataFrame(filas)
    rpm4["mes"] = rpm4["mes"].astype("datetime64[us]")
    rpm4 = guardar(m, pd, "rpm_disp", rpm4)
    disp = m.disponible_centros(rpm4, ab, 2026, "2026-10", 5)
    # Rojo: sin el pedido antiguo P1 el disponible de MANT saldría 1.000 y no 400; con el presupuesto de los diez meses
    # cerrados en lugar del del año, −1.600, que es el margen
    comprobar(cerca(disp.loc["MANT", "disponible"], 12000 - 1100 - 10500), f"A5 disponible de MANT: {disp.loc['MANT'].to_dict()}")
    comprobar(cerca(disp.loc["MANT", "margen"], 10000 - 1100 - 10500), f"A5 margen de MANT: {disp.loc['MANT'].to_dict()}")
    comprobar(disp.loc["MANT", "fd"] == "F" and bool(disp.loc["MANT", "aviso"]), "A5 MANT por debajo del 5 %: F y con aviso")
    # Rojo: TRIT ha gastado más que su presupuesto del año entero
    comprobar(cerca(disp.loc["TRIT", "disponible"], 12000 - 13000) and disp.loc["TRIT", "fd"] == "D"
              and bool(disp.loc["TRIT", "aviso"]), f"A5 TRIT en negativo: D y con aviso: {disp.loc['TRIT'].to_dict()}")
    # Control que no debe disparar: ENER sin pedidos, disponible 3.000 por encima del 5 % de 12.000
    comprobar(cerca(disp.loc["ENER", "disponible"], 3000) and disp.loc["ENER", "fd"] == "F" and not bool(disp.loc["ENER", "aviso"]),
              f"A5 ENER holgado: F y sin aviso: {disp.loc['ENER'].to_dict()}")

    # --- A6 · Pregunta 5: umbral de D1 y partes de la desviación ----------------------------------------------------
    f5 = [rpm_fila(pd, "TRIT", "640", "2024-03-01", 50000.0, 55000.0, "principal", False, 100.0, 100.0),   # 5.000 justos
          rpm_fila(pd, "TRIT", "642", "2024-03-01", 200000.0, 210000.0, "principal", False, 100.0, 100.0),  # 5 % justo
          rpm_fila(pd, "MOLI", "640", "2024-03-01", 50000.0, 44000.0, "principal", False, 100.0, 100.0),    # pasa, F
          rpm_fila(pd, "MOLI", "642", "2024-03-01", 50000.0, 56000.0, "principal", False, 100.0, 100.0),    # pasa, D
          rpm_fila(pd, "FLOT", "640", "2024-03-01", 0.0, 9000.0, "principal", False, 100.0, 100.0),         # cero
          rpm_fila(pd, "FLOT", "642", "2024-03-01", None, 9000.0, "principal", False, 100.0, 100.0),        # sin fila
          rpm_fila(pd, "TRIT", "640", "2026-11-01", 100.0, None, "principal", False, 100.0, 100.0),         # sin cerrar
          rpm_fila(pd, "FLOT", "602", "2024-03-01", 1000.0, 1320.0, "principal", True, 110.0, 100.0),       # reactivos
          rpm_fila(pd, "MOLI", "628", "2024-03-01", 100000.0, 120000.0, "principal", True, 110.0, 100.0)]  # pasa, D
    rpm5 = pd.DataFrame(f5)
    rpm5["mes"] = rpm5["mes"].astype("datetime64[us]")
    rpm5 = guardar(m, pd, "rpm_umbral", rpm5)
    um = m.umbral_d1(rpm5, 5, 5000)
    comprobar(len(um) == 6, f"A6 filas con presupuesto en meses cerrados: {len(um)}")
    pasan = um[um["pasa"]]
    comprobar(sorted(zip(pasan["centro_coste"], pasan["cuenta"])) == [("MOLI", "628"), ("MOLI", "640"), ("MOLI", "642")],
              f"A6 pasan el umbral solo las de más de 5 % y más de 5.000 €: {sorted(zip(pasan['centro_coste'], pasan['cuenta']))}")
    comprobar(sorted(pasan["fd"]) == ["D", "D", "F"], f"A6 recuento partido: {sorted(pasan['fd'])}")
    consumos = guardar(m, pd, "consumos", pd.DataFrame({
        "centro_coste": ["FLOT"], "mes": pd.to_datetime(["2024-03-01"]), "material": ["reactivos"],
        "cantidad": [600.0], "importe": [1320.0], "precio_estandar": [2.0]}))
    partes = m.partes_desviacion(um, consumos, "602").set_index(["centro_coste", "cuenta"])
    fl = partes.loc[("FLOT", "602")]
    # Rojo: con los kilos del presupuesto (500), la cantidad saldría 200 y las partes sumarían 420, no 320
    comprobar(cerca(fl["actividad"], 100) and cerca(fl["precio"], 120) and cerca(fl["cantidad"], 100),
              f"A6 reactivos: actividad 100, precio 120, cantidad 100: {fl[['actividad', 'precio', 'cantidad']].to_dict()}")
    comprobar(cerca(fl["actividad"] + fl["precio"] + fl["cantidad"], 320), "A6 actividad + precio + cantidad = total")
    ml = partes.loc[("MOLI", "628")]
    comprobar(cerca(ml["actividad"], 10000) and cerca(ml["global"], 10000) and pd.isna(ml["precio"]),
              "A6 energía: actividad y desviación global, sin precio ni cantidad")
    comprobar(bool((partes["diferencia_partes"].abs() < CENTIMO).all()), "A6 las partes suman la total en cada fila")

    # --- A7 · Pregunta 6: reparto y coste por tonelada --------------------------------------------------------------
    mes6 = "2024-03-01"
    reales = {"TRIT": 1000.0, "MOLI": 2000.0, "FLOT": 3000.0, "EXPE": 400.0, "MANT": 1000.0, "ENER": 500.0,
              "LABO": 0.0, "ADMI": 200.0}
    tons = {"TRIT": 100.0, "MOLI": 100.0, "FLOT": 100.0, "EXPE": 10.0}
    f6 = []
    for c, r in reales.items():
        clase = "principal" if c in tons else "auxiliar"
        f6.append(rpm_fila(pd, c, "640", mes6, r, r, clase, False, tons.get(c, 100.0), 100.0))
    f6.append(rpm_fila(pd, "MONT", "640", mes6, 100.0, 100.0, "division_solar", False, None, None))
    rpm6 = pd.DataFrame(f6)
    rpm6["mes"] = rpm6["mes"].astype("datetime64[us]")
    rpm6 = guardar(m, pd, "rpm_reparto", rpm6)
    claves = [("MANT", "TRIT", 0.5), ("MANT", "MOLI", 0.5), ("MANT", "FLOT", 0.0), ("MANT", "EXPE", 0.0),
              ("ENER", "MOLI", 1.0), ("LABO", "TRIT", 0.25), ("LABO", "MOLI", 0.25), ("LABO", "FLOT", 0.25),
              ("LABO", "EXPE", 0.25), ("ADMI", "TRIT", 0.5), ("ADMI", "EXPE", 0.5)]
    cl = pd.DataFrame(claves, columns=["centro_emisor", "centro_receptor", "porcentaje"])
    cl["mes"] = pd.Timestamp(mes6)
    cl6 = guardar(m, pd, "claves", cl)
    ct = m.coste_por_tonelada(rpm6, cl6)["mensual"].set_index("centro_coste")
    esperado = {"TRIT": 16.0, "MOLI": 30.0, "FLOT": 30.0, "EXPE": 50.0}
    comprobar(all(cerca(ct.loc[c, "coste_tonelada"], v, 1e-9) for c, v in esperado.items()),
              f"A7 coste por tonelada tras el reparto directo: {ct['coste_tonelada'].to_dict()}")
    comprobar(cerca(ct["coste"].sum(), sum(reales.values())), "A7 ningún euro se pierde ni se duplica; la división solar fuera")
    rojo6 = cl.copy()
    rojo6.loc[rojo6["centro_emisor"].eq("MANT") & rojo6["centro_receptor"].eq("FLOT"), "centro_receptor"] = "ENER"
    rojo6.loc[rojo6["centro_emisor"].eq("MANT") & rojo6["centro_receptor"].eq("ENER"), "porcentaje"] = 0.5
    rojo6.loc[rojo6["centro_emisor"].eq("MANT") & rojo6["centro_receptor"].eq("MOLI"), "porcentaje"] = 0.0
    comprobar(para(m, m.coste_por_tonelada, rpm6, guardar(m, pd, "claves_rojo", rojo6)),
              "A7 un auxiliar que reparte a otro auxiliar para el script")

    # Rojo (reglas 1.24, D4 de la versión 1.8): coste de subactividad = coste fijo tras el reparto × (1 − toneladas
    # reales ÷ presupuestadas), solo si las reales son menores. En marzo TRIT trata 80 de 100: su coste fijo es su 640
    # (1.000) más el 75 % del 640 de MANT (300), y su 628, que se flexibiliza, no entra: 1.300 × 0,2 = 260. Lo que sale
    # mal: contar la 628 (400), olvidar lo que reparte MANT (200) o dar subactividad negativa a MOLI, que trata 120 de
    # 100. En abril TRIT trata justo su presupuesto (cero) y MOLI no tiene toneladas presupuestadas: queda fuera y se
    # cuenta.
    def subactividad():
        """La subactividad por centro principal y mes, con el coste fijo propio y el recibido de los auxiliares."""
        filas = []
        for mes, t_trit, p_moli in (("2024-03-01", 80.0, 100.0), ("2024-04-01", 100.0, 0.0)):
            filas += [rpm_fila(pd, "TRIT", "640", mes, 1000.0, 1000.0, "principal", False, t_trit, 100.0),
                      rpm_fila(pd, "TRIT", "628", mes, 500.0, 500.0, "principal", True, t_trit, 100.0),
                      rpm_fila(pd, "MOLI", "640", mes, 200.0, 200.0, "principal", False, 120.0, p_moli),
                      rpm_fila(pd, "MANT", "640", mes, 400.0, 400.0, "auxiliar", False, t_trit, 100.0),
                      rpm_fila(pd, "MANT", "628", mes, 100.0, 100.0, "auxiliar", True, t_trit, 100.0),
                      rpm_fila(pd, "MONT", "640", mes, 50.0, 50.0, "division_solar", False, None, None)]
        r = pd.DataFrame(filas)
        r["mes"] = r["mes"].astype("datetime64[us]")
        r = guardar(m, pd, "rpm_subactividad", r)
        k = pd.DataFrame([("MANT", "TRIT", 0.75, mes) for mes in ("2024-03-01", "2024-04-01")]
                         + [("MANT", "MOLI", 0.25, mes) for mes in ("2024-03-01", "2024-04-01")],
                         columns=["centro_emisor", "centro_receptor", "porcentaje", "mes"])
        k["mes"] = pd.to_datetime(k["mes"]).astype("datetime64[us]")
        k = guardar(m, pd, "claves_subactividad", k)
        res = m.subactividad(r, k)
        men = res["mensual"].set_index(["mes", "centro_coste"])
        mar, abr = pd.Timestamp("2024-03-01"), pd.Timestamp("2024-04-01")
        t = men.loc[(mar, "TRIT")]
        comprobar(cerca(t["fijo_propio"], 1000) and cerca(t["fijo_recibido"], 300) and cerca(t["coste_fijo"], 1300),
                  f"A7 el coste fijo de TRIT: el suyo y el 75 % del de MANT, sin la 628: {t.to_dict()}")
        comprobar(cerca(t["subactividad"], 260), f"A7 subactividad de TRIT en marzo, 1.300 × 0,2 = 260: {t['subactividad']}")
        comprobar(not cerca(t["subactividad"], 400) and not cerca(t["subactividad"], 200),
                  "A7 ni la cuenta que se flexibiliza ni el olvido del auxiliar")
        comprobar(cerca(men.loc[(mar, "MOLI"), "subactividad"], 0),
                  f"A7 un mes que trata más de su presupuesto tiene subactividad cero: {men.loc[(mar, 'MOLI'), 'subactividad']}")
        comprobar(cerca(men.loc[(abr, "TRIT"), "subactividad"], 0), "A7 un mes que trata justo su presupuesto, cero")
        comprobar((abr, "MOLI") not in men.index and res["meses_sin_presupuesto"] == 1,
                  f"A7 un mes sin toneladas presupuestadas queda fuera y se cuenta: {res['meses_sin_presupuesto']}")
        ct_s = m.coste_por_tonelada(r, k)["mensual"].set_index(["mes", "centro_coste"])
        comprobar(bool((men["coste_fijo"] <= ct_s.loc[men.index, "coste"] + CENTIMO).all()),
                  "A7 el coste fijo de cada principal no pasa de su coste tras el reparto")
        comprobar(cerca(res["anual"].loc[(2024, "TRIT"), "subactividad"], 260), "A7 el acumulado del año suma los meses")
    intentar("A7 coste de subactividad (reglas 1.24)", subactividad)

    # --- A8 · Pregunta 7: previsión a terminación ------------------------------------------------------------------
    proy = guardar(m, pd, "dim_proyecto", pd.DataFrame({
        "elemento_pep": ["E1", "E2", "E3", "C1"], "proyecto": ["P9", "P9", "P8", "C26"], "nombre": ["a", "b", "c", "obra"],
        "presupuesto": [1000.0, 500.0, 700.0, 99.0], "tipo": ["inversión", "inversión", "inversión", "clientes"],
        "estado": ["liberado", "liberado", "creado", "liberado"], "importe_aprobado": [1500.0, 1500.0, 700.0, 99.0]}))
    part7 = pd.DataFrame({"elemento_pep": ["E1", "E1", "C1"], "origen": ["pedido", "liquidacion", "obra"],
                          "importe": [800.0, -800.0, 5000.0], "pedido": ["X1", None, None]})
    ab7 = pd.DataFrame({"pedido": ["X2"], "elemento_pep": ["E1"], "centro_coste": [None], "comprometido": [400.0]})
    prev = m.prevision_proyectos(proy, part7, ab7, "inversión", "liquidacion", 0.9)
    el = prev["elementos"]
    # Rojo: una previsión que se queda en el presupuesto (1.000) sería menor que real + comprometido (1.200)
    comprobar(cerca(el.loc["E1", "prevision"], 1200) and cerca(el.loc["E1", "real"], 800),
              f"A8 E1: real sin liquidación 800, previsión 1.200: {el.loc['E1'].to_dict()}")
    comprobar(bool((el["prevision"] + CENTIMO >= el["real"] + el["comprometido"]).all()), "A8 ninguna previsión por debajo de real + comprometido")
    comprobar("C1" not in el.index, "A8 las obras solares no entran en la previsión")
    pr = prev["proyectos"]
    comprobar(cerca(pr.loc["P9", "prevision"], 1700) and pr.loc["P9", "fd"] == "D" and bool(pr.loc["P9", "aviso"]),
              f"A8 P9 acaba por encima: D y aviso: {pr.loc['P9'].to_dict()}")
    comprobar(not bool(pr.loc["P9", "vigilancia"]), "A8 real + comprometido en el 80 % no está en vigilancia")
    comprobar(cerca(pr.loc["P8", "prevision"], 700), "A8 un proyecto creado tiene de previsión su presupuesto")
    # Rojo (reglas 1.13): P8 prevé 700 y tiene aprobado 700, la misma cifra: sin desviación, ni F ni D
    comprobar(pr.loc["P8", "fd"] == "sin desviación" and el.loc["E3", "fd"] == "sin desviación",
              f"A8 una previsión igual a lo aprobado no es F: {pr.loc['P8', 'fd']}, {el.loc['E3', 'fd']}")
    comprobar(m.recuento_fd(pr["fd"]) == {"F": 0, "D": 1, "sin desviación": 1}, f"A8 recuento partido: {m.recuento_fd(pr['fd'])}")

    # Rojo (reglas 1.14, CP-009): un proyecto completo no admite costes nuevos, así que acaba en su real. P7 está
    # completo, con presupuesto 1.000, aprobado 1.000 y real 900: la previsión es 900, 100 por debajo (F), y no los
    # 1.000 de lo mayor entre presupuesto y real. Control: P9, liberado, sigue con lo mayor entre las dos cosas.
    def proyecto_completo():
        """Un proyecto completo acaba en su real; con un pedido abierto el dato está mal y el script para."""
        proy_c = guardar(m, pd, "dim_proyecto_completo", pd.DataFrame({
            "elemento_pep": ["E1", "E4"], "proyecto": ["P9", "P7"], "nombre": ["a", "d"],
            "presupuesto": [1000.0, 1000.0], "tipo": ["inversión", "inversión"], "estado": ["liberado", "completo"],
            "importe_aprobado": [1500.0, 1000.0]}))
        part_c = pd.DataFrame({"elemento_pep": ["E1", "E4", "E4"], "origen": ["pedido", "pedido", "liquidacion"],
                               "importe": [400.0, 900.0, -900.0], "pedido": ["X1", "X5", None]})
        sin_abiertos = pd.DataFrame({"pedido": [], "elemento_pep": [], "centro_coste": [], "comprometido": []})
        prev_c = m.prevision_proyectos(proy_c, part_c, sin_abiertos, "inversión", "liquidacion", 0.9)
        el_c, pr_c = prev_c["elementos"], prev_c["proyectos"]
        comprobar(cerca(el_c.loc["E4", "prevision"], 900) and cerca(el_c.loc["E4", "pendiente"], 0),
                  f"A8 un elemento de un proyecto completo acaba en su real (900): {el_c.loc['E4'].to_dict()}")
        comprobar(cerca(pr_c.loc["P7", "prevision"], 900) and cerca(pr_c.loc["P7", "sobre_aprobado"], -100)
                  and pr_c.loc["P7", "fd"] == "F" and not bool(pr_c.loc["P7", "aviso"]),
                  f"A8 un proyecto completo acaba 100 por debajo de lo aprobado (F): {pr_c.loc['P7'].to_dict()}")
        comprobar(cerca(pr_c.loc["P9", "prevision"], 1000) and pr_c.loc["P9", "fd"] == "F",
                  f"A8 control: un proyecto liberado sigue con lo mayor entre presupuesto y real: {pr_c.loc['P9'].to_dict()}")
        con_pedido = pd.DataFrame({"pedido": ["X6"], "elemento_pep": ["E4"], "centro_coste": [None], "comprometido": [50.0]})
        comprobar(para(m, m.prevision_proyectos, proy_c, part_c, con_pedido, "inversión", "liquidacion", 0.9),
                  "A8 un proyecto completo con un pedido abierto no admite costes nuevos: para el script")
    intentar("A8 proyecto completo (CP-009)", proyecto_completo)

    # --- A9 · Pregunta 8: inversión y fotovoltaica ------------------------------------------------------------------
    flujos = pd.DataFrame({"proyecto": ["P3"] * 3, "anio": ["0", "1", "2"], "flujo": [-1000.0, 600.0, 600.0]})
    inv = m.evaluar_inversion(guardar(m, pd, "flujos", flujos), 0.10)
    van = -1000 + 600 / 1.1 + 600 / 1.1 ** 2
    # Rojo: los flujos sumados sin descontar darían 200
    comprobar(cerca(inv["van"], van, 1e-6) and not cerca(inv["van"], 200), f"A9 VAN al 10 %: {inv['van']}")
    comprobar(cerca(inv["suma_sin_descontar"], 200), "A9 la suma sin descontar va aparte")
    comprobar(inv["tir"] is not None and abs(600 / (1 + inv["tir"]) + 600 / (1 + inv["tir"]) ** 2 - 1000) < 1e-6,
              f"A9 la TIR deja el VAN en cero: {inv['tir']}")
    comprobar(cerca(inv["plazo"], 1 + 400 / 600, 1e-9), f"A9 plazo sin descontar: {inv['plazo']}")

    # Rojo (reglas 1.18, CP-007): la tabla de sensibilidad da el valor actual neto a cada tasa de D6, con su signo. Con
    # estos flujos la tasa interna es del 13,07 %: el valor es positivo al 13 % y negativo al 14 %.
    def sensibilidad():
        """Valor actual neto a varias tasas, cada uno con su signo, y el que va a la tasa de D6."""
        tabla = m.sensibilidad_van(guardar(m, pd, "flujos_sens", flujos), (0.06, 0.082, 0.13, 0.14))
        esperado = {t: -1000 + 600 / (1 + t) + 600 / (1 + t) ** 2 for t in (0.06, 0.082, 0.13, 0.14)}
        comprobar([f["tasa"] for f in tabla] == [0.06, 0.082, 0.13, 0.14], f"A9 una fila por tasa, en su orden: {tabla}")
        comprobar(all(cerca(f["van"], esperado[f["tasa"]], 1e-9) for f in tabla), f"A9 el valor actual neto de cada tasa: {tabla}")
        comprobar([f["signo"] for f in tabla] == ["positivo", "positivo", "positivo", "negativo"],
                  f"A9 el signo de cada valor: {[f['signo'] for f in tabla]}")
        comprobar(cerca(tabla[1]["van"], m.evaluar_inversion(guardar(m, pd, "flujos_sens2", flujos), 0.082)["van"], 1e-9),
                  "A9 la fila de la tasa de D6 da el mismo valor que la cifra principal")
        comprobar(not cerca(tabla[0]["van"], 200), "A9 ninguna fila es la suma sin descontar")
        comprobar(para(m, m.sensibilidad_van, guardar(m, pd, "flujos_sens3", flujos), (8.2,)),
                  "A9 una tasa en tanto por cien (8,2 en lugar de 0,082) para el script")
    intentar("A9 sensibilidad del VAN (CP-007)", sensibilidad)

    # Rojo (reglas 1.24, D6): tres escenarios de negocio a la tasa de D6. La inversión un 14,6 % más alta mueve solo el
    # flujo del año 0; los ahorros un 10 % más bajos, solo los de los años 1 en adelante; el tercero, los dos. Lo que
    # sale mal: un escenario que no mueve el valor, o el factor aplicado a todos los flujos.
    def escenarios():
        """El valor actual neto de cada escenario, con su signo."""
        comprobar([(e[1], e[2]) for e in m.ESCENARIOS_D6] == [(1.146, 1.0), (1.0, 0.9), (1.146, 0.9)],
                  f"A9 los tres escenarios de las reglas 1.24: {m.ESCENARIOS_D6}")
        tabla = m.escenarios_van(guardar(m, pd, "flujos_esc", flujos), 0.10, m.ESCENARIOS_D6)
        def van_e(fi, fa):
            return -1000 * fi + 600 * fa / 1.1 + 600 * fa / 1.1 ** 2
        esperado = [van_e(1.146, 1.0), van_e(1.0, 0.9), van_e(1.146, 0.9)]
        comprobar([f["escenario"] for f in tabla] == [e[0] for e in m.ESCENARIOS_D6], f"A9 una fila por escenario: {tabla}")
        comprobar(all(cerca(f["van"], v, 1e-9) for f, v in zip(tabla, esperado)), f"A9 el valor de cada escenario: {tabla}")
        comprobar(all(not cerca(f["van"], van, 1e-6) for f in tabla), "A9 ningún escenario deja el valor como estaba")
        comprobar(not cerca(tabla[0]["van"], 1.146 * van, 1e-6), "A9 la inversión mueve solo el año 0")
        comprobar([f["signo"] for f in tabla] == ["negativo", "negativo", "negativo"],
                  f"A9 el signo de cada escenario: {[f['signo'] for f in tabla]}")
        sin_inversion = flujos.assign(flujo=[100.0, 600.0, 600.0])
        comprobar(para(m, m.escenarios_van, guardar(m, pd, "flujos_esc2", sin_inversion), 0.10, m.ESCENARIOS_D6),
                  "A9 un año 0 que no es una inversión (flujo positivo) para el script")
    intentar("A9 escenarios de la inversión (reglas 1.24)", escenarios)
    energia = guardar(m, pd, "energia", pd.DataFrame({
        "centro_coste": ["TRIT", "MOLI", "TRIT", "MOLI"],
        "mes": pd.to_datetime(["2025-04-01", "2025-04-01", "2026-04-01", "2026-04-01"]),
        "kwh": [600.0, 400.0, 500.0, 400.0], "precio_kwh": [0.12] * 4, "importe": [72.0, 48.0, 60.0, 48.0]}))
    actividad = guardar(m, pd, "actividad", pd.DataFrame({
        "centro_coste": ["TRIT", "TRIT", "MOLI"], "medida": ["toneladas_tratadas"] * 3,
        "mes": pd.to_datetime(["2025-04-01", "2026-04-01", "2026-04-01"]), "cantidad": [100.0, 100.0, 90.0]}))
    fv = m.fotovoltaica(energia, actividad, [4], (2025, 2026), "TRIT", "toneladas_tratadas")
    comprobar(cerca(fv["antes"], 10, 1e-9) and cerca(fv["despues"], 9, 1e-9) and cerca(fv["variacion_pct"], -10, 1e-9),
              f"A9 kWh comprados por tonelada de trituración: {fv}")
    comprobar(fv["fd"] == "F", "A9 menos kWh por tonelada es F")

    # --- A10 · Pregunta 9: cuadre del inmovilizado -----------------------------------------------------------------
    activos = guardar(m, pd, "dim_activo", pd.DataFrame({
        "activo": ["A", "B"], "clase_activo": ["maquinaria general"] * 2, "cuenta": ["213", "213"],
        "fecha_alta": pd.to_datetime(["2022-12-31", "2022-12-31"]), "coste": [100.0, 50.0],
        "vida_util_anios": [10, 1], "coef_fiscal_max": [0.12, 0.12], "acumulada_inicial": [10.0, 50.0],
        "acumulada_fiscal_inicial": [10.0, 50.0], "fecha_baja": pd.to_datetime([None, "2023-02-15"])}))
    amort = guardar(m, pd, "amort", pd.DataFrame({
        "activo": ["A", "A"], "mes": pd.to_datetime(["2023-01-01", "2023-02-01"]), "dotacion": [1.0, 1.0],
        "acumulada": [11.0, 12.0]}))
    part9 = pd.DataFrame({"cuenta": ["232"], "fecha_contabilizacion": pd.to_datetime(["2023-02-10"]), "importe": [30.0]})
    balance = guardar(m, pd, "balance", pd.DataFrame({
        "mes": pd.to_datetime(["2023-01-01", "2023-02-01"]), "inmovilizado_bruto": [150.0, 100.0],
        "amortizacion_acumulada": [61.0, 12.0], "inmovilizado_en_curso": [0.0, 30.0]}))
    cu = m.cuadre_inmovilizado(activos, amort, part9, balance, "232").set_index("mes")
    feb = cu.loc[pd.Timestamp("2023-02-01")]
    # Rojo: B, dado de baja en febrero, no puede seguir en el bruto de febrero (150)
    comprobar(cerca(feb["bruto_registro"], 100) and cerca(feb["dif_bruto"], 0), f"A10 el mes de baja ya no está vivo: {feb.to_dict()}")
    comprobar(bool((cu[["dif_bruto", "dif_acumulada", "dif_en_curso"]].abs() < CENTIMO).all().all()), "A10 cuadra al céntimo")
    comprobar(int(cu["bajas"].sum()) == 1, "A10 la baja se cuenta en su mes")

    # --- A11 · Pregunta 10: D11 --------------------------------------------------------------------------------------
    act11 = guardar(m, pd, "dim_activo_d11", pd.DataFrame({
        "activo": ["X"], "clase_activo": ["equipos"], "cuenta": ["217"], "fecha_alta": pd.to_datetime(["2023-01-31"]),
        "coste": [1200.0], "vida_util_anios": [1], "coef_fiscal_max": [0.5], "acumulada_inicial": [0.0],
        "acumulada_fiscal_inicial": [0.0], "fecha_baja": pd.to_datetime([None])}))
    fiscal = pd.DataFrame({"activo": ["X"], "anio": [2023], "dotacion": [550.0]})
    bien = pd.DataFrame({"activo": ["X"] * 11, "mes": pd.date_range("2023-02-01", "2023-12-01", freq="MS"),
                         "dotacion": [100.0] * 11})
    mal = pd.DataFrame({"activo": ["X"] * 12, "mes": pd.date_range("2023-01-01", "2023-12-01", freq="MS"),
                        "dotacion": [100.0] * 12})
    d_bien = m.recalculo_d11(act11, guardar(m, pd, "reg_bien", bien), fiscal, "2023-01", "2023-12", (2023,), "232")
    d_mal = m.recalculo_d11(act11, guardar(m, pd, "reg_mal", mal), fiscal, "2023-01", "2023-12", (2023,), "232")
    comprobar(d_bien["contable_distintas"] == 0, f"A11 el registro que empieza el mes siguiente al alta cuadra: {d_bien['contable_distintas']}")
    # Rojo: un registro que empieza el mes de alta tiene que salir distinto de D11
    comprobar(d_mal["contable_distintas"] > 0, "A11 una amortización que empieza el mes de alta no cuadra con D11")
    comprobar(d_bien["fiscal_distintas"] == 0, f"A11 la fiscal, con su tope de 11 meses: {d_bien['fiscal_distintas']}")

    # Rojo (reglas 1.19, CP-006): una sola lectura de D11, el mes de baja cuenta como mes de uso, en la contable y en la
    # fiscal. Y dado de alta el 31/01/2023 con vida de dos años (cuota 50) y de baja el 15/06/2023 sin amortizar del
    # todo: el uso son los meses de febrero a junio, cinco, así que la contable es 250 y el tope fiscal, 1.200 × 0,5 ×
    # 5 ÷ 12 = 250. El registro que sigue esa lectura cuadra; el que no amortiza junio, no.
    def mes_de_baja():
        """El mes de baja cuenta en la contable y en la fiscal; una sola lectura, sin dos cifras alternativas."""
        act_b = guardar(m, pd, "dim_activo_baja", pd.DataFrame({
            "activo": ["Y"], "clase_activo": ["equipos"], "cuenta": ["217"], "fecha_alta": pd.to_datetime(["2023-01-31"]),
            "coste": [1200.0], "vida_util_anios": [2], "coef_fiscal_max": [0.5], "acumulada_inicial": [0.0],
            "acumulada_fiscal_inicial": [0.0], "fecha_baja": pd.to_datetime(["2023-06-15"])}))
        fiscal_b = pd.DataFrame({"activo": ["Y"], "anio": [2023], "dotacion": [250.0]})
        con_baja = pd.DataFrame({"activo": ["Y"] * 5, "mes": pd.date_range("2023-02-01", "2023-06-01", freq="MS"),
                                 "dotacion": [50.0] * 5})
        sin_baja = pd.DataFrame({"activo": ["Y"] * 4, "mes": pd.date_range("2023-02-01", "2023-05-01", freq="MS"),
                                 "dotacion": [50.0] * 4})
        d_con = m.recalculo_d11(act_b, guardar(m, pd, "reg_con_baja", con_baja), fiscal_b, "2023-01", "2023-12", (2023,), "232")
        d_sin = m.recalculo_d11(act_b, guardar(m, pd, "reg_sin_baja", sin_baja), fiscal_b, "2023-01", "2023-12", (2023,), "232")
        comprobar(d_con["contable_distintas"] == 0 and d_con["fiscal_distintas"] == 0,
                  f"A11 el registro que amortiza el mes de baja cuadra con D11, en la contable y en la fiscal: {d_con}")
        comprobar(d_sin["contable_distintas"] == 1,
                  f"A11 el registro que no amortiza el mes de baja ya no cuadra con la contable: {d_sin['contable_distintas']}")
        comprobar(d_sin["fiscal_distintas"] == 0 and d_con["casos_fiscal"] == [],
                  "A11 la fiscal cuadra con la tabla y no deja casos")
        fiscal_mal = pd.DataFrame({"activo": ["Y"], "anio": [2023], "dotacion": [200.0]})
        d_mal_f = m.recalculo_d11(act_b, guardar(m, pd, "reg_con_baja2", con_baja), fiscal_mal, "2023-01", "2023-12", (2023,), "232")
        comprobar(d_mal_f["fiscal_distintas"] == 1 and len(d_mal_f["casos_fiscal"]) == 1
                  and "lectura" not in d_mal_f["casos_fiscal"][0] and abs(d_mal_f["casos_fiscal"][0]["diferencia"] + 50.0) < 1e-9,
                  f"A11 una fiscal que se queda en 200 es un caso, sin lecturas alternativas: {d_mal_f['casos_fiscal']}")
    intentar("A11 mes de baja (CP-006)", mes_de_baja)

    # --- A12 · Pregunta 11: obras terminadas ------------------------------------------------------------------------
    obras = guardar(m, pd, "obras", pd.DataFrame({
        "id_obra": ["O1", "O2"], "fecha_fin": pd.to_datetime(["2026-05-10", None]), "importe": [1000.0, 5000.0],
        "horas_reales": [10.0, None], "horas_presupuestadas": [8.0, 20.0], "coste_materiales": [300.0, None],
        "precio_kw": [250.0, 1000.0], "kw": [4.4, 5.0], "margen_directo": [474.2, None], "coste_mano_obra": [225.8, None]}))
    ob = m.obras_terminadas(obras, pd.Timestamp("2026-10-31"), 22.58, 0.10)
    tot = ob["totales"]
    # Rojo: con la obra sin terminar dentro, el margen no sería 47,42 %
    comprobar(tot["obras"] == 1 and cerca(tot["margen_pct"], 47.42, 1e-9), f"A12 solo obras terminadas: {tot}")
    o1 = ob["obras"].set_index("id_obra").loc["O1"]
    comprobar(cerca(o1["descuento_eur"], 100) and bool(o1["revision"]) and o1["fd_horas"] == "D",
              f"A12 descuento 100 €, 25 % de horas de más, en revisión y D: {o1.to_dict()}")

    # --- A13 · La cifra que mide valor (D17) -----------------------------------------------------------------------
    f13 = []
    for mes in pd.date_range("2026-01-01", "2026-10-01", freq="MS"):
        f13.append(rpm_fila(pd, "MANT", "602", mes, 1000.0, 1100.0, "auxiliar", True, 100.0, 100.0))
        f13.append(rpm_fila(pd, "ENER", "640", mes, 100.0, 150.0, "auxiliar", False, 100.0, 100.0))
        f13.append(rpm_fila(pd, "FLOT", "602", mes, 1000.0, 970.0, "principal", True, 100.0, 100.0))
        f13.append(rpm_fila(pd, "MONT", "640", mes, 10.0, 20.0, "division_solar", False, None, None))
    rpm13 = pd.DataFrame(f13)
    rpm13["mes"] = rpm13["mes"].astype("datetime64[us]")
    rpm13 = guardar(m, pd, "rpm_valor", rpm13)
    pp = pd.DataFrame({"centro_coste": ["MANT", "MANT", "FLOT"],
                       "mes": pd.to_datetime(["2026-03-01", "2026-04-01", "2026-03-01"]).astype("datetime64[us]"),
                       "importe": [600.0, 200.0, 100.0], "avisado": [True, False, True]})
    cv = m.cifra_que_mide_valor(rpm13, pp, 2026, pd.Timestamp("2026-10-01"))
    # Rojo: con ENER dentro, sin pedidos, la cifra bajaría al 50 %
    comprobar(cerca(cv["cifra_pct"], 75, 1e-9), f"A13 cifra que mide valor solo con centros con pedidos: {cv['cifra_pct']}")
    comprobar(cerca(cv["sobrecoste_sin_pedidos"], 500) and cerca(cv["sobrecoste_con_pedidos"], 1000),
              f"A13 el sobrecoste sin pedidos va aparte: {cv['sobrecoste_sin_pedidos']}")
    comprobar("MONT" not in set(cv["por_centro"].index), "A13 la división solar no entra en la cifra")
    comprobar(cerca(cv["por_centro"].loc["FLOT", "sobrecoste"], 0), "A13 un centro con pedidos y sin sobrecoste no rompe la cifra")

    # Rojo (reglas 1.16, CP-011): las falsas alarmas son el real de los pedidos avisados de los centros de la planta sin
    # sobrecoste ÷ el real de todos los pedidos avisados de los centros de la planta. FLOT no tiene sobrecoste y avisó
    # 100 €; MANT sí lo tiene y avisó 600: 100 ÷ 700 = 14,29 %. ENER, sin pedidos, no suma nada a ninguno de los dos.
    def falsas_alarmas():
        """Falsas alarmas de D17 con sus controles."""
        comprobar(cerca(cv["falsas_alarmas_pct"], 100 * 100 / 700, 1e-9),
                  f"A13 las falsas alarmas son el 14,29 % (100 ÷ 700): {cv['falsas_alarmas_pct']}")
        comprobar(cerca(cv["por_centro"].loc["FLOT", "real_avisado"], 100.0) and bool(cv["por_centro"].loc["FLOT", "sin_sobrecoste"])
                  and not bool(cv["por_centro"].loc["MANT", "sin_sobrecoste"]),
                  "A13 FLOT es un centro sin sobrecoste y MANT no")
        comprobar(cerca(cv["falsas_alarmas_pct"] + 100 * 600 / 700, 100, 1e-9),
                  "A13 las falsas alarmas y el avisado de los centros con sobrecoste suman el 100 % de lo avisado")
        sin_avisados = pp.assign(avisado=False)
        cv0 = m.cifra_que_mide_valor(rpm13, sin_avisados, 2026, pd.Timestamp("2026-10-01"))
        comprobar(cv0["falsas_alarmas_pct"] is None, f"A13 sin ningún pedido avisado no hay falsas alarmas que medir: {cv0['falsas_alarmas_pct']}")
        solo_sobrecoste = pp[pp["centro_coste"] == "MANT"]
        cv1 = m.cifra_que_mide_valor(rpm13, solo_sobrecoste, 2026, pd.Timestamp("2026-10-01"))
        comprobar(cerca(cv1["falsas_alarmas_pct"], 0.0), f"A13 si solo avisa un centro con sobrecoste, 0 % de falsas alarmas: {cv1['falsas_alarmas_pct']}")
    intentar("A13 falsas alarmas (CP-011)", falsas_alarmas)

    # --- A14 · Amortización de 2027 con el calendario del registro de activos (reglas 1.20, CP-012) -----------------
    # X: 1.200 € a un año, alta 30/06/2026, cuota 100; el registro lleva 400 a octubre. Noviembre y diciembre de 2026
    # gastan 200 y a 2027 le quedan 600, en seis meses. Z: 1.000 € a un año, cuota 83,33, alta 30/09/2026: 2027 son nueve
    # cuotas y la décima de 0,04 € que recoge los céntimos, 750,01 €. Y está amortizado del todo, W se dio de baja en
    # 2026 y E es inmovilizado en curso: ninguno suma. Copiar el cierre de 2026 daría otra cifra.
    def calendario():
        """El calendario de 2027 activo a activo, el activo en curso aparte y la cuenta 681 del presupuesto con él."""
        act_c = guardar(m, pd, "dim_activo_cal", pd.DataFrame({
            "activo": ["X", "Y", "Z", "W", "E"], "centro_coste": ["TRIT", "TRIT", "MOLI", "MOLI", "FLOT"],
            "cuenta": ["213", "213", "213", "213", "232"],
            "fecha_alta": pd.to_datetime(["2026-06-30", "2020-01-31", "2026-09-30", "2026-01-31", "2026-03-27"]),
            "coste": [1200.0, 2400.0, 1000.0, 1200.0, 500.0], "vida_util_anios": [1, 2, 1, 1, 0],
            "acumulada_inicial": [0.0, 2400.0, 0.0, 0.0, 0.0],
            "fecha_baja": pd.to_datetime([None, None, None, "2026-03-31", None])}))
        am_c = guardar(m, pd, "amort_cal", pd.DataFrame({
            "activo": ["X"] * 4 + ["Z"],
            "mes": pd.to_datetime(["2026-07-01", "2026-08-01", "2026-09-01", "2026-10-01", "2026-10-01"]),
            "dotacion": [100.0] * 4 + [83.33], "acumulada": [100.0, 200.0, 300.0, 400.0, 83.33]}))
        cal = m.calendario_amortizacion(act_c, am_c, 2027, pd.Timestamp("2026-10-01"), "232")
        men_c = cal["mensual"]
        por_c = men_c.groupby("centro_coste")["importe"].sum()
        comprobar(cerca(por_c.get("TRIT", 0), 600) and cerca(por_c.get("MOLI", 0), 750.01),
                  f"A14 amortización de 2027 por centro: {por_c.to_dict()}")
        x_m = men_c[men_c["activo"] == "X"]
        comprobar(sorted(x_m["mes"].dt.month) == [1, 2, 3, 4, 5, 6] and cerca(x_m["importe"].sum(), 600),
                  f"A14 X: seis cuotas de 100 y ya está: {x_m['importe'].tolist()}")
        z_m = men_c[men_c["activo"] == "Z"].sort_values("mes")["importe"].tolist()
        comprobar(len(z_m) == 10 and cerca(z_m[-1], 0.04), f"A14 Z: la última cuota recoge los céntimos: {z_m[-2:]}")
        comprobar(set(men_c["activo"]) == {"X", "Z"},
                  f"A14 ni el amortizado, ni el de baja de 2026, ni el en curso suman: {set(men_c['activo'])}")
        comprobar(list(cal["sin_fecha"]["activo"]) == ["E"] and cerca(cal["sin_fecha"]["coste"].sum(), 500),
                  f"A14 el activo sin fecha de entrada en servicio va aparte, con su coste: {cal['sin_fecha'].to_dict('list')}")
        extra = pd.DataFrame([rpm_fila(pd, "TRIT", "681", mes, 1000.0, 1000.0, "principal", False, 100.0, 100.0)
                              for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS")])
        r681 = pd.concat([rpm_presupuesto_2027(pd), extra], ignore_index=True)
        r681["mes"] = r681["mes"].astype("datetime64[us]")
        r681 = guardar(m, pd, "rpm_681", r681)
        sig_c = m.presupuesto_siguiente(r681, 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT",
                                        men_c[men_c["centro_coste"] == "TRIT"], pd.Series(dtype=float))
        comprobar(cerca(sig_c["anual"].loc[("TRIT", "681"), "anual"], 600),
                  f"A14 la 681 de 2027 sale del calendario (600) y no del cierre de 2026 (12.000): {sig_c['anual'].loc[('TRIT', '681')].to_dict()}")
        mm = sig_c["mensual"]
        mm = mm[(mm["centro_coste"] == "TRIT") & (mm["cuenta"] == "681")]
        por_mes = dict(zip(mm["mes"].dt.month, mm["importe"]))
        comprobar(cerca(por_mes.get(1, -1), 100) and cerca(por_mes.get(7, -1), 0) and cerca(mm["importe"].sum(), 600),
                  f"A14 los meses siguen el calendario, no el peso del real de 2023 a 2025: {por_mes}")
        comprobar(bool(sig_c["comprobaciones"]["doce_meses_suman_el_anual"]) and bool(sig_c["comprobaciones"]["pesos_suman_uno"]),
                  "A14 doce meses suman el anual y los pesos suman uno con la 681 del calendario")
        comprobar(para(m, m.presupuesto_siguiente, r681, 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", men_c,
                       pd.Series(dtype=float)),
                  "A14 un centro con amortización en 2027 y sin cuenta 681 en 2026 para el script")
    intentar("A14 calendario de amortización (CP-012)", calendario)

    # --- A15 · Reactivos y bolas: kilos por tonelada frente al estándar, y lo que se repite (reglas D15) -----------------
    # FLOT gasta 9 kg por tonelada con 10 de estándar en 2024: un 10 % menos.
    def kilos_por_tonelada():
        """Kilos por tonelada reales y estándar por año, y la racha de meses con el mismo signo (D15, CP-013)."""
        pr_ = pd.DataFrame({
            "centro_coste": ["FLOT", "FLOT", "FLOT", "MOLI", "MOLI"],
            "mes": pd.to_datetime(["2024-01-01", "2024-02-01", "2025-01-01", "2024-01-01", "2025-01-01"]),
            "kilos": [90.0, 90.0, 95.0, 105.0, 90.0], "kilos_estandar": [100.0, 100.0, 100.0, 100.0, 100.0],
            "toneladas_reales": [10.0, 10.0, 10.0, 10.0, 10.0], "cantidad": [-20.0, -20.0, -10.0, 10.0, -20.0]})
        kt = m.consumo_por_tonelada(pr_)
        f24 = kt["por_anio"].loc[("FLOT", 2024)]
        comprobar(cerca(f24["kilos_real_t"], 9.0, 1e-9) and cerca(f24["kilos_estandar_t"], 10.0, 1e-9)
                  and cerca(f24["diferencia_pct"], -10.0, 1e-9) and cerca(f24["cantidad"], -40),
                  f"A15 FLOT 2024: 9 kg/t reales, 10 de estándar, 10 % menos: {f24.to_dict()}")
        # Rojo (D15, CP-013): estructural con 8 meses cerrados seguidos del mismo signo hasta el último mes. FLOT lleva
        # 8 favorables; MOLI, 7 (se queda corto); EXPE lleva 8, pero el último mes cambia de signo y corta la racha.
        meses = pd.date_range("2025-01-01", periods=9, freq="MS")
        filas_r = ([("FLOT", x, -5.0) for x in meses[1:]] + [("MOLI", x, -5.0) for x in meses[2:]]
                   + [("EXPE", x, -5.0) for x in meses[:8]] + [("EXPE", meses[8], 5.0)])
        rr = pd.DataFrame(filas_r, columns=["centro_coste", "mes", "cantidad"]).assign(
            kilos=1.0, kilos_estandar=1.0, toneladas_reales=1.0)
        kr = m.consumo_por_tonelada(rr)
        comprobar(kr["estructural"] == {"EXPE": False, "FLOT": True, "MOLI": False},
                  f"A15 estructural solo con 8 meses seguidos del mismo signo hasta el último: {kr['estructural']}")
        comprobar(kr["racha"] == {"EXPE": 1, "FLOT": 8, "MOLI": 7},
                  f"A15 la racha se cuenta desde el último mes hacia atrás: {kr['racha']}")
    intentar("A15 kilos por tonelada y estructural (D15)", kilos_por_tonelada)

    # --- A16 · Falsas alarmas en el primer cierre del año (enero), sin pedidos avisados -----------------------------------
    def falsas_enero():
        """En enero, sin ningún pedido avisado, las falsas alarmas son «sin dato» y no el 100 %; con avisados, se calculan."""
        enero = pd.Timestamp("2026-01-01")
        vacio = pd.DataFrame({"centro_coste": pd.Series([], dtype=object), "mes": pd.Series([], dtype="datetime64[us]"),
                              "importe": pd.Series([], dtype=float), "avisado": pd.Series([], dtype=bool)})
        c0 = m.cifra_que_mide_valor(rpm13, vacio, 2026, enero)
        comprobar(c0["falsas_alarmas_pct"] is None, f"A16 enero sin ningún pedido: sin dato, no 100 %: {c0['falsas_alarmas_pct']}")
        sin_av = pd.DataFrame({"centro_coste": ["FLOT"], "mes": pd.to_datetime(["2026-01-01"]).astype("datetime64[us]"),
                               "importe": [100.0], "avisado": [False]})
        c1 = m.cifra_que_mide_valor(rpm13, sin_av, 2026, enero)
        comprobar(c1["falsas_alarmas_pct"] is None, f"A16 enero con pedidos y ninguno avisado: sin dato: {c1['falsas_alarmas_pct']}")
        c2 = m.cifra_que_mide_valor(rpm13, sin_av.assign(avisado=True), 2026, enero)
        comprobar(cerca(c2["falsas_alarmas_pct"], 100.0),
                  f"A16 control: avisado solo en un centro sin sobrecoste es el 100 % de verdad: {c2['falsas_alarmas_pct']}")
    intentar("A16 falsas alarmas en enero", falsas_enero)

    # --- A17 · Las altas del año sin presupuestar en los centros sin pedidos (reglas D17) -----------------------------------
    def altas_del_anio():
        """La amortización de las altas del año hasta octubre, en los centros que se piden."""
        act_a = guardar(m, pd, "dim_activo_altas", pd.DataFrame({
            "activo": ["A1", "A2", "A3", "A4"], "centro_coste": ["ENER", "ADMI", "MANT", "ENER"],
            "descripcion": ["fotovoltaica", "servidores", "furgoneta", "vieja"], "cuenta": ["215", "217", "218", "215"],
            "fecha_alta": pd.to_datetime(["2026-03-31", "2026-03-31", "2026-03-31", "2025-03-31"]),
            "coste": [1200.0, 1200.0, 600.0, 1200.0], "vida_util_anios": [1, 1, 1, 1], "acumulada_inicial": [0.0] * 4,
            "fecha_baja": pd.to_datetime([None] * 4)}))
        meses = list(pd.date_range("2026-04-01", "2026-10-01", freq="MS"))
        am_a = guardar(m, pd, "amort_altas", pd.DataFrame({
            "activo": ["A1"] * 7 + ["A2"] * 7 + ["A3"] * 7 + ["A4"] * 7, "mes": meses * 4,
            "dotacion": [100.0] * 14 + [50.0] * 7 + [100.0] * 7,
            "acumulada": [100.0 * i for i in range(1, 8)] * 2 + [50.0 * i for i in range(1, 8)] + [100.0 * i for i in range(1, 8)]}))
        a = m.altas_del_anio(act_a, am_a, ["ENER", "ADMI"], 2026, pd.Timestamp("2026-10-01"), "232")
        comprobar(sorted(a["activo"]) == ["A1", "A2"] and cerca(a["dotacion"].sum(), 1400),
                  f"A17 solo las altas de 2026 de los centros pedidos, 7 × 100 cada una: {a.to_dict('list')}")
    intentar("A17 altas del año sin presupuestar", altas_del_anio)

    # --- A18 · El cierre previsto con la amortización que queda del registro de activos (reglas 1.22) ----------------
    # TRIT: X (cuota 100, 400 amortizados a octubre) y B (cuota 100, 900 a octubre, baja el 30/11/2026, que en octubre no
    # se sabía): noviembre y diciembre son 200 + 200 = 400. MOLI: Z (cuota 83,33) suma 166,66; V se da de alta en
    # noviembre y en octubre no existía: no suma. Con el presupuesto, la 681 de TRIT cerraría en 12.000 y no en 10.400.
    def cierre_con_registro():
        """La amortización que queda, por las dos vías, y su uso en el cierre previsto y en la reprevisión."""
        act_q = guardar(m, pd, "dim_activo_q", pd.DataFrame({
            "activo": ["X", "B", "Z", "V", "Y"], "centro_coste": ["TRIT", "TRIT", "MOLI", "MOLI", "TRIT"],
            "cuenta": ["213", "213", "213", "213", "213"],
            "fecha_alta": pd.to_datetime(["2026-06-30", "2026-01-31", "2026-09-30", "2026-11-15", "2020-01-31"]),
            "coste": [1200.0, 1200.0, 1000.0, 600.0, 2400.0], "vida_util_anios": [1, 1, 1, 1, 2],
            "acumulada_inicial": [0.0, 0.0, 0.0, 0.0, 2400.0],
            "fecha_baja": pd.to_datetime([None, "2026-11-30", None, None, None])}))
        am_q = guardar(m, pd, "amort_q", pd.DataFrame({
            "activo": ["X", "B", "Z"], "mes": pd.to_datetime(["2026-10-01"] * 3),
            "dotacion": [100.0, 100.0, 83.33], "acumulada": [400.0, 900.0, 83.33]}))
        p681_q = pd.DataFrame({"activo": ["X", "B", "Z"], "mes": pd.to_datetime(["2026-10-01"] * 3),
                               "importe": [400.0, 900.0, 83.33]})
        corte = pd.Timestamp("2026-10-01")
        q = m.amortizacion_que_queda(act_q, am_q, 2026, corte, "232")
        comprobar(cerca(q.get("TRIT", 0), 400) and cerca(q.get("MOLI", 0), 166.66),
                  f"A18 amortización que queda por el registro, sin altas posteriores y sin la baja futura: {q.to_dict()}")
        qc = m.amortizacion_que_queda_cerrada(act_q, p681_q, 2026, corte, "232")
        comprobar(cerca(qc.get("TRIT", 0), 400) and cerca(qc.get("MOLI", 0), 166.66),
                  f"A18 la misma cifra en forma cerrada, con las dotaciones del extracto: {qc.to_dict()}")
        extra = pd.DataFrame([rpm_fila(pd, "TRIT", "681", mes, 1000.0, 1000.0, "principal", False, 100.0, 100.0)
                              for mes in pd.date_range("2023-01-01", "2026-12-01", freq="MS")])
        r = pd.concat([rpm_presupuesto_2027(pd), extra], ignore_index=True)
        r["mes"] = r["mes"].astype("datetime64[us]")
        r = guardar(m, pd, "rpm_681_q", r)
        c = m.cierre_previsto(r, 2026, pd.Series({"TRIT": 400.0}))
        comprobar(cerca(c.loc[("TRIT", "681"), "cierre"], 10 * 1000 + 400),
                  f"A18 la 681 cierra con el real y la amortización que queda (10.400), no con su presupuesto (12.000): {c.loc[('TRIT', '681'), 'cierre']}")
        comprobar(cerca(c.loc[("TRIT", "628"), "cierre"], 10 * 110 + 2 * 100),
                  "A18 las demás cuentas siguen con el presupuesto de los meses que quedan")
        comprobar(para(m, m.cierre_previsto, r, 2026, pd.Series({"MOLI": 100.0})),
                  "A18 un centro con amortización que queda y sin cuenta 681 en el año para el script")
        rep = m.reprevision(r[r["cuenta"] == "681"], [2023], 6, ["TRIT"], {2023: pd.Series({"TRIT": 3000.0})})["por_centro"]
        comprobar(cerca(rep.iloc[0]["previsto"], 6 * 1000 + 3000),
                  f"A18 la reprevisión a junio usa también la amortización del registro: {rep.iloc[0].to_dict()}")
    intentar("A18 cierre previsto con la amortización del registro (reglas 1.22)", cierre_con_registro)

    # --- A19 · El error de la amortización de julio a diciembre, con el presupuesto y con el registro (revisión 30/11) -
    # TRIT, 681 de 2023: 1.000 de real y 1.000 de presupuesto cada mes. De julio a diciembre, real 6.000, presupuesto
    # 6.000 (0 %) y registro 6.600 (+10 %). MOLI no tiene 681 y no entra. Un año sin la amortización del registro para.
    def error_amortizacion():
        """El error de la 681 tras el corte, año a año y en el conjunto, con el presupuesto y con el registro."""
        extra = pd.DataFrame([rpm_fila(pd, "TRIT", "681", mes, 1000.0, 1000.0, "principal", False, 100.0, 100.0)
                              for mes in pd.date_range("2023-01-01", "2023-12-01", freq="MS")])
        extra["mes"] = extra["mes"].astype("datetime64[us]")
        r = guardar(m, pd, "rpm_681_e", extra)
        e = m.error_amortizacion_tras_corte(r, [2023], 6, ["TRIT", "MOLI"], {2023: pd.Series({"TRIT": 6600.0})})
        fila = e["por_anio"].iloc[0]
        comprobar(cerca(fila["real"], 6000) and cerca(fila["presupuesto"], 6000) and cerca(fila["registro"], 6600),
                  f"A19 julio a diciembre: real, presupuesto y registro de la 681: {fila.to_dict()}")
        comprobar(abs(e["conjunto"]["error_presupuesto_pct"]) < 1e-9 and abs(e["conjunto"]["error_registro_pct"] - 10) < 1e-9,
                  f"A19 el error del conjunto: 0 % con el presupuesto y +10 % con el registro: {e['conjunto']}")
        comprobar(para(m, m.error_amortizacion_tras_corte, r, [2023], 6, ["TRIT"], {}),
                  "A19 un año sin la amortización del registro para el script")
    intentar("A19 error de la amortización tras el corte", error_amortizacion)

    # --- A20 · La fecha del pedido antiguo sale de la fecha de referencia (D3), no va escrita ------------------------
    def fecha_antiguo():
        """Seis meses naturales antes de la fecha de referencia, con los finales de mes cortos."""
        casos = {"2026-10-31": "2026-04-30", "2026-08-31": "2026-02-28", "2026-03-31": "2025-09-30", "2024-08-31": "2024-02-29", "2026-09-30": "2026-03-31"}
        for ref, esperado in casos.items():
            r = m.fecha_pedido_antiguo(pd.Timestamp(ref))
            comprobar(r == pd.Timestamp(esperado), f"A20 pedido antiguo con referencia {ref}: {r.date()} y no {esperado}")
        comprobar(m.FECHA_ANTIGUO == m.fecha_pedido_antiguo(m.FECHA_REF), "A20 la constante sale de la fecha de referencia")
        # Se lee el script bajo prueba, que puede ser un mutante, y no el del caso
        codigo = SCRIPT.read_text(encoding="utf-8")
        comprobar(not re.search(r"^FECHA_ANTIGUO = pd\.Timestamp\(\"", codigo, flags=re.M),
                  "A20 FECHA_ANTIGUO no va escrita a mano en el script")
    intentar("A20 fecha del pedido antiguo desde la fecha de referencia", fecha_antiguo)

    # --- A21 · Una comprobación de una pregunta que sale falsa termina el script en ERROR ---------------------------
    def comprobacion_falsa():
        """Rojo: hasta el 02/12/2026 una comprobación falsa quedaba apuntada en el JSON y el script seguía en OK."""
        v = {"segunda_via": True, "_cifras_que_no_coinciden": [], "_comprobaciones_falsas": [("P1", "cobertura")]}
        comprobar(m.validaciones_que_fallan(v) != [], "A21 una comprobación falsa hace que el script termine en ERROR")
        comprobar(m.validaciones_que_fallan(dict(v, _comprobaciones_falsas=[])) == [],
                  "A21 sin comprobaciones falsas ni validaciones que no pasan no hay fallo")
        comprobar(m.validaciones_que_fallan(dict(v, segunda_via=False, _comprobaciones_falsas=[])) == ["segunda_via"],
                  "A21 una validación que no pasa sigue contando")
        comprobar('validaciones_que_fallan(R["validaciones"])' in SCRIPT.read_text(encoding="utf-8"),
                  "A21 el bloque principal decide el ERROR con validaciones_que_fallan")
    intentar("A21 comprobación falsa", comprobacion_falsa)

    # --- A22 · Sin toneladas en el cierre previsto o en el centro base no hay factor de flexibilización ---------------
    def sin_toneladas():
        """Rojo: con cero toneladas el factor salía infinito y el JSON lo escribía como vacío, sin parar."""
        cero = rpm.copy()
        es = (cero["centro_coste"] == "TRIT") & (cero["mes"].dt.year == 2026)
        cero.loc[es, ["toneladas_reales", "toneladas_presupuestadas"]] = 0.0
        comprobar(para(m, m.presupuesto_siguiente, guardar(m, pd, "rpm_sin_toneladas_cierre", cero), 2026,
                       (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", cal0, q0),
                  "A22 un centro que se flexibiliza sin toneladas en el cierre previsto para el script")
        base = rpm.copy()
        es_b = (base["centro_coste"] == "TRIT") & base["mes"].dt.year.between(2023, 2025)
        base.loc[es_b, "toneladas_reales"] = 0.0
        comprobar(para(m, m.presupuesto_siguiente, guardar(m, pd, "rpm_sin_toneladas_base", base), 2026,
                       (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT", cal0, q0),
                  "A22 un centro base sin toneladas reales en los años del rendimiento para el script")
        # Control: con las toneladas del caso pequeño no para
        comprobar(not para(m, m.presupuesto_siguiente, rpm, 2026, (2023, 2024, 2025), (2023, 2025), 2400.0, "TRIT",
                           cal0, q0), "A22 con toneladas en los dos sitios el presupuesto de 2027 se calcula")
    intentar("A22 factor sin toneladas", sin_toneladas)

    # --- A23 · El medio céntimo solo se escribe en la constante CENTIMO --------------------------------------------
    sueltos = re.findall(r'(?<!["\d.])0\.005(?!\d)', SCRIPT.read_text(encoding="utf-8"))
    comprobar(len(sueltos) == 1, f"A23 el medio céntimo en euros solo va en CENTIMO: aparece {len(sueltos)} veces")

    # --- A24 · La segunda vía del presupuesto de 2027 recorre sus combinaciones en orden (error 7) --------------------
    # Rojo: recorrer el conjunto sin ordenar hacía que la cifra cambiara en la octava decimal de una ejecución a otra
    comprobar(not re.search(r"^\s*for c, k in combos:", SCRIPT.read_text(encoding="utf-8"), flags=re.M),
              "A24 las combinaciones de la segunda vía se recorren ordenadas")


# =====================================================================================================================
# Parte B · comprobación por otro camino sobre los datos reales (solo con --datos)
# =====================================================================================================================

def leer_listas(nombre, columnas):
    """Lee una tabla de data/processed/ con pyarrow y la devuelve como diccionario de listas de Python, sin pandas."""
    import pyarrow.parquet as pq
    t = pq.read_table(PROCESSED / f"{nombre}.parquet", columns=columnas)
    return {c: t.column(c).to_pylist() for c in t.column_names}


def dec(x):
    """Un número de la tabla como Decimal, desde su texto (sin arrastrar el error binario)."""
    return Decimal(repr(float(x)))


def ym(d):
    """(año, mes) de una fecha."""
    return (d.year, d.month)


def parte_b():
    """Rehace con Decimal y numpy, sin pandas, cinco cifras del JSON del script."""
    import numpy as np
    getcontext().prec = 50

    ruta_json = CASO / "informes" / "indicadores.json"
    comprobar(ruta_json.exists() and (CASO / "informes" / "indicadores.md").exists(), "B el script tiene que dejar el JSON y el .md")
    if not ruta_json.exists():
        return
    j = json.loads(ruta_json.read_text(encoding="utf-8"))
    comprobar(j.get("fecha_datos") == "2026-10-31", "B fecha_datos 2026-10-31")
    comprobar(j.get("resultado", {}).get("estado") in ("OK", "AVISO"), f"B estado del JSON: {j.get('resultado')}")

    # Huellas de data/processed/: las de ahora, las que el script leyó antes y después
    for e in j.get("entradas", []):
        ruta = CASO / e["ruta"]
        h = hashlib.sha256(ruta.read_bytes()).hexdigest()
        comprobar(h == e["sha256"] and e.get("sha256_despues") == e["sha256"], f"B huella de {e['ruta']}")

    P = {p["id"]: p for p in j["preguntas"]}

    # --- Tablas como listas -----------------------------------------------------------------------------------------
    cen = leer_listas("dim_centro_coste", ["centro_coste", "clase_centro"])
    clase = dict(zip(cen["centro_coste"], cen["clase_centro"]))
    planta = {c for c, k in clase.items() if k != "division_solar"}
    cue = leer_listas("dim_cuenta", ["cuenta", "naturaleza"])
    gasto_c = {c for c, n in zip(cue["cuenta"], cue["naturaleza"]) if n == "gasto"}
    pa = leer_listas("hechos_partidas", ["centro_coste", "cuenta", "fecha_contabilizacion", "importe", "pedido"])
    pre = leer_listas("hechos_presupuesto", ["centro_coste", "cuenta", "ejercicio", "periodo", "importe"])
    ped = leer_listas("hechos_pedidos", ["centro_coste", "fecha_pedido", "fecha_recepcion", "importe_pedido",
                                         "importe_recibido"])

    # real y presupuesto por (centro, cuenta, año, mes) con Decimal, sumados con un diccionario
    real = {}
    for c, k, f, imp in zip(pa["centro_coste"], pa["cuenta"], pa["fecha_contabilizacion"], pa["importe"]):
        if c is not None and k in gasto_c:
            clave = (c, k, f.year, f.month)
            real[clave] = real.get(clave, Decimal(0)) + dec(imp)
    pres = {}
    for c, k, y, p, imp in zip(pre["centro_coste"], pre["cuenta"], pre["ejercicio"], pre["periodo"], pre["importe"]):
        clave = (c, k, int(y), int(p))
        pres[clave] = pres.get(clave, Decimal(0)) + dec(imp)

    # --- B1 · Cierre previsto de 2026 de la planta -----------------------------------------------------------------
    # La amortización de noviembre y diciembre (reglas 1.22), con la acumulada de octubre del registro de amortización:
    # lo menor entre lo que queda y dos cuotas, en los activos dados de alta hasta octubre y sin baja hasta octubre
    acv = leer_listas("dim_activo", ["activo", "centro_coste", "cuenta", "fecha_alta", "coste", "vida_util_anios",
                                     "acumulada_inicial", "fecha_baja"])
    hac = leer_listas("hechos_amortizacion_contable", ["activo", "mes", "acumulada"])
    acum_oct = {}
    for a_, mes_, ac_ in sorted(zip(hac["activo"], hac["mes"], hac["acumulada"]), key=lambda x: (x[0], x[1])):
        if ym(mes_) <= (2026, 10):
            acum_oct[a_] = dec(ac_)
    queda_681 = Decimal(0)
    for a_, c, k, fa, coste, vida, ini_, fb in zip(acv["activo"], acv["centro_coste"], acv["cuenta"], acv["fecha_alta"],
                                                    acv["coste"], acv["vida_util_anios"], acv["acumulada_inicial"],
                                                    acv["fecha_baja"]):
        if c not in planta or k == "232" or ym(fa) > (2026, 10) or (fb is not None and ym(fb) <= (2026, 10)):
            continue
        cuota = (dec(coste) / (int(vida) * 12)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        queda_681 += max(min(dec(coste) - acum_oct.get(a_, dec(ini_)), 2 * cuota), Decimal(0))
    cierre = (sum((v for (c, k, y, mm), v in real.items() if c in planta and y == 2026 and mm <= 10), Decimal(0))
              + sum((v for (c, k, y, mm), v in pres.items() if c in planta and y == 2026 and mm >= 11 and k != "681"),
                    Decimal(0))
              + queda_681)
    v1 = next((x["valor"] for x in P["P2"]["cifras"] if x["nombre"] == "cierre previsto de 2026 de la planta"), None)
    comprobar(cerca(v1, cierre), f"B1 cierre previsto de 2026 de la planta: JSON {v1}, Decimal {cierre}")

    # --- B1b · El error de la amortización de julio a diciembre de 2023 a 2025, con el presupuesto y con el registro --
    # Real y presupuesto de la 681 de la planta de julio a diciembre; el registro, con la acumulada de junio de cada año:
    # lo menor entre lo que queda y seis cuotas, en los activos dados de alta hasta junio y sin baja hasta junio
    r681 = p681 = g681 = Decimal(0)
    for anio in (2023, 2024, 2025):
        r681 += sum((v for (c, k, y, mm), v in real.items() if c in planta and k == "681" and y == anio and mm > 6), Decimal(0))
        p681 += sum((v for (c, k, y, mm), v in pres.items() if c in planta and k == "681" and y == anio and mm > 6), Decimal(0))
        acum_jun = {}
        for a_, mes_, ac_ in sorted(zip(hac["activo"], hac["mes"], hac["acumulada"]), key=lambda x: (x[0], x[1])):
            if ym(mes_) <= (anio, 6):
                acum_jun[a_] = dec(ac_)
        for a_, c, k, fa, coste, vida, ini_, fb in zip(acv["activo"], acv["centro_coste"], acv["cuenta"], acv["fecha_alta"],
                                                        acv["coste"], acv["vida_util_anios"], acv["acumulada_inicial"],
                                                        acv["fecha_baja"]):
            if c not in planta or k == "232" or ym(fa) > (anio, 6) or (fb is not None and ym(fb) <= (anio, 6)):
                continue
            cuota = (dec(coste) / (int(vida) * 12)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            g681 += max(min(dec(coste) - acum_jun.get(a_, dec(ini_)), 6 * cuota), Decimal(0))
    for via, valor in (("presupuesto", p681), ("registro de activos", g681)):
        nombre = f"error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el {via}"
        vj = next((x["valor"] for x in P["P2"]["cifras"] if x["nombre"] == nombre), None)
        esperado = 100 * (valor - r681) / r681
        comprobar(vj is not None and abs(Decimal(str(vj)) - esperado) < Decimal("1e-6"),
                  f"B1b {nombre}: JSON {vj}, Decimal {esperado}")

    # --- B2 · Disponible de cada centro ----------------------------------------------------------------------------
    comp = {}
    for c, fp, imp_p, imp_r in zip(ped["centro_coste"], ped["fecha_pedido"], ped["importe_pedido"], ped["importe_recibido"]):
        if c is not None and dec(imp_r) < dec(imp_p):
            comp[c] = comp.get(c, Decimal(0)) + dec(imp_p) - dec(imp_r)
    tabla = {f["centro_coste"]: f for f in P["P4"]["tablas"]["por_centro"]}
    for c in clase:
        p_ = sum((v for (cc, k, y, mm), v in pres.items() if cc == c and y == 2026), Decimal(0))
        m_ = sum((v for (cc, k, y, mm), v in pres.items() if cc == c and y == 2026 and mm <= 10), Decimal(0))
        r_ = sum((v for (cc, k, y, mm), v in real.items() if cc == c and y == 2026 and mm <= 10), Decimal(0))
        d_ = p_ - comp.get(c, Decimal(0)) - r_
        v = tabla.get(c, {}).get("disponible")
        comprobar(cerca(v, d_), f"B2 disponible de {c}: JSON {v}, Decimal {d_}")
        mg = tabla.get(c, {}).get("margen")
        comprobar(cerca(mg, m_ - comp.get(c, Decimal(0)) - r_), f"B2 margen de {c}: JSON {mg}")

    # --- B3 · Tres partes de la desviación de reactivos y bolas ----------------------------------------------------
    act = leer_listas("hechos_actividad", ["centro_coste", "medida", "periodo", "cantidad"])
    ton = {}
    for c, med, f, q in zip(act["centro_coste"], act["medida"], act["periodo"], act["cantidad"]):
        if med in ("toneladas_tratadas", "toneladas_concentrado"):
            ton[(c, f.year, f.month)] = dec(q)
    # D4 punto 3, rehecho: peso de agosto con el presupuesto de la 628 de la planta; rendimiento de 2023 a 2025
    p628 = {}
    for (c, k, y, mm), v in pres.items():
        if k == "628" and c in planta:
            p628[(y, mm)] = p628.get((y, mm), Decimal(0)) + v
    normales = [v for (y, mm), v in p628.items() if mm != 8]
    peso_ago = (sum((v for (y, mm), v in p628.items() if mm == 8), Decimal(0)) / 4) / (sum(normales, Decimal(0)) / len(normales))
    base = sum((v for (c, y, mm), v in ton.items() if c == "TRIT" and 2023 <= y <= 2025), Decimal(0))
    con = leer_listas("hechos_consumos", ["centro_coste", "periodo", "cantidad", "importe", "precio_estandar"])
    filas_json = {(f["centro_coste"], f["mes"][:7]): f for f in P["P5"]["tablas"]["reactivos_y_bolas"]}
    malas, n_ = [], 0
    for c, f, kg, imp, pstd in zip(con["centro_coste"], con["periodo"], con["cantidad"], con["importe"], con["precio_estandar"]):
        if (f.year, f.month) > (2026, 10):
            continue
        rend = sum((v for (cc, y, mm), v in ton.items() if cc == c and 2023 <= y <= 2025), Decimal(0)) / base
        normal = Decimal(1200000) * rend / (11 + peso_ago)
        tp = normal * peso_ago if f.month == 8 else normal
        tr = ton[(c, f.year, f.month)]
        p_ = pres[(c, "602", f.year, f.month)]
        kg, imp, pstd = dec(kg), dec(imp), dec(pstd)
        actividad = p_ * tr / tp - p_
        precio = (imp / kg - pstd) * kg
        cantidad = (kg - tr * p_ / tp / pstd) * pstd
        total = real[(c, "602", f.year, f.month)] - p_
        fj = filas_json.get((c, f"{f.year:04d}-{f.month:02d}"), {})
        n_ += 1
        ok = (cerca(fj.get("actividad"), actividad) and cerca(fj.get("precio"), precio)
              and cerca(fj.get("cantidad"), cantidad) and abs(actividad + precio + cantidad - total) < Decimal("0.005"))
        if not ok:
            malas.append((c, f.isoformat(), fj.get("actividad"), float(actividad)))
    comprobar(n_ == 92 and not malas, f"B3 reactivos y bolas, {n_} filas; distintas: {malas[:3]}")

    # --- B4 · Coste por tonelada de octubre de 2026 -----------------------------------------------------------------
    cla = leer_listas("claves_reparto", ["periodo", "centro_emisor", "centro_receptor", "porcentaje"])
    principales = sorted(c for c, k in clase.items() if k == "principal")
    auxiliares = sorted(c for c, k in clase.items() if k == "auxiliar")
    K = np.zeros((len(auxiliares), len(principales)))
    for f, e, r, p in zip(cla["periodo"], cla["centro_emisor"], cla["centro_receptor"], cla["porcentaje"]):
        if (f.year, f.month) == (2026, 10):
            K[auxiliares.index(e), principales.index(r)] = p
    real_c = {c: float(sum((v for (cc, k, y, mm), v in real.items() if cc == c and (y, mm) == (2026, 10)), Decimal(0)))
              for c in principales + auxiliares}
    coste = np.array([real_c[c] for c in principales]) + np.array([real_c[a] for a in auxiliares]) @ K
    mens = {(f["centro_coste"], f["mes"][:7]): f for f in P["P6"]["tablas"]["mensual"]}
    for i, c in enumerate(principales):
        v = mens.get((c, "2026-10"), {}).get("coste_tonelada")
        esperado = coste[i] / float(ton[(c, 2026, 10)])
        comprobar(cerca(v, esperado, 1e-9), f"B4 coste por tonelada de {c} en octubre de 2026: JSON {v}, numpy {esperado}")

    # --- B5 · Cifra que mide valor de 2026, con las fechas de los pedidos ------------------------------------------
    sob = {}
    for c in planta:
        r_ = sum((v for (cc, k, y, mm), v in real.items() if cc == c and y == 2026 and mm <= 10), Decimal(0))
        p_ = sum((v for (cc, k, y, mm), v in pres.items() if cc == c and y == 2026 and mm <= 10), Decimal(0))
        sob[c] = max(r_ - p_, Decimal(0))
    tot, av = {}, {}
    for c, fp, fr, imp_r in zip(ped["centro_coste"], ped["fecha_pedido"], ped["fecha_recepcion"], ped["importe_recibido"]):
        if c in planta and fr is not None and fr.year == 2026 and fr.month <= 10 and imp_r:
            tot[c] = tot.get(c, Decimal(0)) + dec(imp_r)
            if ym(fp) < ym(fr):          # pedido antes del primer día del mes de recepción (D17)
                av[c] = av.get(c, Decimal(0)) + dec(imp_r)
    con_ped = [c for c in planta if tot.get(c, 0) != 0]
    num = sum((sob[c] * av.get(c, Decimal(0)) / tot[c] for c in con_ped), Decimal(0))
    den = sum((sob[c] for c in con_ped), Decimal(0))
    aparte = sum((sob[c] for c in planta if c not in con_ped), Decimal(0))
    cv = P["valor"]
    v_cifra = next((x["valor"] for x in cv["cifras"] if x["nombre"] == "cifra que mide valor de 2026"), None)
    v_aparte = next((x["valor"] for x in cv["cifras"] if x["nombre"] == "sobrecoste sin pedidos de 2026"), None)
    comprobar(cerca(v_cifra, 100 * num / den, 1e-9), f"B5 cifra que mide valor: JSON {v_cifra}, Decimal {100 * num / den}")
    comprobar(cerca(v_aparte, aparte), f"B5 sobrecoste sin pedidos: JSON {v_aparte}, Decimal {aparte}")

    # --- B6 · Falsas alarmas de 2026 (CP-011), con las fechas de los pedidos --------------------------------------------
    # Los centros sin sobrecoste son los que dejan de gastar por encima de su presupuesto; su real avisado entre el real
    # avisado de todos los centros de la planta
    sin_sob = [c for c in planta if sob[c] < Decimal("0.005")]
    av_total = sum((av.get(c, Decimal(0)) for c in planta), Decimal(0))
    av_falsas = sum((av.get(c, Decimal(0)) for c in sin_sob), Decimal(0))
    v_falsas = next((x["valor"] for x in cv["cifras"] if x["nombre"] == "falsas alarmas de 2026"), None)
    comprobar(v_falsas is not None and av_total != 0 and cerca(v_falsas, 100 * av_falsas / av_total, 1e-9),
              f"B6 falsas alarmas: JSON {v_falsas}, Decimal {100 * av_falsas / av_total if av_total else None}")
    serie = cv["tablas"]["serie_de_cierres"]
    comprobar(bool(serie) and all("falsas_alarmas_pct" in x for x in serie) and cerca(serie[-1]["falsas_alarmas_pct"], v_falsas, 1e-9),
              "B6 la serie de cierres lleva las falsas alarmas y el último cierre es el de 2026")

    # --- B7 · Previsión a terminación: un proyecto completo acaba en su real (CP-009) --------------------------------
    pro = leer_listas("dim_proyecto", ["elemento_pep", "proyecto", "presupuesto", "tipo", "estado", "importe_aprobado"])
    pe_ = leer_listas("hechos_partidas", ["elemento_pep", "origen", "importe"])
    pd_ = leer_listas("hechos_pedidos", ["elemento_pep", "importe_pedido", "importe_recibido"])
    prev_p, aprobado = {}, {}
    for el_, py, pres_el, tipo, est, apr in zip(pro["elemento_pep"], pro["proyecto"], pro["presupuesto"], pro["tipo"],
                                                 pro["estado"], pro["importe_aprobado"]):
        if tipo != "inversión":
            continue
        r_ = sum((dec(i) for e2, o, i in zip(pe_["elemento_pep"], pe_["origen"], pe_["importe"])
                  if e2 == el_ and o != "liquidacion"), Decimal(0))
        c_ = sum((dec(a) - dec(b) for e2, a, b in zip(pd_["elemento_pep"], pd_["importe_pedido"], pd_["importe_recibido"])
                  if e2 == el_ and dec(b) < dec(a)), Decimal(0))
        prev_p[py] = prev_p.get(py, Decimal(0)) + (r_ if est == "completo" else max(dec(pres_el), r_ + c_))
        aprobado[py] = dec(apr)
        if est == "completo":
            comprobar(c_ == 0, f"B7 un proyecto completo sin pedidos abiertos: {el_} con {c_}")
    for py in sorted(prev_p):
        v7 = next((x["valor"] for x in P["P7"]["cifras"] if x["nombre"] == f"previsión a terminación de {py}"), None)
        comprobar(cerca(v7, prev_p[py]), f"B7 previsión a terminación de {py}: JSON {v7}, Decimal {prev_p[py]}")
    estados = {f["proyecto"]: f for f in P["P7"]["tablas"]["proyectos"]}
    completos = [py for py, f in estados.items() if f["estado"] == "completo"]
    comprobar(bool(completos) and all(cerca(estados[py]["prevision"], estados[py]["real"]) for py in completos),
              f"B7 los proyectos completos acaban en su real: {[(py, estados[py]['prevision'], estados[py]['real']) for py in completos]}")
    comprobar(all(estados[py]["fd"] == ("F" if prev_p[py] < aprobado[py] else "D" if prev_p[py] > aprobado[py] else "sin desviación")
                  for py in prev_p), "B7 la palabra F o D de cada proyecto sale de su previsión frente a lo aprobado")

    # --- B8 · Presupuesto de 2027: el gasto sin presupuesto de 2026 queda aparte (CP-010) -------------------------------
    pres_2026 = {}
    for (c, k, y, mm), v in pres.items():
        if y == 2026:
            pres_2026[(c, k)] = pres_2026.get((c, k), Decimal(0)) + v
    fuera = {}
    for (c, k, y, mm), v in real.items():
        if y == 2026 and mm <= 10 and pres_2026.get((c, k), Decimal(0)) == 0:
            fuera[(c, k)] = fuera.get((c, k), Decimal(0)) + v
    v_fuera = next((x["valor"] for x in P["P1"]["cifras"]
                    if x["nombre"] == "gasto de 2026 pendiente de revisar, fuera del presupuesto de 2027 (D10)"), None)
    comprobar(cerca(v_fuera, sum(fuera.values(), Decimal(0))),
              f"B8 gasto de 2026 pendiente de revisar: JSON {v_fuera}, Decimal {sum(fuera.values(), Decimal(0))}")
    en_json = {(f["centro_coste"], f["cuenta"]) for f in P["P1"]["tablas"]["pendientes_de_revisar"]}
    comprobar(en_json == set(fuera), f"B8 las combinaciones aparte: JSON {sorted(en_json)}, Decimal {sorted(fuera)}")
    en_meses = {(f["centro_coste"], f["cuenta"]) for f in P["P1"]["tablas"]["mensual"]}
    comprobar(not (en_meses & set(fuera)), "B8 ninguna de ellas está en los meses de 2027")

    # --- B9 · Sensibilidad del valor actual neto (CP-007), con Decimal, flujo a flujo ----------------------------------
    fl = leer_listas("hechos_flujos_proyecto", ["anio", "flujo"])
    sens = P["P8"]["tablas"]["sensibilidad"]
    comprobar(sens is not None and [f["tasa"] for f in sens] == [0.06, 0.07, 0.08, 0.082, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14],
              f"B9 las diez tasas de D6, en su orden: {[f['tasa'] for f in (sens or [])]}")
    en_cifras = [x for x in P["P8"]["cifras"] if x["nombre"].startswith("sensibilidad del valor actual neto al ")]
    comprobar(len(en_cifras) == 10, f"B9 una cifra por tasa: {len(en_cifras)}")
    for f, x in zip(sens or [], en_cifras):
        van_d = sum((dec(v) / (Decimal(1) + Decimal(repr(f["tasa"]))) ** int(a) for a, v in zip(fl["anio"], fl["flujo"])), Decimal(0))
        comprobar(cerca(f["van"], van_d) and cerca(x["valor"], van_d),
                  f"B9 valor actual neto al {f['tasa']}: JSON {f['van']} y {x['valor']}, Decimal {van_d}")
        comprobar(f["signo"] == ("positivo" if van_d > 0 else "negativo" if van_d < 0 else "cero"), f"B9 signo al {f['tasa']}: {f['signo']}")
    comprobar(bool(sens) and sens[0]["signo"] == "positivo" and sens[-1]["signo"] == "negativo",
              "B9 el valor pasa de positivo a negativo dentro de la tabla: la tabla llega más allá de la tasa interna")
    comprobar(P["P8"]["sin_conclusion"] == [] and P["P8"]["estado"] == "OK" and P["P10"]["estado"] == "OK" and P["P10"]["sin_conclusion"] == [],
              "B9 la sensibilidad ya no está parada: P8 y P10 en OK y sin conclusiones pendientes")
    comprobar(j.get("pendientes") == [] and j["resultado"]["estado"] == "OK", f"B9 sin cuestiones pendientes: estado {j['resultado']['estado']}")

    # --- B10 · D11, una sola lectura: la fiscal del registro sigue la tabla en todos los activo-años (CP-006) ------------
    f10 = next((x["valor"] for x in P["P10"]["cifras"] if x["nombre"] == "activo-años de la fiscal que no siguen la tabla (D11)"), None)
    comprobar(f10 == 0, f"B10 la fiscal del registro sigue la tabla en todos los activo-años: {f10}")
    comprobar(P["P10"]["tablas"]["d11"]["casos_fiscal"] == [] and not any("mes de baja" in x["nombre"] for x in P["P10"]["cifras"]),
              "B10 ni casos ni cifras de una segunda lectura del mes de baja")

    # --- B11 · Escenarios de la inversión (reglas 1.24), con Decimal, flujo a flujo ------------------------------------
    esc = P["P8"]["tablas"].get("escenarios") or []
    factores = [(Decimal("1.146"), Decimal(1)), (Decimal(1), Decimal("0.9")), (Decimal("1.146"), Decimal("0.9"))]
    comprobar(len(esc) == 3, f"B11 tres escenarios: {len(esc)}")
    for f, (fi, fa) in zip(esc, factores):
        van_d = sum((dec(v) * (fi if int(a_) == 0 else fa) / (Decimal(1) + Decimal("0.082")) ** int(a_)
                     for a_, v in zip(fl["anio"], fl["flujo"])), Decimal(0))
        comprobar(cerca(f["van"], van_d), f"B11 {f['escenario']}: JSON {f['van']}, Decimal {van_d}")
    comprobar([f["signo"] for f in esc] == ["positivo", "positivo", "negativo"],
              f"B11 solo los dos escenarios a la vez dejan el valor negativo: {[f['signo'] for f in esc]}")

    # --- B12 · Coste de subactividad (reglas 1.24): partidas sin las cuentas que se flexibilizan, claves de cada mes y
    # toneladas presupuestadas rehechas desde D4 (las de B3), sin real_presupuesto_mes ---------------------------------
    cue_f = leer_listas("dim_cuenta", ["cuenta", "flexibiliza"])
    flex = {c for c, x in zip(cue_f["cuenta"], cue_f["flexibiliza"]) if x}
    claves_mes = {}
    for f, e, r, p in zip(cla["periodo"], cla["centro_emisor"], cla["centro_receptor"], cla["porcentaje"]):
        claves_mes.setdefault((f.year, f.month), []).append((e, r, dec(p)))
    rend = {c: sum((v for (cc, y, mm), v in ton.items() if cc == c and 2023 <= y <= 2025), Decimal(0)) / base
            for c in principales}
    sub_d = {}
    for (y, mm), ks in claves_mes.items():
        if (y, mm) > (2026, 10):
            continue
        fijo = {c: sum((v for (cc, k, yy, m2), v in real.items() if cc == c and k not in flex and (yy, m2) == (y, mm)),
                       Decimal(0)) for c in principales + auxiliares}
        recibido = {c: Decimal(0) for c in principales}
        for e, r, p in ks:
            recibido[r] += sum((v for (cc, k, yy, m2), v in real.items() if cc == e and k not in flex and (yy, m2) == (y, mm)),
                               Decimal(0)) * p
        for c in principales:
            normal = Decimal(1200000) * rend[c] / (11 + peso_ago)
            tp = normal * peso_ago if mm == 8 else normal
            tr = ton[(c, y, mm)]
            sub_d[(c, f"{y:04d}-{mm:02d}")] = (fijo[c] + recibido[c]) * max(Decimal(0), 1 - tr / tp)
    sm_j = {(f["centro_coste"], f["mes"][:7]): f["subactividad"] for f in P["P6"]["tablas"]["subactividad_mensual"]}
    distintas = [(k, sm_j.get(k), float(v)) for k, v in sub_d.items() if not cerca(sm_j.get(k), v)]
    comprobar(len(sub_d) == len(sm_j) == 184 and not distintas,
              f"B12 subactividad por centro y mes, {len(sub_d)} filas; distintas: {distintas[:3]}")
    total_j = next((x["valor"] for x in P["P6"]["cifras"] if x["nombre"] == "coste de subactividad de los principales, 46 meses"), None)
    comprobar(cerca(total_j, sum(sub_d.values(), Decimal(0))), f"B12 total de 46 meses: JSON {total_j}")


# =====================================================================================================================
# Ejecución
# =====================================================================================================================

if __name__ == "__main__":
    if not SCRIPT.exists():
        print("FALLA: no existe el script", SCRIPT)
        sys.exit(1)
    try:
        parte_a(cargar_modulo(SCRIPT))
        if CON_DATOS:
            parte_b()
    finally:
        if TMP.exists():
            shutil.rmtree(TMP)
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
