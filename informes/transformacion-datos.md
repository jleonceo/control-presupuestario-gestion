# Informe de transformación de datos

**Estado: OK.** 23 tablas guardadas; 7 cruces; 65 de 65 validaciones pasan; 0 fichas nuevas en el registro.

## Fuente

- Entrada: las 22 tablas corregidas de `data/processed/` y el Calendario (`data/processed/calendario.parquet`).
- Salida: 23 tablas en `data/processed/`, con el nombre que llevan en el modelo.
- Contexto: `reglas-transformacion.md`, `modelo-datos.md`, `reglas-negocio.md` y el plan de cruces de `informes/modelado-datos.json`.
- Ejecución: 2026-11-28T20:25:06; datos a 2026-10-31; Python 3.13.15, pandas 3.0.6.

| Entrada | Filas | Huella SHA-256 |
|---|---:|---|
| `data/processed/centros_coste_corregido.parquet` | 10 | `a09509f02c7b0f77…` |
| `data/processed/cuentas_corregido.parquet` | 20 | `f462db51ca58af54…` |
| `data/processed/clientes_corregido.parquet` | 521 | `4444b7adcdb43b89…` |
| `data/processed/proveedores_corregido.parquet` | 60 | `8c97a097ed6197e3…` |
| `data/processed/comerciales_corregido.parquet` | 3 | `642afbe0e537125a…` |
| `data/processed/proyectos_corregido.parquet` | 7 | `b6d73e982671e83d…` |
| `data/processed/elementos_pep_corregido.parquet` | 583 | `4729c412353e327e…` |
| `data/processed/proyecto_flujos_corregido.parquet` | 11 | `cad5605cd12d8c90…` |
| `data/processed/activos_fijos_corregido.parquet` | 66 | `45c6d98f774b011e…` |
| `data/processed/extracto_sap_corregido.parquet` | 11.067 | `0a6498045236f2d9…` |
| `data/processed/presupuesto_corregido.parquet` | 2.292 | `5cc750891e880695…` |
| `data/processed/presupuesto_mantenimiento_corregido.parquet` | 144 | `5f796e11ba0ca018…` |
| `data/processed/pedidos_corregido.parquet` | 4.782 | `ef00d25d3b22b22a…` |
| `data/processed/actividad_corregido.parquet` | 368 | `4d7aee5f66eda638…` |
| `data/processed/consumos_corregido.parquet` | 92 | `d93ee3184896e5d5…` |
| `data/processed/energia_corregido.parquet` | 368 | `5abd088f30c9f4ff…` |
| `data/processed/claves_reparto_corregido.parquet` | 736 | `982bd80b4cf7850d…` |
| `data/processed/sucesos_mantenimiento_corregido.parquet` | 860 | `262949a03a17c15c…` |
| `data/processed/obras_solares_corregido.parquet` | 571 | `85f3804a51e282a9…` |
| `data/processed/amortizaciones_corregido.parquet` | 1.978 | `46a19a3d3a403200…` |
| `data/processed/balance_inmovilizado_corregido.parquet` | 46 | `5741045d4371e129…` |
| `data/processed/mayor_contable_corregido.parquet` | 669 | `2ba7f6274b4e88db…` |
| `data/processed/calendario.parquet` | 1.461 | `efdd5f432108b7c8…` |

## Objetivo

Dejar las tablas del modelo listas para el análisis de las once preguntas y para Power BI. Son siete dimensiones, las tablas de hechos con su mes, la clase de mantenimiento y el pedido avisado. Se añade la tabla de real y presupuesto por centro, cuenta y mes. Esta fase no calcula desviaciones, repartos, coste por tonelada ni cuadres: los hace el análisis de cada pregunta con los cruces 8 a 23.

## Transformaciones aplicadas

| Id | Transformación | Resultado | Ficha |
|---|---|---|---|
| T-01 | siete dimensiones; clase_centro, medida_actividad y flexibiliza | aplicada | R-004 |
| T-02 | dim_proyecto: elementos con su proyecto (cruce 1) | aplicada | R-004 |
| T-03 | tablas de hechos con su mes | aplicada | R-005 |
| T-04 | amortización partida en contable y fiscal | aplicada | R-005 |
| T-05 | clase D16 de cada pedido (cruce 2) | aplicada | R-006 |
| T-06 | pedido avisado | aplicada | R-006 |
| T-07 | fecha de pedido, clase D16 y avisado de cada partida (cruce 3) | aplicada | R-006 |
| T-08 | real_presupuesto_mes (cruces 4 a 7) | aplicada | R-009 |

## Variables generadas

| Columna | Tablas | Fórmula | Sale de | Unidad |
|---|---|---|---|---|
| `clase_centro` | dim_centro_coste, real_presupuesto_mes | principal, auxiliar o division_solar según el nodo (np.select; SIN_REGLA para) | nodo_jerarquia | — |
| `medida_actividad` | dim_centro_coste, real_presupuesto_mes | medida de D4 del centro; vacía en la división solar | centro_coste, clase_centro | — |
| `flexibiliza` | dim_cuenta, real_presupuesto_mes | gasto de comportamiento variable o cuenta 628 | naturaleza, comportamiento, cuenta | — |
| `mes` | hechos_partidas, hechos_presupuesto, hechos_presupuesto_mantenimiento, hechos_mayor, hechos_pedidos, hechos_actividad, hechos_consumos, hechos_energia, claves_reparto, hechos_balance_inmovilizado, hechos_sucesos_mantenimiento, hechos_obras, hechos_amortizacion_contable, real_presupuesto_mes | primer día del mes de la fecha del hecho | la fecha de cada tabla (reglas de transformación §2) | — |
| `anio` | hechos_amortizacion_fiscal | año del periodo, el año cerrado | periodo | — |
| `clase_d16` | hechos_pedidos, hechos_partidas | correctivo si la parada es avería, preventivo si es mantenimiento, resto en lo demás | id_suceso, tipo (cruce 2), pedido (cruce 3) | — |
| `avisado` | hechos_pedidos, hechos_partidas | fecha_pedido anterior al primer día del mes de fecha_recepcion; vacío sin recibir | fecha_pedido, fecha_recepcion | — |
| `fecha_pedido` | hechos_partidas | la del pedido de la partida (cruce 3) | pedido | — |
| `presupuesto` | real_presupuesto_mes | suma del presupuesto de centro, cuenta y mes; vacío sin fila | hechos_presupuesto.importe | euros |
| `real` | real_presupuesto_mes | suma de las partidas de gasto con centro; cero en mes cerrado sin partidas; vacío sin cerrar | hechos_partidas.importe | euros |
| `mes_cerrado` | real_presupuesto_mes | la del Calendario para ese mes (D8) | calendario.mes_cerrado | — |
| `toneladas_reales` | real_presupuesto_mes | cantidad de la medida de D4 del centro ese mes (cruce 7) | hechos_actividad.cantidad | toneladas |
| `toneladas_presupuestadas` | real_presupuesto_mes | cifra de D4 punto 3 de un mes normal o de agosto; la propia en molienda y flotación | medida_actividad, centro_coste, mes | toneladas |

Ninguna variable usa información posterior a su fila, sale de una variable objetivo o es suma de otras: el caso no tiene modelo predictivo.

## Transformaciones pendientes

Ninguna: todas las reglas del fichero de transformación se pudieron aplicar.

## Cambios estructurales

De las partidas de gasto con centro y las filas de presupuesto a un centro, una cuenta y un mes en real_presupuesto_mes. Las sumas cuadran al céntimo:

- presupuesto: 71.965.509,65 € antes y 71.965.509,65 € después; coinciden.
- real: 67.993.228,88 € antes y 67.993.228,88 € después; coinciden.

| Cruce | Partida | Se une | Tipo | Filas antes | Filas después | Sin pareja en la partida | Sin pareja en el maestro | Cardinalidad | Hecho |
|---:|---|---|---|---:|---:|---:|---:|---|---|
| 1 | elementos_pep | proyectos | left | 583 | 583 | 0 | 0 | N:1 esperada, N:1 observada | sí |
| 2 | hechos_pedidos | hechos_sucesos_mantenimiento | left | 4.782 | 4.782 | 4.242 | 320 | N:1 esperada, N:1 observada | sí |
| 3 | hechos_partidas | hechos_pedidos | left | 11.067 | 11.067 | 6.358 | 73 | N:1 esperada, N:1 observada | sí |
| 4 | hechos_presupuesto | partidas de gasto con centro | outer | 2.292 | 2.336 | 103 | 44 | 1:1 esperada, 1:1 observada | sí |
| 5 | real_presupuesto_mes | dim_cuenta | left | 2.336 | 2.336 | 0 | 11 | N:1 esperada, N:1 observada | sí |
| 6 | real_presupuesto_mes | dim_centro_coste | left | 2.336 | 2.336 | 0 | 0 | N:1 esperada, N:1 observada | sí |
| 7 | real_presupuesto_mes | hechos_actividad | left | 2.336 | 2.336 | 507 | 0 | N:1 esperada, N:1 observada | sí |

En los cruces 2 y 3, las filas sin pareja de la partida son las de clave vacía: pedidos sin suceso y partidas sin pedido. En el cruce 7 son las de la división solar, que no tiene medida de actividad, más las de los meses sin cerrar, que no tienen toneladas. Todas se quedan con las columnas del maestro vacías. En el cruce 4 son el presupuesto sin real y el real sin presupuesto, que se quedan los dos.

## Validación

Se calcularon 65 validaciones sobre lo ejecutado. Todas pasan.

Cifras de control:

- real_presupuesto_mes: 2.336 filas, 2.240 de meses cerrados y 96 de meses sin cerrar.
- Presupuesto: 71.965.509,65 €. Real: 67.993.228,88 €, de 7.380 partidas de gasto con centro.
- Pedidos por clase: `correctivo`, 312; `preventivo`, 223; `resto`, 4.247.
- Pedidos avisados: 2.826; sin avisar, 1.883; sin recibir, 73.

## Registro de exclusiones

Cada clase sale de algún cálculo de las preguntas. Ninguna se quita de las tablas: la quita la pregunta que la excluye. Las cifras salen del código y se comparan con el registro del diseño.

| Id | Qué sale | De qué cálculo | Filas | Importe (€) | Se puede recuperar | Igual que el diseño |
|---|---|---|---:|---:|---|---|
| EX-01 | partidas fuera de enero de 2023 a octubre de 2026 | todo el gasto (reglas de negocio §7, población) | 0 | 0,00 | no: fuera del alcance del caso | sí |
| EX-02 | presupuesto de noviembre y diciembre de 2026, meses sin cerrar | desviación, ejecución y disponible (preguntas 4 y 5; D8) | 96 | 3.157.930,60; mantenimiento 198.923,08 | sí: con el real de cada mes cuando se cierre | sí |
| EX-03 | partidas sin centro o de una cuenta que no es de gasto | real de un centro: desviación, ejecución, disponible, reparto y coste por tonelada | 3.687 | -1.747.329,35 | no se pierden: se usan en las preguntas 7, 9, 10 y 11 y en D14 | sí |
| EX-04 | partidas de gasto en un centro y una cuenta sin presupuesto, o con presupuesto cero, ese año | desviación en porcentaje y umbral de D1 | 49 | 120.244,61 | con su responsable: si el presupuesto estaba en otro centro (D10) | sí |
| EX-05 | centros que no son principales | coste por tonelada (pregunta 6) | 5.449 | auxiliares 25.283.959,48; división solar 2.004.516,28 | auxiliares: sí, por el reparto; división solar: no, no es de la planta | sí |
| EX-06 | meses de un centro principal sin toneladas | coste por tonelada (pregunta 6) | 0 | — | con la actividad del mes de administración | sí |
| EX-07 | obras sin terminar a 31/10/2026 | margen directo y horas de más (preguntas 5 y 11) | 13 | 95.883,18 | sí: cuando terminen | sí |
| EX-08 | partidas de liquidación con elemento de proyecto | real de un elemento en la previsión a terminación (pregunta 7) | 11 | -1.520.644,00 | no se pierden: son el paso al activo y entran en el cuadre del inmovilizado (pregunta 9) | sí |
| EX-09 | elementos de proyecto de las obras solares | previsión a terminación (pregunta 7) | 571 | 1.948.067,38 | no se pierden: entran en la pregunta 11 | sí |
| EX-10 | pares activo y mes en que el activo no está vivo a fin de mes | cuadre del inmovilizado y amortización sobre gasto (preguntas 9 y 10) | 830 | — | no aplica: ese mes no estaban en el balance | sí |

## Dataset generado

- `data/processed/dim_centro_coste.parquet`: 10 filas, 14 columnas; una fila es un centro de coste.
- `data/processed/dim_cuenta.parquet`: 20 filas, 6 columnas; una fila es una cuenta.
- `data/processed/dim_proyecto.parquet`: 583 filas, 11 columnas; una fila es un elemento de proyecto con los atributos de su proyecto.
- `data/processed/dim_activo.parquet`: 66 filas, 14 columnas; una fila es un activo.
- `data/processed/dim_proveedor.parquet`: 60 filas, 3 columnas; una fila es un proveedor.
- `data/processed/dim_cliente.parquet`: 521 filas, 3 columnas; una fila es un cliente de la división solar.
- `data/processed/dim_comercial.parquet`: 3 filas, 3 columnas; una fila es un comercial.
- `data/processed/hechos_partidas.parquet`: 11.067 filas, 25 columnas; una fila es una partida.
- `data/processed/hechos_presupuesto.parquet`: 2.292 filas, 8 columnas; una fila es un centro, una cuenta y un mes de presupuesto.
- `data/processed/hechos_presupuesto_mantenimiento.parquet`: 144 filas, 8 columnas; una fila es un mes y una clase del presupuesto de repuestos de mantenimiento.
- `data/processed/hechos_mayor.parquet`: 669 filas, 9 columnas; una fila es una cuenta, un mes y un origen de la financiera.
- `data/processed/hechos_pedidos.parquet`: 4.782 filas, 17 columnas; una fila es un pedido.
- `data/processed/hechos_actividad.parquet`: 368 filas, 6 columnas; una fila es un centro, una medida y un mes.
- `data/processed/hechos_consumos.parquet`: 92 filas, 9 columnas; una fila es un centro, un material y un mes.
- `data/processed/hechos_energia.parquet`: 368 filas, 7 columnas; una fila es un centro de la planta y un mes.
- `data/processed/hechos_balance_inmovilizado.parquet`: 46 filas, 5 columnas; una fila es un mes, con los saldos a su último día.
- `data/processed/hechos_sucesos_mantenimiento.parquet`: 860 filas, 11 columnas; una fila es una parada de un equipo.
- `data/processed/hechos_obras.parquet`: 571 filas, 23 columnas; una fila es una obra solar.
- `data/processed/hechos_flujos_proyecto.parquet`: 11 filas, 3 columnas; una fila es un año, de 0 a 10, del proyecto propuesto.
- `data/processed/hechos_amortizacion_contable.parquet`: 1.844 filas, 7 columnas; una fila es un activo y un mes del área 1.
- `data/processed/hechos_amortizacion_fiscal.parquet`: 134 filas, 7 columnas; una fila es un activo y un año cerrado del área 15.
- `data/processed/claves_reparto.parquet`: 736 filas, 8 columnas; una fila es un auxiliar, un principal y un mes.
- `data/processed/real_presupuesto_mes.parquet`: 2.336 filas, 13 columnas; una fila es un centro, una cuenta y un mes.

`real_presupuesto_mes` es una tabla de análisis: si se carga en Power BI, va sin relación con las de hechos. Sus toneladas e importes no se suman entre filas de centros distintos.

## Datos personales

No existe `docs/fuentes/proteccion-datos.json`: los datos no pasaron por la protección porque no hay datos personales (reglas de negocio §9). Clientes, proveedores y comerciales llegan con código; los responsables de cada centro, por su cargo. Esta fase no usa ni deja ninguna columna de datos personales. El código de comercial sigue como atributo en `dim_comercial` y `hechos_obras`; no se presentan resultados por comercial.

## Teoría aplicada

- clases con np.select: clase_centro y clase_d16 con np.select y SIN_REGLA por defecto: si alguna fila lo recibe falta una condición y el script para.
- agregación: al pasar las partidas a centro, cuenta y mes se suman los flujos (importes) y se cuadran antes y después; las toneladas son un nivel que no se suma entre centros.
- el mes de cada hecho: el mes de cada hecho es su fecha llevada al periodo mes (to_period) y a su primer día, que es como se une al Calendario.
