"""Comprobación del diseño del modelo de datos de Coureval.

El diseño está en docs/modelo/modelo-datos.md. Este script no cruza tablas, no transforma datos y no
construye ninguna dimensión. Comprueba sobre las 22 tablas corregidas de data/processed/ lo que el diseño afirma:

- que cada tabla tiene las columnas que el diseño clasifica y ninguna sin clasificar;
- que la clave de grano de cada tabla es única y sin vacíos, y otras claves que el diseño da por únicas;
- que las claves de cada relación tienen el mismo tipo a los dos lados;
- el rango de cada fecha, cómo se forma la fecha del mes donde llega como ejercicio y periodo en texto y qué fechas
  caen fuera del calendario;
- los recuentos del registro de exclusiones (población del análisis, §2);
- las medidas de lo que cambia en las cuestiones pendientes de negocio.

Lee la aprobación de la persona responsable en «Decisiones de modelado» de modelo-datos.md. Sin la línea
«Aprobado: sí · <nombre> · AAAA-MM-DD» deja aprobado en false, estado PARADO y no construye el Calendario. Con ella,
construye el Calendario y lo guarda en data/processed/calendario.parquet.

Deja informes/modelado-datos.json, con el plan de cruces que lee integracion-datos, y, generado de él,
informes/modelado-datos.md.

Depende de: informes/correccion-datos.json (scripts/03_correccion_datos.py), que tiene que estar en OK o AVISO, y de
que las huellas de data/processed/ sean las de sus salidas.

Uso:
    python -W error scripts/04_modelado_datos.py
Sale con 0 si termina (PARADO por falta de aprobación, AVISO u OK) y con 1 si una comprobación falla (ERROR).
"""

import datetime as dt
import hashlib
import json
import platform
import re
import sys
import time
from pathlib import Path

import pandas as pd
import pyarrow
import pyarrow.parquet as pq

# =====================================================================================================================
# 0 · Configuración, copiada del diseño (modelo-datos.md)
# =====================================================================================================================

# --- 0.1 · Rutas y fechas: todo desde la carpeta del caso -----------------------------------------------------------
CASO = Path(__file__).resolve().parents[1]
PROCESSED = CASO / "data" / "processed"
INFORMES = CASO / "informes"
RUTA_CORRECCION = INFORMES / "correccion-datos.json"
RUTA_DISENO = CASO / "docs" / "modelo" / "modelo-datos.md"
RUTA_PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
METODO = "modelado-datos"
VERSION_METODO = "20/11/2026"
RUTA_JSON = INFORMES / "modelado-datos.json"
RUTA_MD = INFORMES / "modelado-datos.md"
RUTA_CALENDARIO = PROCESSED / "calendario.parquet"
FECHA_DATOS = "2026-10-31"  # fecha de referencia, reglas de negocio §5

# --- 0.2 · Calendario: por días; el presupuesto llega a diciembre de 2026; cerrado hasta octubre de 2026 (D8) --------
CALENDARIO = {"desde": "2023-01-01", "hasta": "2026-12-31", "ultimo_mes_cerrado": "2026-10",
              "alcance_desde": "2023-01-01"}

# --- 0.3 · Tablas: grano, clave de grano, tipo, nombre en el modelo y cada columna clasificada -------
TABLAS = {
    "centros_coste": {"modelo": "dim_centro_coste", "tipo": "dimension", "grano": "un centro de coste",
                      "clave": ["centro_coste"], "claves": ["centro_coste"], "medidas": [],
                      "atributos": ["nombre", "valido_desde", "valido_hasta", "responsable", "area_funcional",
                                    "categoria", "tipo_funcion", "nodo_jerarquia", "centro_beneficio", "personas",
                                    "metros_cuadrados"]},
    "cuentas": {"modelo": "dim_cuenta", "tipo": "dimension", "grano": "una cuenta del plan contable, más la de coste "
                "secundario de las horas de montaje", "clave": ["cuenta"], "claves": ["cuenta"], "medidas": [],
                "atributos": ["nombre", "grupo_pgc", "naturaleza", "comportamiento"]},
    "clientes": {"modelo": "dim_cliente", "tipo": "dimension", "grano": "un cliente de la división solar",
                 "clave": ["cliente"], "claves": ["cliente"], "medidas": [], "atributos": ["tipo_cliente", "fecha_alta"]},
    "proveedores": {"modelo": "dim_proveedor", "tipo": "dimension", "grano": "un proveedor", "clave": ["proveedor"],
                    "claves": ["proveedor"], "medidas": [], "atributos": ["nombre", "categoria"]},
    "comerciales": {"modelo": "dim_comercial", "tipo": "dimension", "grano": "un comercial de la división solar",
                    "clave": ["comercial"], "claves": ["comercial"], "medidas": [],
                    "atributos": ["centro_coste", "fecha_alta"]},
    "proyectos": {"modelo": "dim_proyecto", "tipo": "dimension", "grano": "un proyecto: tres de inversión y uno de "
                  "obras por año", "clave": ["proyecto"], "claves": ["proyecto"], "medidas": ["importe_aprobado"],
                  "atributos": ["nombre", "tipo", "estado", "fecha_inicio", "fecha_fin_prevista", "fecha_fin_real"]},
    "elementos_pep": {"modelo": "dim_proyecto", "tipo": "dimension", "grano": "un elemento de proyecto; cada obra "
                      "solar es uno", "clave": ["elemento_pep"], "claves": ["elemento_pep", "proyecto"],
                      "medidas": ["presupuesto"], "atributos": ["nombre"]},
    "proyecto_flujos": {"modelo": "hechos_flujos_proyecto", "tipo": "hechos", "grano": "un año, de 0 a 10, de la vida "
                        "del proyecto propuesto", "clave": ["proyecto", "anio"], "claves": ["proyecto"],
                        "medidas": ["flujo"], "atributos": ["anio"]},
    "activos_fijos": {"modelo": "dim_activo", "tipo": "dimension", "grano": "un activo del registro",
                      "clave": ["activo"], "claves": ["activo"],
                      "medidas": ["coste", "acumulada_inicial", "acumulada_fiscal_inicial"],
                      "atributos": ["sociedad", "clase_activo", "centro_coste", "descripcion", "renglon_fiscal",
                                    "cuenta", "fecha_alta", "vida_util_anios", "coef_fiscal_max", "fecha_baja"]},
    "extracto_sap": {"modelo": "hechos_partidas", "tipo": "hechos", "grano": "una partida: una posición de un "
                     "documento", "clave": ["id_apunte"],
                     "claves": ["id_apunte", "fecha_contabilizacion", "cuenta", "centro_coste", "elemento_pep",
                                "activo", "pedido", "pedido_venta"],
                     "medidas": ["importe"],
                     "atributos": ["sociedad", "area_costes", "ejercicio", "periodo", "documento", "posicion",
                                   "centro_beneficio", "proyecto", "texto", "moneda", "origen", "id_origen"]},
    "presupuesto": {"modelo": "hechos_presupuesto", "tipo": "hechos", "grano": "un centro, una cuenta y un mes de "
                    "presupuesto", "clave": ["ejercicio", "periodo", "centro_coste", "cuenta"],
                    "claves": ["ejercicio", "periodo", "centro_coste", "cuenta"], "medidas": ["importe"],
                    "atributos": ["id_presupuesto", "categoria_plan"]},
    "presupuesto_mantenimiento": {"modelo": "hechos_presupuesto_mantenimiento", "tipo": "hechos",
                                  "grano": "un mes y una clase del presupuesto de repuestos de mantenimiento",
                                  "clave": ["ejercicio", "periodo", "centro_coste", "cuenta", "clase"],
                                  "claves": ["ejercicio", "periodo", "centro_coste", "cuenta"], "medidas": ["importe"],
                                  "atributos": ["id_presupuesto_mant", "clase"]},
    "pedidos": {"modelo": "hechos_pedidos", "tipo": "hechos", "grano": "un pedido de compra, con lo recibido y lo "
                "facturado a 31/10/2026", "clave": ["pedido"],
                "claves": ["pedido", "fecha_pedido", "fecha_recepcion", "fecha_factura", "proveedor", "centro_coste",
                           "elemento_pep", "activo", "id_suceso", "cuenta"],
                "medidas": ["importe_pedido", "importe_recibido", "importe_facturado"], "atributos": ["estado"]},
    "actividad": {"modelo": "hechos_actividad", "tipo": "hechos", "grano": "un centro, una medida y un mes",
                  "clave": ["periodo", "centro_coste", "medida"], "claves": ["periodo", "centro_coste"],
                  "medidas": ["cantidad"], "atributos": ["id_actividad", "medida"]},
    "consumos": {"modelo": "hechos_consumos", "tipo": "hechos", "grano": "un centro, un material y un mes",
                 "clave": ["periodo", "centro_coste", "material"], "claves": ["periodo", "centro_coste"],
                 "medidas": ["cantidad", "importe", "precio_estandar"],
                 "atributos": ["id_consumo", "material", "unidad"]},
    "energia": {"modelo": "hechos_energia", "tipo": "hechos", "grano": "un centro de la planta y un mes",
                "clave": ["periodo", "centro_coste"], "claves": ["periodo", "centro_coste"],
                "medidas": ["kwh", "precio_kwh", "importe"], "atributos": ["id_energia"]},
    "claves_reparto": {"modelo": "claves_reparto", "tipo": "auxiliar", "grano": "un centro auxiliar, un centro "
                       "principal y un mes", "clave": ["periodo", "centro_emisor", "centro_receptor"],
                       "claves": ["periodo", "centro_emisor", "centro_receptor"],
                       "medidas": ["cantidad", "porcentaje"], "atributos": ["id_clave", "base"]},
    "sucesos_mantenimiento": {"modelo": "hechos_sucesos_mantenimiento", "tipo": "hechos",
                              "grano": "una parada de un equipo", "clave": ["id_suceso"],
                              "claves": ["id_suceso", "fecha_inicio", "activo", "centro_coste"],
                              "medidas": ["horas_paradas", "coste_repuesto", "t_dia_equipo", "perdida_produccion"],
                              "atributos": ["tipo", "familia_pieza"]},
    "obras_solares": {"modelo": "hechos_obras", "tipo": "hechos", "grano": "una obra solar", "clave": ["id_obra"],
                      "claves": ["id_obra", "elemento_pep", "pedido_venta", "cliente", "comercial", "fecha_venta",
                                 "fecha_inicio", "fecha_fin"],
                      "medidas": ["paneles", "w_panel", "kw", "precio_kw", "descuento", "importe", "dias",
                                  "operarios", "horas_presupuestadas", "horas_reales", "coste_hora",
                                  "coste_mano_obra", "coste_materiales", "margen_directo"],
                      "atributos": []},
    "amortizaciones": {"modelo": "hechos_amortizacion_contable y hechos_amortizacion_fiscal", "tipo": "hechos",
                       "grano": "un activo y un mes en el área 1, contable; un activo y un año cerrado en el área 15, "
                       "fiscal", "clave": ["activo", "periodo", "area_amortizacion"],
                       "claves": ["activo", "periodo"], "medidas": ["dotacion", "acumulada"],
                       "atributos": ["id_amortizacion", "area_amortizacion"]},
    "balance_inmovilizado": {"modelo": "hechos_balance_inmovilizado", "tipo": "hechos",
                             "grano": "un mes, con los saldos a su último día", "clave": ["periodo"],
                             "claves": ["periodo"],
                             "medidas": ["inmovilizado_bruto", "amortizacion_acumulada", "inmovilizado_en_curso"],
                             "atributos": []},
    "mayor_contable": {"modelo": "hechos_mayor", "tipo": "hechos", "grano": "una cuenta, un mes y un origen de la "
                       "contabilidad financiera", "clave": ["id_mayor"], "claves": ["ejercicio", "periodo", "cuenta"],
                       "medidas": ["importe"], "atributos": ["id_mayor", "sociedad", "origen", "texto"]},
}

# --- 0.4 · Otras claves que el diseño da por únicas (petición 08 y grano del mayor) ----------------------------------
UNICAS_EXTRA = [("extracto_sap", ["documento", "posicion"]), ("obras_solares", ["pedido_venta"]),
                ("obras_solares", ["elemento_pep"]), ("mayor_contable", ["ejercicio", "periodo", "cuenta", "origen"])]

# --- 0.5 · Relaciones de los hechos con las dimensiones: la cardinalidad sale de las reglas o del diccionario --------
DIC = "diccionario de la organización (data/raw/diccionario.md), columna «Relación»"
RELACIONES = [
    # desde (tabla de origen, columna), hacia (tabla de origen, columna), cardinalidad, procedencia, en Power BI
    ("extracto_sap", "cuenta", "cuentas", "cuenta", "N:1", f"reglas de negocio §4 (cuenta); {DIC}", "activa"),
    ("extracto_sap", "centro_coste", "centros_coste", "centro_coste", "N:1",
     f"reglas de negocio §3, la partida va a un solo objeto real; {DIC}", "activa"),
    ("extracto_sap", "elemento_pep", "elementos_pep", "elemento_pep", "N:1",
     f"reglas de negocio §3, la partida va a un solo objeto real; {DIC}", "activa"),
    ("extracto_sap", "activo", "activos_fijos", "activo", "N:1", f"reglas de negocio §5, amortización por activo; {DIC}", "activa"),
    ("presupuesto", "centro_coste", "centros_coste", "centro_coste", "N:1",
     f"reglas de negocio §6, presupuesto por centro, cuenta y mes; {DIC}", "activa"),
    ("presupuesto", "cuenta", "cuentas", "cuenta", "N:1", f"reglas de negocio §6, presupuesto por centro, cuenta y mes; {DIC}",
     "activa"),
    ("presupuesto_mantenimiento", "centro_coste", "centros_coste", "centro_coste", "N:1", f"reglas de negocio §5 y D16; {DIC}",
     "activa"),
    ("presupuesto_mantenimiento", "cuenta", "cuentas", "cuenta", "N:1", f"reglas de negocio §5 y D16; {DIC}", "activa"),
    ("mayor_contable", "cuenta", "cuentas", "cuenta", "N:1",
     "reglas de negocio §5, el mayor apunta cada cuenta y cada mes, y §4 (cuenta); el diccionario no la declara", "activa"),
    ("pedidos", "proveedor", "proveedores", "proveedor", "N:1", f"reglas de negocio §5 (pedido); {DIC}", "activa"),
    ("pedidos", "centro_coste", "centros_coste", "centro_coste", "N:1", f"reglas de negocio §5 (pedido); {DIC}", "activa"),
    ("pedidos", "elemento_pep", "elementos_pep", "elemento_pep", "N:1", f"reglas de negocio §5 (pedido); {DIC}", "activa"),
    ("pedidos", "activo", "activos_fijos", "activo", "N:1", f"{DIC}", "activa"),
    ("pedidos", "cuenta", "cuentas", "cuenta", "N:1", f"{DIC}", "activa"),
    ("actividad", "centro_coste", "centros_coste", "centro_coste", "N:1", f"reglas D4, medida por centro; {DIC}",
     "activa"),
    ("consumos", "centro_coste", "centros_coste", "centro_coste", "N:1", f"reglas de negocio §5 (consumos); {DIC}", "activa"),
    ("energia", "centro_coste", "centros_coste", "centro_coste", "N:1", f"reglas de negocio §5 (energía); {DIC}", "activa"),
    ("claves_reparto", "centro_receptor", "centros_coste", "centro_coste", "N:1", f"reglas D5; {DIC}", "activa"),
    ("claves_reparto", "centro_emisor", "centros_coste", "centro_coste", "N:1", f"reglas D5; {DIC}", "inactiva"),
    ("sucesos_mantenimiento", "activo", "activos_fijos", "activo", "N:1", f"{DIC}", "activa"),
    ("sucesos_mantenimiento", "centro_coste", "centros_coste", "centro_coste", "N:1", f"{DIC}", "activa"),
    ("obras_solares", "elemento_pep", "elementos_pep", "elemento_pep", "1:1",
     "reglas de negocio §3, cada obra solar es un elemento de proyecto; diccionario de la organización, «uno a uno»", "activa"),
    ("obras_solares", "cliente", "clientes", "cliente", "N:1", f"{DIC}", "activa"),
    ("obras_solares", "comercial", "comerciales", "comercial", "N:1", f"{DIC}", "activa"),
    ("amortizaciones", "activo", "activos_fijos", "activo", "N:1", f"reglas de negocio §5, dotación de cada activo; {DIC}",
     "activa"),
    # entre hechos o dentro de una dimensión: no son relaciones de Power BI, son cruces del plan
    ("elementos_pep", "proyecto", "proyectos", "proyecto", "N:1",
     f"reglas de negocio §3, un proyecto se divide en elementos; {DIC}", "se junta en dim_proyecto"),
    ("pedidos", "id_suceso", "sucesos_mantenimiento", "id_suceso", "N:1",
     "reglas D16, pedido ligado a una parada; diccionario de la organización, «suceso al que corresponde el repuesto»",
     "columna de la transformación"),
    ("extracto_sap", "pedido", "pedidos", "pedido", "N:1", f"reglas de negocio §5, el real nace con la entrada del pedido; {DIC}",
     "columna de la transformación"),
]

# --- 0.6 · Fechas: qué evento es cada una y cómo se une al Calendario -------------------------------------
FECHAS = [
    # tabla, columna, evento, granularidad, papel con el Calendario
    ("extracto_sap", "fecha_contabilizacion", "la partida; en el gasto, la entrada de mercancías (reglas de negocio §5)", "día",
     "activa"),
    ("presupuesto", "ejercicio+periodo", "el mes presupuestado", "mes", "activa"),
    ("presupuesto_mantenimiento", "ejercicio+periodo", "el mes presupuestado", "mes", "activa"),
    ("mayor_contable", "ejercicio+periodo", "el mes del apunte de la financiera", "mes", "activa"),
    ("pedidos", "fecha_recepcion", "la entrada de mercancías: nace el real (reglas de negocio §5, D2)", "día", "activa"),
    ("pedidos", "fecha_pedido", "el pedido: antigüedad (D3) y pedido avisado (D17)", "día", "inactiva"),
    ("pedidos", "fecha_factura", "la factura: no mueve el coste (reglas de negocio §5)", "día", "inactiva"),
    ("actividad", "periodo", "el mes de la actividad", "mes", "activa"),
    ("consumos", "periodo", "el mes de los kilos recibidos", "mes", "activa"),
    ("energia", "periodo", "el mes de la energía comprada", "mes", "activa"),
    ("claves_reparto", "periodo", "el mes de la clave", "mes", "activa"),
    ("sucesos_mantenimiento", "fecha_inicio", "el inicio de la parada; se une por su día", "día y hora", "activa"),
    ("obras_solares", "fecha_fin", "el fin del montaje: el ingreso se apunta el mes en que termina (reglas de negocio §5)", "día",
     "activa"),
    ("obras_solares", "fecha_venta", "la venta", "día", "inactiva"),
    ("obras_solares", "fecha_inicio", "el inicio del montaje", "día", "inactiva"),
    ("amortizaciones", "periodo", "el mes de la dotación contable; el 1 de diciembre del año en la fiscal", "mes o año",
     "activa"),
    ("balance_inmovilizado", "periodo", "el mes; el saldo es a su último día", "mes", "activa"),
    ("centros_coste", "valido_desde", "inicio de la validez del centro", "día", "atributo"),
    ("centros_coste", "valido_hasta", "fin de la validez; 9999-12-31 si sigue", "día", "atributo"),
    ("clientes", "fecha_alta", "primera venta del cliente", "día", "atributo"),
    ("comerciales", "fecha_alta", "alta del comercial", "día", "atributo"),
    ("proyectos", "fecha_inicio", "inicio del proyecto", "día", "atributo"),
    ("proyectos", "fecha_fin_prevista", "fin previsto del proyecto", "día", "atributo"),
    ("proyectos", "fecha_fin_real", "fin real del proyecto", "día", "atributo"),
    ("activos_fijos", "fecha_alta", "alta del activo", "día", "atributo"),
    ("activos_fijos", "fecha_baja", "baja del activo", "día", "atributo"),
]

# --- 0.7 · Clases de centro (reglas de negocio §3) y medida de actividad de cada centro (reglas D4) ----------------------------
PRINCIPALES = ["TRIT", "MOLI", "FLOT", "EXPE"]
AUXILIARES = ["MANT", "ENER", "LABO", "ADMI"]
DIVISION_SOLAR = ["MONT", "GGSO"]
MEDIDA_DE_CENTRO = {"TRIT": "toneladas_tratadas", "MOLI": "toneladas_tratadas", "FLOT": "toneladas_tratadas",
                    "EXPE": "toneladas_concentrado"}
CUENTA_ENERGIA = "628"  # D4: la energía de los suministros; diccionario: el importe de energia es el apunte de la 628
CUENTA_EN_CURSO = "232"  # inmovilizado en curso: aparte del bruto (reglas de negocio §7, el cuadre del inmovilizado)

# --- 0.8 · Plan de cruces, copiado del diseño: lo que leen integracion-datos y transformacion-datos ------
MES = "primer día del mes"
PLAN_CRUCES = [
    {"partida": "elementos_pep", "se_une": "proyectos", "clave_partida": ["proyecto"], "clave_une": ["proyecto"],
     "cardinalidad": "N:1", "tipo_cruce": "left", "magnitudes_control": ["presupuesto"], "agregar_antes": None,
     "resultado": "dim_proyecto", "preguntas": [7, 11]},
    {"partida": "hechos_pedidos", "se_une": "hechos_sucesos_mantenimiento", "clave_partida": ["id_suceso"],
     "clave_une": ["id_suceso"], "cardinalidad": "N:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe_pedido", "importe_recibido", "importe_facturado"], "agregar_antes": None,
     "resultado": "clase D16 de cada pedido (tipo del suceso)", "preguntas": [5]},
    {"partida": "hechos_partidas", "se_une": "hechos_pedidos", "clave_partida": ["pedido"], "clave_une": ["pedido"],
     "cardinalidad": "N:1", "tipo_cruce": "left", "magnitudes_control": ["importe"], "agregar_antes": None,
     "resultado": "fecha de pedido (D17) y clase D16 de cada partida de pedido", "preguntas": [5, "cifra que mide valor"]},
    {"partida": "hechos_presupuesto", "se_une": "hechos_partidas", "clave_partida": ["centro_coste", "cuenta", "mes"],
     "clave_une": ["centro_coste", "cuenta", "mes"], "cardinalidad": "1:1", "tipo_cruce": "outer",
     "magnitudes_control": ["importe presupuesto", "importe real"],
     "agregar_antes": f"partidas de gasto con centro, sumadas por centro, cuenta y {MES} de fecha_contabilizacion; "
                      f"presupuesto con su mes formado de ejercicio y periodo",
     "resultado": "real y presupuesto por centro, cuenta y mes", "preguntas": [1, 2, 3, 4, 5, "cifra que mide valor"]},
    {"partida": "real y presupuesto por centro, cuenta y mes", "se_une": "dim_cuenta", "clave_partida": ["cuenta"],
     "clave_une": ["cuenta"], "cardinalidad": "N:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe presupuesto", "importe real"], "agregar_antes": None,
     "resultado": "comportamiento y naturaleza de cada cuenta (D4, D7)", "preguntas": [1, 5]},
    {"partida": "real y presupuesto por centro, cuenta y mes", "se_une": "dim_centro_coste",
     "clave_partida": ["centro_coste"], "clave_une": ["centro_coste"], "cardinalidad": "N:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe presupuesto", "importe real"], "agregar_antes": None,
     "resultado": "clase del centro (reglas de negocio §3) y centro de beneficio", "preguntas": [1, 2, 4, 5, 6, "cifra que mide valor"]},
    {"partida": "real y presupuesto por centro, cuenta y mes", "se_une": "hechos_actividad",
     "clave_partida": ["centro_de_medida", "mes"], "clave_une": ["centro_coste", "periodo"], "cardinalidad": "N:1",
     "tipo_cruce": "left", "magnitudes_control": ["importe presupuesto", "importe real"],
     "agregar_antes": "actividad filtrada a la medida de D4 de cada centro: tratadas en TRIT, MOLI y FLOT; concentrado "
                      "en EXPE, con 17.560 t de concentrado presupuestadas al año (CP-002, reglas 1.7); los "
                      "auxiliares toman las tratadas de TRIT",
     "resultado": "toneladas reales del mes para el presupuesto flexible", "preguntas": [1, 5]},
    {"partida": "hechos_consumos", "se_une": "hechos_partidas", "clave_partida": ["centro_coste", "periodo"],
     "clave_une": ["centro_coste", "mes"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe", "cantidad", "importe real"],
     "agregar_antes": f"partidas de la cuenta 602 de FLOT y MOLI, sumadas por centro y {MES}",
     "resultado": "kilos, precio estándar e importe real de reactivos y bolas", "preguntas": [5]},
    {"partida": "hechos_energia", "se_une": "hechos_partidas", "clave_partida": ["centro_coste", "periodo"],
     "clave_une": ["centro_coste", "mes"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["kwh", "importe", "importe real"],
     "agregar_antes": f"partidas de origen energía de la cuenta 628, sumadas por centro y {MES}",
     "resultado": "energía comprada frente a su partida", "preguntas": [5, 8]},
    {"partida": "hechos_presupuesto_mantenimiento", "se_une": "hechos_partidas", "clave_partida": ["mes", "clase"],
     "clave_une": ["mes", "clase"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe presupuesto", "importe real"],
     "agregar_antes": f"partidas de la 602 de MANT con su clase D16 (cruce 3), sumadas por {MES} y clase; el "
                      "presupuesto, solo en meses cerrados",
     "resultado": "real y presupuesto de mantenimiento por clase", "preguntas": [5]},
    {"partida": "hechos_presupuesto_mantenimiento", "se_une": "hechos_presupuesto", "clave_partida": ["mes"],
     "clave_une": ["mes"], "cardinalidad": "1:1", "tipo_cruce": "left", "magnitudes_control": ["importe"],
     "agregar_antes": "las tres clases sumadas por mes; el presupuesto, filtrado a MANT y 602",
     "resultado": "las tres partes suman el presupuesto (D16)", "preguntas": [5]},
    {"partida": "claves_reparto", "se_une": "hechos_partidas", "clave_partida": ["centro_emisor", "periodo"],
     "clave_une": ["centro_coste", "mes"], "cardinalidad": "N:1", "tipo_cruce": "left",
     "magnitudes_control": ["porcentaje", "cantidad", "real × porcentaje = real de los auxiliares"],
     "agregar_antes": f"real de gasto de los cuatro auxiliares, sumado por centro y {MES}",
     "resultado": "real de cada auxiliar repartido a cada principal (D5)", "preguntas": [6]},
    {"partida": "coste de los principales tras el reparto", "se_une": "hechos_actividad",
     "clave_partida": ["centro_coste", "mes"], "clave_une": ["centro_coste", "periodo"], "cardinalidad": "1:1",
     "tipo_cruce": "left", "magnitudes_control": ["coste tras el reparto"],
     "agregar_antes": "real propio de cada principal más lo recibido en el reparto, por centro y mes; actividad "
                      "filtrada a la medida de D4 de cada principal",
     "resultado": "coste por tonelada", "preguntas": [6]},
    {"partida": "hechos_amortizacion_contable", "se_une": "hechos_partidas", "clave_partida": ["activo", "periodo"],
     "clave_une": ["activo", "mes"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["dotacion", "importe real"],
     "agregar_antes": f"partidas de origen amortización de la cuenta 681, sumadas por activo y {MES}",
     "resultado": "registro frente a extracto", "preguntas": [10]},
    {"partida": "hechos_amortizacion_contable", "se_une": "hechos_mayor", "clave_partida": ["mes"],
     "clave_une": ["mes"], "cardinalidad": "1:1", "tipo_cruce": "left", "magnitudes_control": ["dotacion", "importe"],
     "agregar_antes": "dotación contable sumada por mes; mayor de origen amortización de la 681, sumado por mes",
     "resultado": "registro frente a la financiera", "preguntas": [10]},
    {"partida": "hechos_amortizacion_fiscal", "se_une": "hechos_amortizacion_contable",
     "clave_partida": ["activo", "anio"], "clave_une": ["activo", "anio"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["dotacion fiscal", "dotacion contable"],
     "agregar_antes": "dotación contable sumada por activo y año, de 2023 a 2025",
     "resultado": "diferencia contable y fiscal por clase", "preguntas": [10]},
    {"partida": "hechos_balance_inmovilizado", "se_une": "dim_activo", "clave_partida": ["periodo"],
     "clave_une": ["mes"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["inmovilizado_bruto", "amortizacion_acumulada", "inmovilizado_en_curso"],
     "agregar_antes": "activos sin la 232 vivos al último día de cada mes cerrado (Calendario): su coste y su "
                      "acumulada contable del mes, sumados por mes; las partidas de la 232 acumuladas a fin de mes",
     "resultado": "cuadre del inmovilizado", "preguntas": [9]},
    {"partida": "hechos_mayor", "se_une": "hechos_partidas", "clave_partida": ["cuenta", "mes"],
     "clave_une": ["cuenta", "mes"], "cardinalidad": "1:1", "tipo_cruce": "outer",
     "magnitudes_control": ["importe financiera", "importe analítica"],
     "agregar_antes": "las dos sumadas por cuenta y mes (el mayor, con su mes formado de ejercicio y periodo); el "
                      "veredicto de D14 se da por año y cuenta",
     "resultado": "conciliación de la financiera con la analítica (D14)", "preguntas": ["D14, previa de todas"]},
    {"partida": "elementos de inversión por fin de mes", "se_une": "hechos_partidas",
     "clave_partida": ["elemento_pep", "mes"], "clave_une": ["elemento_pep", "mes"], "cardinalidad": "1:1",
     "tipo_cruce": "left", "magnitudes_control": ["presupuesto", "importe real"],
     "agregar_antes": "elementos de dim_proyecto de tipo inversión por cada mes cerrado; partidas con elemento sin "
                      "las de liquidación, acumuladas por elemento a fin de mes",
     "resultado": "real acumulado de cada elemento", "preguntas": [7]},
    {"partida": "elementos de inversión por fin de mes", "se_une": "hechos_pedidos",
     "clave_partida": ["elemento_pep", "mes"], "clave_une": ["elemento_pep", "mes"], "cardinalidad": "1:1",
     "tipo_cruce": "left", "magnitudes_control": ["presupuesto", "comprometido"],
     "agregar_antes": "pedidos con elemento pedidos hasta fin de mes y sin recibir a esa fecha (pedido − recibido), "
                      "sumados por elemento y mes",
     "resultado": "comprometido de cada elemento a fin de mes", "preguntas": [7]},
    {"partida": "dim_centro_coste", "se_une": "real y presupuesto por centro, cuenta y mes",
     "clave_partida": ["centro_coste"], "clave_une": ["centro_coste"], "cardinalidad": "1:1", "tipo_cruce": "left",
     "magnitudes_control": ["importe presupuesto", "importe real"],
     "agregar_antes": "presupuesto y real de enero a octubre de 2026, sumados por centro",
     "resultado": "presupuesto y real acumulados de cada centro", "preguntas": [4]},
    {"partida": "dim_centro_coste", "se_une": "hechos_pedidos", "clave_partida": ["centro_coste"],
     "clave_une": ["centro_coste"], "cardinalidad": "1:1", "tipo_cruce": "left", "magnitudes_control": ["comprometido"],
     "agregar_antes": "comprometido de los pedidos abiertos a 31/10/2026, antiguos incluidos, sumado por centro",
     "resultado": "comprometido de cada centro", "preguntas": [4]},
    {"partida": "hechos_energia", "se_une": "hechos_actividad", "clave_partida": ["mes"], "clave_une": ["periodo"],
     "cardinalidad": "1:1", "tipo_cruce": "left", "magnitudes_control": ["kwh"],
     "agregar_antes": "kWh de los ocho centros sumados por mes, de abril a octubre de 2025 y de 2026; toneladas "
                      "tratadas de TRIT, las que entran en la planta (CP-001, reglas 1.7)",
     "resultado": "energía comprada por tonelada tratada", "preguntas": [8]},
]

# --- 0.9 · Cuestiones de negocio, con su pregunta y sus opciones; la medida la calcula el script ---------------------
# Una cuestión resuelta lleva su fecha en "resuelta" y deja de salir en pendientes. Las dos se resolvieron el
# 27/11/2026 (docs/negocio/cuestiones-pendientes.md; reglas 1.7).
CUESTIONES = [
    {"id": "CP-001", "resuelta": "2026-11-27", "tabla": "actividad", "columna": "cantidad",
     "pregunta": "¿Con las toneladas tratadas de qué centro se calcula la energía comprada por tonelada de la "
                 "fotovoltaica (pregunta 8)?",
     "opciones": ["trituración, las toneladas que entran en la planta, como D4 en los auxiliares",
                  "molienda", "flotación"]},
    {"id": "CP-002", "resuelta": "2026-11-27", "tabla": "actividad", "columna": "cantidad",
     "pregunta": "¿Qué actividad presupuestada se usa en expedición, cuya medida son las toneladas de concentrado, en "
                 "el presupuesto flexible (D4) y en el de 2027 (D7)?",
     "opciones": ["unas toneladas de concentrado presupuestadas que dé la dirección financiera",
                  "las toneladas tratadas de trituración, como los auxiliares",
                  "no flexibilizar expedición y explicar su desviación por su causa"]},
]
PENDIENTES = [c for c in CUESTIONES if not c.get("resuelta")]

# --- 0.10 · Teoría aplicada -------------------------------------------------------
TEORIA = [
    {"apartado": "granularidad", "por_que": "granularidad y cardinalidad: la cardinalidad sale del negocio, no de los datos; "
                                   "dos hechos de grano distinto no se cruzan fila a fila"},
    {"apartado": "cambio de nivel", "por_que": "subir de nivel es agregar: flujos se suman; niveles (saldos, leyes, "
                                         "precios) no; las sumas se cuadran antes y después"},
    {"apartado": "saldos y movimientos", "por_que": "saldos frente a movimientos: el balance y la acumulada son niveles; el real de un "
                                    "mes cerrado sin partidas es cero (reglas de negocio §5), el de un mes sin cerrar no consta"},
]


# =====================================================================================================================
# 1 · Funciones de comprobación
# =====================================================================================================================

def huella(ruta):
    """Huella SHA-256 de un fichero."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def ruta_tabla(tabla):
    """Ruta del Parquet corregido de una tabla."""
    return PROCESSED / f"{tabla}_corregido.parquet"


def comprobar_columnas(df, declaradas):
    """Columnas que el diseño nombra y faltan, y columnas de la tabla que el diseño no clasifica."""
    nombradas = [c for grupo in declaradas.values() for c in grupo]
    faltan = [c for c in nombradas if c not in df.columns]
    sin_clasificar = [c for c in df.columns if c not in nombradas]
    return {"faltan": faltan, "sin_clasificar": sin_clasificar}


def comprobar_grano(df, clave):
    """Unicidad de la clave de grano: filas que comparten clave y claves con algún vacío."""
    repetidas = int(df.duplicated(subset=clave, keep=False).sum())
    nulas = int(df[clave].isna().any(axis=1).sum())
    return {"clave_unica": repetidas == 0 and nulas == 0, "filas_repetidas": repetidas, "claves_nulas": nulas}


def tipo_columna(ruta, columna):
    """Tipo con que quedó escrita una columna en su Parquet (el de campos_salida de la corrección)."""
    return str(pq.read_schema(ruta).field(columna).type)


def fecha_de_mes(ejercicio, periodo):
    """Primer día del mes formado con el ejercicio y el periodo en texto; para si alguno no forma una fecha."""
    anio = pd.to_numeric(ejercicio, errors="coerce")
    mes = pd.to_numeric(periodo, errors="coerce")
    malos = anio.isna() | mes.isna() | ~mes.between(1, 12)
    if malos.any():
        raise ValueError(f"{int(malos.sum())} filas con ejercicio o periodo que no forman un mes")
    return pd.to_datetime(pd.DataFrame({"year": anio.astype(int), "month": mes.astype(int), "day": 1}))


def construir_calendario(desde, hasta, ultimo_cerrado):
    """Calendario por días, continuo, con año, mes, primer día del mes y la marca de mes cerrado (D8)."""
    fechas = pd.date_range(desde, hasta, freq="D")
    cal = pd.DataFrame({"fecha": fechas})
    cal["anio"] = cal["fecha"].dt.year
    cal["mes"] = cal["fecha"].dt.month
    cal["inicio_mes"] = cal["fecha"].dt.to_period("M").dt.start_time
    cal["mes_cerrado"] = cal["inicio_mes"] <= pd.Timestamp(f"{ultimo_cerrado}-01")
    return cal


def leer_aprobacion(texto):
    """Busca la línea de aprobación solo dentro del apartado «Decisiones de modelado»; sin ella, no hay aprobación."""
    seccion = re.search(r"^## (?:\d+\.\s*)?Decisiones de modelado\s*$(.*?)(?=^## |\Z)", texto, flags=re.M | re.S)
    linea = re.search(r"^Aprobado: sí · ([^·<>\n]+?) · (\d{4}-\d{2}-\d{2})\s*$", seccion.group(1), flags=re.M) \
        if seccion else None
    return {"aprobado": linea is not None, "fecha": linea.group(2) if linea else None,
            "quien": linea.group(1).strip() if linea else None}


def a_fecha(serie):
    """Pasa una columna de fecha del Parquet a Timestamp de pandas."""
    return pd.to_datetime(serie.astype("object"))


def activos_por_mes(activos, meses):
    """Pares activo-mes: vivos al último día del mes, antes del alta, después de la baja y en curso (la 232)."""
    definitivos = activos.loc[activos["cuenta"] != CUENTA_EN_CURSO]
    alta, baja = a_fecha(definitivos["fecha_alta"]), a_fecha(definitivos["fecha_baja"])
    r = {"pares": 0, "vivos": 0, "antes_del_alta": 0, "despues_de_la_baja": 0, "en_curso": 0}
    for mes in meses:
        fin = mes + pd.offsets.MonthEnd(0)
        dado_de_alta = alta <= fin
        de_baja = baja.notna() & (baja <= fin)
        r["vivos"] += int((dado_de_alta & ~de_baja).sum())
        r["antes_del_alta"] += int((~dado_de_alta).sum())
        r["despues_de_la_baja"] += int((dado_de_alta & de_baja).sum())
        r["en_curso"] += int((activos["cuenta"] == CUENTA_EN_CURSO).sum())
    r["pares"] = r["vivos"] + r["antes_del_alta"] + r["despues_de_la_baja"] + r["en_curso"]
    return r


def meses_sin_medida(actividad, medida_de_centro, meses):
    """Meses de cada centro sin fila de su medida de actividad o con un valor cero o negativo."""
    periodo = a_fecha(actividad["periodo"])
    r = {}
    for centro, medida in medida_de_centro.items():
        filas = actividad.loc[(actividad["centro_coste"] == centro) & (actividad["medida"] == medida)]
        validos = set(periodo.loc[filas.index][filas["cantidad"] > 0])
        r[centro] = int(sum(1 for m in meses if m not in validos))
    return r


def redondea(x):
    """Importe a dos decimales, como número."""
    return round(float(x), 2)


# =====================================================================================================================
# 2 · Comprobaciones sobre los datos
# =====================================================================================================================

def comprobar_tablas(datos):
    """Columnas, grano y filas de cada tabla."""
    salida, fallos = [], []
    for tabla, cfg in TABLAS.items():
        df = datos[tabla]
        cols = comprobar_columnas(df, {k: cfg[k] for k in ("claves", "medidas", "atributos")})
        grano = comprobar_grano(df, cfg["clave"])
        if cols["faltan"] or cols["sin_clasificar"]:
            fallos.append(f"{tabla}: columnas que faltan {cols['faltan']} o sin clasificar {cols['sin_clasificar']}")
        if not grano["clave_unica"]:
            fallos.append(f"{tabla}: clave de grano {cfg['clave']} con {grano['filas_repetidas']} filas repetidas y "
                          f"{grano['claves_nulas']} vacías")
        clave_modelo = ["elemento_pep"] if cfg["modelo"] == "dim_proyecto" else cfg["clave"]
        salida.append({"tabla": tabla, "fichero": str(ruta_tabla(tabla).relative_to(CASO)).replace("\\", "/"),
                       "nombre_modelo": cfg["modelo"], "tipo": cfg["tipo"], "grano": cfg["grano"],
                       "clave_grano": cfg["clave"], "clave_modelo": clave_modelo, "filas": len(df),
                       "columnas": len(df.columns), "claves": cfg["claves"], "medidas": cfg["medidas"],
                       "atributos": cfg["atributos"], **grano, **cols})
    return salida, fallos


def comprobar_unicas_extra(datos):
    """Otras claves que el diseño da por únicas."""
    salida, fallos = [], []
    for tabla, clave in UNICAS_EXTRA:
        g = comprobar_grano(datos[tabla], clave)
        salida.append({"tabla": tabla, "clave": clave, **g})
        if not g["clave_unica"]:
            fallos.append(f"{tabla}: la clave {clave} no es única")
    return salida, fallos


def comprobar_relaciones():
    """Tipo de la clave a los dos lados de cada relación."""
    salida, fallos = [], []
    for desde, col_d, hacia, col_h, card, procedencia, powerbi in RELACIONES:
        td, th = tipo_columna(ruta_tabla(desde), col_d), tipo_columna(ruta_tabla(hacia), col_h)
        salida.append({"desde": TABLAS[desde]["modelo"], "hacia": TABLAS[hacia]["modelo"], "tabla_desde": desde,
                       "tabla_hacia": hacia, "clave_desde": [col_d], "clave_hacia": [col_h],
                       "maestro": TABLAS[hacia]["modelo"], "cardinalidad": card, "procedencia": procedencia,
                       "power_bi": powerbi, "tipo_desde": td, "tipo_hacia": th, "mismo_tipo": td == th})
        if td != th:
            fallos.append(f"{desde}.{col_d} ({td}) y {hacia}.{col_h} ({th}) no tienen el mismo tipo")
    return salida, fallos


def comprobar_fechas(datos):
    """Rango de cada fecha, cómo se forma la del mes y cuántas caen fuera del calendario."""
    desde, hasta = pd.Timestamp(CALENDARIO["desde"]), pd.Timestamp(CALENDARIO["hasta"]) + pd.Timedelta(days=1)
    salida, fallos = {}, []
    for tabla, col, evento, gran, papel in FECHAS:
        df = datos[tabla]
        if col == "ejercicio+periodo":
            try:
                f = fecha_de_mes(df["ejercicio"], df["periodo"])
                forma = "primer día del mes formado con ejercicio y periodo, que llegan como texto"
            except ValueError as e:
                fallos.append(f"{tabla}: {e}")
                continue
        else:
            f = a_fecha(df[col])
            forma = "su propio día" if gran != "mes" else "su valor, que ya es el día 1 del mes"
        presentes = f.dropna()
        fuera = int(((presentes < desde) | (presentes >= hasta)).sum())
        no_dia_1 = int((presentes.dt.day != 1).sum()) if gran == "mes" else None
        if no_dia_1:
            fallos.append(f"{tabla}.{col}: {no_dia_1} fechas de un mes que no son el día 1")
        if papel != "atributo" and fuera:
            fallos.append(f"{tabla}.{col}: {fuera} fechas de una relación fuera del calendario")
        salida[f"{tabla}.{col}"] = {"evento": evento, "granularidad": gran, "papel": papel, "se_forma": forma,
                                    "min": presentes.min().date().isoformat() if len(presentes) else None,
                                    "max": presentes.max().date().isoformat() if len(presentes) else None,
                                    "vacias": int(f.isna().sum()), "fuera_del_calendario": fuera,
                                    "no_dia_1": no_dia_1}
    # el ejercicio y el periodo del extracto tienen que ser el mes de su fecha: D14 compara el mayor por mes
    ex = datos["extracto_sap"]
    fc = a_fecha(ex["fecha_contabilizacion"])
    distintas = int(((fc.dt.year.astype(str) != ex["ejercicio"]) | (fc.dt.month.astype(str) != ex["periodo"])).sum())
    if distintas:
        fallos.append(f"extracto_sap: {distintas} partidas con ejercicio o periodo distinto del de su fecha")
    return salida, distintas, fallos


def calendario_resumen(datos):
    """Rango del calendario y si el primer y el último periodo están completos."""
    fc = a_fecha(datos["extracto_sap"]["fecha_contabilizacion"])
    primer_mes = fc.min().to_period("M").start_time
    ultimo_mes_real = fc.max().to_period("M").start_time
    fin_cal = pd.Timestamp(CALENDARIO["hasta"]).to_period("M").start_time
    cal = construir_calendario(CALENDARIO["desde"], CALENDARIO["hasta"], CALENDARIO["ultimo_mes_cerrado"])
    return {"periodo": "día", "desde": CALENDARIO["desde"], "hasta": CALENDARIO["hasta"], "dias": len(cal),
            "meses": int(cal["inicio_mes"].nunique()), "meses_cerrados": int(cal.loc[cal["mes_cerrado"], "inicio_mes"].nunique()),
            "columnas": list(cal.columns),
            "primer_periodo_completo": bool(primer_mes == pd.Timestamp(CALENDARIO["alcance_desde"])),
            "ultimo_periodo_completo": bool(ultimo_mes_real == fin_cal),
            "ultimo_mes_con_real": ultimo_mes_real.date().isoformat(), "fichero": None}


# =====================================================================================================================
# 3 · Registro de exclusiones (población del análisis, §2): los recuentos salen del código
# =====================================================================================================================

def exclusiones(datos):
    """Cuenta cada clase de registro que sale de algún cálculo, con su importe."""
    ex, pr, pm = datos["extracto_sap"], datos["presupuesto"], datos["presupuesto_mantenimiento"]
    cu, ob, af, act = datos["cuentas"], datos["obras_solares"], datos["activos_fijos"], datos["actividad"]
    gasto_cuentas = set(cu.loc[cu["naturaleza"] == "gasto", "cuenta"])
    es_gasto = ex["centro_coste"].notna() & ex["cuenta"].isin(gasto_cuentas)
    fc = a_fecha(ex["fecha_contabilizacion"])
    cerrado = pd.Timestamp(CALENDARIO["ultimo_mes_cerrado"] + "-01") + pd.offsets.MonthEnd(0)
    meses = pd.date_range(CALENDARIO["alcance_desde"], CALENDARIO["ultimo_mes_cerrado"] + "-01", freq="MS")
    r = []

    # EX-01 · partidas fuera del alcance de la ficha (enero de 2023 a octubre de 2026)
    fuera = (fc < pd.Timestamp(CALENDARIO["alcance_desde"])) | (fc > cerrado)
    r.append({"id": "EX-01", "que_sale": "partidas fuera de enero de 2023 a octubre de 2026",
              "de_que_calculo": "todo el gasto (reglas de negocio §7, población)", "como_se_trata": "sale de todo cálculo",
              "por_que": "fuera del alcance (ficha §1.5)", "recuperable": "no: fuera del alcance del caso",
              "filas": int(fuera.sum()), "importe": redondea(ex.loc[fuera, "importe"].sum())})

    # EX-02 · meses sin cerrar: presupuesto de noviembre y diciembre de 2026
    abierto = (pr["ejercicio"] == "2026") & pr["periodo"].isin(["11", "12"])
    abierto_m = (pm["ejercicio"] == "2026") & pm["periodo"].isin(["11", "12"])
    r.append({"id": "EX-02", "que_sale": "presupuesto de noviembre y diciembre de 2026, meses sin cerrar",
              "de_que_calculo": "desviación, ejecución y disponible (preguntas 4 y 5; D8)",
              "como_se_trata": "sale de la desviación; entra en el cierre previsto (preguntas 1 y 2)",
              "por_que": "no tienen real: no son un gasto de cero ni una desviación del −100 % (reglas de negocio §5)",
              "recuperable": "sí: con el real de cada mes cuando se cierre",
              "filas": int(abierto.sum()), "importe": redondea(pr.loc[abierto, "importe"].sum()),
              "filas_presupuesto_mantenimiento": int(abierto_m.sum()),
              "importe_presupuesto_mantenimiento": redondea(pm.loc[abierto_m, "importe"].sum())})

    # EX-03 · partidas que no son gasto de un centro: van a su propio cálculo
    r.append({"id": "EX-03", "que_sale": "partidas sin centro o de una cuenta que no es de gasto",
              "de_que_calculo": "real de un centro: desviación, ejecución, disponible, reparto y coste por tonelada",
              "como_se_trata": "entran en su cálculo: elemento de proyecto (7 y 11), inmovilizado (9 y 10), coste "
                               "secundario e ingreso (D14)",
              "por_que": "la partida va a un solo objeto real (reglas de negocio §3); el gasto de un centro son sus partidas de "
                         "gasto (diccionario del origen, filtros de negocio)",
              "recuperable": "no se pierden: se usan en las preguntas 7, 9, 10 y 11 y en D14",
              "filas": int((~es_gasto).sum()), "importe": redondea(ex.loc[~es_gasto, "importe"].sum())})

    # EX-04 · partidas de gasto en un centro y cuenta sin presupuesto ese año (D10)
    anual = pr.groupby(["ejercicio", "centro_coste", "cuenta"])["importe"].sum()
    con_pres = set(anual[anual != 0].index)
    claves = list(zip(ex["ejercicio"], ex["centro_coste"], ex["cuenta"]))
    sin_pres = es_gasto & pd.Series([k not in con_pres for k in claves], index=ex.index)
    r.append({"id": "EX-04", "que_sale": "partidas de gasto en un centro y una cuenta sin presupuesto, o con "
                                         "presupuesto cero, ese año",
              "de_que_calculo": "desviación en porcentaje y umbral de D1",
              "como_se_trata": "punto de revisión de D10; siguen en la ejecución y en el disponible",
              "por_que": "sin presupuesto no hay porcentaje (D1, D10)",
              "recuperable": "con su responsable: si el presupuesto estaba en otro centro (D10)",
              "filas": int(sin_pres.sum()), "importe": redondea(ex.loc[sin_pres, "importe"].sum()),
              "combinaciones": int(len({k for k, s in zip(claves, sin_pres) if s}))})

    # EX-05 · centros que no son principales, en el coste por tonelada
    aux = es_gasto & ex["centro_coste"].isin(AUXILIARES)
    sol = es_gasto & ex["centro_coste"].isin(DIVISION_SOLAR)
    r.append({"id": "EX-05", "que_sale": "centros que no son principales",
              "de_que_calculo": "coste por tonelada (pregunta 6)",
              "como_se_trata": "los auxiliares entran por el reparto (D5); los de la división solar salen",
              "por_que": "el coste por tonelada es de los centros principales (reglas de negocio §7); la división solar no "
                         "entra en el reparto (reglas de negocio §3)",
              "recuperable": "auxiliares: sí, por el reparto; división solar: no, no es de la planta",
              "centros": len(AUXILIARES) + len(DIVISION_SOLAR), "filas": int((aux | sol).sum()),
              "filas_auxiliares": int(aux.sum()), "importe_auxiliares": redondea(ex.loc[aux, "importe"].sum()),
              "filas_division_solar": int(sol.sum()), "importe_division_solar": redondea(ex.loc[sol, "importe"].sum())})

    # EX-06 · meses sin toneladas en un centro principal
    sin_t = meses_sin_medida(act, MEDIDA_DE_CENTRO, list(meses))
    r.append({"id": "EX-06", "que_sale": "meses de un centro principal sin toneladas",
              "de_que_calculo": "coste por tonelada (pregunta 6)", "como_se_trata": "el mes sale del coste por tonelada",
              "por_que": "solo en meses con toneladas (reglas de negocio §7)", "recuperable": "con la actividad del mes de "
              "administración", "filas": int(sum(sin_t.values())), "por_centro": sin_t})

    # EX-07 · obras sin terminar
    sin_fin = ob["fecha_fin"].isna()
    r.append({"id": "EX-07", "que_sale": "obras sin terminar a 31/10/2026",
              "de_que_calculo": "margen directo y horas de más (preguntas 5 y 11)", "como_se_trata": "salen",
              "por_que": "solo las terminadas (reglas de negocio §7); fecha de fin, horas reales, costes y margen vacíos son "
                         "normales (reglas de negocio §5)", "recuperable": "sí: cuando terminen",
              "filas": int(sin_fin.sum()), "importe": redondea(ob.loc[sin_fin, "importe"].sum())})

    # EX-08 · partidas de liquidación con elemento de proyecto
    liq = (ex["origen"] == "liquidacion") & ex["elemento_pep"].notna()
    r.append({"id": "EX-08", "que_sale": "partidas de liquidación con elemento de proyecto",
              "de_que_calculo": "real de un elemento en la previsión a terminación (pregunta 7)", "como_se_trata": "salen",
              "por_que": "el real de un elemento son sus partidas sin las de liquidación (reglas de negocio §6)",
              "recuperable": "no se pierden: son el paso al activo y entran en el cuadre del inmovilizado (pregunta 9)",
              "filas": int(liq.sum()), "importe": redondea(ex.loc[liq, "importe"].sum())})

    # EX-09 · elementos de las obras solares en la previsión a terminación
    clientes = set(datos["proyectos"].loc[datos["proyectos"]["tipo"] == "clientes", "proyecto"])
    obras_el = datos["elementos_pep"]["proyecto"].isin(clientes)
    r.append({"id": "EX-09", "que_sale": "elementos de proyecto de las obras solares",
              "de_que_calculo": "previsión a terminación (pregunta 7)", "como_se_trata": "salen; se miden por su margen",
              "por_que": "las obras solares no entran (reglas de negocio §6)", "recuperable": "no se pierden: entran en la "
              "pregunta 11", "filas": int(obras_el.sum()),
              "importe": redondea(datos["elementos_pep"].loc[obras_el, "presupuesto"].sum())})

    # EX-10 · activos que no están vivos en cada mes; las bajas, en su mes
    v = activos_por_mes(af, list(meses))
    baja = a_fecha(af["fecha_baja"])
    bajas = int(((af["cuenta"] != CUENTA_EN_CURSO) & baja.notna() & (baja >= meses[0]) & (baja <= cerrado)).sum())
    r.append({"id": "EX-10", "que_sale": "pares activo y mes en que el activo no está vivo a fin de mes",
              "de_que_calculo": "cuadre del inmovilizado y amortización sobre gasto (preguntas 9 y 10)",
              "como_se_trata": "salen del bruto y de la acumulada de ese mes; la 232 va aparte, al inmovilizado en "
                               "curso; las bajas se dan en su mes",
              "por_que": "solo el vivo está en el balance (reglas de negocio §3 y §7); el saldo es a fin de mes (diccionario de "
                         "la organización, balance_inmovilizado)",
              "recuperable": "no aplica: ese mes no estaban en el balance", "filas": v["antes_del_alta"] +
              v["despues_de_la_baja"], **v, "bajas_en_el_periodo": bajas,
              "activos_en_curso": int((af["cuenta"] == CUENTA_EN_CURSO).sum())})
    return r


# =====================================================================================================================
# 4 · Medida de lo que cambia en cada cuestión pendiente
# =====================================================================================================================

def medir_pendientes(datos):
    """Mide cuánto cambia la respuesta según la opción de cada cuestión pendiente de negocio."""
    act, en, pr, cu = datos["actividad"], datos["energia"], datos["presupuesto"], datos["cuentas"]
    pa_, pe = a_fecha(act["periodo"]), a_fecha(en["periodo"])

    # CP-001 · kWh por tonelada de abril a octubre, 2025 y 2026, con las toneladas de cada centro
    def ventana(fechas, anio):
        return (fechas.dt.year == anio) & fechas.dt.month.between(4, 10)
    cp1 = {}
    for centro in ("TRIT", "MOLI", "FLOT"):
        tons = act["medida"].eq("toneladas_tratadas") & act["centro_coste"].eq(centro)
        kwh_t = {a: en.loc[ventana(pe, a), "kwh"].sum() / act.loc[tons & ventana(pa_, a), "cantidad"].sum()
                 for a in (2025, 2026)}
        cp1[centro] = {"kwh_t_2025": round(kwh_t[2025], 4), "kwh_t_2026": round(kwh_t[2026], 4),
                       "ahorro_kwh_t": round(kwh_t[2025] - kwh_t[2026], 4),
                       "variacion_pct": round((kwh_t[2026] / kwh_t[2025] - 1) * 100, 2)}

    # CP-002 · presupuesto de expedición en cuentas que se flexibilizan y distancia entre las dos medidas
    flex = set(cu.loc[(cu["naturaleza"] == "gasto") & (cu["comportamiento"] == "variable"), "cuenta"]) | {CUENTA_ENERGIA}
    cerrado = ~((pr["ejercicio"] == "2026") & pr["periodo"].isin(["11", "12"]))
    expe = pr.loc[(pr["centro_coste"] == "EXPE") & pr["cuenta"].isin(flex)]
    conc = act.loc[act["medida"].eq("toneladas_concentrado"), "cantidad"].sum()
    trat = act.loc[act["medida"].eq("toneladas_tratadas") & act["centro_coste"].eq("TRIT"), "cantidad"].sum()
    cp2 = {"cuentas_flexibilizables": sorted(flex), "cuentas_de_expedicion": sorted(set(expe["cuenta"])),
           "presupuesto_meses_cerrados": redondea(expe.loc[cerrado.loc[expe.index], "importe"].sum()),
           "presupuesto_2026_entero": redondea(expe.loc[expe["ejercicio"] == "2026", "importe"].sum()),
           "concentrado_entre_tratadas_pct": round(conc / trat * 100, 3)}

    medidas = {"CP-001": {"lo_que_cambia": "el ahorro de energía por tonelada de la pregunta 8", "medida": cp1},
               "CP-002": {"lo_que_cambia": "la parte de actividad y de eficiencia de la desviación de expedición "
                                           "(pregunta 5) y su presupuesto de 2027 (pregunta 1)", "medida": cp2}}
    return [{**p, **medidas[p["id"]]} for p in PENDIENTES]


# =====================================================================================================================
# 5 · Informe para la persona, generado del JSON
# =====================================================================================================================

def miles(x):
    """Número con punto de miles y coma decimal."""
    if isinstance(x, float):
        return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{x:,}".replace(",", ".")


def informe_md(r):
    """Genera informes/modelado-datos.md a partir del diccionario del JSON."""
    res = r["resultado"]
    L = ["# Modelado de datos de Coureval", "",
         f"**Estado: {res['estado']}.** {res['resumen']}", "", "## Fuente", "",
         f"- Diseño: `{r['diseno']}`. Aprobado: {'sí, ' + r['aprobado']['quien'] + ' el ' + r['aprobado']['fecha'] if r['aprobado']['aprobado'] else 'no'}.",
         f"- Tablas: las {len(r['tablas'])} de `data/processed/`, {miles(r['total_filas'])} filas en total.",
         f"- Ejecución: {r['fecha_ejecucion']}; datos a {r['fecha_datos']}; script `{r['script']}`.", "",
         "## Tablas y grano", "", "| Tabla | En el modelo | Tipo | Grano | Clave | Filas | Única |", "|---|---|---|---|---|---:|---|"]
    for t in r["tablas"]:
        L.append(f"| {t['tabla']} | {t['nombre_modelo']} | {t['tipo']} | {t['grano']} | {', '.join(t['clave_grano'])} | "
                 f"{miles(t['filas'])} | {'sí' if t['clave_unica'] else 'NO'} |")
    L += ["", "Otras claves únicas:", ""]
    L += [f"- {e['tabla']}: {', '.join(e['clave'])}, {'única' if e['clave_unica'] else 'NO única'}."
          for e in r["claves_unicas_extra"]]
    L += ["", "## Relaciones", "", "| Desde | Hacia | Clave | Cardinalidad | Power BI | Mismo tipo |",
          "|---|---|---|---|---|---|"]
    for x in r["relaciones"]:
        L.append(f"| {x['desde']} | {x['hacia']} | {x['clave_desde'][0]} → {x['clave_hacia'][0]} | {x['cardinalidad']} | "
                 f"{x['power_bi']} | {'sí' if x['mismo_tipo'] else 'NO'} |")
    c = r["calendario"]
    L += ["", "## Fechas y calendario", "",
          f"El Calendario va por días del {c['desde']} al {c['hasta']}: {miles(c['dias'])} días, {c['meses']} meses, "
          f"{c['meses_cerrados']} cerrados. El último mes con real es {c['ultimo_mes_con_real']}, así que el último "
          f"periodo del calendario {'está' if c['ultimo_periodo_completo'] else 'no está'} completo. "
          f"{'Se construyó.' if c['fichero'] else 'No se construye hasta que se apruebe el diseño.'}", "",
          "| Fecha | Papel | Desde | Hasta | Vacías | Fuera del calendario |", "|---|---|---|---|---:|---:|"]
    for k, f in r["fechas"].items():
        L.append(f"| {k} | {f['papel']} | {f['min']} | {f['max']} | {miles(f['vacias'])} | {miles(f['fuera_del_calendario'])} |")
    L += ["", f"Partidas cuyo ejercicio y periodo no son el mes de su fecha: {r['extracto_mes_distinto']}.", "",
          "## Registro de exclusiones", "", "| Id | Qué sale | De qué cálculo | Filas | Importe | Recuperable |",
          "|---|---|---|---:|---:|---|"]
    for e in r["exclusiones"]:
        imp = miles(e["importe"]) if "importe" in e else "—"
        L.append(f"| {e['id']} | {e['que_sale']} | {e['de_que_calculo']} | {miles(e['filas'])} | {imp} | {e['recuperable']} |")
    L += ["", "## Plan de cruces", "", f"Forma de entrega: {r['forma_entrega']}. {r['quien_cruza']}", "",
          "| Orden | Partida | Se une | Clave | Cardinalidad | Tipo |", "|---:|---|---|---|---|---|"]
    for p in r["plan_cruces"]:
        L.append(f"| {p['orden']} | {p['partida']} | {p['se_une']} | {', '.join(p['clave_partida'])} → "
                 f"{', '.join(p['clave_une'])} | {p['cardinalidad']} | {p['tipo_cruce']} |")
    L += ["", "## Decisiones pendientes", ""]
    for p in r["pendientes"]:
        L.append(f"- **{p['id']}.** {p['pregunta']} Cambia {p['lo_que_cambia']}. Medida: `{json.dumps(p['medida'], ensure_ascii=False)}`.")
    L += ["", "## Datos personales", "", r["datos_personales"]["texto"], "", "## Límites", ""]
    L += [f"- {x}" for x in r["limites"]]
    if res["fallos"]:
        L += ["", "## Fallos", ""] + [f"- {x}" for x in res["fallos"]]
    return "\n".join(L) + "\n"


# =====================================================================================================================
# 6 · Ejecución
# =====================================================================================================================

def escribir(r):
    """Escribe el JSON y el informe generado de él."""
    RUTA_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    RUTA_MD.write_text(informe_md(r), encoding="utf-8")


def main():
    """Comprueba el diseño, lee la aprobación y deja el JSON y el informe."""
    inicio = time.perf_counter()
    correccion = json.loads(RUTA_CORRECCION.read_text(encoding="utf-8"))
    salidas = {s["tabla"]: s for s in correccion["salidas"]}
    antes = {t: huella(ruta_tabla(t)) for t in TABLAS}
    fallos = [f"{t}: su huella no es la de la corrección" for t in TABLAS if antes[t] != salidas[t]["sha256"]]
    if correccion["resultado"]["estado"] not in ("OK", "AVISO"):
        fallos.append(f"la corrección está en {correccion['resultado']['estado']}")

    # 6.1 · Lectura y comprobaciones
    datos = {t: pd.read_parquet(ruta_tabla(t)) for t in TABLAS}
    tablas, f1 = comprobar_tablas(datos)
    extra, f2 = comprobar_unicas_extra(datos)
    relaciones, f3 = comprobar_relaciones()
    fechas, mes_distinto, f4 = comprobar_fechas(datos)
    fallos += f1 + f2 + f3 + f4
    calendario = calendario_resumen(datos)
    excl = exclusiones(datos)
    pendientes = medir_pendientes(datos)
    aprobado = leer_aprobacion(RUTA_DISENO.read_text(encoding="utf-8")) if RUTA_DISENO.exists() else \
        {"aprobado": False, "fecha": None, "quien": None}
    if not RUTA_DISENO.exists():
        fallos.append("no existe docs/modelo/modelo-datos.md")

    # 6.2 · Calendario: solo con el diseño aprobado y sin fallos
    if aprobado["aprobado"] and not fallos:
        construir_calendario(CALENDARIO["desde"], CALENDARIO["hasta"], CALENDARIO["ultimo_mes_cerrado"]) \
            .to_parquet(RUTA_CALENDARIO, index=False)
        calendario["fichero"] = str(RUTA_CALENDARIO.relative_to(CASO)).replace("\\", "/")

    # 6.3 · Huellas al final y estado
    despues = {t: huella(ruta_tabla(t)) for t in TABLAS}
    iguales = all(antes[t] == despues[t] == salidas[t]["sha256"] for t in TABLAS)
    if not iguales:
        fallos.append("las huellas de data/processed/ cambiaron durante la ejecución")
    if fallos:
        estado, riesgo = "ERROR", "alto"
    elif not aprobado["aprobado"]:
        estado, riesgo = "PARADO", "medio"
    else:
        estado, riesgo = ("AVISO", "medio") if pendientes else ("OK", "bajo")
    siguiente = {"ERROR": "revisar los fallos del diseño frente a los datos con modelado-datos",
                 "PARADO": "aprobación del diseño por la persona responsable y respuesta a "
                           + " y ".join(p["id"] for p in pendientes) + "; después, las reglas de transformación",
                 "AVISO": "reglas de transformación; " + " y ".join(p["id"] for p in pendientes) + " siguen abiertas",
                 "OK": "reglas de transformación y transformacion-datos con este plan de cruces"}[estado]
    filas_total = sum(t["filas"] for t in tablas)
    unicas = sum(t["clave_unica"] for t in tablas)
    proteccion = RUTA_PROTECCION.exists()
    artefactos = ["informes/modelado-datos.json", "informes/modelado-datos.md"] + \
        ([calendario["fichero"]] if calendario["fichero"] else [])
    r = {
        "metodo": METODO, "version_metodo": VERSION_METODO, "script": "scripts/04_modelado_datos.py",
        "fecha_datos": FECHA_DATOS, "fecha_ejecucion": dt.datetime.now().isoformat(timespec="seconds"),
        "entradas": [{"ruta": s["ruta"], "sha256": antes[s["tabla"]], "filas": len(datos[s["tabla"]]),
                      "columnas": len(datos[s["tabla"]].columns)} for s in correccion["salidas"]],
        "resultado": {"estado": estado, "riesgo": riesgo,
                      "resumen": f"{len(tablas)} tablas con {filas_total} filas; {unicas} claves de grano únicas de "
                                 f"{len(tablas)}; {len(relaciones)} relaciones, {len(PLAN_CRUCES)} cruces en el plan y "
                                 f"{len(pendientes)} cuestiones de negocio abiertas. "
                                 + ("Falta la aprobación del diseño." if not aprobado["aprobado"] else ""),
                      "artefactos": artefactos, "siguiente": siguiente, "fallos": fallos},
        "pendientes": pendientes,
        "entorno": {"python": Path(sys.executable).name, "version_python": platform.python_version(),
                    "pandas": pd.__version__, "pyarrow": pyarrow.__version__},
        "diseno": "docs/modelo/modelo-datos.md", "aprobado": aprobado,
        "total_filas": filas_total, "tablas": tablas, "claves_unicas_extra": extra, "relaciones": relaciones,
        "fechas": fechas, "extracto_mes_distinto": mes_distinto,
        "presupuesto_ejercicios": sorted(datos["presupuesto"]["ejercicio"].unique().tolist()),
        "calendario": calendario, "forma_entrega": "tablas_separadas",
        "quien_cruza": "integracion-datos no cruza nada antes: cada cruce del plan lo hace transformacion-datos con los "
                       "controles de integracion-datos, porque casi todos necesitan antes una variable (el mes, la "
                       "clase D16, la medida de D4) o una agregación al grano común.",
        "plan_cruces": [{"orden": i, **p} for i, p in enumerate(PLAN_CRUCES, start=1)],
        "exclusiones": excl, "teoria_aplicada": TEORIA,
        "datos_personales": {"proteccion_existe": proteccion,
                             "texto": "No existe docs/fuentes/proteccion-datos.json: los datos no pasaron "
                                      "por la protección porque no hay datos personales (reglas de negocio §9). Clientes, "
                                      "proveedores y comerciales llegan con código y los responsables, por su cargo. "
                                      "Este paso no usa ni deja ninguna columna de datos personales; el código de "
                                      "comercial queda como atributo y no se presentan resultados por comercial."},
        "limites": ["El script comprueba el grano y los tipos de las claves; si las claves casan entre tablas lo mide "
                    "integracion-datos (o la transformación con sus controles) con el plan aprobado.",
                    "En pandas, a diferencia de SQL, las claves vacías se emparejan entre sí al cruzar: cada cruce del "
                    "plan con claves vacías en la partida (pedido, suceso, elemento) las deja sin pareja a propósito; "
                    "ningún maestro tiene claves vacías.",
                    "Un maestro que cambia con el tiempo se modela con la versión que hay: el estado de los proyectos "
                    "y de los pedidos solo consta a 31/10/2026.",
                    "Las medidas de CP-001 y CP-002 sirven para decidir; no son las respuestas de las preguntas."],
        "huellas_iguales_al_final": iguales,
        "duracion_segundos": round(time.perf_counter() - inicio, 2),
    }
    escribir(r)
    print(f"{Path(sys.executable).name}\nestado {estado}; {unicas}/{len(tablas)} claves únicas; {filas_total} filas; "
          f"huellas iguales: {iguales}; {r['duracion_segundos']} s")
    for x in fallos:
        print("FALLO:", x)
    return 1 if estado == "ERROR" else 0


if __name__ == "__main__":
    sys.exit(main())
