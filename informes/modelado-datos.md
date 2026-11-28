# Modelado de datos de Coureval

**Estado: OK.** 22 tablas con 25254 filas; 22 claves de grano únicas de 22; 28 relaciones, 23 cruces en el plan y 0 cuestiones de negocio abiertas. 

## Fuente

- Diseño: `docs/modelo/modelo-datos.md`. Aprobado: sí, dirección financiera el 2026-11-27.
- Tablas: las 22 de `data/processed/`, 25.254 filas en total.
- Ejecución: 2026-11-28T20:25:04; datos a 2026-10-31; script `scripts/04_modelado_datos.py`.

## Tablas y grano

| Tabla | En el modelo | Tipo | Grano | Clave | Filas | Única |
|---|---|---|---|---|---:|---|
| centros_coste | dim_centro_coste | dimension | un centro de coste | centro_coste | 10 | sí |
| cuentas | dim_cuenta | dimension | una cuenta del plan contable, más la de coste secundario de las horas de montaje | cuenta | 20 | sí |
| clientes | dim_cliente | dimension | un cliente de la división solar | cliente | 521 | sí |
| proveedores | dim_proveedor | dimension | un proveedor | proveedor | 60 | sí |
| comerciales | dim_comercial | dimension | un comercial de la división solar | comercial | 3 | sí |
| proyectos | dim_proyecto | dimension | un proyecto: tres de inversión y uno de obras por año | proyecto | 7 | sí |
| elementos_pep | dim_proyecto | dimension | un elemento de proyecto; cada obra solar es uno | elemento_pep | 583 | sí |
| proyecto_flujos | hechos_flujos_proyecto | hechos | un año, de 0 a 10, de la vida del proyecto propuesto | proyecto, anio | 11 | sí |
| activos_fijos | dim_activo | dimension | un activo del registro | activo | 66 | sí |
| extracto_sap | hechos_partidas | hechos | una partida: una posición de un documento | id_apunte | 11.067 | sí |
| presupuesto | hechos_presupuesto | hechos | un centro, una cuenta y un mes de presupuesto | ejercicio, periodo, centro_coste, cuenta | 2.292 | sí |
| presupuesto_mantenimiento | hechos_presupuesto_mantenimiento | hechos | un mes y una clase del presupuesto de repuestos de mantenimiento | ejercicio, periodo, centro_coste, cuenta, clase | 144 | sí |
| pedidos | hechos_pedidos | hechos | un pedido de compra, con lo recibido y lo facturado a 31/10/2026 | pedido | 4.782 | sí |
| actividad | hechos_actividad | hechos | un centro, una medida y un mes | periodo, centro_coste, medida | 368 | sí |
| consumos | hechos_consumos | hechos | un centro, un material y un mes | periodo, centro_coste, material | 92 | sí |
| energia | hechos_energia | hechos | un centro de la planta y un mes | periodo, centro_coste | 368 | sí |
| claves_reparto | claves_reparto | auxiliar | un centro auxiliar, un centro principal y un mes | periodo, centro_emisor, centro_receptor | 736 | sí |
| sucesos_mantenimiento | hechos_sucesos_mantenimiento | hechos | una parada de un equipo | id_suceso | 860 | sí |
| obras_solares | hechos_obras | hechos | una obra solar | id_obra | 571 | sí |
| amortizaciones | hechos_amortizacion_contable y hechos_amortizacion_fiscal | hechos | un activo y un mes en el área 1, contable; un activo y un año cerrado en el área 15, fiscal | activo, periodo, area_amortizacion | 1.978 | sí |
| balance_inmovilizado | hechos_balance_inmovilizado | hechos | un mes, con los saldos a su último día | periodo | 46 | sí |
| mayor_contable | hechos_mayor | hechos | una cuenta, un mes y un origen de la contabilidad financiera | id_mayor | 669 | sí |

Otras claves únicas:

- extracto_sap: documento, posicion, única.
- obras_solares: pedido_venta, única.
- obras_solares: elemento_pep, única.
- mayor_contable: ejercicio, periodo, cuenta, origen, única.

## Relaciones

| Desde | Hacia | Clave | Cardinalidad | Power BI | Mismo tipo |
|---|---|---|---|---|---|
| hechos_partidas | dim_cuenta | cuenta → cuenta | N:1 | activa | sí |
| hechos_partidas | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_partidas | dim_proyecto | elemento_pep → elemento_pep | N:1 | activa | sí |
| hechos_partidas | dim_activo | activo → activo | N:1 | activa | sí |
| hechos_presupuesto | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_presupuesto | dim_cuenta | cuenta → cuenta | N:1 | activa | sí |
| hechos_presupuesto_mantenimiento | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_presupuesto_mantenimiento | dim_cuenta | cuenta → cuenta | N:1 | activa | sí |
| hechos_mayor | dim_cuenta | cuenta → cuenta | N:1 | activa | sí |
| hechos_pedidos | dim_proveedor | proveedor → proveedor | N:1 | activa | sí |
| hechos_pedidos | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_pedidos | dim_proyecto | elemento_pep → elemento_pep | N:1 | activa | sí |
| hechos_pedidos | dim_activo | activo → activo | N:1 | activa | sí |
| hechos_pedidos | dim_cuenta | cuenta → cuenta | N:1 | activa | sí |
| hechos_actividad | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_consumos | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_energia | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| claves_reparto | dim_centro_coste | centro_receptor → centro_coste | N:1 | activa | sí |
| claves_reparto | dim_centro_coste | centro_emisor → centro_coste | N:1 | inactiva | sí |
| hechos_sucesos_mantenimiento | dim_activo | activo → activo | N:1 | activa | sí |
| hechos_sucesos_mantenimiento | dim_centro_coste | centro_coste → centro_coste | N:1 | activa | sí |
| hechos_obras | dim_proyecto | elemento_pep → elemento_pep | 1:1 | activa | sí |
| hechos_obras | dim_cliente | cliente → cliente | N:1 | activa | sí |
| hechos_obras | dim_comercial | comercial → comercial | N:1 | activa | sí |
| hechos_amortizacion_contable y hechos_amortizacion_fiscal | dim_activo | activo → activo | N:1 | activa | sí |
| dim_proyecto | dim_proyecto | proyecto → proyecto | N:1 | se junta en dim_proyecto | sí |
| hechos_pedidos | hechos_sucesos_mantenimiento | id_suceso → id_suceso | N:1 | columna de la transformación | sí |
| hechos_partidas | hechos_pedidos | pedido → pedido | N:1 | columna de la transformación | sí |

## Fechas y calendario

El Calendario va por días del 2023-01-01 al 2026-12-31: 1.461 días, 48 meses, 46 cerrados. El último mes con real es 2026-10-01, así que el último periodo del calendario no está completo. Se construyó.

| Fecha | Papel | Desde | Hasta | Vacías | Fuera del calendario |
|---|---|---|---|---:|---:|
| extracto_sap.fecha_contabilizacion | activa | 2023-01-03 | 2026-10-31 | 0 | 0 |
| presupuesto.ejercicio+periodo | activa | 2023-01-01 | 2026-12-01 | 0 | 0 |
| presupuesto_mantenimiento.ejercicio+periodo | activa | 2023-01-01 | 2026-12-01 | 0 | 0 |
| mayor_contable.ejercicio+periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| pedidos.fecha_recepcion | activa | 2023-01-03 | 2026-10-31 | 73 | 0 |
| pedidos.fecha_pedido | inactiva | 2023-01-01 | 2026-10-31 | 0 | 0 |
| pedidos.fecha_factura | inactiva | 2023-01-17 | 2026-10-31 | 170 | 0 |
| actividad.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| consumos.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| energia.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| claves_reparto.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| sucesos_mantenimiento.fecha_inicio | activa | 2023-01-01 | 2026-10-31 | 0 | 0 |
| obras_solares.fecha_fin | activa | 2023-01-31 | 2026-10-30 | 13 | 0 |
| obras_solares.fecha_venta | inactiva | 2023-01-10 | 2026-10-31 | 0 | 0 |
| obras_solares.fecha_inicio | inactiva | 2023-01-30 | 2026-12-02 | 0 | 0 |
| amortizaciones.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| balance_inmovilizado.periodo | activa | 2023-01-01 | 2026-10-01 | 0 | 0 |
| centros_coste.valido_desde | atributo | 2008-01-01 | 2008-01-01 | 0 | 10 |
| centros_coste.valido_hasta | atributo | 9999-12-31 | 9999-12-31 | 0 | 10 |
| clientes.fecha_alta | atributo | 2023-01-10 | 2026-10-31 | 0 | 0 |
| comerciales.fecha_alta | atributo | 2019-03-01 | 2022-04-01 | 0 | 3 |
| proyectos.fecha_inicio | atributo | 2023-01-01 | 2027-01-04 | 0 | 1 |
| proyectos.fecha_fin_prevista | atributo | 2023-12-31 | 2027-12-31 | 0 | 2 |
| proyectos.fecha_fin_real | atributo | 2024-02-29 | 2026-03-31 | 3 | 0 |
| activos_fijos.fecha_alta | atributo | 2008-01-31 | 2026-05-29 | 0 | 45 |
| activos_fijos.fecha_baja | atributo | 2023-05-31 | 2026-05-29 | 48 | 0 |

Partidas cuyo ejercicio y periodo no son el mes de su fecha: 0.

## Registro de exclusiones

| Id | Qué sale | De qué cálculo | Filas | Importe | Recuperable |
|---|---|---|---:|---:|---|
| EX-01 | partidas fuera de enero de 2023 a octubre de 2026 | todo el gasto (reglas de negocio §7, población) | 0 | 0,00 | no: fuera del alcance del caso |
| EX-02 | presupuesto de noviembre y diciembre de 2026, meses sin cerrar | desviación, ejecución y disponible (preguntas 4 y 5; D8) | 96 | 3.157.930,60 | sí: con el real de cada mes cuando se cierre |
| EX-03 | partidas sin centro o de una cuenta que no es de gasto | real de un centro: desviación, ejecución, disponible, reparto y coste por tonelada | 3.687 | -1.747.329,35 | no se pierden: se usan en las preguntas 7, 9, 10 y 11 y en D14 |
| EX-04 | partidas de gasto en un centro y una cuenta sin presupuesto, o con presupuesto cero, ese año | desviación en porcentaje y umbral de D1 | 49 | 120.244,61 | con su responsable: si el presupuesto estaba en otro centro (D10) |
| EX-05 | centros que no son principales | coste por tonelada (pregunta 6) | 5.449 | — | auxiliares: sí, por el reparto; división solar: no, no es de la planta |
| EX-06 | meses de un centro principal sin toneladas | coste por tonelada (pregunta 6) | 0 | — | con la actividad del mes de administración |
| EX-07 | obras sin terminar a 31/10/2026 | margen directo y horas de más (preguntas 5 y 11) | 13 | 95.883,18 | sí: cuando terminen |
| EX-08 | partidas de liquidación con elemento de proyecto | real de un elemento en la previsión a terminación (pregunta 7) | 11 | -1.520.644,00 | no se pierden: son el paso al activo y entran en el cuadre del inmovilizado (pregunta 9) |
| EX-09 | elementos de proyecto de las obras solares | previsión a terminación (pregunta 7) | 571 | 1.948.067,38 | no se pierden: entran en la pregunta 11 |
| EX-10 | pares activo y mes en que el activo no está vivo a fin de mes | cuadre del inmovilizado y amortización sobre gasto (preguntas 9 y 10) | 830 | — | no aplica: ese mes no estaban en el balance |

## Plan de cruces

Forma de entrega: tablas_separadas. integracion-datos no cruza nada antes: cada cruce del plan lo hace transformacion-datos con los controles de integracion-datos, porque casi todos necesitan antes una variable (el mes, la clase D16, la medida de D4) o una agregación al grano común.

| Orden | Partida | Se une | Clave | Cardinalidad | Tipo |
|---:|---|---|---|---|---|
| 1 | elementos_pep | proyectos | proyecto → proyecto | N:1 | left |
| 2 | hechos_pedidos | hechos_sucesos_mantenimiento | id_suceso → id_suceso | N:1 | left |
| 3 | hechos_partidas | hechos_pedidos | pedido → pedido | N:1 | left |
| 4 | hechos_presupuesto | hechos_partidas | centro_coste, cuenta, mes → centro_coste, cuenta, mes | 1:1 | outer |
| 5 | real y presupuesto por centro, cuenta y mes | dim_cuenta | cuenta → cuenta | N:1 | left |
| 6 | real y presupuesto por centro, cuenta y mes | dim_centro_coste | centro_coste → centro_coste | N:1 | left |
| 7 | real y presupuesto por centro, cuenta y mes | hechos_actividad | centro_de_medida, mes → centro_coste, periodo | N:1 | left |
| 8 | hechos_consumos | hechos_partidas | centro_coste, periodo → centro_coste, mes | 1:1 | left |
| 9 | hechos_energia | hechos_partidas | centro_coste, periodo → centro_coste, mes | 1:1 | left |
| 10 | hechos_presupuesto_mantenimiento | hechos_partidas | mes, clase → mes, clase | 1:1 | left |
| 11 | hechos_presupuesto_mantenimiento | hechos_presupuesto | mes → mes | 1:1 | left |
| 12 | claves_reparto | hechos_partidas | centro_emisor, periodo → centro_coste, mes | N:1 | left |
| 13 | coste de los principales tras el reparto | hechos_actividad | centro_coste, mes → centro_coste, periodo | 1:1 | left |
| 14 | hechos_amortizacion_contable | hechos_partidas | activo, periodo → activo, mes | 1:1 | left |
| 15 | hechos_amortizacion_contable | hechos_mayor | mes → mes | 1:1 | left |
| 16 | hechos_amortizacion_fiscal | hechos_amortizacion_contable | activo, anio → activo, anio | 1:1 | left |
| 17 | hechos_balance_inmovilizado | dim_activo | periodo → mes | 1:1 | left |
| 18 | hechos_mayor | hechos_partidas | cuenta, mes → cuenta, mes | 1:1 | outer |
| 19 | elementos de inversión por fin de mes | hechos_partidas | elemento_pep, mes → elemento_pep, mes | 1:1 | left |
| 20 | elementos de inversión por fin de mes | hechos_pedidos | elemento_pep, mes → elemento_pep, mes | 1:1 | left |
| 21 | dim_centro_coste | real y presupuesto por centro, cuenta y mes | centro_coste → centro_coste | 1:1 | left |
| 22 | dim_centro_coste | hechos_pedidos | centro_coste → centro_coste | 1:1 | left |
| 23 | hechos_energia | hechos_actividad | mes → periodo | 1:1 | left |

## Decisiones pendientes


## Datos personales

No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección porque no hay datos personales (reglas de negocio §9). Clientes, proveedores y comerciales llegan con código y los responsables, por su cargo. Este paso no usa ni deja ninguna columna de datos personales; el código de comercial queda como atributo y no se presentan resultados por comercial.

## Límites

- El script comprueba el grano y los tipos de las claves; si las claves casan entre tablas lo mide integracion-datos (o la transformación con sus controles) con el plan aprobado.
- En pandas, a diferencia de SQL, las claves vacías se emparejan entre sí al cruzar: cada cruce del plan con claves vacías en la partida (pedido, suceso, elemento) las deja sin pareja a propósito; ningún maestro tiene claves vacías.
- Un maestro que cambia con el tiempo se modela con la versión que hay: el estado de los proyectos y de los pedidos solo consta a 31/10/2026.
- Las medidas de CP-001 y CP-002 sirven para decidir; no son las respuestas de las preguntas.
