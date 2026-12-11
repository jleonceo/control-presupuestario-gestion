---
titulo: Modelo de datos de Coureval: grano, hechos y dimensiones, relaciones, calendario y plan de cruces de las 22 tablas corregidas
estado: vigente; aprobado por la dirección financiera el 27/11/2026; los cambios posteriores, en el historial de cambios
fecha_documento: 2026-12-11
dueno: persona responsable del proyecto (aprueba) · equipo de análisis (mantiene)
---

# Modelo de datos

**En resumen.** Las 22 tablas pasan a un esquema en estrella con catorce tablas de hechos, siete dimensiones, una tabla
auxiliar y un Calendario por días. Las 22 claves de grano son únicas en los datos (`scripts/04_modelado_datos.py`).
Ningún par de hechos de grano distinto se une fila a fila: las partidas se llevan al grano del presupuesto y las demás
parejas se comparan por las dimensiones que comparten. Las once preguntas llegan hasta su cifra final. Dos celdas
dependían de dos criterios de negocio, CP-001 y CP-002, que la dirección financiera resolvió el 27/11/2026 (reglas 1.7).
El diseño está aprobado desde el 27/11/2026 y el Calendario, construido; las dimensiones las construye la transformación.

## 1. Fuentes consultadas

- La ficha (`../negocio/01_ficha_del_caso.md`, apartado 1.3 y los indicadores del apartado 5).
- Las reglas de negocio (`../negocio/reglas-negocio.md`): objetos de coste (§3), agrupaciones (§4), operaciones y
  tiempo (§5), métricas (§6), las decisiones D1 a D17 y la población del análisis (§7), datos personales (§9).
- `../fuentes/02_datos_necesarios.md` y `../fuentes/diccionario-datos-origen.json`; el diccionario de la organización
  (`data/raw/diccionario.md`), solo para las relaciones que declara.
- `registro-transformaciones.md` (R-001 a R-003); `informes/correccion-datos.json` (estado OK, sin pendientes; tipos de
  `campos_salida`) e `informes/calidad-datos.json` (sus `cruces`).
- La teoría de modelado aplicada: granularidad y cardinalidad; cambiar el nivel de detalle; saldos frente a movimientos.

## 2. Preguntas y lo que necesitan

Cada pregunta mide euros, salvo la 8 en su parte de energía (kilovatios hora por tonelada). Los ejes son los de las
reglas de negocio §4: centro de coste y su clase, cuenta y su comportamiento, elemento de proyecto y proyecto, activo y su clase,
obra, mes. La fecha de cada hecho está en el apartado 6.

| # | Qué se mide | Ejes | Fecha |
|---:|---|---|---|
| 1 | presupuesto de 2027 | centro, cuenta, mes | cierre previsto de 2026; perfil del real de 2023 a 2025 |
| 2 | cierre previsto de 2026 | centro, cuenta, mes | real hasta octubre; presupuesto de noviembre y diciembre; la amortización de esos dos meses, del registro de activos |
| 3 | comprometido de pedidos antiguos; gasto sin presupuesto | pedido; centro, cuenta, año | fecha de pedido; fecha de contabilización |
| 4 | disponible | centro | 31/10/2026 |
| 5 | desviación y sus partes; horas de más | centro, cuenta, mes; obra | meses cerrados; fin de la obra |
| 6 | coste por tonelada tras el reparto | centro principal, mes | meses cerrados |
| 7 | previsión a terminación frente a lo aprobado | elemento, proyecto, fin de mes | meses cerrados |
| 8 | valor actual neto, tasa interna y plazo; kWh por tonelada | año del proyecto; mes | años 0 a 10; abril a octubre de 2025 y 2026 |
| 9 | inmovilizado del registro frente al balance; altas y bajas | activo, mes | fin de cada mes cerrado |
| 10 | amortización del registro frente a la contabilidad; contable frente a fiscal | activo, clase, año | mes; año cerrado |
| 11 | margen directo, horas de más y descuento | obra | obra terminada |

### Cada pregunta de punta a punta

Las fórmulas, la población y las cifras finales están copiadas de la ficha y de las reglas. Los números de cruce
remiten al plan del apartado 8; las exclusiones, al registro de abajo.

| # | Tabla de partida | Cruces | Cifra final | Fórmula | Estadístico | Población | Exclusiones | Mínimo |
|---:|---|---|---|---|---|---|---|---|
| 1 | real y presupuesto por centro, cuenta y mes (cruce 4) | 4, 5, 6, 7 | «¿Cuántos euros hay que presupuestar en 2027 para cada centro y cuenta, por mes?» | D7: «Incremental: se parte del cierre previsto de 2026 de cada centro y cuenta. Las cuentas que se flexibilizan (D4) se multiplican por las toneladas previstas para 2027 (1,2 millones, las del briefing) ÷ las toneladas del cierre previsto de 2026; en molienda, flotación y expedición, las de su rendimiento (D4, punto 3), cada una ÷ las del cierre previsto de 2026 de su centro.» Por meses, con el peso de cada mes en el real de 2023 a 2025 (reglas 1.9, CP-003) | suma; el perfil es un ratio de sumas | el gasto de la planta y de la división solar (§7) | EX-03; el presupuesto de EX-02 entra en el cierre previsto | perfil de tres años, 2023 a 2025 (D7); en molienda, 1.117.315 t; en flotación, 1.044.153 t (D7, reglas 1.8); en expedición, 17.560 t de concentrado (D7, CP-002) |
| 2 | cruce 4 | 4, 6 | «¿En cuántos euros cerrará 2026 cada centro?» | «Cierre previsto de un año = real de los meses cerrados + presupuesto de los meses que quedan, salvo la amortización (681): la de los meses que quedan sale del calendario del registro de activos, como en D7, con los activos que existen en el último mes cerrado» (reglas 1.22) | suma | el gasto de la planta y de la división solar (§7) | EX-03; el presupuesto de EX-02 entra, salvo el de la 681 | no aplica: es un censo, sin muestra (ficha §1.6) |
| 3 | hechos_pedidos; cruce 4 | 4 | pedidos con más de seis meses abiertos y sus euros; euros de gasto en un centro y una cuenta sin presupuesto | D3: «abierto a la fecha de referencia y pedido el 30/04/2026 o antes»; comprometido = pedido − recibido; D10 | recuento y suma | pedidos abiertos a 31/10/2026; partidas de gasto con centro | EX-03; EX-04 es la propia respuesta de D10 | no aplica: censo |
| 4 | dim_centro_coste | 4, 21, 22 | «¿Cuántos euros le quedan disponibles a cada centro a 31/10/2026?» | «Disponible de un centro = presupuesto de los doce meses de 2026 − comprometido de todos sus pedidos abiertos, antiguos incluidos − real de enero a octubre de 2026» | suma | los diez centros | EX-02, EX-03 | no aplica: censo |
| 5 | cruce 4, solo meses cerrados; hechos_obras | 2 a 11 | desviaciones que pasan del umbral y sus euros de actividad, precio y cantidad | D1; D4: «presupuesto flexible = su presupuesto × toneladas reales del mes ÷ toneladas presupuestadas del mes», actividad, desviación global, precio y cantidad; D16; D15 | suma por combinación; recuento de las que pasan; porcentaje con los totales | «Las desviaciones, solo en meses cerrados (D8) y con el presupuesto de los mismos meses»; las obras terminadas | EX-02, EX-03, EX-04 (sin porcentaje), EX-07 | umbral de D1: 5 % y 5.000 € a la vez; en molienda, 1.117.315 t al año; en flotación, 1.044.153 t (D4, reglas 1.8); en expedición, 17.560 t de concentrado al año (D4, CP-002) |
| 6 | claves_reparto; coste de los principales tras el reparto | 4, 6, 12, 13 | «¿Cuántos euros cuesta la tonelada en cada centro principal después del reparto?» | «su coste real después del reparto, amortización incluida, ÷ sus toneladas del mismo periodo»; D5. Coste de subactividad: «su coste fijo × (1 − toneladas reales ÷ toneladas presupuestadas del mes), solo cuando las reales son menores» (reglas 1.24) | ratio de sumas, por mes y acumulado del año; la subactividad, suma por centro y mes | «solo en los centros principales y en meses con toneladas» | EX-03, EX-05, EX-06 | no aplica: censo |
| 7 | elementos de inversión por fin de mes | 1, 19, 20 | «¿Qué proyecto acabará por encima de lo aprobado y por cuántos euros?» | «la suma, en cada elemento de proyecto, de lo mayor entre su presupuesto y su real más su comprometido»; D9 | suma | los proyectos de inversión | EX-08, EX-09 | no aplica: censo; el estado solo a 31/10/2026 |
| 8 | hechos_flujos_proyecto; hechos_energia | 23 | VAN, TIR y plazo del proyecto propuesto; kWh por tonelada ahorrados | D6, 8,20 % con tabla de sensibilidad y tres escenarios de negocio (inversión +14,6 %, ahorros −10 % y los dos; reglas 1.24); «Se compara la energía comprada por tonelada tratada de abril a octubre de 2026 con la de los mismos meses de 2025» | descuento de flujos; ratio de sumas | P3, años 0 a 10; los ocho centros de la planta | ninguna | un año para la revisión posterior: con siete meses «Se dice que es una revisión adelantada»; las toneladas, las de trituración (CP-001) |
| 9 | hechos_balance_inmovilizado | 17 | cuadre al céntimo de cada mes; altas y bajas | «el bruto con el coste de los activos vivos, la amortización acumulada con la suma de la de cada activo; el inmovilizado en curso aparte» | diferencia por mes; recuento | «Los activos, los vivos en cada mes; las bajas, en el mes de baja» | EX-10 | no aplica: censo |
| 10 | hechos_amortizacion_contable; hechos_amortizacion_fiscal | 14, 15, 16 | cuadre de la amortización; euros entre contable y fiscal por clase | D11; «Ajuste del impuesto por amortización = amortización fiscal − amortización contable del año cerrado, en base»; la diferencia da un activo por impuesto diferido, sin importe (reglas 1.24) | suma por activo, clase y año | los activos; la fiscal de 2023 a 2025 | EX-10; la fiscal de 2026 no existe hasta cerrar el año (ficha 1.3) | no aplica: censo |
| 11 | hechos_obras | ninguno | margen directo en euros y en porcentaje; horas de más; margen que se va en el descuento | «Margen directo de una obra = importe − mano de obra − materiales»; «sus horas reales × 22,58 €»; horas: «horas reales entre horas presupuestadas, menos uno»; descuento en euros = precio_kw × kw − importe | por obra; porcentaje con los totales | «Las obras, para el margen y las horas, solo las terminadas» | EX-07 | no aplica: cada obra terminada tiene su cifra |

La cifra que mide valor de la ficha (§6, D17) sale de los cruces 3, 4 y 6.

### Registro de exclusiones

Una fila por clase de registro que sale de algún cálculo, con las clases de la población de las reglas de negocio §7 y dos de las
métricas de §6. Los recuentos salen de `scripts/04_modelado_datos.py` (`exclusiones` del JSON).

| Id | Qué sale | De qué cálculo | Cómo se trata | Recuento | Importe (€) | Se puede recuperar |
|---|---|---|---|---:|---:|---|
| EX-01 | partidas fuera de enero de 2023 a octubre de 2026 | todo el gasto | sale | 0 | 0,00 | no: fuera del alcance |
| EX-02 | presupuesto de noviembre y diciembre de 2026 | desviación, ejecución | sale de la desviación; entra en el disponible y en el cierre previsto, salvo el de la 681 (reglas 1.22) | 96 filas; 6 del de mantenimiento | 3.157.930,60; 198.923,08 | sí, con el real de cada mes al cerrarlo |
| EX-03 | partidas sin centro o de cuenta que no es de gasto | real de un centro | van a su propio cálculo (7, 9, 10, 11, D14) | 3.687 | −1.747.329,35 | no se pierden |
| EX-04 | partidas de gasto sin presupuesto ese año (D10) | desviación en porcentaje y umbral | punto de revisión; siguen en ejecución y disponible | 49 partidas en 9 combinaciones | 120.244,61 | con su responsable |
| EX-05 | centros que no son principales | coste por tonelada | auxiliares por el reparto; división solar fuera | 4.939 partidas de auxiliares; 510 de la división solar | 25.283.959,48; 2.004.516,28 | auxiliares sí; división solar no |
| EX-06 | meses de un principal sin toneladas | coste por tonelada | el mes sale | 0 | — | con la actividad del mes |
| EX-07 | obras sin terminar | margen y horas | salen | 13 | 95.883,18 de venta | sí, al terminar |
| EX-08 | partidas de liquidación con elemento | real de un elemento | salen | 11 | −1.520.644,00 | no se pierden: van al cuadre del inmovilizado |
| EX-09 | elementos de las obras solares | previsión a terminación | salen | 571 | 1.948.067,38 de presupuesto | no se pierden: van a la pregunta 11 |
| EX-10 | activo y mes sin el activo vivo a fin de mes | cuadre del inmovilizado | sale de ese mes; la 232 aparte | 384 antes del alta y 446 después de la baja; 2.114 vivos; 92 en curso | — | no aplica |

En el periodo hay 17 bajas de activos definitivos, que se dan en su mes.

## 3. Tablas

Una fila por tabla de origen. Las columnas de cada tabla están clasificadas enteras en el bloque `TABLAS` del script,
que comprueba que no falta ni sobra ninguna. Las fechas que se unen al Calendario cuentan como claves.

| Tabla | En el modelo | Tipo | Grano | Clave del grano | Claves | Medidas | Atributos |
|---|---|---|---|---|---|---|---|
| centros_coste | dim_centro_coste | dimensión | un centro de coste | centro_coste | centro_coste | — | nombre, validez, responsable, área, categoría, tipo de función, nodo, centro de beneficio, personas, metros |
| cuentas | dim_cuenta | dimensión | una cuenta, más la de coste secundario | cuenta | cuenta | — | nombre, grupo_pgc, naturaleza, comportamiento |
| clientes | dim_cliente | dimensión | un cliente de la división solar | cliente | cliente | — | tipo_cliente, fecha_alta |
| proveedores | dim_proveedor | dimensión | un proveedor | proveedor | proveedor | — | nombre, categoría |
| comerciales | dim_comercial | dimensión | un comercial | comercial | comercial | — | centro_coste, fecha_alta |
| proyectos | dim_proyecto | dimensión | un proyecto | proyecto | proyecto | importe_aprobado | nombre, tipo, estado, tres fechas |
| elementos_pep | dim_proyecto | dimensión | un elemento de proyecto | elemento_pep | elemento_pep, proyecto | presupuesto | nombre |
| proyecto_flujos | hechos_flujos_proyecto | hechos | un año de 0 a 10 del proyecto propuesto | proyecto, anio | proyecto | flujo | anio |
| activos_fijos | dim_activo | dimensión | un activo | activo | activo | coste, acumulada_inicial, acumulada_fiscal_inicial | clase, centro_coste, cuenta, alta, baja, vida útil, coeficiente fiscal y el resto |
| extracto_sap | hechos_partidas | hechos | una partida | id_apunte | fecha_contabilizacion, cuenta, centro_coste, elemento_pep, activo, pedido, pedido_venta | importe | ejercicio, periodo, documento, posición, origen, texto y el resto |
| presupuesto | hechos_presupuesto | hechos | centro, cuenta y mes | ejercicio, periodo, centro_coste, cuenta | las cuatro | importe | id_presupuesto, categoria_plan |
| presupuesto_mantenimiento | hechos_presupuesto_mantenimiento | hechos | mes y clase de MANT y 602 | ejercicio, periodo, centro_coste, cuenta, clase | las cuatro primeras | importe | clase, id |
| pedidos | hechos_pedidos | hechos | un pedido a 31/10/2026 | pedido | sus tres fechas, proveedor, centro_coste, elemento_pep, activo, id_suceso, cuenta | importe_pedido, importe_recibido, importe_facturado | estado |
| actividad | hechos_actividad | hechos | centro, medida y mes | periodo, centro_coste, medida | periodo, centro_coste | cantidad | medida, id |
| consumos | hechos_consumos | hechos | centro, material y mes | periodo, centro_coste, material | periodo, centro_coste | cantidad, importe, precio_estandar | material, unidad, id |
| energia | hechos_energia | hechos | centro de la planta y mes | periodo, centro_coste | periodo, centro_coste | kwh, precio_kwh, importe | id |
| claves_reparto | claves_reparto | auxiliar | emisor, receptor y mes | periodo, centro_emisor, centro_receptor | las tres | cantidad, porcentaje | base, id |
| sucesos_mantenimiento | hechos_sucesos_mantenimiento | hechos | una parada | id_suceso | fecha_inicio, activo, centro_coste | horas_paradas, coste_repuesto, t_dia_equipo, perdida_produccion | tipo, familia_pieza |
| obras_solares | hechos_obras | hechos | una obra | id_obra | elemento_pep, pedido_venta, cliente, comercial, tres fechas | importe, horas, costes, margen y los demás números de la obra | — |
| amortizaciones | hechos_amortizacion_contable y hechos_amortizacion_fiscal | hechos | activo y mes (área 1); activo y año (área 15) | activo, periodo, area_amortizacion | activo, periodo | dotacion, acumulada | area_amortizacion, id |
| balance_inmovilizado | hechos_balance_inmovilizado | hechos | un mes, saldos a su último día | periodo | periodo | inmovilizado_bruto, amortizacion_acumulada, inmovilizado_en_curso | — |
| mayor_contable | hechos_mayor | hechos | cuenta, mes y origen | id_mayor | ejercicio, periodo, cuenta | importe | origen, texto, sociedad, id |

Las 22 claves de grano son únicas y sin vacíos: 25.254 filas en total. También son únicas la pareja documento y
posición del extracto, el pedido de venta y el elemento de cada obra; también la cuenta, el mes y el origen del mayor.

Tres clases de medida no se suman entre filas. Los saldos (acumulada, balance) son niveles que no se suman entre meses
. Las leyes y la recuperación de la actividad se ponderan por toneladas. Los precios y el descuento se
promedian con los totales. La cantidad de la actividad tiene la unidad de su medida: nunca se suman dos medidas.

### Las dimensiones

Ninguna se construye en esta petición. Todas son planas y ninguna se relaciona con otra.

- **dim_centro_coste**, clave `centro_coste`, de `centros_coste`: sus once atributos y la clase del centro de las
  reglas de negocio §3, que la transformación saca de `nodo_jerarquia` (planta/produccion son los principales, planta/servicios
  los auxiliares, solar los de la división solar).
- **dim_cuenta**, clave `cuenta`, de `cuentas`: grupo, naturaleza y comportamiento, que deciden qué cuentas se
  flexibilizan (D4).
- **dim_activo**, clave `activo`, de `activos_fijos`. Su centro y su cuenta quedan como atributos: si fueran
  relaciones, el centro llegaría a las partidas por dos caminos.
- **dim_proyecto**, clave `elemento_pep`: los 583 elementos de `elementos_pep` con los atributos de su proyecto de
  `proyectos` (cruce 1). Se juntan porque son una sola entidad en dos niveles, como un producto y su categoría. Cada
  cruce de más es un sitio más donde duplicar filas. Los siete proyectos tienen elementos, así que no se
  pierde ninguno. El importe aprobado pasa a atributo del proyecto: se toma una vez por proyecto y nunca se suma por
  elementos.
- **dim_proveedor**, **dim_cliente** y **dim_comercial**, con la clave de su tabla. El centro del comercial es un
  atributo. No se presentan resultados por comercial (reglas de negocio §9).

## 4. Relaciones

Todas van de los hechos a la dimensión, con la dimensión de maestro. Ninguna cardinalidad sale de los datos: la columna
«Procedencia» dice de dónde sale. Las claves tienen el mismo tipo a los dos lados en las 28 relaciones comprobadas.

| Desde | Clave | Hacia | Cardinalidad | Procedencia | Claves sin pareja y qué dicen las reglas |
|---|---|---|---|---|---|
| hechos_partidas | cuenta | dim_cuenta | N:1 | reglas de negocio §4; diccionario de la organización | ninguna; la 211 no tiene partidas |
| hechos_partidas | centro_coste | dim_centro_coste | N:1 | reglas de negocio §3; diccionario | 3.641 vacías: partidas de elemento o de balance (reglas de negocio §3) |
| hechos_partidas | elemento_pep | dim_proyecto | N:1 | reglas de negocio §3; diccionario | 9.328 vacías; 15 elementos sin partidas: 11 obras de 2026 y los 4 de P3, creado, que no admite costes (reglas de negocio §3) |
| hechos_partidas | activo | dim_activo | N:1 | reglas de negocio §5; diccionario | 9.150 vacías: solo llevan activo la amortización, las altas, las bajas y el curso |
| hechos_presupuesto | centro_coste; cuenta | dim_centro_coste; dim_cuenta | N:1 | reglas de negocio §6; diccionario | ninguna; las cuentas de balance, ingreso y coste secundario no tienen presupuesto |
| hechos_presupuesto_mantenimiento | centro_coste; cuenta | dim_centro_coste; dim_cuenta | N:1 | reglas de negocio §5 y D16; diccionario | ninguna |
| hechos_mayor | cuenta | dim_cuenta | N:1 | reglas de negocio §4 y §5; el diccionario no la declara | la 662, 46 líneas y 460.000 € de intereses del préstamo: queda sin atributos de cuenta; D14 la clasifica en la conciliación |
| hechos_pedidos | proveedor; centro_coste; elemento_pep; activo; cuenta | las cinco dimensiones | N:1 | reglas de negocio §5; diccionario | centro vacío en 610 (van a un elemento o a un activo), elemento en 4.190, activo en 4.747; 4 proveedores sin pedidos |
| hechos_actividad; hechos_consumos; hechos_energia | centro_coste | dim_centro_coste | N:1 | reglas de negocio §5 y D4; diccionario | ninguna; cada tabla trae solo sus centros |
| claves_reparto | centro_receptor; centro_emisor | dim_centro_coste | N:1 | D5; diccionario | ninguna |
| hechos_sucesos_mantenimiento | activo; centro_coste | dim_activo; dim_centro_coste | N:1 | diccionario | ninguna |
| hechos_obras | elemento_pep | dim_proyecto | 1:1 | reglas de negocio §3, cada obra es un elemento; diccionario, «uno a uno» | 12 elementos sin obra: los de inversión |
| hechos_obras | cliente; comercial | dim_cliente; dim_comercial | N:1 | diccionario | ninguna |
| hechos_amortizacion_contable y fiscal | activo | dim_activo | N:1 | reglas de negocio §5; diccionario | 9 activos sin dotación de 2023 a 2026: los 2 en curso, que no se amortizan (reglas de negocio §3); 7 con baja entre 2023 y 2025 |

La obra y su elemento son 1:1: la obra es el elemento de un proyecto de clientes. No se funden porque la obra trae los
hechos (importe, horas, costes) y la dimensión sirve también a las partidas y a los pedidos.

Tres relaciones unen dos tablas de hechos o dos partes de una dimensión. Son cruces del plan, no relaciones del modelo:
elementos con proyectos (cruce 1), pedidos con sucesos por `id_suceso` (cruce 2: 4.242 pedidos sin suceso, que no son
repuestos por R-002 y van a la clase resto de D16; 320 sucesos sin pedido, sin pieza) y partidas con pedidos por
`pedido` (cruce 3: 6.358 partidas sin pedido, de contrato o de otro origen; 73 pedidos sin partida, que no se han
recibido: el real nace con la entrada, reglas de negocio §5). El pedido de venta del extracto queda como atributo: ninguna
pregunta lo cruza; sus 13 obras sin ingreso son las 13 sin terminar.

### En Power BI

Las mismas tablas y relaciones, de los hechos a las dimensiones, de muchos a uno y en una sola dirección. La relación de
la obra con su elemento se declara de muchos a uno, también en una dirección. Las relaciones inactivas son estas:

- `claves_reparto[centro_emisor]` con `dim_centro_coste`: activa la del receptor, porque el coste por tonelada se lee
  por centro principal;
- `hechos_pedidos[fecha_pedido]` y `hechos_pedidos[fecha_factura]` con el Calendario;
- `hechos_obras[fecha_venta]` y `hechos_obras[fecha_inicio]` con el Calendario.

Lo que une dos hechos (la clase D16 del suceso, la fecha de pedido de una partida) llega a Power BI como columna que deja
la transformación, nunca como relación: una relación entre hechos abriría dos caminos desde una misma dimensión.
`hechos_flujos_proyecto` no se relaciona con nada.

## 5. Hechos con grano distinto

Ninguna pareja se une fila a fila. Cada una tiene su forma:

- partidas frente al presupuesto: las partidas de gasto con centro se suman por centro, cuenta y mes, el grano del
  presupuesto y de la desviación (reglas de negocio §6; D1). Después se unen 1:1 (cruce 4).
- financiera frente a analítica: el mayor y las partidas se suman por cuenta y mes y se comparan 1:1 (cruce 18,
  D14).
- actividad, consumos y energía frente a las partidas: las partidas se suman por centro y mes, en la 602 de FLOT y
  MOLI para los consumos y en la 628 de origen energía para la energía; la actividad entra filtrada a la medida de D4
  de cada centro (cruces 7, 8, 9 y 13).
- presupuesto de mantenimiento frente al presupuesto: sus tres clases se suman por mes y se comparan con la 602 de
  MANT (cruce 11); frente al real, por mes y clase (cruce 10).
- amortización frente a las partidas, el mayor y el balance: el registro contable se compara con las partidas de la
  681 por activo y mes (cruce 14), con el mayor por mes (cruce 15) y con el balance por mes, sumando los activos vivos a
  fin de mes (cruce 17). La fiscal se compara con la contable sumada por activo y año (cruce 16).
- pedidos frente a elementos y centros: el comprometido se suma por elemento y fin de mes (cruce 20) o por centro
  (cruce 22) antes de unirlo.
- claves de reparto frente al real de los auxiliares: el real se suma por centro y mes; la clave lo reparte a sus
  cuatro principales. Las filas crecen a propósito: lo que no cambia es la suma del real repartido (cruce 12).

## 6. Fechas y calendario

El **Calendario** va por días del 01/01/2023 al 31/12/2026, porque el presupuesto llega a diciembre de 2026: 1.461 días
y 48 meses. Lleva cinco columnas: `fecha`, `anio`, `mes`, `inicio_mes` y `mes_cerrado`, que marca de enero de 2023 a
octubre de 2026 (D8). Noviembre y diciembre de 2026 no tienen real (reglas de negocio §5): el último periodo no está completo y no
se compara como si lo estuviera. El primero, enero de 2023, empieza con el alcance. Se construye en Python con el
script, solo cuando se apruebe este diseño.

| Tabla | Fecha con que se une | Papel | Cómo se forma |
|---|---|---|---|
| hechos_partidas | fecha_contabilizacion | activa | su día; del 03/01/2023 al 31/10/2026 |
| hechos_presupuesto, hechos_presupuesto_mantenimiento, hechos_mayor | primer día del mes | activa | `ejercicio` y `periodo` llegan como texto: año = ejercicio, mes = periodo, día 1 |
| hechos_pedidos | fecha_recepcion | activa | su día: el real nace con la entrada (reglas de negocio §5; D2); 73 vacías, pedidos sin recibir |
| hechos_pedidos | fecha_pedido | inactiva | para la antigüedad (D3) y el pedido avisado (D17) |
| hechos_pedidos | fecha_factura | inactiva | la factura no mueve el coste; ninguna pregunta la usa |
| hechos_actividad, hechos_consumos, hechos_energia, claves_reparto, hechos_balance_inmovilizado | periodo | activa | ya es el día 1 del mes |
| hechos_sucesos_mantenimiento | fecha_inicio | activa | su día, sin la hora |
| hechos_obras | fecha_fin | activa | el ingreso de una obra se apunta el mes en que termina (reglas de negocio §5) |
| hechos_obras | fecha_venta, fecha_inicio | inactivas | la venta y el inicio del montaje |
| hechos_amortizacion_contable | periodo | activa | día 1 del mes |
| hechos_amortizacion_fiscal | periodo | activa | 1 de diciembre del año cerrado |

Las fechas que caen fuera del Calendario son atributos, no relaciones: las altas de activos desde 2008 (45 activos),
la validez de los centros (2008 y 9999-12-31), las altas de los comerciales (2019 a 2022), el inicio y el fin previsto
del proyecto propuesto (desde 2027) y los años 0 a 10 de sus flujos. Ninguna fecha que se une al Calendario cae fuera
de él. El ejercicio y el periodo del extracto coinciden con el mes de su fecha en todas las partidas.

Un activo está vivo en un mes si está dado de alta y no de baja al último día de ese mes: el balance es a fin de mes y
solo el vivo está en él (reglas de negocio §3). Con esa lectura el reconocimiento de los datos cuadró los 46 meses.

## 7. Forma de entrega al análisis

**Tablas separadas y un cruce por pregunta.** Las preguntas tienen granos distintos (partida, pedido, centro y mes,
elemento y fin de mes, activo y mes, obra, año del proyecto). Una tabla plana repetiría el presupuesto o el pedido en
cada partida y multiplicaría las sumas.

**integracion-datos no tiene nada que cruzar antes de la transformación.** Los cruces 1 a 7 los hace
`transformacion-datos` con los controles de `integracion-datos`, como permite su método: dejan la tabla de
real y presupuesto por centro, cuenta y mes que usan casi todas las preguntas. Los cruces 8 a 23 los hace el análisis
de la pregunta que los pide, con los mismos controles (decisión 7 del apartado 9). Casi todos necesitan antes una
variable que crea la transformación (el mes formado de ejercicio y periodo, la clase D16, la medida de D4) o una
agregación al grano común.

## 8. Plan de cruces

El plan completo, con las magnitudes de control y la agregación previa de cada cruce, está en `plan_cruces` de
`informes/modelado-datos.json`: es lo que leen la integración y la transformación. Todos los cruces van por la
izquierda desde la tabla de partida, salvo dos que van completos por los dos lados porque las reglas piden conservar
lo que falta en cada uno. En el 4, un centro y una cuenta sin partidas tienen un real de cero en un mes cerrado (reglas de
negocio §5) y el gasto sin presupuesto se queda (D10). En el 18, la conciliación clasifica las diferencias de los dos lados
(D14).

| # | Partida | Se une | Clave | Card. | Tipo | Agregar antes | Suma que no cambia |
|---:|---|---|---|---|---|---|---|
| 1 | elementos_pep | proyectos | proyecto | N:1 | izquierda | — | presupuesto |
| 2 | hechos_pedidos | hechos_sucesos_mantenimiento | id_suceso | N:1 | izquierda | — | importes del pedido |
| 3 | hechos_partidas | hechos_pedidos | pedido | N:1 | izquierda | — | importe |
| 4 | hechos_presupuesto | partidas de gasto | centro, cuenta, mes | 1:1 | completo | partidas por centro, cuenta y mes | presupuesto y real |
| 5 | resultado del 4 | dim_cuenta | cuenta | N:1 | izquierda | — | presupuesto y real |
| 6 | resultado del 4 | dim_centro_coste | centro | N:1 | izquierda | — | presupuesto y real |
| 7 | resultado del 4 | hechos_actividad | centro de la medida, mes | N:1 | izquierda | actividad filtrada a la medida de D4 | presupuesto y real |
| 8 | hechos_consumos | partidas de la 602 | centro, mes | 1:1 | izquierda | partidas por centro y mes | kilos, importe y real |
| 9 | hechos_energia | partidas de energía | centro, mes | 1:1 | izquierda | partidas por centro y mes | kWh, importe y real |
| 10 | hechos_presupuesto_mantenimiento | real de MANT por clase | mes, clase | 1:1 | izquierda | real con su clase D16 por mes y clase | presupuesto y real |
| 11 | hechos_presupuesto_mantenimiento | hechos_presupuesto | mes | 1:1 | izquierda | tres clases por mes; MANT y 602 | importe |
| 12 | claves_reparto | real de los auxiliares | emisor, mes | N:1 | izquierda | real por centro y mes | porcentaje; real repartido = real |
| 13 | coste tras el reparto | hechos_actividad | centro, mes | 1:1 | izquierda | coste propio más recibido; medida de D4 | coste |
| 14 | hechos_amortizacion_contable | partidas de la 681 | activo, mes | 1:1 | izquierda | partidas por activo y mes | dotación y real |
| 15 | hechos_amortizacion_contable | hechos_mayor | mes | 1:1 | izquierda | las dos por mes | dotación e importe |
| 16 | hechos_amortizacion_fiscal | hechos_amortizacion_contable | activo, año | 1:1 | izquierda | contable por activo y año | las dos dotaciones |
| 17 | hechos_balance_inmovilizado | dim_activo | mes | 1:1 | izquierda | activos vivos a fin de mes; la 232 acumulada | los tres saldos |
| 18 | hechos_mayor | partidas | cuenta, mes | 1:1 | completo | las dos por cuenta y mes | las dos sumas |
| 19 | elementos de inversión por fin de mes | partidas | elemento, mes | 1:1 | izquierda | real sin liquidación, acumulado | presupuesto y real |
| 20 | elementos de inversión por fin de mes | hechos_pedidos | elemento, mes | 1:1 | izquierda | comprometido a fin de mes | presupuesto y comprometido |
| 21 | dim_centro_coste | resultado del 4 | centro | 1:1 | izquierda | enero a octubre de 2026 por centro | presupuesto y real |
| 22 | dim_centro_coste | hechos_pedidos | centro | 1:1 | izquierda | comprometido de los abiertos por centro | comprometido |
| 23 | hechos_energia | hechos_actividad | mes | 1:1 | izquierda | kWh de la planta y toneladas de trituración por mes (CP-001) | kWh |

## 9. Decisiones de modelado

Propuestas por el equipo de análisis el 27/11/2026, para que la persona responsable las apruebe:

1. **La amortización se parte en dos tablas de hechos**, la contable por activo y mes y la fiscal por activo y año.
   Tienen grano distinto y las reglas piden no mezclarlas (§10). En una sola tabla, la fiscal fechada el 1 de
   diciembre se sumaría a la contable de diciembre.
2. **El proyecto es una sola dimensión al grano del elemento**, con el importe aprobado como atributo del proyecto.
3. **Los centros y las cuentas de los activos y el centro del comercial son atributos**, no relaciones, para que cada
   hecho tenga un solo camino a cada dimensión.
4. **Las claves de reparto son una tabla auxiliar** y conservan su nombre: el método solo fija prefijo para hechos y
   dimensiones.
5. **Dos cruces van completos por los dos lados**, el 4 y el 18, porque las reglas piden conservar lo que falta en cada
   lado (reglas de negocio §5, D10 y D14).
6. **La fecha activa de los pedidos es la de recepción** y la de las obras, la de fin, porque es la que fijan las
   reglas de negocio §5 para el real y para el ingreso.

7. **La transformación hace los cruces 1 a 7 y el análisis, los 8 a 23.** Cambiado el 27/11/2026 al aprobar las
   reglas de transformación; antes, este diseño decía que la transformación hacía todos. La transformación deja las tablas y
   columnas que lee el análisis; los cruces 8 a 23 calculan respuestas.

Aprobado: sí · dirección financiera · 2026-11-27

## 10. Observaciones y pendientes

**Cuestiones de negocio, resueltas el 27/11/2026** (en `../negocio/cuestiones-pendientes.md`); la medida que sirvió para decidir:

- **CP-001.** Las reglas no dicen con qué toneladas tratadas se mide la energía por tonelada de la fotovoltaica.
  Trituración, molienda y flotación tratan toneladas distintas. El ahorro sale de 3,00 kWh por tonelada con las de
  trituración, de 3,62 con las de molienda y de 3,72 con las de flotación. Resuelta: las de trituración.
- **CP-002.** D4 da la actividad presupuestada en toneladas tratadas (1,2 millones al año), pero la medida de
  expedición son toneladas de concentrado, un 1,454 % de las tratadas. Sin otro criterio, el presupuesto flexible de
  expedición saldría unas setenta veces por debajo de su presupuesto. Depende de ello el reparto entre actividad y
  desviación global de 3.440.420,12 € de presupuesto de expedición en meses cerrados (cuentas 624 y 628), además de su
  presupuesto de 2027. Resuelta: 17.560 t de concentrado al año (1,2 millones × 1,4634 %, rendimiento de 2023 a 2025). Desde las reglas
  1.12, el rendimiento se calcula con los datos y todos sus decimales.

**Comprobado por el script:**

- comprueba el grano y los tipos de las claves; si las claves casan entre tablas lo mide la integración (o la
  transformación con sus controles) con el plan aprobado. Los recuentos de claves sin pareja del apartado 4 son los de
  `informes/calidad-datos.json`;
- en pandas, a diferencia de SQL, las claves vacías se emparejan entre sí al cruzar. Los cruces 2 y 3 tienen claves
  vacías en la partida y ningún maestro las tiene, así que quedan sin pareja, como deben;
- un maestro que cambia con el tiempo se modela con la versión que hay: el estado de proyectos y pedidos solo consta
  a 31/10/2026.

**Interpretaciones sin validar:**

- D14 dice que la conciliación se hace «por año y cuenta»; la petición pide comparar por cuenta y mes. El cruce 18 va al
  mes, que es más fino; el veredicto de D14 se da sumando al año. Las dos lecturas no chocan.
- `02_datos_necesarios.md` pone el comprometido entre lo que mueve el cierre de 2026 (pregunta 2), pero la fórmula de
  las reglas y de la ficha no lo usa. El diseño sigue la fórmula.
- El margen que se va en el descuento se lee como los euros de descuento: precio por kilovatio × kilovatios − importe,
  con la fórmula del importe del diccionario de la organización. El margen baja en lo mismo, porque la mano de obra y
  los materiales no dependen del descuento.
- La clase de cada centro sale de `nodo_jerarquia`, cuyos nombres son supuestos del diccionario de la organización.
  Los cuatro nodos coinciden uno a uno con las tres clases de las reglas de negocio §3.

### Historial de cambios

| Fecha | Cambio |
|---|---|
| 27/11/2026 | aprobado por la dirección financiera; CP-001 y CP-002, resueltas el mismo día (reglas 1.7) |
| 28/11/2026 | las toneladas presupuestadas de molienda y flotación, al día con las reglas 1.8 en las preguntas 1 y 5 |
| 28/11/2026 | el perfil mensual de la pregunta 1 sale del real (reglas 1.9) |
| 28/11/2026 | «desviación global» en lugar de «eficiencia» (reglas 1.11) |
| 28/11/2026 | las toneladas presupuestadas con todos sus decimales y agosto al 73,00 % (reglas 1.12) |
| 30/11/2026 | la amortización de los meses que quedan en el cierre previsto sale del registro de activos (reglas 1.22) |
| 05/12/2026 | preguntas 6, 8 y 10 al día con las reglas 1.24: coste de subactividad, escenarios de la inversión y activo por impuesto diferido |
| 11/12/2026 | pregunta 4 al día con las reglas 1.25: el disponible, con el presupuesto del año |
