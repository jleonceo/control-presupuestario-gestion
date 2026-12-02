---
titulo: Registro de transformaciones de Coureval
estado: vivo; solo acumula fichas
fecha_documento: 2026-11-27
dueno: persona responsable del proyecto (decide) · equipo de análisis (mantiene)
---

# Registro de transformaciones

Cada ficha cuenta una regla que se añade, cambia o retira en los datos del caso, con su comprobación y cómo deshacerla.
Una ficha no se borra ni se reescribe: si una regla cambia, entra una ficha nueva que lo dice. Las cifras de cada ficha
salen de `informes/correccion-datos.json` de la ejecución del 27/11/2026 (2026-11-27T20:37:52).

## R-001 · Cada columna al tipo de su rol

**1. Tabla y columna.** Las 22 tablas de `data/raw/`, con sus 180 columnas. Cambian de tipo 72: 42 magnitudes
decimales, 7 magnitudes enteras, 22 fechas y la fecha con hora de `sucesos_mantenimiento.fecha_inicio`. La lista
entera, columna a columna, está en `correcciones` del JSON (fichas R-001).

**2. Cómo estaba.** Los CSV llegan como texto: punto decimal y fechas aaaa-mm-dd, como dice `data/raw/README.md`. Se
leen con `dtype=str` y `keep_default_na=False`, así que ninguna celda se interpreta al leer.

**3. Problema.** Con el texto no se suma un importe ni se compara una fecha. El diccionario del origen da a cada
columna su rol: identificador, clave, código, categórica, texto libre, magnitud o fecha.

**4. Decisión.** Petición 07 del 27/11/2026, aprobada por la persona responsable:
- las magnitudes pasan a número: a entero las que el diccionario declara enteras, a decimal las demás;
- las fechas pasan a fecha sin hora (date32, que llega al 9999-12-31 de `centros_coste.valido_hasta`);
- `sucesos_mantenimiento.fecha_inicio` conserva la hora;
- los identificadores, los códigos y las claves se quedan como texto, con sus ceros a la izquierda (`documento`,
  `cuenta`, `pedido`). Así se quedan también los 11 códigos que el diccionario declara enteros, como `ejercicio` y
  `periodo`, aunque la tabla de tipos de la calidad les daba entero;
- un tipo que ya está bien no es una corrección: las columnas de texto no cambian.

Es una corrección técnicamente inequívoca: el formato de cada columna se censa antes de convertir y
ningún valor se convierte a la fuerza.

**5. Qué se hizo.** En `scripts/03_correccion_datos.py`, apartado 2.2:

```python
destino = destino_de(tabla, col, campo["rol"], campo["tipo_declarado"])
censo = censar_formato(df[col], destino)          # vacíos, con formato y sin formato
tipado[col] = convertir_columna(df[col], destino)  # para si un valor no tiene el formato demostrado
```

Una celda vacía del CSV queda como nulo de su tipo. El CSV no distingue entre vacío y nulo, así que no es un relleno
ni un valor nuevo. En las columnas de texto son 58.193 celdas; en las convertidas, 346.

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 07
, que la persona responsable aprobó el 27/11/2026.

**7. Comprobación.**
- Filas: 25.254 antes y después. Columnas: 180 antes y después, con los mismos nombres.
- Las 72 columnas convertidas no tienen ningún valor sin el formato demostrado.
- Las 49 magnitudes suman lo mismo al céntimo, con Decimal sobre el CSV y sobre el Parquet leído. Por ejemplo,
  `extracto_sap.importe` da 66.245.899,53 € antes y después.
- Comparando cada celda del Parquet con su CSV, llevadas las dos al mismo tipo, solo difieren las 4.242 de R-002.
- La huella SHA-256 de `data/raw/` es la misma al empezar y al terminar.

**8. Cómo quedó.** `data/processed/<tabla>_corregido.parquet`, uno por tabla. El tipo con que quedó escrita cada
columna está en `campos_salida` del JSON: `date32[day]`, `timestamp[ms]`, `int64`, `double` o `large_string`.

**9. Cómo deshacer.** Leer los CSV de `data/raw/`, que no se tocan. Para volver al texto desde el Parquet: los números,
con su forma decimal; las fechas, en aaaa-mm-dd; la fecha con hora, en aaaa-mm-dd hh:mm:ss; los nulos, como celda vacía.

## R-002 · El suceso 0 de los pedidos pasa a vacío

**1. Tabla y columna.** `pedidos.id_suceso`.

**2. Cómo estaba.** 4.242 de los 4.782 pedidos llevan el valor 0. Los otros 540 llevan el número del suceso de
mantenimiento al que corresponde el repuesto.

**3. Problema.** El 0 no es un suceso: es el código de «no es un repuesto». Leído como un valor, haría pasar esos
pedidos por un suceso que no existe.

**4. Decisión.** Petición 07 del 27/11/2026. El código está documentado en `data/raw/diccionario.md`, tabla `pedidos`
(«0 si no es un repuesto»). Pasar a nulo un código de ausencia documentado es técnicamente inequívoco. Ningún otro cero cambia: los demás ceros que el plan de calidad llama «no aplica» son cantidades
que valen cero.

**5. Qué se hizo.** En `scripts/03_correccion_datos.py`, apartado 2.3, con la regla de `CODIGOS_DE_AUSENCIA`:

```python
es_codigo = (serie == codigo).fillna(False).astype(bool)  # solo el «0» exacto; «10» o «540» no
return serie.mask(es_codigo), int(es_codigo.sum())
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 07, aprobada por la persona
responsable el 27/11/2026.

**7. Comprobación.**
- Vacíos de `id_suceso`: 0 antes y 4.242 después, tantos como ceros había.
- Los 540 pedidos con suceso conservan su valor.
- Ninguna otra celda de las 22 tablas cambia de valor.

**8. Cómo quedó.** `id_suceso` es texto en `data/processed/pedidos_corregido.parquet`, con 4.242 nulos.

**9. Cómo deshacer.** Escribir 0 en los nulos de `id_suceso`. La columna no tenía ningún vacío en el origen, así que
cada nulo es un 0 del CSV.

## R-003 · Lo que se deja sin cambios y las 15 cuestiones de la calidad

**1. Tabla y columna.** Los 35 problemas de `informes/calidad-datos.json`, de C-01 a C-35. Sus 15 cuestiones:
RC-01 a RC-12, PQ-C-12, PQ-C-13 y PQ-C-26. También los nombres de las 180 columnas.

**2. Cómo estaba.** La calidad dejó los 35 problemas sin corregir y las 15 cuestiones para la persona responsable, con
estado AVISO.

**3. Problema.** Hacía falta decidir, uno a uno, si cada problema se corrige. Las cuestiones tenían que cerrarse con
una de las opciones que ofreció la calidad.

**4. Decisión.** Petición 07 del 27/11/2026. Ningún problema se corrige: el motivo de cada uno está en `sin_cambios` del
JSON. Problema a problema:
- C-01, C-02 y C-16 describen la estructura; la transformación los tiene en cuenta;
- C-03 a C-09 son vacíos normales (reglas de negocio §5) y no se rellenan;
- C-10: los 50 años son la vida útil de los edificios industriales en las políticas, apartado 6;
- C-11, C-14 y C-15 se parecen sin ser el mismo hecho;
- C-12: las dos partidas de −9.032 € son la liquidación de enero y de febrero de 2026 de P1.03;
- C-13 son plazos de un mismo contrato o pedidos de obras distintas;
- C-17: la categoría del proveedor no la usa ninguna pregunta;
- C-18, C-19 y C-32 se revisan con su responsable (D10 y D3);
- C-20 es una imputación errónea de D14 que corrige su responsable; la clasifica la conciliación;
- C-21 a C-25 y C-33 son diferencias de la financiera con la analítica que clasifica la conciliación (D14);
- C-26: el importe del fichero es el cobrado;
- C-27 a C-30 y C-35 caen fuera de «Lo esperable»; se explican con control de gestión (reglas de negocio §13);
- C-31: ponerlos a cero dejaría siete repartos sin sumar 1, en contra de D5;
- C-34: las obras sin terminar no entran en el margen ni en las horas (reglas de negocio §7).

Las 15 cuestiones quedan decididas: RC-01 a RC-12, «no aprobarla»; PQ-C-12, «dos apuntes reales: se quedan los dos»;
PQ-C-13, «pedidos distintos: se quedan todos»; PQ-C-26, «el del fichero, que es el que se cobró». Los nombres de
columna se quedan como llegan: ninguno cambia al normalizarlos y la petición pide los mismos.

La fecha 9999-12-31 de `centros_coste.valido_hasta` es el fin abierto de un centro que sigue y se queda.

**5. Qué se hizo.** Nada en los datos. El script lleva los motivos y las decisiones en su bloque de decisiones
(apartados 1.3 y 1.4) y comprueba, antes de corregir, que cada decisión responde a un pendiente real con una opción
ofrecida y que cada problema tiene su motivo:

```python
fallos = comprobar_decisiones(calidad)  # si falla, el script para sin corregir nada
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 07. El sí de la persona
responsable a esa petición cierra las 15 cuestiones.

**7. Comprobación.** Los 35 problemas están una vez cada uno en `sin_cambios`. Las 15 cuestiones están en
`decisiones_usuario` con su fecha y su fuente; `pendientes` queda vacío.

**8. Cómo quedó.** Los valores de esos problemas llegan a `data/processed/` tal como estaban en `data/raw/`, con su
tipo de R-001.

**9. Cómo deshacer.** No hay nada que deshacer en los datos. Para corregir uno de esos problemas más adelante, entra una
ficha nueva con su regla.

## R-004 · Las siete dimensiones y el cruce 1

<!-- transformacion: dimensiones · firma: 62d1f37bba1d95fe -->

**1. Tabla y columna.** `dim_centro_coste` con `clase_centro` y `medida_actividad`; `dim_cuenta` con `flexibiliza`; `dim_proyecto`, de `elementos_pep` con los atributos de `proyectos`; `dim_activo`, `dim_proveedor`, `dim_cliente` y `dim_comercial` sin columnas nuevas.

**2. Cómo estaba.** Los maestros corregidos (centros, cuentas, activos, proveedores, clientes y comerciales), con los elementos de proyecto y los proyectos en dos tablas. No había clase de centro, medida de actividad ni marca de las cuentas que se flexibilizan.

**3. Problema o finalidad.** El presupuesto flexible (D4), el reparto (D5) y el coste por tonelada necesitan saber la clase de cada centro, su medida de actividad y qué cuentas se flexibilizan. La previsión a terminación lee el proyecto de cada elemento.

**4. Decisión.** Reglas de transformación §1: la clase sale de `nodo_jerarquia` (reglas de negocio §3, diseño §3); la medida, de D4 punto 2; `flexibiliza`, de D4 punto 1. El proyecto se junta al elemento con el cruce 1 del plan, N:1 por la izquierda. `importe_aprobado` es del proyecto: se repite en cada elemento y no se suma.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 3. La clase lleva `SIN_REGLA` por defecto y el script para si algún centro lo recibe.

```python
def construir_dim_centro(cc):
    """dim_centro_coste: clase_centro desde nodo_jerarquia (np.select con SIN_REGLA) y medida_actividad de D4."""
    nodo = cc["nodo_jerarquia"]
    condiciones, clases = [], []
    for modo, patron, clase in REGLAS_NODO:
        c = nodo.eq(patron) if modo == "igual" else nodo.str.startswith(patron)
        condiciones.append(c.fillna(False).astype(bool).to_numpy())
        clases.append(clase)
    clase = np.select(condiciones, clases, default=SIN_REGLA)
    sin_regla = int((clase == SIN_REGLA).sum())
    if sin_regla:
        raise Parada(f"{sin_regla} centros con un nodo_jerarquia que no está en las reglas: clase {SIN_REGLA}")
    d = cc.copy()
    d["clase_centro"] = clase
    medida = pd.Series([None] * len(d), index=d.index, dtype="object")
    principal, auxiliar = d["clase_centro"].eq("principal"), d["clase_centro"].eq("auxiliar")
    medida[principal] = d.loc[principal, "centro_coste"].map(MEDIDA_PRINCIPAL)
    medida[auxiliar] = MEDIDA_AUXILIARES
    sin_medida = int((principal & medida.isna()).sum())
    if sin_medida:
        raise Parada(f"{sin_medida} centros principales sin medida de actividad en D4")
    d["medida_actividad"] = medida.astype("str")
    return d
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día.

**7. Comprobación.** Filas de las dimensiones, las de su tabla: `dim_centro_coste`, 10; `dim_cuenta`, 20; `dim_proyecto`, 583; `dim_activo`, 66; `dim_proveedor`, 60; `dim_cliente`, 521; `dim_comercial`, 3. Claves repetidas: 0. Principales: EXPE, FLOT, MOLI, TRIT. Auxiliares: ADMI, ENER, LABO, MANT. División solar: GGSO, MONT. `flexibiliza` es verdadero en 602, 607, 624, 628. Elementos sin proyecto: 0; el presupuesto de los elementos suma lo mismo antes y después.

**8. Cómo quedó.** `data/processed/dim_*.parquet`, una tabla por dimensión.

**9. Cómo deshacer.** Borrar las siete `dim_*.parquet`. Las tablas corregidas no cambian.

## R-005 · Las tablas de hechos con su mes y la amortización en dos

<!-- transformacion: hechos_mes · firma: 1d5b057511e9320c -->

**1. Tabla y columna.** Catorce tablas de hechos más `claves_reparto`, con la columna nueva `mes`. `hechos_amortizacion_fiscal` lleva `anio` en su lugar; `hechos_flujos_proyecto` no lleva mes.

**2. Cómo estaba.** Cada tabla traía su fecha (día, día y hora, o ejercicio y periodo en texto). La amortización mezclaba el área 1, contable por mes, con el área 15, fiscal por año.

**3. Problema o finalidad.** Cada hecho se une al Calendario por el primer día de su mes (diseño §6). Si las dos áreas fueran juntas, la fiscal fechada el 1 de diciembre se sumaría a la contable de diciembre.

**4. Decisión.** Reglas de transformación §2 y decisión 1 del diseño. El mes de los pedidos es el de recepción, porque el real nace con la entrada (D2); el de las obras, el de fin (reglas de negocio §5). `acumulada` es un saldo que no se suma entre meses ni entre años.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 4.

```python
def separar_amortizacion(am):
    """Parte la amortización: área 1 contable con mes; área 15 fiscal con anio, el año cerrado (diseño, decisión 1)."""
    otras = ~am["area_amortizacion"].isin([AREA_CONTABLE, AREA_FISCAL])
    if otras.any():
        raise Parada(f"{int(otras.sum())} filas de amortización de un área que no es la {AREA_CONTABLE} ni la {AREA_FISCAL}")
    contable = am.loc[am["area_amortizacion"].eq(AREA_CONTABLE)].reset_index(drop=True)
    contable["mes"] = mes_de(contable["periodo"])
    fiscal = am.loc[am["area_amortizacion"].eq(AREA_FISCAL)].reset_index(drop=True)
    fiscal["anio"] = a_fecha(fiscal["periodo"]).dt.year.astype("int64")
    return contable, fiscal
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día.

**7. Comprobación.** Cada tabla tiene las filas de su origen: `hechos_partidas`, 11.067; `hechos_presupuesto`, 2.292; `hechos_presupuesto_mantenimiento`, 144; `hechos_mayor`, 669; `hechos_pedidos`, 4.782; `hechos_actividad`, 368; `hechos_consumos`, 92; `hechos_energia`, 368; `claves_reparto`, 736; `hechos_balance_inmovilizado`, 46; `hechos_sucesos_mantenimiento`, 860; `hechos_obras`, 571; `hechos_flujos_proyecto`, 11; `hechos_amortizacion_contable`, 1.844; `hechos_amortizacion_fiscal`, 134. Las partidas suman 66.245.899,53 €; el presupuesto, 71.965.509,65 €. Amortización contable: 1.844 filas con 9.776.298,67 € de dotación. Fiscal: 134 filas con 7.061.037,52 €. Juntas suman las 1.978 filas y los 16.837.336,19 € de la corrección. Quedan sin mes 73 pedidos sin recibir y 13 obras sin terminar.

**8. Cómo quedó.** `data/processed/hechos_*.parquet` y `claves_reparto.parquet`, con las columnas de su tabla corregida más `mes` o `anio`.

**9. Cómo deshacer.** Borrar esas tablas. Las tablas corregidas no cambian.

## R-006 · La clase D16 y el pedido avisado en los cruces 2 y 3

<!-- transformacion: d16_avisado · firma: e21b19fcc4ebee0d -->

**1. Tabla y columna.** `hechos_pedidos.clase_d16` y `hechos_pedidos.avisado`; en `hechos_partidas`, `fecha_pedido`, `clase_d16` y `avisado` de su pedido.

**2. Cómo estaba.** El pedido traía su `id_suceso` y sus fechas; la partida, su `pedido`. Ninguna tabla decía la clase de mantenimiento ni si el pedido estuvo en el comprometido de un cierre anterior.

**3. Problema o finalidad.** D16 separa el real de repuestos de mantenimiento en correctivo, preventivo y resto. D17 mide qué parte del sobrecoste se vio antes de recibir lo pedido.

**4. Decisión.** Reglas de transformación §3. Correctivo, un pedido ligado a una parada de tipo avería; preventivo, a una de tipo mantenimiento; resto, todo lo demás, sin suceso o de otro tipo (D16). Avisado, si se pidió antes del primer día del mes en que se recibe; vacío si no se ha recibido (D17). Un `id_suceso` que no está en las paradas recibe `SIN_REGLA` y para el script.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 5.

```python
def clase_d16_de_pedidos(pedidos, sucesos):
    """Clase D16 de cada pedido por el tipo de su parada (cruce 2). Sin suceso es id_suceso vacío; un id_suceso que
    no está en las paradas recibe SIN_REGLA y para el script."""
    df, info = cruzar(2, "hechos_pedidos", "hechos_sucesos_mantenimiento", pedidos, sucesos[["id_suceso", "tipo"]],
                      ["id_suceso"], "N:1", "left",
                      [(c, c, "partida") for c in ("importe_pedido", "importe_recibido", "importe_facturado")])
    tipo = df["tipo"]
    condiciones = [tipo.eq(TIPO_CORRECTIVO).fillna(False), tipo.eq(TIPO_PREVENTIVO).fillna(False),
                   df["id_suceso"].isna(), tipo.notna()]
    clase = np.select([c.astype(bool).to_numpy() for c in condiciones],
                      ["correctivo", "preventivo", "resto", "resto"], default=SIN_REGLA)
    sin_regla = int((clase == SIN_REGLA).sum())
    info["sin_regla"] = sin_regla
    if sin_regla:
        raise Parada(f"{sin_regla} pedidos con un id_suceso que no está en las paradas: clase {SIN_REGLA}", info)
    por_pedido = pd.Series(clase, index=df["pedido"].to_numpy())
    return pedidos["pedido"].map(por_pedido).astype("str"), info
```

```python
def calcular_avisado(fecha_pedido, fecha_recepcion):
    """D17: verdadero si el pedido es anterior al primer día del mes en que se recibe; vacío si no se ha recibido."""
    pedido = a_fecha(fecha_pedido)
    mes_recepcion = mes_de(fecha_recepcion)
    avisado = pd.Series(pd.array((pedido < mes_recepcion).to_numpy(), dtype="boolean"), index=fecha_pedido.index)
    avisado[mes_recepcion.isna().to_numpy() | pedido.isna().to_numpy()] = pd.NA
    return avisado
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día.

**7. Comprobación.** Pedidos por clase: `correctivo`, 312; `preventivo`, 223; `resto`, 4.247. Avisados, 2.826; sin avisar, 1.883; sin recibir, 73. Partidas sin pedido, 6.358, con las tres columnas vacías. Partidas de la 602 de mantenimiento: correctivo 312 y 2.742.462,51 €; preventivo 223 y 2.007.973,16 €; resto 2.712 y 1.478.303,21 €. Ningún pedido ni ninguna partida gana o pierde filas.

**8. Cómo quedó.** Tres columnas nuevas en `hechos_pedidos.parquet` y en `hechos_partidas.parquet`.

**9. Cómo deshacer.** Quitar esas columnas o volver a generar las dos tablas sin ellas. Las tablas corregidas no cambian.

## R-007 · La tabla de real y presupuesto con los cruces 4 a 7

<!-- transformacion: real_presupuesto · firma: 5a5443f20a1bdd46 -->

**1. Tabla y columna.** Tabla nueva `real_presupuesto_mes`: `centro_coste`, `cuenta`, `mes`, `presupuesto`, `real`, `mes_cerrado`, `clase_centro`, `medida_actividad`, `naturaleza`, `comportamiento`, `flexibiliza`, `toneladas_reales` y `toneladas_presupuestadas`.

**2. Cómo estaba.** El presupuesto venía por centro, cuenta y mes; el real, en partidas sueltas.

**3. Problema o finalidad.** Es la base de las preguntas 1 a 5: el presupuesto y el real al mismo grano, con lo que necesita el presupuesto flexible (D4).

**4. Decisión.** Reglas de transformación §4 y diseño §8. Las partidas de gasto con centro se suman por centro, cuenta y mes. El cruce 4 va completo por los dos lados: sin fila de presupuesto queda vacío (D10); en un mes cerrado sin partidas el real vale cero; en noviembre y diciembre de 2026 queda vacío (reglas de negocio §5). Las toneladas presupuestadas son las cuatro cifras de D4 punto 3. Toneladas e importes no se suman entre centros.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 6. Los importes se suman en céntimos enteros.

```python
def toneladas_presupuestadas(medida, mes):
    """Actividad presupuestada de D4, punto 3: la de agosto o la de un mes normal de cada medida; vacía sin medida."""
    agosto = mes.dt.month.eq(MES_AGOSTO)
    normal = medida.map({k: v["normal"] for k, v in TONELADAS_PRESUPUESTADAS.items()})
    de_agosto = medida.map({k: v["agosto"] for k, v in TONELADAS_PRESUPUESTADAS.items()})
    return de_agosto.where(agosto, normal).astype("float64")
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día.

**7. Comprobación.** 2.336 filas: 2.189 con presupuesto y real, 103 solo con presupuesto (96 de meses sin cerrar y 7 de meses cerrados) y 44 solo con real. Presupuesto, 71.965.509,65 €; real, 67.993.228,88 € de 7.380 partidas de gasto con centro. Las dos sumas cuadran al céntimo con su origen. Toneladas reales con dato en 1.829 filas.

**8. Cómo quedó.** `data/processed/real_presupuesto_mes.parquet`, sin clave repetida.

**9. Cómo deshacer.** Borrar `real_presupuesto_mes.parquet`. Ninguna otra tabla depende de ella.

## R-008 · La tabla de real y presupuesto con los cruces 4 a 7

<!-- transformacion: real_presupuesto · firma: 9b8b6a5186e7c27d -->

La regla de esta transformación cambió: esta ficha sustituye a la anterior.

**1. Tabla y columna.** Tabla nueva `real_presupuesto_mes`: `centro_coste`, `cuenta`, `mes`, `presupuesto`, `real`, `mes_cerrado`, `clase_centro`, `medida_actividad`, `naturaleza`, `comportamiento`, `flexibiliza`, `toneladas_reales` y `toneladas_presupuestadas`.

**2. Cómo estaba.** El presupuesto venía por centro, cuenta y mes; el real, en partidas sueltas.

**3. Problema o finalidad.** Es la base de las preguntas 1 a 5: el presupuesto y el real al mismo grano, con lo que necesita el presupuesto flexible (D4).

**4. Decisión.** Reglas de transformación §4 y diseño §8. Las partidas de gasto con centro se suman por centro, cuenta y mes. El cruce 4 va completo por los dos lados: sin fila de presupuesto queda vacío (D10); en un mes cerrado sin partidas el real vale cero; en noviembre y diciembre de 2026 queda vacío (reglas de negocio §5). Las toneladas presupuestadas son las de D4 punto 3: trituración y los auxiliares, 1,2 millones al año; molienda y flotación, las suyas, con su rendimiento sobre trituración; expediciones, las de concentrado. Toneladas e importes no se suman entre centros.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 6. Los importes se suman en céntimos enteros.

```python
def toneladas_presupuestadas(medida, mes, centro=None):
    """Actividad presupuestada de D4, punto 3: la de agosto o la de un mes normal de cada medida; vacía sin medida.

    Molienda y flotación llevan la suya, con su rendimiento sobre trituración (reglas 1.8); los demás centros, la de
    su medida.
    """
    agosto = mes.dt.month.eq(MES_AGOSTO)
    normal = medida.map({k: v["normal"] for k, v in TONELADAS_PRESUPUESTADAS.items()})
    de_agosto = medida.map({k: v["agosto"] for k, v in TONELADAS_PRESUPUESTADAS.items()})
    if centro is not None:
        # El centro manda sobre la medida donde tiene cifra propia
        propio_normal = centro.map({k: v["normal"] for k, v in TONELADAS_POR_CENTRO.items()})
        propio_agosto = centro.map({k: v["agosto"] for k, v in TONELADAS_POR_CENTRO.items()})
        normal = propio_normal.where(propio_normal.notna(), normal)
        de_agosto = propio_agosto.where(propio_agosto.notna(), de_agosto)
    return de_agosto.where(agosto, normal).astype("float64")
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día. Las toneladas de molienda y flotación cambiaron el 28/11/2026 con la versión 1.8 de las reglas, que la dirección financiera aprobó ese día.

**7. Comprobación.** 2.336 filas: 2.189 con presupuesto y real, 103 solo con presupuesto (96 de meses sin cerrar y 7 de meses cerrados) y 44 solo con real. Presupuesto, 71.965.509,65 €; real, 67.993.228,88 € de 7.380 partidas de gasto con centro. Las dos sumas cuadran al céntimo con su origen. Toneladas reales con dato en 1.829 filas.

**8. Cómo quedó.** `data/processed/real_presupuesto_mes.parquet`, sin clave repetida.

**9. Cómo deshacer.** Borrar `real_presupuesto_mes.parquet`. Ninguna otra tabla depende de ella.

## R-009 · La tabla de real y presupuesto con los cruces 4 a 7

<!-- transformacion: real_presupuesto · firma: feea2ea86d8e7e68 -->

La regla de esta transformación cambió: esta ficha sustituye a la anterior.

**1. Tabla y columna.** Tabla nueva `real_presupuesto_mes`: `centro_coste`, `cuenta`, `mes`, `presupuesto`, `real`, `mes_cerrado`, `clase_centro`, `medida_actividad`, `naturaleza`, `comportamiento`, `flexibiliza`, `toneladas_reales` y `toneladas_presupuestadas`.

**2. Cómo estaba.** El presupuesto venía por centro, cuenta y mes; el real, en partidas sueltas.

**3. Problema o finalidad.** Es la base de las preguntas 1 a 5: el presupuesto y el real al mismo grano, con lo que necesita el presupuesto flexible (D4).

**4. Decisión.** Reglas de transformación §4 y diseño §8. Las partidas de gasto con centro se suman por centro, cuenta y mes. El cruce 4 va completo por los dos lados: sin fila de presupuesto queda vacío (D10); en un mes cerrado sin partidas el real vale cero; en noviembre y diciembre de 2026 queda vacío (reglas de negocio §5). Las toneladas presupuestadas son las de D4 punto 3, calculadas con los datos y todos sus decimales: el peso de agosto sale del presupuesto de la 628 de la planta sin la división solar; el rendimiento de molienda, flotación y expedición, de sus toneladas reales de 2023 a 2025 sobre las de trituración; trituración y los auxiliares, 1,2 millones al año. Toneladas e importes no se suman entre centros.

**5. Qué se hizo.** En `scripts/05_transformacion_datos.py`, apartado 6. Los importes se suman en céntimos enteros.

```python
def calcular_actividad(hp, hact, dcc):
    """Actividad presupuestada de D4, punto 3, con los datos y todos sus decimales (reglas de negocio 1.12).

    - peso de agosto: presupuesto de la cuenta 628 de los centros de la planta (clase distinta de la división solar)
      en agosto ÷ el de un mes normal; los importes se suman en céntimos enteros. Para si no da lo mismo en todos los
      años y en los once meses normales.
    - rendimiento de molienda, flotación y expedición: sus toneladas reales de 2023 a 2025 ÷ las de trituración;
      para si a un centro le falta algún mes de esos años.
    - toneladas del año: 1,2 millones × rendimiento; un mes normal = año ÷ (11 + peso); agosto = normal × peso.
    """
    # Peso de agosto con la planta, sin la división solar y sin el presupuesto de otras cuentas
    planta = set(dcc.loc[~dcc["clase_centro"].eq("division_solar"), "centro_coste"])
    energia = hp.loc[hp["cuenta"].eq(CUENTA_ENERGIA) & hp["centro_coste"].isin(planta)].copy()
    energia["cent"] = en_centimos(energia["importe"])
    por_mes = energia.groupby("mes")["cent"].sum()
    en_agosto = por_mes.index.month == MES_AGOSTO
    agosto, normales = por_mes[en_agosto], por_mes[~en_agosto]
    if agosto.empty or len(normales) != 11 * len(agosto) or (normales <= 0).any():
        raise Parada("el presupuesto de energía de la planta no trae un agosto y once meses normales por año")
    peso = 11 * int(agosto.sum()) / int(normales.sum())
    razones = [int(agosto[agosto.index.year == m.year].iloc[0]) / int(v) for m, v in normales.items()]
    desviacion = max(abs(r - peso) for r in razones)
    if desviacion > TOLERANCIA_PESO:
        raise Parada(f"el peso de agosto no es el mismo en todos los años y meses normales: {desviacion}")

    # Rendimiento de cada centro sobre trituración: una cifra por centro y mes, de la tabla de actividad
    desde, hasta = ANIOS_RENDIMIENTO
    pares = set(MEDIDA_PRINCIPAL.items())
    act = hact.loc[[x in pares for x in zip(hact["centro_coste"], hact["medida"])]]
    act = act.loc[act["mes"].dt.year.between(desde, hasta)]
    meses_esperados = 12 * (hasta - desde + 1)
    toneladas = {}
    for centro in MEDIDA_PRINCIPAL:
        propias = act.loc[act["centro_coste"].eq(centro)]
        if len(propias) != meses_esperados or propias["mes"].duplicated().any():
            raise Parada(f"{centro} no tiene sus {meses_esperados} meses de toneladas reales de {desde} a {hasta}")
        toneladas[centro] = math.fsum(propias["cantidad"])
    rendimiento = {c: v / toneladas[CENTRO_MEDIDA_AUXILIARES] for c, v in toneladas.items()}

    # Toneladas del año, de un mes normal y de agosto
    por_centro = {}
    for centro, r in rendimiento.items():
        anual = ACTIVIDAD_ANUAL * r
        normal = anual / (11 + peso)
        por_centro[centro] = {"anual": anual, "normal": normal, "agosto": normal * peso}
    return {"peso_agosto": peso, "peso_desviacion_maxima": desviacion, "peso_meses_comparados": len(razones),
            "rendimiento": rendimiento, "toneladas": por_centro}
```

```python
def toneladas_presupuestadas(medida, mes, centro, actividad):
    """Actividad presupuestada de D4, punto 3: la de agosto o la de un mes normal de cada centro; vacía sin medida.

    Cada principal lleva la suya; los auxiliares toman la de trituración, que es la que entra en la planta.
    """
    agosto = mes.dt.month.eq(MES_AGOSTO)
    clave = centro.where(centro.isin(list(actividad["toneladas"])), CENTRO_MEDIDA_AUXILIARES).where(medida.notna())
    normal = clave.map({k: v["normal"] for k, v in actividad["toneladas"].items()})
    de_agosto = clave.map({k: v["agosto"] for k, v in actividad["toneladas"].items()})
    return de_agosto.where(agosto, normal).astype("float64")
```

**6. Quién y con qué permiso.** El equipo de análisis de datos, con la petición 09, que la persona responsable aprobó el 27/11/2026. Las reglas son las de `reglas-transformacion.md`, aprobadas por la dirección financiera ese mismo día. Las toneladas presupuestadas pasaron el 28/11/2026 de cifras redondeadas a un cálculo con los datos (reglas de negocio 1.12, reglas de transformación 1.2), que la dirección financiera aprobó ese día.

**7. Comprobación.** 2.336 filas: 2.189 con presupuesto y real, 103 solo con presupuesto (96 de meses sin cerrar y 7 de meses cerrados) y 44 solo con real. Presupuesto, 71.965.509,65 €; real, 67.993.228,88 € de 7.380 partidas de gasto con centro. Las dos sumas cuadran al céntimo con su origen. Toneladas reales con dato en 1.829 filas. Peso de agosto, 0.7300000648408335; toneladas de un mes normal y de agosto: TRIT, 102301.7897 y 74680.3131; MOLI, 95252.7377 y 69534.5047; FLOT, 89015.6793 y 64981.4516; EXPE, 1497.0381 y 1092.8379.

**8. Cómo quedó.** `data/processed/real_presupuesto_mes.parquet`, sin clave repetida.

**9. Cómo deshacer.** Borrar `real_presupuesto_mes.parquet`. Ninguna otra tabla depende de ella.

## R-010 · La primera letra del nombre de proyecto en mayúscula en Power BI

**1. Tabla y columna.** `dim_proyecto.nombre_proyecto`, solo en el modelo de Power BI
(`powerbi/control_presupuestario.SemanticModel/definition/tables/dim_proyecto.tmdl`). `data/processed/dim_proyecto.parquet` no
cambia.

**2. Cómo estaba.** Los siete nombres llegan en minúscula, como en el origen: «ampliación de la flotación»,
«instalación fotovoltaica de autoconsumo en la planta», «planta de recuperación de agua (propuesto)» y «obras solares
de 2023» a «obras solares de 2026».

**3. Problema.** En la página «Pedidos y proyectos» del informe de Power BI, los nombres de los tres proyectos de
inversión son las etiquetas del eje del gráfico. En minúscula no se leen como nombres.

**4. Decisión.** La primera letra de cada nombre pasa a mayúscula y el resto queda igual. Es un cambio de presentación:
ninguna cifra depende del texto del nombre.

**5. Qué se hizo.** Un paso más en la consulta de Power Query de `dim_proyecto`, detrás del de los tipos:

```
Mayuscula = Table.TransformColumns(Tipos, {{"nombre_proyecto", each if _ = null then null else Text.Upper(Text.Start(_, 1)) & Text.Middle(_, 1), type text}})
```

**6. Quién y con qué permiso.** Se añadió el 28/11/2026 al construir el paquete mensual de Power BI. La persona
responsable lo aprobó ese mismo día.

**7. Comprobación.** Con una consulta DAX al modelo cargado: 583 filas, ninguna sin nombre. Los siete proyectos
llevan la primera letra en mayúscula. Por proyecto: P1, P2 y P3 con 4 elementos cada uno; las obras solares de 2023 a 2026,
con 127, 145, 149 y 150. Las cifras del informe salen iguales antes y después, porque ninguna medida usa
`nombre_proyecto`.

**8. Cómo quedó.** «Ampliación de la flotación», «Instalación fotovoltaica de autoconsumo en la planta», «Planta de
recuperación de agua (propuesto)» y «Obras solares de 2023» a «Obras solares de 2026».

**9. Cómo deshacer.** Quitar el paso `Mayuscula` de la consulta y volver a poner `Tipos` en su `in`.

## R-011 · La fecha de las 15 cuestiones decididas, la del día en que se decidieron

**1. Tabla y columna.** La `fecha` de cada elemento de `decisiones_usuario` en `informes/correccion-datos.json`. No es
una columna de datos: `data/processed/` no cambia.

**2. Cómo estaba.** Cada decisión llevaba la fecha del día en que se ejecutaba `scripts/03_correccion_datos.py`, como
pedía la petición 07 («la fecha de ejecución»). La petición se ejecutó el 27/11/2026, pero el JSON publicado salía de una
ejecución del 28/11/2026 y llevaba esa fecha.

**3. Problema.** La fecha de una decisión cambiaba cada vez que se volvía a ejecutar el script, sin que cambiara la
decisión. El JSON no salía igual de una ejecución a otra. Lo señaló una revisión externa del repositorio el 02/12/2026.

**4. Decisión.** Cada decisión lleva la fecha en que la persona responsable la tomó, el 27/11/2026. Es la práctica
habitual en un registro de decisiones. La persona responsable lo dejó a la buena práctica el 02/12/2026.

**5. Qué se hizo.** En `scripts/03_correccion_datos.py`, apartado 1, una constante con la fecha:

```python
FECHA_DECISIONES = "2026-11-27"
r["decisiones_usuario"] = [dict(d, fecha=FECHA_DECISIONES, fuente=FUENTE_DECISIONES) for d in DECISIONES_USUARIO]
```

**6. Quién y con qué permiso.** El equipo de análisis, al aplicar los arreglos de la revisión externa que la persona
responsable aprobó el 02/12/2026.

**7. Comprobación.** Las 15 decisiones llevan el 27/11/2026. La prueba del script falla si la fecha es otra o si el
script vuelve a fechar con el día de la ejecución. `data/processed/` sale idéntico, fichero a fichero.

**8. Cómo quedó.** `informes/correccion-datos.json`, con la fecha 2026-11-27 en las 15 decisiones.

**9. Cómo deshacer.** Volver a poner `dt.date.today().isoformat()` en lugar de la constante.
