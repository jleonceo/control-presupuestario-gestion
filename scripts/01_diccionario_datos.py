"""Diccionario de datos del origen de Coureval.

Lee las veintidós tablas de data/raw/ sin tocarlas, perfila cada columna, la compara con el diccionario de la
organización (data/raw/diccionario.md), con el manifiesto y con el schema.ini, y escribe:
- docs/fuentes/diccionario-datos-origen.json, para calidad-datos;
- docs/fuentes/diccionario-datos-origen.md, generado del JSON en la misma ejecución.

No corrige, no renombra, no imputa y no cruza tablas. Se ejecuta así:
    PYTHONUTF8=1 <python del entorno control_presupuestario> -W error scripts/01_diccionario_datos.py
No depende de la salida de ningún otro script.
"""

import csv
import hashlib
import io
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

# =====================================================================================================================
# 0 · Configuración del caso
# =====================================================================================================================

# --- 0.1 · Rutas y fechas: todo desde la carpeta del caso, para que funcione lo lance quien lo lance ----------------
CASO = Path(__file__).resolve().parents[1]
RAW = CASO / "data" / "raw"
SALIDA_JSON = CASO / "docs" / "fuentes" / "diccionario-datos-origen.json"
SALIDA_MD = CASO / "docs" / "fuentes" / "diccionario-datos-origen.md"
PROTECCION = CASO / "docs" / "fuentes" / "proteccion-datos.json"
METODO = "diccionario-datos"
VERSION_METODO = "20/11/2026"
DICCIONARIO_ORG = RAW / "diccionario.md"
MANIFIESTO = RAW / "manifest.json"
SCHEMA_INI = RAW / "schema.ini"
FECHA_DATOS = "2026-10-31"  # reglas de negocio §5: fecha de referencia, último día del mes que se cierra
DOC = "data/raw/diccionario.md"

# --- 0.2 · Parámetros del método: se escriben en el JSON con su origen ------------------------------
PARAMETROS = {
    "codificaciones": ["utf-8", "utf-8-sig", "cp1252", "latin-1"],
    "filas_cabecera_excel": 20,
    "max_lista_valores": 15,
    "rara_pct": 2.5,
    "rara_min_apariciones": 5,
    "apertura_bases_de_datos": "solo lectura",
    "zip_no_se_abren": ["código", "pickle", "joblib", "otro ZIP"],
}

# --- 0.3 · Las tablas, en el orden de uso de los datos necesarios §2: maestros, hechos, activos -----------------------
TABLAS = [
    "centros_coste", "cuentas", "clientes", "proveedores", "comerciales", "proyectos", "elementos_pep",
    "proyecto_flujos", "activos_fijos", "extracto_sap", "presupuesto", "presupuesto_mantenimiento", "pedidos",
    "actividad", "consumos", "energia", "claves_reparto", "sucesos_mantenimiento", "obras_solares",
    "amortizaciones", "balance_inmovilizado", "mayor_contable",
]

# --- 0.4 · Meses esperados: 46 cerrados (reglas de negocio §5 y D8); el presupuesto llega a diciembre de 2026 (reglas de negocio §5) ------
MESES_CERRADOS = [f"{a}-{m:02d}-01" for a in range(2023, 2027) for m in range(1, 13) if (a, m) <= (2026, 10)]
MESES_PRESUPUESTO = [(a, m) for a in range(2023, 2027) for m in range(1, 13)]

# --- 0.5 · Qué es una fila, clave de negocio y rejilla esperada de cada tabla ----------------------------------------
# «fila» describe el grano medido en el reconocimiento (sección 2); la unicidad se vuelve a medir aquí.
# «rejilla» dice qué filas tienen que existir en una tabla por periodo: si falta alguna, el script lo cuenta.
# «entidad» marca las tablas cuya fila es una cosa y no un periodo: ahí la fila que falta no aplica.
TABLA_CFG = {
    "centros_coste": {"fila": "un centro de coste", "entidad": True},
    "cuentas": {"fila": "una cuenta del plan contable, más la de coste secundario de las horas de montaje", "entidad": True},
    "clientes": {"fila": "un cliente de la división solar", "entidad": True},
    "proveedores": {"fila": "un proveedor", "entidad": True},
    "comerciales": {"fila": "un comercial de la división solar", "entidad": True},
    "proyectos": {"fila": "un proyecto: tres de inversión y uno de obras por año", "entidad": True},
    "elementos_pep": {"fila": "un elemento de proyecto; cada obra solar es uno", "entidad": True},
    "proyecto_flujos": {"fila": "un año de la vida del proyecto propuesto", "entidad": False,
                        "rejilla": ("anio", [str(i) for i in range(11)], [])},
    "activos_fijos": {"fila": "un activo del registro", "entidad": True},
    "extracto_sap": {"fila": "una partida: una posición de un documento", "entidad": False,
                     "clave_negocio": ["documento", "posicion"]},
    "presupuesto": {"fila": "un centro, una cuenta y un mes de presupuesto", "entidad": False,
                    "clave_negocio": ["ejercicio", "periodo", "centro_coste", "cuenta"]},
    "presupuesto_mantenimiento": {"fila": "un mes y una clase del presupuesto de repuestos de mantenimiento",
                                  "entidad": False, "clave_negocio": ["ejercicio", "periodo", "clase"],
                                  "rejilla": ("ejercicio_periodo", [f"{a}-{m}" for a, m in MESES_PRESUPUESTO], ["clase"])},
    "pedidos": {"fila": "un pedido de compra, con lo recibido y lo facturado a 31/10/2026", "entidad": True},
    "actividad": {"fila": "un centro, una medida y un mes", "entidad": False,
                  "clave_negocio": ["periodo", "centro_coste", "medida"],
                  "rejilla": ("periodo", MESES_CERRADOS, ["centro_coste", "medida"])},
    "consumos": {"fila": "un centro, un material y un mes", "entidad": False,
                 "clave_negocio": ["periodo", "centro_coste", "material"],
                 "rejilla": ("periodo", MESES_CERRADOS, ["centro_coste", "material"])},
    "energia": {"fila": "un centro de la planta y un mes", "entidad": False, "clave_negocio": ["periodo", "centro_coste"],
                "rejilla": ("periodo", MESES_CERRADOS, ["centro_coste"])},
    "claves_reparto": {"fila": "un centro auxiliar, un centro principal y un mes", "entidad": False,
                       "clave_negocio": ["periodo", "centro_emisor", "centro_receptor"],
                       "rejilla": ("periodo", MESES_CERRADOS, ["centro_emisor", "centro_receptor"])},
    "sucesos_mantenimiento": {"fila": "una parada de un equipo", "entidad": True,
                              "clave_negocio": ["activo", "fecha_inicio"]},
    "obras_solares": {"fila": "una obra solar", "entidad": True, "clave_negocio": ["elemento_pep"]},
    "amortizaciones": {"fila": "un activo y un mes (área 1, contable) o un año (área 15, fiscal)", "entidad": False,
                       "clave_negocio": ["activo", "periodo", "area_amortizacion"]},
    "balance_inmovilizado": {"fila": "un mes", "entidad": False, "rejilla": ("periodo", MESES_CERRADOS, [])},
    "mayor_contable": {"fila": "una cuenta, un mes y un origen de la contabilidad financiera", "entidad": False,
                       "clave_negocio": ["ejercicio", "periodo", "cuenta", "origen"]},
}

# --- 0.6 · Relaciones supuestas: claves que apuntan a otra tabla sin estar declaradas en el diccionario ------------
SUPUESTAS = {
    "extracto_sap": [("pedido_venta", "obras_solares.pedido_venta", "mismo código PV en las dos tablas"),
                     ("centro_beneficio", "centros_coste.centro_beneficio", "mismos dos valores"),
                     ("id_origen", "la tabla que nombra «origen»", "el diccionario lo dice en texto, sin relación")],
    "obras_solares": [("pedido_venta", "extracto_sap.pedido_venta", "mismo código PV en las dos tablas")],
    "pedidos": [("id_suceso", "sucesos_mantenimiento.id_suceso", "el diccionario lo dice en texto; 0 no es un suceso")],
    "mayor_contable": [("cuenta", "cuentas.cuenta", "el diccionario no declara la relación")],
}

# --- 0.7 · Rol de cada columna y lo que el caso sabe de ella ---------------------------------------------------------
# El significado se toma del diccionario de la organización (declarado). Aquí va solo lo que el caso añade:
# el rol, el dominio documentado, qué significa el cero y la fila que falta de cada magnitud, con su procedencia.
R = "reglas de negocio"
ROLES = {
    "centros_coste": "centro_coste:identificador nombre:texto_libre valido_desde:fecha valido_hasta:fecha "
                     "responsable:texto_libre area_funcional:categorica categoria:categorica tipo_funcion:categorica "
                     "nodo_jerarquia:categorica centro_beneficio:categorica personas:magnitud metros_cuadrados:magnitud",
    "cuentas": "cuenta:identificador nombre:texto_libre grupo_pgc:codigo naturaleza:categorica comportamiento:categorica",
    "clientes": "cliente:identificador tipo_cliente:categorica fecha_alta:fecha",
    "proveedores": "proveedor:identificador nombre:texto_libre categoria:categorica",
    "comerciales": "comercial:identificador centro_coste:clave fecha_alta:fecha",
    "proyectos": "proyecto:identificador nombre:texto_libre tipo:categorica estado:categorica importe_aprobado:magnitud "
                 "fecha_inicio:fecha fecha_fin_prevista:fecha fecha_fin_real:fecha",
    "elementos_pep": "elemento_pep:identificador proyecto:clave nombre:texto_libre presupuesto:magnitud",
    "proyecto_flujos": "proyecto:clave anio:codigo flujo:magnitud",
    "activos_fijos": "activo:identificador sociedad:categorica clase_activo:categorica centro_coste:clave "
                     "descripcion:texto_libre renglon_fiscal:categorica cuenta:clave fecha_alta:fecha coste:magnitud "
                     "vida_util_anios:magnitud coef_fiscal_max:magnitud acumulada_inicial:magnitud "
                     "acumulada_fiscal_inicial:magnitud fecha_baja:fecha",
    "extracto_sap": "id_apunte:identificador sociedad:categorica area_costes:categorica ejercicio:codigo periodo:codigo "
                    "documento:identificador posicion:identificador fecha_contabilizacion:fecha cuenta:clave "
                    "centro_coste:clave centro_beneficio:categorica elemento_pep:clave proyecto:clave activo:clave "
                    "pedido:clave pedido_venta:clave texto:texto_libre importe:magnitud moneda:categorica "
                    "origen:categorica id_origen:clave",
    "presupuesto": "id_presupuesto:identificador categoria_plan:categorica ejercicio:codigo periodo:codigo "
                   "centro_coste:clave cuenta:clave importe:magnitud",
    "presupuesto_mantenimiento": "id_presupuesto_mant:identificador ejercicio:codigo periodo:codigo centro_coste:clave "
                                 "cuenta:clave clase:categorica importe:magnitud",
    "pedidos": "pedido:identificador fecha_pedido:fecha proveedor:clave centro_coste:clave elemento_pep:clave "
               "activo:clave id_suceso:clave cuenta:clave importe_pedido:magnitud importe_recibido:magnitud "
               "importe_facturado:magnitud fecha_recepcion:fecha fecha_factura:fecha estado:categorica",
    "actividad": "id_actividad:identificador periodo:fecha centro_coste:clave medida:categorica cantidad:magnitud",
    "consumos": "id_consumo:identificador periodo:fecha centro_coste:clave material:categorica unidad:categorica "
                "cantidad:magnitud importe:magnitud precio_estandar:magnitud",
    "energia": "id_energia:identificador periodo:fecha centro_coste:clave kwh:magnitud precio_kwh:magnitud "
               "importe:magnitud",
    "claves_reparto": "id_clave:identificador periodo:fecha centro_emisor:clave centro_receptor:clave base:categorica "
                      "cantidad:magnitud porcentaje:magnitud",
    "sucesos_mantenimiento": "id_suceso:identificador fecha_inicio:fecha activo:clave centro_coste:clave "
                             "tipo:categorica horas_paradas:magnitud familia_pieza:categorica coste_repuesto:magnitud "
                             "t_dia_equipo:magnitud perdida_produccion:magnitud",
    "obras_solares": "id_obra:identificador elemento_pep:clave pedido_venta:clave cliente:clave comercial:clave "
                     "fecha_venta:fecha fecha_inicio:fecha fecha_fin:fecha paneles:magnitud w_panel:magnitud "
                     "kw:magnitud precio_kw:magnitud descuento:magnitud importe:magnitud dias:magnitud "
                     "operarios:magnitud horas_presupuestadas:magnitud horas_reales:magnitud coste_hora:magnitud "
                     "coste_mano_obra:magnitud coste_materiales:magnitud margen_directo:magnitud",
    "amortizaciones": "id_amortizacion:identificador activo:clave periodo:fecha area_amortizacion:codigo "
                      "dotacion:magnitud acumulada:magnitud",
    "balance_inmovilizado": "periodo:fecha inmovilizado_bruto:magnitud amortizacion_acumulada:magnitud "
                            "inmovilizado_en_curso:magnitud",
    "mayor_contable": "id_mayor:identificador sociedad:categorica ejercicio:codigo periodo:codigo cuenta:clave "
                      "origen:categorica texto:texto_libre importe:magnitud",
}

# Lo que el caso sabe de cada columna, además del diccionario de la organización.
# «dominio»: valores documentados (genera una comprobación). «cero» y «sin_fila»: (texto, procedencia).
# Un «cero» con «condicion» se mide: si los ceros son exactamente las filas de la condición, queda explicado.
SIN_FILA_PARTIDA = ("en un mes cerrado, un centro y una cuenta sin partidas tienen un real de cero; noviembre y "
                    "diciembre de 2026 no tienen real porque están sin cerrar", f"{R} §5")
COLUMNAS = {
    "centros_coste": {
        "area_funcional": {"dominio": ["producción", "administración", "ventas y distribución"]},
        "categoria": {"dominio": ["producción", "administración", "ventas"]},
        "tipo_funcion": {"dominio": ["operativo", "de apoyo", "auxiliar"]},
        "nodo_jerarquia": {"raras_explicadas": ("cada nodo agrupa una clase de centro de las reglas de negocio §3 (principales, "
                                                "auxiliares y los dos de la división solar); por encima del centro "
                                                "solo cuenta el centro de beneficio", f"{R} §3 y §4")},
        "centro_beneficio": {"dominio": ["PLANTA", "SOLAR"]},
        "personas": {"nota": ("base de reparto de administración", f"{R} D5")},
        "metros_cuadrados": {"cero": ("el centro no recibe reparto del laboratorio", "declarado"),
                             "nota": ("base de reparto del laboratorio", f"{R} D5")},
    },
    "cuentas": {
        "naturaleza": {"dominio": ["gasto", "ingreso", "balance", "coste secundario"]},
        "comportamiento": {"dominio": ["fijo", "variable", "semivariable", "mixto"],
                           "nota": ("criterio de gestión de la empresa; viene en los datos", f"{R} §4")},
    },
    "clientes": {"tipo_cliente": {"dominio": ["particular", "empresa"]}},
    "proyectos": {
        "tipo": {"dominio": ["inversión", "clientes"]},
        "estado": {"dominio": ["creado", "liberado", "completo"],
                   "nota": ("solo a la fecha de referencia; un proyecto no vuelve a un estado anterior", f"{R} §3")},
        "importe_aprobado": {"nota": ("el techo de toda la inversión, no lo gastado en el año", f"{R} §6")},
        "fecha_inicio": {"nota": ("el proyecto propuesto empieza en 2027: es su vida entera, no un error", f"{R} §5")},
    },
    "elementos_pep": {"presupuesto": {"nota": ("presupuesto para toda la vida del elemento", f"{R} §6")}},
    "proyecto_flujos": {"flujo": {"nota": ("años 0 a 10 del proyecto propuesto: su vida entera", f"{R} §5")}},
    "activos_fijos": {
        "sociedad": {"dominio": ["CV01"]},
        "clase_activo": {"dominio": ["edificios industriales", "maquinaria general", "molinos", "resto de instalaciones",
                                     "transporte externo", "equipos informáticos", "inmovilizado en curso"]},
        "vida_util_anios": {"cero": ("inmovilizado en curso, que no se amortiza", "declarado")},
        "coef_fiscal_max": {"cero": ("inmovilizado en curso, que no se amortiza", "declarado")},
        "acumulada_inicial": {"cero": ("el alta es posterior al 31/12/2022", "declarado")},
        "acumulada_fiscal_inicial": {"cero": {"texto": "el alta es posterior al 31/12/2022: no había amortización "
                                                       "fiscal acumulada a esa fecha",
                                              "condicion": lambda d: d["fecha_alta"] > "2022-12-31"}},
        "fecha_baja": {"nota": ("vacía si el activo sigue vivo: vacío normal", f"{R} §5")},
    },
    "extracto_sap": {
        "sociedad": {"dominio": ["CV01"]},
        "area_costes": {"dominio": ["CV00"]},
        "centro_beneficio": {"dominio": ["PLANTA", "SOLAR"]},
        "moneda": {"dominio": ["EUR"], "nota": ("todos los importes en euros, sin IVA", f"{R} §6")},
        "origen": {"dominio": ["pedido", "energia", "gasto_fijo", "obra", "horas", "amortizacion", "liquidacion",
                               "baja"]},
        "importe": {"sin_fila": SIN_FILA_PARTIDA,
                    "nota": ("positivo al debe y negativo al haber; un ingreso es negativo", "declarado (README)")},
        "fecha_contabilizacion": {"nota": ("en el gasto, la de la entrada de mercancías", f"{R} §5")},
    },
    "presupuesto": {
        "categoria_plan": {"dominio": ["PLAN1"], "nota": ("solo la versión inicial de cada año", f"{R} §6")},
        "importe": {"cero": ("presupuesto cero: se trata igual que sin presupuesto, punto de revisión", f"{R} D10"),
                    "sin_fila": ("sin presupuesto en ese centro y cuenta: punto de revisión, no error ni ahorro",
                                 f"{R} D10")},
    },
    "presupuesto_mantenimiento": {
        "clase": {"dominio": ["correctivo", "preventivo", "resto"]},
        "importe": {"nota": ("preventivo 42 %, correctivo 35 % y resto lo que queda", f"{R} D16")},
    },
    "pedidos": {
        "estado": {"dominio": ["abierto", "recibido", "facturado"]},
        "id_suceso": {"nota": ("0 es el código de un pedido que no es repuesto", "declarado")},
        "importe_recibido": {"cero": {"texto": "el pedido no ha recibido nada a 31/10/2026",
                                      "condicion": lambda d: d["fecha_recepcion"] == ""},
                             "nota": ("es el coste real: el coste nace con la entrada de mercancías", f"{R} §5 y D2")},
        "importe_facturado": {"cero": {"texto": "no ha llegado la factura a 31/10/2026",
                                       "condicion": lambda d: d["fecha_factura"] == ""},
                              "nota": ("la factura no mueve el coste", f"{R} §5")},
        "fecha_recepcion": {"nota": ("vacía si el pedido no se ha recibido: vacío normal", f"{R} §5")},
    },
    "actividad": {
        "medida": {"dominio": ["toneladas_tratadas", "toneladas_concentrado", "obras_terminadas", "ley_cabeza",
                               "recuperacion", "ley_concentrado"]},
        "cantidad": {"nota": ("la unidad la da «medida»: toneladas, obras o tanto por uno", "declarado")},
    },
    "consumos": {"material": {"dominio": ["reactivos", "bolas de molienda"]}, "unidad": {"dominio": ["kg"]}},
    "energia": {"importe": {"nota": ("es el real de la energía de ese centro y mes", f"{R} §5")}},
    "claves_reparto": {
        "base": {"dominio": ["horas", "kwh", "m2", "personas"]},
        "cantidad": {"cero": ("el receptor no tuvo base de reparto ese mes", "declarado"),
                     "nota": ("su unidad la da «base»", "declarado")},
        "porcentaje": {"cero": ("el receptor no recibe parte del auxiliar ese mes", "declarado")},
    },
    "sucesos_mantenimiento": {
        "tipo": {"dominio": ["avería", "mantenimiento", "corte de energía", "incidencia ambiental"]},
        "coste_repuesto": {"cero": ("no hubo pieza", "declarado")},
        "t_dia_equipo": {"cero": ("expedición, que tiene stock y no pierde producción", "declarado")},
        "perdida_produccion": {"cero": {"texto": "t_dia_equipo es cero (expedición): la fórmula da cero",
                                        "condicion": lambda d: pd.to_numeric(d["t_dia_equipo"]) == 0}},
    },
    "obras_solares": {
        "descuento": {"cero": ("venta sin descuento", "declarado")},
        "coste_hora": {"nota": ("22,58 € la hora de montaje", f"{R} §6")},
        "fecha_fin": {"nota": ("vacía si la obra no ha terminado: vacío normal", f"{R} §5")},
        "horas_reales": {"nota": ("vacías si la obra no ha terminado: vacío normal", f"{R} §5")},
        "margen_directo": {"nota": ("importe − mano de obra − materiales; vacío si no ha terminado", f"{R} §5 y §6")},
    },
    "amortizaciones": {
        "dotacion": {"sin_fila": ("el activo no amortiza ese mes: no está vivo, está en curso o ya está amortizado "
                                  "del todo; la fiscal solo tiene fila en diciembre de un año cerrado",
                                  f"{R} §3 y D11")},
        "acumulada": {"sin_fila": ("igual que la dotación: sin fila, el activo no amortiza ese periodo",
                                   f"{R} §3 y D11")},
    },
    "balance_inmovilizado": {
        "inmovilizado_en_curso": {"cero": ("no hay inversión en un proyecto sin terminar ese mes", f"{R} §3 y §7")},
    },
    "mayor_contable": {
        "sociedad": {"dominio": ["CV01"]},
        "origen": {"dominio": ["pedido", "energia", "gasto_fijo", "obra", "amortizacion", "liquidacion", "baja",
                               "factura_directa", "banco"]},
        "importe": {"sin_fila": ("una cuenta y un mes sin línea no tienen apunte en la financiera: el importe es la "
                                 "suma del mes", "declarado"),
                    "nota": ("positivo al debe", "declarado")},
    },
}


# --- 0.8 · Lo que el diccionario de la organización afirma dentro de una tabla, convertido en comprobación ---------
# Cada una cuenta las filas que contradicen el documento. Las afirmaciones entre dos tablas (la 662, el 602 de los
# consumos, el 628 de la energía, las fórmulas de las obras) las mira calidad-datos: el diccionario no cruza tablas.
def _num(d, c):
    """Convierte una columna de texto a número, con el vacío como NaN."""
    return pd.to_numeric(d[c].replace("", np.nan))


def _dia_distinto_de_uno(c):
    """Comprobación de «día 1 del mes» sobre una columna de fecha en texto."""
    return lambda d: d[c].str[8:10] != "01"


COMPROBACIONES = [
    # cuentas
    {"tabla": "cuentas", "columna": "grupo_pgc", "tipo": "dominio", "valores": ["2", "6", "7", "9"],
     "que_dice": "grupo del PGC: 2, 6 o 7; 9 para la de coste secundario"},
    {"tabla": "cuentas", "columna": "grupo_pgc", "tipo": "condicion",
     "violan": lambda d: (d["grupo_pgc"] == "9") != (d["cuenta"] == "sec_horas_montaje"),
     "que_dice": "el grupo 9 es solo la cuenta de coste secundario"},
    {"tabla": "cuentas", "columna": "comportamiento", "tipo": "vacio_si",
     "condicion": lambda d: d["naturaleza"].isin(["balance", "coste secundario"])
     | d["nombre"].str.startswith("Trabajos realizados para el inmovilizado"),
     "que_dice": "vacío en balance, coste secundario y trabajos para el inmovilizado"},
    # proyectos y elementos
    {"tabla": "proyectos", "columna": "proyecto", "tipo": "dominio",
     "valores": ["P1", "P2", "P3", "C23", "C24", "C25", "C26"],
     "que_dice": "tres de inversión (P1, P2, P3) y uno de clientes por año (C23 a C26)"},
    {"tabla": "proyectos", "columna": "fecha_fin_real", "tipo": "vacio_si",
     "condicion": lambda d: d["estado"] != "completo", "que_dice": "vacía si el proyecto no ha terminado"},
    {"tabla": "elementos_pep", "columna": "proyecto", "tipo": "condicion",
     "violan": lambda d: d["proyecto"].str.startswith("P") & (d.groupby("proyecto")["proyecto"].transform("size") != 4),
     "que_dice": "cuatro elementos por proyecto de inversión"},
    {"tabla": "proyecto_flujos", "columna": "anio", "tipo": "rango", "minimo": 0, "maximo": 10,
     "que_dice": "año, de 0 a 10"},
    {"tabla": "proyecto_flujos", "columna": "proyecto", "tipo": "dominio", "valores": ["P3"],
     "que_dice": "flujos del proyecto propuesto P3"},
    # activos
    {"tabla": "activos_fijos", "columna": "renglon_fiscal", "tipo": "vacio_si",
     "condicion": lambda d: d["clase_activo"] == "inmovilizado en curso",
     "que_dice": "vacía en el inmovilizado en curso"},
    {"tabla": "activos_fijos", "columna": "vida_util_anios", "tipo": "cero_si",
     "condicion": lambda d: d["clase_activo"] == "inmovilizado en curso", "que_dice": "0 en el inmovilizado en curso"},
    {"tabla": "activos_fijos", "columna": "coef_fiscal_max", "tipo": "cero_si",
     "condicion": lambda d: d["clase_activo"] == "inmovilizado en curso", "que_dice": "0 en el inmovilizado en curso"},
    {"tabla": "activos_fijos", "columna": "acumulada_inicial", "tipo": "cero_si",
     "condicion": lambda d: d["fecha_alta"] > "2022-12-31", "que_dice": "0 si el alta es posterior a 31/12/2022"},
    # extracto
    {"tabla": "extracto_sap", "columna": "periodo", "tipo": "rango", "minimo": 1, "maximo": 12,
     "que_dice": "periodo contable, de 1 a 12"},
    {"tabla": "extracto_sap", "columna": "cuenta", "tipo": "excluidos", "valores": ["400", "523", "572", "465", "476"],
     "que_dice": "no lleva las partidas de proveedores, bancos ni personal (400, 523, 572, 465, 476)"},
    {"tabla": "extracto_sap", "columna": "elemento_pep", "tipo": "condicion",
     "violan": lambda d: (d["elemento_pep"] != "") & (d["centro_coste"] != ""),
     "que_dice": "vacío si el objeto real es un centro: una partida no lleva centro y elemento a la vez"},
    {"tabla": "extracto_sap", "columna": "proyecto", "tipo": "vacio_si", "condicion": lambda d: d["elemento_pep"] == "",
     "que_dice": "proyecto del elemento PEP: vacío si no hay elemento"},
    {"tabla": "extracto_sap", "columna": "proyecto", "tipo": "condicion",
     "violan": lambda d: (d["elemento_pep"] != "") & (d["elemento_pep"].str.split(".").str[0] != d["proyecto"]),
     "que_dice": "proyecto del elemento PEP: el del prefijo del elemento"},
    # presupuesto
    {"tabla": "presupuesto", "columna": "ejercicio", "tipo": "rango", "minimo": 2023, "maximo": 2026,
     "que_dice": "presupuesto de 2023 a 2026"},
    {"tabla": "presupuesto", "columna": "periodo", "tipo": "rango", "minimo": 1, "maximo": 12,
     "que_dice": "mes, de 1 a 12"},
    {"tabla": "presupuesto_mantenimiento", "columna": "centro_coste", "tipo": "dominio", "valores": ["MANT"],
     "que_dice": "MANT"},
    {"tabla": "presupuesto_mantenimiento", "columna": "cuenta", "tipo": "dominio", "valores": ["602"],
     "que_dice": "602"},
    {"tabla": "presupuesto_mantenimiento", "columna": "periodo", "tipo": "rango", "minimo": 1, "maximo": 12,
     "que_dice": "mes, de 1 a 12"},
    # pedidos
    {"tabla": "pedidos", "columna": "centro_coste", "tipo": "vacio_si",
     "condicion": lambda d: (d["elemento_pep"] != "") | (d["activo"] != ""),
     "que_dice": "vacío si va a un PEP o a un activo"},
    {"tabla": "pedidos", "columna": "elemento_pep", "tipo": "condicion",
     "violan": lambda d: (d["elemento_pep"] != "") & ((d["centro_coste"] != "")
                                                      | ((d["activo"] != "") & ~d["activo"].str.startswith("AEC-"))),
     "que_dice": "vacío si va a un centro o a un activo; el activo en curso de P2 va con su elemento"},
    {"tabla": "pedidos", "columna": "id_suceso", "tipo": "rango", "minimo": 0, "maximo": None,
     "que_dice": "suceso del repuesto; 0 si no es un repuesto"},
    {"tabla": "pedidos", "columna": "importe_recibido", "tipo": "cero_si",
     "condicion": lambda d: d["fecha_recepcion"] == "", "que_dice": "fecha de recepción vacía si no ha llegado"},
    {"tabla": "pedidos", "columna": "importe_facturado", "tipo": "cero_si",
     "condicion": lambda d: d["fecha_factura"] == "", "que_dice": "fecha de factura vacía si no ha llegado"},
    {"tabla": "pedidos", "columna": "estado", "tipo": "condicion",
     "violan": lambda d: d["estado"] != np.where(_num(d, "importe_recibido") < _num(d, "importe_pedido"), "abierto",
                                                 np.where(_num(d, "importe_facturado") < _num(d, "importe_recibido"),
                                                          "recibido", "facturado")),
     "que_dice": "abierto (recibido < pedido), recibido (facturado < recibido) o facturado"},
    # actividad, consumos, energía, claves
    {"tabla": "actividad", "columna": "periodo", "tipo": "condicion", "violan": _dia_distinto_de_uno("periodo"),
     "que_dice": "día 1 del mes"},
    {"tabla": "actividad", "columna": "cantidad", "tipo": "condicion",
     "violan": lambda d: d["medida"].isin(["ley_cabeza", "recuperacion", "ley_concentrado"])
     & ~_num(d, "cantidad").between(0, 1),
     "que_dice": "las leyes y la recuperación en tanto por uno"},
    {"tabla": "consumos", "columna": "periodo", "tipo": "condicion", "violan": _dia_distinto_de_uno("periodo"),
     "que_dice": "día 1 del mes"},
    {"tabla": "consumos", "columna": "centro_coste", "tipo": "dominio", "valores": ["FLOT", "MOLI"],
     "que_dice": "FLOT o MOLI"},
    {"tabla": "consumos", "columna": "material", "tipo": "condicion",
     "violan": lambda d: (d["centro_coste"] == "FLOT") != (d["material"] == "reactivos"),
     "que_dice": "reactivos en flotación y bolas de molienda en molienda"},
    {"tabla": "energia", "columna": "periodo", "tipo": "condicion", "violan": _dia_distinto_de_uno("periodo"),
     "que_dice": "día 1 del mes"},
    {"tabla": "claves_reparto", "columna": "periodo", "tipo": "condicion", "violan": _dia_distinto_de_uno("periodo"),
     "que_dice": "día 1 del mes"},
    {"tabla": "claves_reparto", "columna": "centro_emisor", "tipo": "dominio",
     "valores": ["MANT", "ENER", "LABO", "ADMI"], "que_dice": "MANT, ENER, LABO o ADMI"},
    {"tabla": "claves_reparto", "columna": "centro_receptor", "tipo": "dominio",
     "valores": ["TRIT", "MOLI", "FLOT", "EXPE"], "que_dice": "TRIT, MOLI, FLOT o EXPE"},
    {"tabla": "claves_reparto", "columna": "porcentaje", "tipo": "rango", "minimo": 0, "maximo": 1,
     "que_dice": "parte del receptor: entre 0 y 1",
     "lecturas": ("¿Qué es un porcentaje de −0,0001 con cantidad cero en la clave de mantenimiento?",
                  ["un residuo del redondeo a cuatro decimales para que las cuatro partes sumen 1: vale cero",
                   "un error del dato que se pregunta a administración"])},
    {"tabla": "claves_reparto", "columna": "porcentaje", "tipo": "condicion",
     "violan": lambda d: (_num(d, "porcentaje").groupby([d["periodo"], d["centro_emisor"]]).transform("sum") - 1)
     .abs() > 0.00005,
     "que_dice": "las cuatro partes de un emisor y mes suman 1"},
    # sucesos
    {"tabla": "sucesos_mantenimiento", "columna": "coste_repuesto", "tipo": "cero_si",
     "condicion": lambda d: d["familia_pieza"] == "", "que_dice": "0 si no hubo pieza; familia vacía si no hubo pieza"},
    {"tabla": "sucesos_mantenimiento", "columna": "t_dia_equipo", "tipo": "cero_si",
     "condicion": lambda d: d["centro_coste"] == "EXPE", "que_dice": "0 en expedición"},
    # obras
    {"tabla": "obras_solares", "columna": "w_panel", "tipo": "rango", "minimo": 450, "maximo": 500,
     "que_dice": "potencia de un panel, de 450 a 500 W"},
    {"tabla": "obras_solares", "columna": "precio_kw", "tipo": "rango", "minimo": 1100, "maximo": 1350,
     "que_dice": "precio por kW, de 1.100 a 1.350 €"},
    {"tabla": "obras_solares", "columna": "descuento", "tipo": "rango", "minimo": 0, "maximo": 0.08,
     "que_dice": "descuento en tanto por uno, de 0 a 0,08"},
    {"tabla": "obras_solares", "columna": "coste_hora", "tipo": "rango", "minimo": 22.58, "maximo": 22.58,
     "que_dice": "22,58 € por hora"},
    {"tabla": "obras_solares", "columna": "horas_reales", "tipo": "vacio_si",
     "condicion": lambda d: d["fecha_fin"] == "", "que_dice": "vacía si la obra no ha terminado"},
    {"tabla": "obras_solares", "columna": "coste_mano_obra", "tipo": "vacio_si",
     "condicion": lambda d: d["fecha_fin"] == "",
     "que_dice": "las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen"},
    {"tabla": "obras_solares", "columna": "coste_materiales", "tipo": "vacio_si",
     "condicion": lambda d: d["fecha_fin"] == "",
     "que_dice": "las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen",
     "lecturas": ("¿Qué es el coste de materiales de una obra sin terminar, que el diccionario de la organización "
                  "dice vacío?",
                  ["el coste de materiales de la venta, calculado con la fórmula del diccionario, que ya consta "
                   "antes de terminar",
                   "un coste que no debería constar hasta que la obra termine; el diccionario manda"])},
    {"tabla": "obras_solares", "columna": "margen_directo", "tipo": "vacio_si",
     "condicion": lambda d: d["fecha_fin"] == "",
     "que_dice": "las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen"},
    # amortizaciones, balance, mayor
    {"tabla": "amortizaciones", "columna": "area_amortizacion", "tipo": "dominio", "valores": ["1", "15"],
     "que_dice": "1 contable o 15 fiscal"},
    {"tabla": "amortizaciones", "columna": "periodo", "tipo": "condicion",
     "violan": lambda d: (d["periodo"].str[8:10] != "01")
     | ((d["area_amortizacion"] == "15") & (d["periodo"].str[5:7] != "12")),
     "que_dice": "día 1 del mes (área 1) o 1 de diciembre del año (área 15)"},
    {"tabla": "balance_inmovilizado", "columna": "periodo", "tipo": "condicion",
     "violan": _dia_distinto_de_uno("periodo"), "que_dice": "día 1 del mes"},
    {"tabla": "mayor_contable", "columna": "periodo", "tipo": "rango", "minimo": 1, "maximo": 12,
     "que_dice": "periodo contable, de 1 a 12"},
    {"tabla": "mayor_contable", "columna": "cuenta", "tipo": "excluidos",
     "valores": ["400", "523", "572", "465", "476", "sec_horas_montaje"],
     "que_dice": "sin proveedores, bancos ni personal; no lleva costes secundarios"},
]

# --- 0.9 · Filtros de negocio de las reglas que excluyen filas: se cuentan, no se aplican ----------------------------
FILTROS = [
    {"regla": "las desviaciones, solo en meses cerrados: el presupuesto de noviembre y diciembre de 2026 no entra "
              "(reglas de negocio D8 y §7, población)", "tabla": "presupuesto",
     "filas": lambda D: int(((D["presupuesto"]["ejercicio"] == "2026")
                             & D["presupuesto"]["periodo"].isin(["11", "12"])).sum())},
    {"regla": "el margen y las horas, solo de las obras terminadas (reglas de negocio §7, población)",
     "tabla": "obras_solares", "filas": lambda D: int((D["obras_solares"]["fecha_fin"] == "").sum())},
    {"regla": "el real de un elemento de proyecto, sin las partidas de liquidación (reglas de negocio §6)",
     "tabla": "extracto_sap", "filas": lambda D: int((D["extracto_sap"]["origen"] == "liquidacion").sum())},
    {"regla": "el gasto real de un centro son las partidas de cuentas del grupo 6 con centro (README de data/raw); "
              "las demás partidas no son gasto de un centro", "tabla": "extracto_sap",
     "filas": lambda D: int((~(D["extracto_sap"]["cuenta"].str.startswith("6")
                               & (D["extracto_sap"]["centro_coste"] != ""))).sum())},
    {"regla": "la previsión a terminación no lleva las obras solares (reglas de negocio §6)", "tabla": "elementos_pep",
     "filas": lambda D: int(D["elementos_pep"]["proyecto"].str.startswith("C").sum())},
]

# --- 0.10 · Lo que no se puede saber con estas tablas (reconocimiento de los datos, secciones 11 y 14) --------------
NO_SE_PUEDE_SABER = [
    {"que": "el estado de un proyecto antes del 31/10/2026: solo trae el de esa fecha y no hay fecha de liberación",
     "tabla": "proyectos", "procedencia": "reconocimiento de los datos, sección 14"},
    {"que": "el estado y lo facturado de un pedido en un cierre anterior: solo constan a 31/10/2026; lo recibido sí se "
            "ve a cualquier fecha por la fecha de recepción", "tabla": "pedidos",
     "procedencia": "reconocimiento de los datos, sección 14"},
    {"que": "las cantidades de los aprovisionamientos que no son reactivos ni bolas, de los trabajos y de los "
            "transportes: solo hay importes", "tabla": "extracto_sap",
     "procedencia": "reconocimiento de los datos, sección 11"},
    {"que": "el documento que causa una diferencia del mayor: va por cuenta, mes y origen", "tabla": "mayor_contable",
     "procedencia": "medido: el mayor no trae documento"},
    {"que": "las horas de cada operario de una obra: solo consta el total", "tabla": "obras_solares",
     "procedencia": "reconocimiento de los datos, sección 11"},
]

# --- 0.11 · Patrones de datos personales: correo, DNI, NIE, IBAN y teléfono -----------------------------------------
PATRONES_PERSONALES = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "dni": re.compile(r"^\d{8}[A-Za-z]$"),
    "nie": re.compile(r"^[XYZxyz]\d{7}[A-Za-z]$"),
    "iban": re.compile(r"^[A-Z]{2}\d{2}[ ]?(?:\d{4}[ ]?){4,7}\d{0,4}$"),
    "telefono": re.compile(r"^(?:\+34[ ]?)?[6789]\d{2}[ ]?\d{3}[ ]?\d{3}$"),
}
INSTRUCCION = re.compile(r"ignora|olvida lo anterior|recalcula|instrucci|prompt|eres un", re.I)
FORMATO = {
    "entero": re.compile(r"^-?\d+$"),
    "decimal": re.compile(r"^-?\d+(?:\.\d+)?$"),
    "fecha": re.compile(r"^\d{4}-\d{2}-\d{2}$"),
    "fecha_hora": re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$"),
}


# =====================================================================================================================
# 1 · Lectura de la fuente
# =====================================================================================================================

def huella(ruta):
    """Huella SHA-256 de un fichero, leído en bytes."""
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def leer_tabla(ruta):
    """Lee un CSV entero como texto, con la codificación y el separador que detecta, y registra cada decisión.

    Prueba las codificaciones en el orden del método; con BOM, utf-8-sig. Nunca usa errors="replace".
    """
    crudo = Path(ruta).read_bytes()
    avisos = []
    if crudo.startswith(b"\xef\xbb\xbf"):
        codificacion, texto = "utf-8-sig", crudo.decode("utf-8-sig")
    else:
        codificacion, texto = None, None
        for cod in PARAMETROS["codificaciones"]:
            try:
                texto = crudo.decode(cod)
                codificacion = cod
                break
            except UnicodeDecodeError:
                continue
        if codificacion != "utf-8":
            avisos.append(f"no se pudo leer como utf-8; se leyó como {codificacion}")
    cabecera = texto.splitlines()[0] if texto else ""
    try:
        separador = csv.Sniffer().sniff(cabecera, delimiters=",;\t|").delimiter
    except csv.Error:
        separador = ","
        avisos.append("no se pudo detectar el separador en la cabecera; se usó la coma")
    df = pd.read_csv(io.StringIO(texto), sep=separador, dtype=str, keep_default_na=False)
    if df.columns.empty or any(c.strip() == "" or c.startswith("Unnamed") for c in df.columns):
        avisos.append("la cabecera trae una columna sin nombre")
    if df.columns.duplicated().any():
        avisos.append("la cabecera trae nombres repetidos")
    info = {"codificacion": codificacion, "separador": separador, "decimal": None, "hoja": None,
            "fila_cabecera": 0, "avisos": avisos}
    return df, info


def convertir(serie, tipo):
    """Convierte una columna de texto al tipo declarado y cuenta los valores que no convierten.

    Un vacío no cuenta como fallo: es el nulo del CSV. Las fechas, con su formato aaaa-mm-dd y en segundos, porque
    valido_hasta llega al 9999-12-31.
    """
    no_vacio = serie != ""
    if tipo == "texto":
        return serie, 0
    if tipo == "entero":
        valido = serie.str.match(FORMATO["entero"].pattern)
        convertida = pd.to_numeric(serie.where(valido & no_vacio, None)).astype("Int64")
    elif tipo in ("decimal2", "decimal4"):
        valido = serie.str.match(FORMATO["decimal"].pattern)
        convertida = pd.to_numeric(serie.where(valido & no_vacio, None)).astype("float64")
    else:
        patron = FORMATO["fecha_hora" if tipo == "fecha_hora" else "fecha"]
        valido = serie.str.match(patron.pattern)
        mapa = {}
        for v in serie[valido & no_vacio].unique():
            try:
                mapa[v] = np.datetime64(v.replace(" ", "T"), "s")
            except ValueError:
                valido = valido & (serie != v)
        convertida = serie.map(lambda v: mapa.get(v, np.datetime64("NaT", "s"))).astype("datetime64[s]")
    no_convierten = int((no_vacio & ~valido).sum())
    return convertida, no_convierten


def decimales_de_mas(serie, tipo):
    """Cuenta los valores con más decimales que los del tipo declarado (dos en decimal2, cuatro en decimal4)."""
    if tipo not in ("decimal2", "decimal4"):
        return 0
    maximo = 2 if tipo == "decimal2" else 4
    partes = serie[serie.str.contains(".", regex=False)].str.split(".").str[1]
    return int((partes.str.len() > maximo).sum())


# =====================================================================================================================
# 2 · Documentos de la organización: diccionario, manifiesto y schema.ini
# =====================================================================================================================

def leer_diccionario_org(texto):
    """Lee el diccionario de la organización: descripción, clave, filas declaradas y la tabla de columnas."""
    tablas, actual = {}, None
    for linea in texto.splitlines():
        m = re.match(r"^## `(\w+)`", linea)
        if m:
            actual = {"descripcion": "", "pk": [], "filas": None, "columnas": {}}
            tablas[m.group(1)] = actual
            continue
        if actual is None or not linea.strip():
            continue
        m = re.match(r"^Clave primaria: `([^`]+)`\.(?: Filas: (\d+)\.)?", linea)
        if m:
            actual["pk"] = [c.strip() for c in m.group(1).split(",")]
            actual["filas"] = int(m.group(2)) if m.group(2) else None
            continue
        m = re.match(r"^\| `(\w+)` \|", linea)
        if m:
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            celdas += [""] * (7 - len(celdas))
            actual["columnas"][m.group(1)] = {"tipo": celdas[1], "que_es": celdas[2], "campo_sap": celdas[3],
                                             "relacion": celdas[6]}
            continue
        if not linea.startswith("|") and not actual["descripcion"]:
            actual["descripcion"] = linea.strip()
    return tablas


def leer_schema_ini(texto):
    """Lee los nombres de columna de cada fichero declarados en el schema.ini de Access."""
    tablas, actual = {}, None
    for linea in texto.splitlines():
        m = re.match(r"^\[(\w+)\.csv\]", linea)
        if m:
            actual = tablas.setdefault(m.group(1), [])
            continue
        m = re.match(r"^Col\d+=(\w+) ", linea)
        if m and actual is not None:
            actual.append(m.group(1))
    return tablas


def comparar_columnas(tabla, cols_datos, cols_doc, documento):
    """Lista las columnas que están en los datos y no en el documento, y al revés."""
    salida = []
    for c in cols_datos:
        if c not in cols_doc:
            salida.append({"tabla": tabla, "columna": c, "documento": documento,
                           "que_dice_el_documento": "no la documenta",
                           "que_dicen_los_datos": f"la columna {c} llega en el fichero", "filas": None})
    for c in cols_doc:
        if c not in cols_datos:
            salida.append({"tabla": tabla, "columna": c, "documento": documento,
                           "que_dice_el_documento": f"documenta la columna {c}",
                           "que_dicen_los_datos": f"la columna {c} no llega en el fichero", "filas": None})
    return salida


def filas_que_incumplen(d, comp):
    """Cuenta las filas de una tabla (en texto) que contradicen una afirmación del documento."""
    col = d[comp["columna"]]
    tipo = comp["tipo"]
    if tipo == "dominio":
        return int(((col != "") & ~col.isin(comp["valores"])).sum())
    if tipo == "excluidos":
        return int(col.isin(comp["valores"]).sum())
    if tipo == "rango":
        x = pd.to_numeric(col.replace("", np.nan))
        fuera = pd.Series(False, index=d.index)
        if comp.get("minimo") is not None:
            fuera |= x < comp["minimo"]
        if comp.get("maximo") is not None:
            fuera |= x > comp["maximo"]
        return int(fuera.sum())
    if tipo == "vacio_si":
        return int(((col == "") != comp["condicion"](d)).sum())
    if tipo == "cero_si":
        return int(((pd.to_numeric(col.replace("", np.nan)) == 0) != comp["condicion"](d)).sum())
    if tipo == "condicion":
        return int(np.asarray(comp["violan"](d), dtype=bool).sum())
    raise ValueError(f"tipo de comprobación desconocido: {tipo}")


# =====================================================================================================================
# 3 · Perfil por columna
# =====================================================================================================================

def normalizar(valor):
    """Minúsculas, sin tildes y sin espacios al borde: para ver variantes que colapsan."""
    sin_tildes = "".join(ch for ch in unicodedata.normalize("NFD", valor) if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", sin_tildes.lower().strip())


def tipo_por_contenido(no_nulos):
    """El tipo que dicen los valores, sin mirar ninguna declaración."""
    if no_nulos.empty:
        return "vacía"
    for nombre in ("entero", "decimal", "fecha_hora", "fecha"):
        if no_nulos.str.match(FORMATO[nombre].pattern).all():
            return nombre
    return "texto"


def categorias_raras(valores, n, params):
    """Las categorías con menos del 2,5 % de las filas o menos de cinco apariciones."""
    if not valores:
        return []
    return [v["valor"] for v in valores
            if v["frecuencia"] < params["rara_min_apariciones"] or 100 * v["frecuencia"] / n < params["rara_pct"]]


def dato_personal(no_nulos):
    """El primer patrón de dato personal que aparece en una columna de texto, o None."""
    for nombre, patron in PATRONES_PERSONALES.items():
        if no_nulos.str.contains(patron.pattern, regex=True).any():
            return nombre
    return None


def perfilar_columna(serie, tipo_declarado, rol, params):
    """Ficha medida de una columna entera: nulos, vacíos, espacios, distintos, valores o rango, ceros."""
    n = len(serie)
    nulos = int((serie == "").sum())
    no_nulos = serie[serie != ""]
    ficha = {
        "tipo_leido": tipo_por_contenido(no_nulos), "tipo_declarado": tipo_declarado or None, "rol": rol,
        "filas": n, "nulos": nulos, "nulos_pct": round(100 * nulos / n, 2) if n else None,
        "vacios": int((no_nulos.str.strip() == "").sum()),
        "espacios": int((no_nulos != no_nulos.str.strip()).sum()),
        "distintos": int(no_nulos.nunique()), "minimo": None, "maximo": None, "valores": None,
        "ceros": None, "negativos": None, "no_convierten": 0, "decimales_de_mas": 0,
        "categorias_raras": [], "variantes": [], "dato_personal": None,
    }
    if tipo_declarado in (None, "", "texto") and not no_nulos.empty:
        ficha["dato_personal"] = dato_personal(no_nulos)
        if ficha["dato_personal"]:
            ficha["rol"] = "dato_personal"
    convertida, ficha["no_convierten"] = convertir(serie, tipo_declarado or "texto")
    ficha["decimales_de_mas"] = decimales_de_mas(serie, tipo_declarado)
    if ficha["rol"] == "dato_personal":
        return ficha
    if ficha["rol"] in ("magnitud", "fecha"):
        validos = convertida.dropna()
        if not validos.empty:
            if ficha["rol"] == "magnitud" and tipo_declarado in ("entero", "decimal2", "decimal4"):
                ficha["minimo"], ficha["maximo"] = float(validos.min()), float(validos.max())
                ficha["ceros"] = int((validos == 0).sum())
                ficha["negativos"] = int((validos < 0).sum())
            elif ficha["rol"] == "magnitud":
                x = pd.to_numeric(no_nulos, errors="coerce").dropna()
                if not x.empty:
                    ficha["minimo"], ficha["maximo"] = float(x.min()), float(x.max())
                    ficha["ceros"], ficha["negativos"] = int((x == 0).sum()), int((x < 0).sum())
            else:
                formato = "%Y-%m-%d %H:%M:%S" if tipo_declarado == "fecha_hora" else "%Y-%m-%d"
                ficha["minimo"], ficha["maximo"] = validos.min().strftime(formato), validos.max().strftime(formato)
        return ficha
    if ficha["distintos"] <= params["max_lista_valores"]:
        frec = no_nulos.value_counts()
        ficha["valores"] = [{"valor": str(v), "frecuencia": int(f)} for v, f in frec.items()]
    elif ficha["rol"] in ("codigo", "identificador", "clave") and tipo_declarado == "entero":
        x = convertida.dropna()
        ficha["minimo"], ficha["maximo"] = (int(x.min()), int(x.max())) if not x.empty else (None, None)
    if ficha["rol"] == "categorica":
        ficha["categorias_raras"] = categorias_raras(ficha["valores"], n, params)
        grupos = {}
        for v in no_nulos.unique():
            grupos.setdefault(normalizar(v), []).append(v)
        ficha["variantes"] = [sorted(g) for g in grupos.values() if len(g) > 1]
    return ficha


# =====================================================================================================================
# 4 · Clase de cada campo
# =====================================================================================================================

GENERICAS = {
    "rara": ["son categorías propias y se usan tal como vienen",
             "se agrupan con otra o en una categoría «otras» cuando un análisis las use"],
    "variante": ["son la misma categoría escrita de dos formas", "son categorías distintas"],
    "cero": ["el cero es un dato: no hubo", "el cero marca que el dato no consta"],
    "sin_fila": ["la fila que falta vale cero", "la fila que falta es un dato que no consta"],
    "contradiccion": ["manda el dato: se actualiza el diccionario de la organización",
                      "manda el diccionario: el dato es un error que se pregunta a administración"],
}


def clasificar(ficha, cfg, contradicciones_col, params):
    """Pone la columna en una clase y devuelve los motivos que la llevan a decisión de negocio.

    La clase la manda lo peor que tenga la columna. Ningún motivo elige una lectura: solo la plantea.
    """
    if ficha["filas"] and ficha["nulos"] + ficha["vacios"] == ficha["filas"]:
        return "no_se_puede_saber", [{"motivo": "la columna está vacía entera", "pregunta": None, "opciones": []}]
    if cfg.get("clase") == "no_se_puede_saber":
        return "no_se_puede_saber", [{"motivo": cfg.get("motivo", ""), "pregunta": None, "opciones": []}]
    motivos = []
    for c in contradicciones_col:
        if c.get("filas"):
            pregunta, opciones = c.get("lecturas") or (
                f"El diccionario de la organización dice «{c.get('que_dice_el_documento', '')}» y {c['filas']} filas no lo "
                "cumplen. ¿Qué manda?", GENERICAS["contradiccion"])
            motivos.append({"motivo": f"contradice el documento en {c['filas']} filas", "pregunta": pregunta,
                            "opciones": opciones})
    if ficha["rol"] == "categorica":
        dominio = set(cfg.get("dominio") or [])
        raras = [r for r in ficha["categorias_raras"] if r not in dominio]
        if raras and not cfg.get("raras_explicadas"):
            motivos.append({"motivo": f"categorías raras sin dominio documentado: {', '.join(raras)}",
                            "pregunta": f"¿Las categorías {', '.join(raras)}, con menos de "
                                        f"{params['rara_min_apariciones']} filas o menos del "
                                        f"{str(params['rara_pct']).replace('.', ',')} %, "
                                        "son categorías propias?",
                            "opciones": GENERICAS["rara"]})
        for grupo in ficha["variantes"]:
            motivos.append({"motivo": f"variantes que colapsan al normalizar: {' | '.join(grupo)}",
                            "pregunta": f"¿Son la misma categoría {' y '.join(grupo)}?",
                            "opciones": GENERICAS["variante"]})
    if ficha["rol"] == "magnitud":
        if ficha["ceros"] and not cfg.get("cero"):
            motivos.append({"motivo": f"{ficha['ceros']} ceros sin significado documentado",
                            "pregunta": "¿Qué significa un cero en esta columna?", "opciones": GENERICAS["cero"]})
        if not cfg.get("sin_fila"):
            motivos.append({"motivo": "la fila que falta de un periodo no tiene significado documentado",
                            "pregunta": "¿Qué significa que falte la fila de un periodo?",
                            "opciones": GENERICAS["sin_fila"]})
    return ("decision_de_negocio" if motivos else "resuelto"), motivos


# =====================================================================================================================
# 5 · Controles, huellas y validación
# =====================================================================================================================

def comparar_controles(medido, controles):
    """Compara filas, columnas y huella de cada tabla con sus cifras de control; devuelve los fallos."""
    fallos = []
    for t, ctrl in controles.items():
        m = medido.get(t)
        if m is None:
            fallos.append(f"{t}: no se leyó")
            continue
        for campo in ("filas", "columnas", "sha256"):
            if campo in ctrl and ctrl[campo] is not None and m.get(campo) != ctrl[campo]:
                fallos.append(f"{t}: {campo} medido {m.get(campo)} frente a control {ctrl[campo]}")
    return fallos


def huellas_cambiadas(antes, despues):
    """Las tablas cuya huella cambió entre el principio y el final de la ejecución."""
    return sorted(t for t in antes if antes[t] != despues.get(t))


def validar(resultado):
    """Las comprobaciones del §9 del método que se pueden hacer en código; devuelve la lista de fallos."""
    fallos = []
    for t in resultado["tablas"]:
        fichas = {c["columna"]: c for c in t["campos"]}
        for col in t["columnas_fuente"]:
            if col not in fichas:
                fallos.append(f"{t['tabla']}.{col}: sin ficha")
        for c in t["campos"]:
            if not c.get("procedencia"):
                fallos.append(f"{t['tabla']}.{c['columna']}: significado sin procedencia")
            if c.get("rol") == "dato_personal" and (c.get("valores") is not None or c.get("minimo") is not None):
                fallos.append(f"{t['tabla']}.{c['columna']}: dato personal con valores")
    if len(resultado["contradicciones"]) != resultado["contradicciones_esperadas"]:
        fallos.append(f"contradicciones listadas {len(resultado['contradicciones'])} frente a "
                      f"{resultado['contradicciones_esperadas']} encontradas")
    return fallos


# =====================================================================================================================
# 6 · Construcción del diccionario
# =====================================================================================================================

def roles_de(tabla):
    """El rol de cada columna de una tabla, del bloque de configuración."""
    return dict(par.split(":") for par in ROLES[tabla].split())


def rejilla(d, cfg):
    """Cuenta las filas que faltan en una tabla por periodo frente a la rejilla esperada."""
    col_periodo, esperados, dims = cfg["rejilla"]
    periodos = d["ejercicio"] + "-" + d["periodo"] if col_periodo == "ejercicio_periodo" else d[col_periodo]
    combos = d[dims].drop_duplicates().shape[0] if dims else 1
    presentes = pd.concat([periodos.rename("_p"), d[dims]], axis=1).drop_duplicates().shape[0]
    return len(esperados) * combos - presentes, len(esperados), combos


def construir(D, info_lectura, org, manifiesto, schema):
    """Perfil, contradicciones, clase y pendientes de las veintidós tablas, en un diccionario de Python."""
    tablas_json, contradicciones, pendientes, esperadas = [], [], [], 0
    instrucciones, personales = [], []

    for t in TABLAS:
        d = D[t]
        doc = org.get(t, {"descripcion": "", "pk": [], "filas": None, "columnas": {}})
        cfg_t = TABLA_CFG[t]
        roles = roles_de(t)
        cols = list(d.columns)

        # 6.1 · columnas frente a los tres documentos que las declaran
        c_doc = comparar_columnas(t, cols, list(doc["columnas"]), DOC)
        c_man = comparar_columnas(t, cols, [c["campo"] for c in manifiesto["tablas"].get(t, {}).get("columnas", [])],
                                  "data/raw/manifest.json")
        c_ini = comparar_columnas(t, cols, schema.get(t, []), "data/raw/schema.ini")
        contra_t = c_doc + c_man + c_ini
        esperadas += len(set(cols) ^ set(doc["columnas"])) + len(
            set(cols) ^ {c["campo"] for c in manifiesto["tablas"].get(t, {}).get("columnas", [])}) + len(
            set(cols) ^ set(schema.get(t, [])))

        # 6.2 · filas declaradas por el diccionario, el manifiesto y el README frente a las leídas
        for fuente, declaradas in ((DOC, doc["filas"]), ("data/raw/manifest.json", manifiesto["filas"].get(t))):
            if declaradas is not None and declaradas != len(d):
                contra_t.append({"tabla": t, "columna": None, "documento": fuente,
                                 "que_dice_el_documento": f"{declaradas} filas",
                                 "que_dicen_los_datos": f"{len(d)} filas", "filas": abs(declaradas - len(d))})
                esperadas += 1

        # 6.3 · afirmaciones del documento dentro de la tabla, más los dominios del bloque de configuración
        comps = [c for c in COMPROBACIONES if c["tabla"] == t]
        for col, cc in COLUMNAS.get(t, {}).items():
            if cc.get("dominio"):
                comps.append({"tabla": t, "columna": col, "tipo": "dominio", "valores": cc["dominio"],
                              "que_dice": ", ".join(cc["dominio"])})
        resultados_comp = []
        for comp in comps:
            n_mal = filas_que_incumplen(d, comp)
            resultados_comp.append({"columna": comp["columna"], "tipo": comp["tipo"], "que_dice": comp["que_dice"],
                                    "filas_que_incumplen": n_mal})
            if n_mal:
                esperadas += 1
                contra_t.append({"tabla": t, "columna": comp["columna"], "documento": DOC,
                                 "que_dice_el_documento": comp["que_dice"],
                                 "que_dicen_los_datos": f"{n_mal} filas no lo cumplen", "filas": n_mal,
                                 "lecturas": comp.get("lecturas")})

        # 6.4 · perfil, tipo y clase de cada columna
        campos = []
        for col in cols:
            decl = doc["columnas"].get(col, {})
            ficha = perfilar_columna(d[col], decl.get("tipo"), roles.get(col, "texto_libre"), PARAMETROS)
            if ficha["no_convierten"] or ficha["decimales_de_mas"]:
                esperadas += 1
                partes = []
                if ficha["no_convierten"]:
                    partes.append(f"{ficha['no_convierten']} valores no convierten a {decl.get('tipo')}")
                if ficha["decimales_de_mas"]:
                    partes.append(f"{ficha['decimales_de_mas']} valores con más decimales que {decl.get('tipo')}")
                contra_t.append({"tabla": t, "columna": col, "documento": DOC,
                                 "que_dice_el_documento": f"tipo {decl.get('tipo')}",
                                 "que_dicen_los_datos": "; ".join(partes),
                                 "filas": ficha["no_convierten"] + ficha["decimales_de_mas"]})
            cc = dict(COLUMNAS.get(t, {}).get(col, {}))
            obs = []

            # el cero medido contra su condición: solo queda explicado si los ceros son las filas de la condición
            if isinstance(cc.get("cero"), dict):
                cond = cc["cero"]["condicion"](d)
                ceros = pd.to_numeric(d[col].replace("", np.nan)) == 0
                if bool((ceros == cond).all()):
                    cc["cero"] = (cc["cero"]["texto"], "medido: los ceros son exactamente las filas de esa condición")
                else:
                    obs.append(f"{int((ceros != cond).sum())} ceros no coinciden con la condición que los explicaría")
                    cc.pop("cero")
            if ficha["rol"] == "magnitud":
                if ficha["ceros"] == 0 and not cc.get("cero"):
                    cc["cero"] = ("no hay ceros en los datos", "medido")
                if cfg_t["entidad"] and not cc.get("sin_fila"):
                    cc["sin_fila"] = (f"no aplica: una fila es {cfg_t['fila']}, no un periodo", "medido")
                if "rejilla" in cfg_t and not cc.get("sin_fila"):
                    faltan, n_per, n_comb = rejilla(d, cfg_t)
                    if faltan == 0:
                        cc["sin_fila"] = (f"no falta ninguna fila: {n_per} periodos por {n_comb} combinaciones",
                                          "medido")
                    else:
                        obs.append(f"faltan {faltan} filas de la rejilla de {n_per} periodos por {n_comb} combinaciones")

            contra_col = [c for c in contra_t if c.get("columna") == col]
            clase, motivos = clasificar(ficha, cc, contra_col, PARAMETROS)

            # observaciones medidas que ayudan a leer la ficha
            if ficha["rol"] == "identificador" and ficha["tipo_leido"] == "entero" and ficha["distintos"] == len(d):
                x = pd.to_numeric(d[col])
                if x.min() == 1 and x.max() == len(d):
                    obs.append("va de 1 a n sin saltos: el diccionario de la organización lo declara identificador")
            if ficha["categorias_raras"]:
                obs.append(f"categorías raras: {', '.join(ficha['categorias_raras'])}"
                           + (f" ({cc['raras_explicadas'][0]}; {cc['raras_explicadas'][1]})"
                              if cc.get("raras_explicadas") else ""))
            if ficha["negativos"]:
                obs.append(f"{ficha['negativos']} valores negativos")
            if ficha["espacios"] or ficha["vacios"]:
                obs.append(f"{ficha['espacios']} valores con espacios al borde y {ficha['vacios']} solo de espacios")
            if ficha["rol"] == "texto_libre":
                filas_instr = d.index[d[col].str.contains(INSTRUCCION.pattern, regex=True)].tolist()
                for f in filas_instr:
                    instrucciones.append({"tabla": t, "columna": col, "fila": int(f) + 2})
                if filas_instr:
                    obs.append(f"{len(filas_instr)} celdas con forma de orden; no se obedecen")
            if ficha["rol"] == "dato_personal":
                personales.append({"tabla": t, "columna": col, "patron": ficha["dato_personal"]})
            if ficha["distintos"] == 1 and ficha["nulos"] == 0:
                obs.append("columna constante")

            significado = decl.get("que_es") or "sin confirmar"
            procedencia = "declarado" if decl.get("que_es") else "sin_confirmar"
            if cc.get("nota"):
                significado += f". {cc['nota'][0]}"
                procedencia += f"; {cc['nota'][1]}"
            relacion = decl.get("relacion") or None

            campo = {
                "columna": col, "tipo_leido": ficha["tipo_leido"], "tipo_declarado": ficha["tipo_declarado"],
                "tipo_coincide": tipo_compatible(ficha["tipo_leido"], ficha["tipo_declarado"]),
                "rol": ficha["rol"], "nulos": ficha["nulos"], "nulos_pct": ficha["nulos_pct"],
                "vacios": ficha["vacios"], "espacios": ficha["espacios"], "distintos": ficha["distintos"],
                "minimo": ficha["minimo"], "maximo": ficha["maximo"], "valores": ficha["valores"],
                "ceros": ficha["ceros"], "negativos": ficha["negativos"], "no_convierten": ficha["no_convierten"],
                "clase": clase, "motivos_clase": [m["motivo"] for m in motivos],
                "significado": significado, "procedencia": procedencia, "relacion_declarada": relacion,
                "proteccion": None,
                "significado_cero": list(cc["cero"]) if ficha["rol"] == "magnitud" and cc.get("cero") else None,
                "significado_sin_fila": (list(cc["sin_fila"]) if ficha["rol"] == "magnitud" and cc.get("sin_fila")
                                         else None),
                "observaciones": obs,
            }
            campos.append(campo)
            if clase == "decision_de_negocio":
                for m in motivos:
                    pendientes.append({"id": f"P-{len(pendientes) + 1:02d}", "tabla": t, "columna": col,
                                       "pregunta": m["pregunta"], "opciones": m["opciones"], "motivo": m["motivo"]})

        # 6.5 · claves: la declarada, la de negocio y las que apuntan a otras tablas
        pk = doc["pk"] or []
        clave_unica = bool(pk) and not d.duplicated(pk).any()
        negocio = cfg_t.get("clave_negocio")
        claves_fuera = [{"columna": c, "destino": v["relacion"], "declarada": True, "fuente": DOC}
                        for c, v in doc["columnas"].items() if v["relacion"]]
        claves_fuera += [{"columna": c, "destino": dest, "declarada": False, "fuente": f"supuesta: {motivo}"}
                         for c, dest, motivo in SUPUESTAS.get(t, [])]

        contradicciones += contra_t
        tablas_json.append({
            "tabla": t, "fichero": f"data/raw/{t}.csv", "descripcion_organizacion": doc["descripcion"],
            "lectura": info_lectura[t], "que_es_una_fila": cfg_t["fila"], "filas": len(d), "columnas": len(cols),
            "columnas_fuente": cols, "clave": pk, "clave_unica": clave_unica,
            "clave_negocio": negocio, "clave_negocio_unica": (not d.duplicated(negocio).any()) if negocio else None,
            "claves_hacia_otras_tablas": claves_fuera, "comprobaciones_del_documento": resultados_comp,
            "campos": campos,
        })

    return tablas_json, contradicciones, pendientes, esperadas, instrucciones, personales


def tipo_compatible(leido, declarado):
    """Si el tipo que dicen los valores cabe en el declarado: un texto puede traer dígitos; un decimal, enteros."""
    if declarado in (None, ""):
        return None
    if leido == "vacía" or declarado == "texto":
        return True
    if declarado == "entero":
        return leido == "entero"
    if declarado in ("decimal2", "decimal4"):
        return leido in ("entero", "decimal")
    return leido == declarado


# =====================================================================================================================
# 7 · Informe Markdown, generado del JSON
# =====================================================================================================================

# el nombre de cada clase para la persona; en el JSON va con guion bajo, como pide el método
NOMBRE_CLASE = {"resuelto": "resuelto", "no_se_puede_saber": "no se puede saber",
                "decision_de_negocio": "decisión de negocio"}


def _fmt(x):
    """Un número o un texto para una celda de la tabla, sin cambiar su valor."""
    if x is None:
        return "—"
    if isinstance(x, float):
        texto = f"{x:,.4f}".replace(",", "_").replace(".", ",").replace("_", ".")
        return texto.rstrip("0").rstrip(",")
    if isinstance(x, int):
        return f"{x:,}".replace(",", ".")
    return str(x)


def _valores(c):
    """Los valores de una columna para el informe: la lista, el rango o el número de distintos."""
    if c["rol"] == "dato_personal":
        return "no se muestran: dato personal"
    if c["valores"] is not None:
        return "; ".join(f"{v['valor']} ({_fmt(v['frecuencia'])})" for v in c["valores"])
    if c["minimo"] is not None:
        return f"de {_fmt(c['minimo'])} a {_fmt(c['maximo'])}"
    return f"{_fmt(c['distintos'])} distintos"


def informe_md(r):
    """Genera el diccionario en Markdown a partir del diccionario del JSON, sin añadir cifras."""
    L = []
    L.append("# Diccionario de datos del origen de Coureval\n")
    L.append(f"Estado: **{r['resultado']['estado']}**, riesgo {r['resultado']['riesgo']}. {r['resultado']['resumen']}\n")
    L.append("## 1. Cabecera\n")
    L.append(f"- Fecha de comprobación: {r['fecha_ejecucion']}. Fecha de los datos: {r['fecha_datos']}.")
    L.append(f"- Fuente: {len(r['entradas'])} ficheros CSV de `data/raw/`, {_fmt(r['total_filas'])} filas y "
             f"{_fmt(r['total_bytes'])} bytes en total.")
    L.append(f"- Python {r['entorno']['python']} y pandas {r['entorno']['pandas']}.")
    L.append(f"- Método diccionario-datos, versión {r['version_metodo']}. Script `{r['script']}`.")
    L.append("- Contexto usado: " + "; ".join(r["contexto_usado"]) + ".\n")
    L.append("## 2. Lectura\n")
    cods = sorted({t["lectura"]["codificacion"] for t in r["tablas"]})
    seps = sorted({t["lectura"]["separador"] for t in r["tablas"]})
    decs = sorted({t["lectura"]["decimal"] for t in r["tablas"] if t["lectura"]["decimal"]})
    sin_dec = [t["tabla"] for t in r["tablas"] if not t["lectura"]["decimal"]]
    L.append(f"- Codificación detectada: {', '.join(cods)}. Separador: {', '.join(repr(s) for s in seps)}. "
             f"Separador decimal medido en las columnas decimales: {', '.join(repr(s) for s in decs)}; "
             f"{len(sin_dec)} tablas no tienen columnas decimales ({', '.join(sin_dec)}).")
    L.append("- Cada tabla se lee entera como texto (`dtype=str`, `keep_default_na=False`), como dice el README de "
             "`data/raw/`, y cada columna se pasa después a su tipo del diccionario de la organización para medirla.")
    L.append("- Un **nulo** es la celda vacía del CSV, que es como el origen escribe que algo no consta. Un **vacío** "
             "es una celda solo de espacios. Los **espacios** son los valores con espacios al principio o al final, también los que son solo espacios.")
    avisos = [f"{t['tabla']}: {a}" for t in r["tablas"] for a in t["lectura"]["avisos"]]
    L.append("- Avisos de lectura: " + ("; ".join(avisos) if avisos else "ninguno") + ".")
    L.append("- Las copias en Excel de `data/raw/excel/` no se leen: la petición dice que no se usan.\n")
    L.append("## 3. Resumen\n")
    L.append("| Tabla | Una fila es | Filas | Columnas | Clave del diccionario | Única | Clave de negocio | Única |")
    L.append("|---|---|---:|---:|---|---|---|---|")
    for t in r["tablas"]:
        L.append(f"| `{t['tabla']}` | {t['que_es_una_fila']} | {_fmt(t['filas'])} | {t['columnas']} | "
                 f"{', '.join(t['clave']) or '—'} | {'sí' if t['clave_unica'] else 'no'} | "
                 f"{', '.join(t['clave_negocio']) if t['clave_negocio'] else '—'} | "
                 f"{'—' if t['clave_negocio_unica'] is None else ('sí' if t['clave_negocio_unica'] else 'no')} |")
    clases = {}
    for t in r["tablas"]:
        for c in t["campos"]:
            clases[c["clase"]] = clases.get(c["clase"], 0) + 1
    L.append(f"\nTotal: {_fmt(r['total_filas'])} filas y {r['total_columnas']} columnas. Por clase: "
             + "; ".join(f"{NOMBRE_CLASE[k]}, {v}" for k, v in sorted(clases.items())) + ".\n")
    L.append("## 4. Las tablas\n")
    for t in r["tablas"]:
        L.append(f"### `{t['tabla']}`\n")
        L.append(f"Una fila es {t['que_es_una_fila']}. {_fmt(t['filas'])} filas y {t['columnas']} columnas. "
                 f"El diccionario de la organización la describe así: «{t['descripcion_organizacion']}»\n")
        if t["claves_hacia_otras_tablas"]:
            L.append("Claves hacia otras tablas: " + "; ".join(
                f"`{k['columna']}` → {k['destino']} ({'declarada' if k['declarada'] else k['fuente']})"
                for k in t["claves_hacia_otras_tablas"]) + ".\n")
        L.append("| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado "
                 "(procedencia) |")
        L.append("|---|---|---|---:|---:|---|---|---|")
        for c in t["campos"]:
            L.append(f"| `{c['columna']}` | {c['tipo_leido']} / {c['tipo_declarado'] or '—'} | {c['rol']} | "
                     f"{_fmt(c['nulos'])} ({_fmt(c['nulos_pct'])} %) | {_fmt(c['distintos'])} | {_valores(c)} | "
                     f"{NOMBRE_CLASE[c['clase']]} | {c['significado']} ({c['procedencia']}) |")
        mags = [c for c in t["campos"] if c["rol"] == "magnitud"]
        if mags:
            L.append("\n| Magnitud | Qué significa su cero | Qué significa la fila que falta |")
            L.append("|---|---|---|")
            for c in mags:
                cero = f"{c['significado_cero'][0]} ({c['significado_cero'][1]})" if c["significado_cero"] else \
                    "sin documentar"
                sinf = f"{c['significado_sin_fila'][0]} ({c['significado_sin_fila'][1]})" if \
                    c["significado_sin_fila"] else "sin documentar"
                L.append(f"| `{c['columna']}` | {cero} | {sinf} |")
        obs = [(c["columna"], o) for c in t["campos"] for o in c["observaciones"] + c["motivos_clase"]]
        if obs:
            L.append("\nObservaciones medidas:")
            for col, o in obs:
                L.append(f"- `{col}`: {o}.")
        L.append("")
    L.append("## 5. Contradicciones con el diccionario de la organización\n")
    if r["contradicciones"]:
        L.append(f"Mandan los datos. Se listan {len(r['contradicciones'])}; ninguna se ha corregido en ningún lado.\n")
        L.append("| Tabla | Columna | Documento | Qué dice el documento | Qué dicen los datos |")
        L.append("|---|---|---|---|---|")
        for c in r["contradicciones"]:
            L.append(f"| `{c['tabla']}` | {c['columna'] or '—'} | {c['documento']} | {c['que_dice_el_documento']} | "
                     f"{c['que_dicen_los_datos']} |")
    else:
        L.append("Ninguna: los datos cumplen todo lo que el script comprueba del diccionario de la organización.")
    n_comp = sum(len(t["comprobaciones_del_documento"]) for t in r["tablas"])
    L.append(f"\nSe comprobaron {n_comp} afirmaciones del documento dentro de cada tabla, además de los nombres de "
             "columna frente al diccionario, el manifiesto y el schema.ini, las filas declaradas y el tipo de cada "
             "columna. Las afirmaciones que cruzan dos tablas quedan para calidad-datos (ver Límites).\n")
    L.append("## 6. Columnas que no llegan al análisis\n")
    L.append("No hay código de carga anterior en `scripts/`: ninguna columna se descarta ni se deja de leer. "
             "Las 22 tablas llegan enteras.\n" if not r["columnas_que_no_llegan"] else
             "\n".join(f"- `{c['tabla']}.{c['columna']}`: {c['motivo']}." for c in r["columnas_que_no_llegan"]))
    L.append("## 7. Filtros de negocio\n")
    L.append("Las reglas no quitan filas de las tablas; dicen qué filas no entran en un cálculo. Se cuentan aquí y "
             "no se aplican.\n")
    for f in r["filtros_de_negocio"]:
        L.append(f"- {f['regla']}: {_fmt(f['filas_afectadas'])} filas de `{f['tabla']}`.")
    L.append("\n## 8. Decisiones de negocio pendientes\n")
    if r["pendientes"]:
        for p in r["pendientes"]:
            L.append(f"- **{p['id']}** · `{p['tabla']}.{p['columna']}`. {p['pregunta']} Lecturas posibles: "
                     + "; ".join(f"({chr(97 + i)}) {o}" for i, o in enumerate(p["opciones"])) + ".")
    else:
        L.append("Ninguna columna queda en decisión de negocio.")
    L.append("\n## 9. Lo que no se puede saber\n")
    cols_nssb = [f"`{t['tabla']}.{c['columna']}`" for t in r["tablas"] for c in t["campos"]
                 if c["clase"] == "no_se_puede_saber"]
    L.append("Columnas en esta clase: " + (", ".join(cols_nssb) if cols_nssb else "ninguna") + ".\n")
    L.append("Lo que estas tablas no dejan saber, aunque cada columna esté resuelta:")
    for n in r["no_se_puede_saber"]:
        L.append(f"- {n['que']} (`{n['tabla']}`; {n['procedencia']}).")
    L.append("\n## 10. Datos personales\n")
    dp = r["datos_personales"]
    if not dp["proteccion_existe"]:
        L.append("No existe `docs/fuentes/proteccion-datos.json`: los datos no pasaron por el paso de "
                 "protección. Las reglas de negocio (§9) dicen que no hay datos personales: clientes, proveedores y "
                 "comerciales van con código y los responsables por su cargo.")
    L.append(f"El script buscó correos, DNI, NIE, IBAN y teléfonos en las {dp['columnas_revisadas']} columnas de "
             f"texto. Columnas con un patrón de dato personal: "
             + (", ".join(f"`{x['tabla']}.{x['columna']}` ({x['patron']})" for x in dp["encontrados"])
                if dp["encontrados"] else "ninguna") + ". Este paso no usa ni deja ninguna columna de datos "
             "personales.\n")
    L.append("## 11. Límites\n")
    for lim in r["limites"]:
        L.append(f"- {lim}")
    L.append("")
    return "\n".join(L)


# =====================================================================================================================
# 8 · Ejecución
# =====================================================================================================================

def principal():
    """Lee, perfila, valida y escribe el JSON y el Markdown; para con ERROR si falla una comprobación."""
    inicio = datetime.now()
    resultado = {"metodo": METODO, "version_metodo": VERSION_METODO, "script": "scripts/01_diccionario_datos.py",
                 "fecha_datos": FECHA_DATOS, "fecha_ejecucion": inicio.isoformat(timespec="seconds"),
                 "entradas": [], "resultado": {}, "pendientes": []}
    try:
        # 8.1 · huellas antes de leer nada
        huellas_antes = {t: huella(RAW / f"{t}.csv") for t in TABLAS}

        # 8.2 · lectura de las tablas y de los documentos de la organización
        D, info = {}, {}
        for t in TABLAS:
            D[t], info[t] = leer_tabla(RAW / f"{t}.csv")
        org = leer_diccionario_org(DICCIONARIO_ORG.read_text(encoding="utf-8"))
        manifiesto = json.loads(MANIFIESTO.read_text(encoding="utf-8"))
        schema = leer_schema_ini(SCHEMA_INI.read_text(encoding="utf-8"))

        # 8.3 · separador decimal medido en las columnas que el diccionario declara decimales
        for t in TABLAS:
            decs = [c for c, v in org.get(t, {}).get("columnas", {}).items() if v["tipo"] in ("decimal2", "decimal4")]
            con_coma = sum(int(D[t][c].str.contains(",", regex=False).sum()) for c in decs if c in D[t])
            info[t]["decimal"] = None if not decs else ("," if con_coma else ".")
            if con_coma:
                info[t]["avisos"].append(f"{con_coma} valores decimales con coma")

        # 8.4 · controles del origen: filas y huella frente al manifiesto que entregó administración
        medido = {t: {"filas": len(D[t]), "columnas": D[t].shape[1], "sha256": huellas_antes[t]} for t in TABLAS}
        controles = {t: {"filas": manifiesto["filas"].get(t), "sha256": manifiesto["huellas_sha256"].get(t)}
                     for t in TABLAS}
        fallos_control = comparar_controles(medido, controles)

        # 8.5 · el diccionario
        tablas_json, contradicciones, pendientes, esperadas, instrucciones, personales = construir(
            D, info, org, manifiesto, schema)
        filtros = [{"regla": f["regla"], "tabla": f["tabla"], "filas_afectadas": f["filas"](D)} for f in FILTROS]

        # 8.6 · huellas después y validación del §9
        huellas_despues = {t: huella(RAW / f"{t}.csv") for t in TABLAS}
        cambiadas = huellas_cambiadas(huellas_antes, huellas_despues)
        resultado.update({
            "entradas": [{"ruta": f"data/raw/{t}.csv", "sha256": huellas_antes[t], "filas": len(D[t]),
                          "columnas": D[t].shape[1], "bytes": (RAW / f"{t}.csv").stat().st_size} for t in TABLAS],
            "total_filas": sum(len(D[t]) for t in TABLAS), "total_columnas": sum(D[t].shape[1] for t in TABLAS),
            "total_bytes": sum((RAW / f"{t}.csv").stat().st_size for t in TABLAS),
            "entorno": {"python": sys.version.split()[0], "pandas": pd.__version__, "ejecutable": Path(sys.executable).name},
            "contexto_usado": ["docs/negocio/reglas-negocio.md (versión 1.5)",
                               "docs/negocio/01_ficha_del_caso.md", DOC, "data/raw/README.md",
                               "data/raw/manifest.json", "data/raw/schema.ini",
                               "informes/reconocimiento/reconocimiento_de_los_datos.ipynb, secciones 2, 11, 12 y 14"],
            "parametros": [{"nombre": k, "valor": v, "origen": "por defecto del método"}
                           for k, v in PARAMETROS.items()],
            "diccionario_organizacion": DOC, "tablas": tablas_json, "contradicciones": contradicciones,
            "contradicciones_esperadas": esperadas, "columnas_que_no_llegan": [], "filtros_de_negocio": filtros,
            "no_se_puede_saber": NO_SE_PUEDE_SABER, "instrucciones_en_texto": instrucciones,
            "datos_personales": {"proteccion_existe": PROTECCION.exists(), "encontrados": personales,
                                 "columnas_revisadas": sum(1 for t in tablas_json for c in t["campos"]
                                                           if c["tipo_declarado"] in (None, "texto"))},
            "controles": {"contra": "data/raw/manifest.json", "fallos": fallos_control},
            "huellas_iguales_al_final": not cambiadas, "huellas_cambiadas": cambiadas,
            "pendientes": pendientes,
            "limites": [
                "El diccionario describe una tabla cada vez. Las claves huérfanas o repetidas entre tablas se ven "
                "primero en el apartado «Cruces entre tablas» de calidad-datos y se controlan al cruzarlas con "
                "integracion-datos.",
                "Las afirmaciones del diccionario de la organización que unen dos tablas (la cuenta del maestro, el 602 "
                "de los consumos, el 628 de la energía, el 602 de MANT del presupuesto de mantenimiento, la pérdida de "
                "producción con la ley del mes) y las fórmulas de las obras y de la energía no se comprueban aquí: "
                "las mira calidad-datos.",
                "La detección de datos personales mira columnas enteras con patrones de correo, DNI, NIE, IBAN y "
                "teléfono; un nombre dentro de texto libre no lo caza.",
                "Las descripciones «sin confirmar» son deducciones y no se usan como regla.",
                "El rol «texto_libre» se usa también para las etiquetas descriptivas (nombres, cargos, descripciones), "
                "que no son categorías de análisis.",
            ],
        })
        fallos = validar(resultado) + fallos_control + [f"{t}: la huella cambió" for t in cambiadas]

        # 8.7 · estado: ERROR si falla una comprobación; PARADO si hay un dato personal; AVISO con pendientes
        if fallos:
            estado, riesgo = "ERROR", "alto"
            resumen = "Falló una comprobación del script: " + "; ".join(fallos[:5])
        elif personales:
            estado, riesgo = "PARADO", "alto"
            resumen = "Hay columnas con un patrón de dato personal: el trabajo para y se avisa (reglas de negocio §9)."
        else:
            n_dec = sum(1 for t in tablas_json for c in t["campos"] if c["clase"] == "decision_de_negocio")
            estado = "AVISO" if (pendientes or contradicciones) else "OK"
            riesgo = "medio" if pendientes else "bajo"
            resumen = (f"{len(TABLAS)} tablas y {resultado['total_columnas']} columnas descritas; "
                       f"{len(contradicciones)} contradicciones con el diccionario de la organización y {n_dec} "
                       f"columnas en decisión de negocio, con {len(pendientes)} preguntas. No hubo paso de protección "
                       "de datos: no existe proteccion-datos.json; las reglas de negocio §9 dicen que no hay datos personales.")
        resultado["resultado"] = {"estado": estado, "riesgo": riesgo, "resumen": resumen,
                                  "artefactos": ["docs/fuentes/diccionario-datos-origen.json",
                                                 "docs/fuentes/diccionario-datos-origen.md"],
                                  "siguiente": "calidad-datos, con su plan aprobado antes del script",
                                  "fallos": fallos}
        resultado["duracion_segundos"] = round((datetime.now() - inicio).total_seconds(), 2)
    except Exception as exc:  # la regla 5 del bloque común: el JSON se escribe también cuando falla
        resultado["resultado"] = {"estado": "ERROR", "riesgo": "alto", "resumen": f"fallo técnico: {exc!r}",
                                  "artefactos": [], "siguiente": "arreglar el script", "fallos": [repr(exc)]}
        SALIDA_JSON.parent.mkdir(parents=True, exist_ok=True)
        SALIDA_JSON.write_text(json.dumps(resultado, ensure_ascii=False, indent=1, allow_nan=False, default=str),
                               encoding="utf-8")
        raise

    # 8.8 · escritura: el JSON y el Markdown de la misma ejecución; después se comprueba que dicen lo mismo
    SALIDA_JSON.parent.mkdir(parents=True, exist_ok=True)
    SALIDA_JSON.write_text(json.dumps(resultado, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
    SALIDA_MD.write_text(informe_md(resultado), encoding="utf-8")
    releido = json.loads(SALIDA_JSON.read_text(encoding="utf-8"))
    md = SALIDA_MD.read_text(encoding="utf-8")
    if releido["fecha_ejecucion"] not in md or _fmt(releido["total_filas"]) not in md:
        raise RuntimeError("el Markdown no corresponde a la ejecución del JSON")

    print(Path(sys.executable).name)
    print(f"estado {resultado['resultado']['estado']} · {resultado['total_filas']} filas · "
          f"{len(resultado['contradicciones'])} contradicciones · {len(resultado['pendientes'])} pendientes · "
          f"{resultado['duracion_segundos']} s")
    for f in resultado["resultado"]["fallos"]:
        print("FALLO:", f)
    return 1 if resultado["resultado"]["estado"] == "ERROR" else 0


if __name__ == "__main__":
    sys.exit(principal())
