# Diccionario de datos de Coureval

Diccionario de las 22 tablas de entrada, escrito al diseñar los datos. Las citas `[nn]` numeran la documentación pública de SAP consultada para dar a cada columna su campo equivalente. «En una página actual» dice si el campo de SAP aparece en una página de SAP vigente [30, 31, 32] o solo en la de la versión 1503 [27]. Un campo de SAP vacío quiere decir que no consta.

Tipos: `texto`; `entero`; `decimal2` (importes, dos decimales, punto decimal); `decimal4` (tasas y cantidades, cuatro decimales); `fecha` (aaaa-mm-dd); `fecha_hora` (aaaa-mm-dd hh:mm:ss).

## `centros_coste`

Maestro de los diez centros de coste, con su validez, su nodo de la jerarquía estándar y su centro de beneficio.

Clave primaria: `centro_coste`. Filas: 10.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `centro_coste` | texto | código del centro | RCNTR (en el apunte) | [27] | sí [31] |  |
| `nombre` | texto | nombre del centro |  | [01] |  |  |
| `valido_desde` | fecha | inicio de la validez del centro |  | [01] |  |  |
| `valido_hasta` | fecha | fin de la validez; 9999-12-31 si sigue [supuesto] |  | [01] |  |  |
| `responsable` | texto | una sola persona responsable, por cargo y sin nombre |  | [01] |  |  |
| `area_funcional` | texto | producción, administración o ventas y distribución |  | [01] |  |  |
| `categoria` | texto | categoría del centro: producción, administración o ventas [supuesto en el código] |  | [01, 02] |  |  |
| `tipo_funcion` | texto | operativo, de apoyo o auxiliar; columna de análisis [supuesto] |  | [01] |  |  |
| `nodo_jerarquia` | texto | nodo de la jerarquía estándar [nombres supuestos] |  | [01] |  |  |
| `centro_beneficio` | texto | centro de beneficio que se deriva del centro de coste (PLANTA o SOLAR) [supuesto] | PRCTR (en el apunte) | [05, 27] | no encontrado |  |
| `personas` | entero | plantilla del centro; base de reparto de administración |  |  |  |  |
| `metros_cuadrados` | entero | superficie; base de reparto del laboratorio (0 si no recibe reparto) |  |  |  |  |

## `cuentas`

Cuentas del PGC que usa el grupo, más la cuenta de coste secundario de las horas de montaje.

Clave primaria: `cuenta`. Filas: 20.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `cuenta` | texto | número de cuenta del PGC, o sec_horas_montaje | RACCT (en el apunte) | [27] | sí [30] |  |
| `nombre` | texto | nombre de la cuenta |  |  |  |  |
| `grupo_pgc` | entero | grupo del PGC (2, 6 o 7; 9 para la de coste secundario) |  |  |  |  |
| `naturaleza` | texto | gasto, ingreso, balance o coste secundario |  |  |  |  |
| `comportamiento` | texto | fijo, variable, semivariable o mixto; vacío en balance, coste secundario y trabajos para el inmovilizado. Criterio de gestión |  |  |  |  |

## `clientes`

Clientes de la división solar, con código y sin datos de personas.

Clave primaria: `cliente`. Filas: 521.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `cliente` | texto | código del cliente |  |  |  |  |
| `tipo_cliente` | texto | particular o empresa |  |  |  |  |
| `fecha_alta` | fecha | fecha de su primera venta |  |  |  |  |

## `proveedores`

Proveedores del grupo, con nombre genérico.

Clave primaria: `proveedor`. Filas: 60.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `proveedor` | texto | código del proveedor |  |  |  |  |
| `nombre` | texto | nombre genérico |  |  |  |  |
| `categoria` | texto | qué suministra |  |  |  |  |

## `comerciales`

Comerciales de la división solar, con código.

Clave primaria: `comercial`. Filas: 3.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `comercial` | texto | código del comercial |  |  |  |  |
| `centro_coste` | texto | centro al que pertenece |  |  |  | centros_coste.centro_coste |
| `fecha_alta` | fecha | fecha de alta |  |  |  |  |

## `proyectos`

Siete proyectos: tres de inversión (P1, P2, P3) y uno de clientes por año (C23 a C26).

Clave primaria: `proyecto`. Filas: 7.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `proyecto` | texto | código del proyecto | PS_PSPID (en el apunte) | [27] | no encontrado |  |
| `nombre` | texto | nombre |  |  |  |  |
| `tipo` | texto | inversión o clientes |  | [11] |  |  |
| `estado` | texto | creado, liberado o completo a 31/10/2026 |  | [08] |  |  |
| `importe_aprobado` | decimal2 | importe aprobado (en los de clientes, suma de los presupuestos de sus obras) |  | [09] |  |  |
| `fecha_inicio` | fecha | inicio |  |  |  |  |
| `fecha_fin_prevista` | fecha | fin previsto |  |  |  |  |
| `fecha_fin_real` | fecha | fin real; vacía si no ha terminado |  |  |  |  |

## `elementos_pep`

Elementos PEP: cuatro por proyecto de inversión y uno por obra solar.

Clave primaria: `elemento_pep`. Filas: 583.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `elemento_pep` | texto | código del elemento PEP | PS_POSID (en el apunte) | [27] | no encontrado |  |
| `proyecto` | texto | proyecto al que pertenece | PS_PSPID | [27] | no encontrado | proyectos.proyecto |
| `nombre` | texto | nombre |  |  |  |  |
| `presupuesto` | decimal2 | presupuesto de coste del elemento; obliga [09] |  | [09] |  |  |

## `proyecto_flujos`

Flujos de caja esperados del proyecto propuesto P3, para VAN, TIR y plazo de recuperación.

Clave primaria: `proyecto, anio`. Filas: 11.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `proyecto` | texto | proyecto |  |  |  | proyectos.proyecto |
| `anio` | entero | año, de 0 a 10 |  |  |  |  |
| `flujo` | decimal2 | flujo de caja del año; negativo la inversión |  |  |  |  |

## `activos_fijos`

Ficha de cada activo: clase, cuenta, alta, coste, vida contable, coeficiente fiscal máximo, centro y baja.

Clave primaria: `activo`. Filas: 66.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `activo` | texto | número de activo | ANLN1 | [27] | sí [32] |  |
| `sociedad` | texto | sociedad (CV01) [supuesto en el código] | RBUKRS | [13, 27] | sí [31, 32] |  |
| `clase_activo` | texto | edificios industriales, maquinaria general, molinos, resto de instalaciones, transporte externo, equipos informáticos o inmovilizado en curso |  | [14] |  |  |
| `centro_coste` | texto | centro del activo |  | [13] |  | centros_coste.centro_coste |
| `descripcion` | texto | descripción |  | [13] |  |  |
| `renglon_fiscal` | texto | fila de la tabla del art. 12.1.a de la Ley 27/2014; vacía en el inmovilizado en curso |  |  |  |  |
| `cuenta` | texto | cuenta del PGC del activo |  |  |  | cuentas.cuenta |
| `fecha_alta` | fecha | fecha de alta |  |  |  |  |
| `coste` | decimal2 | coste de adquisición o producción |  |  |  |  |
| `vida_util_anios` | entero | vida útil contable en años; 0 en el inmovilizado en curso |  |  |  |  |
| `coef_fiscal_max` | decimal4 | coeficiente lineal máximo de la tabla; 0 en el inmovilizado en curso |  |  |  |  |
| `acumulada_inicial` | decimal2 | amortización contable acumulada a 31/12/2022 (0 si el alta es posterior) |  |  |  |  |
| `acumulada_fiscal_inicial` | decimal2 | amortización fiscal acumulada a 31/12/2022 |  |  |  |  |
| `fecha_baja` | fecha | fecha de baja; vacía si sigue |  |  |  |  |

## `actividad`

Actividad por mes: toneladas tratadas, concentrado expedido, obras terminadas y, en flotación, leyes y recuperación.

Clave primaria: `id_actividad`. Filas: 368.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_actividad` | entero | identificador |  |  |  |  |
| `periodo` | fecha | día 1 del mes |  |  |  |  |
| `centro_coste` | texto | centro |  |  |  | centros_coste.centro_coste |
| `medida` | texto | toneladas_tratadas, toneladas_concentrado, obras_terminadas, ley_cabeza, recuperacion o ley_concentrado |  |  |  |  |
| `cantidad` | decimal4 | valor de la medida; las leyes y la recuperación en tanto por uno |  |  |  |  |

## `energia`

Energía eléctrica comprada por mes y centro de la planta, con su precio e importe.

Clave primaria: `id_energia`. Filas: 368.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_energia` | entero | identificador |  |  |  |  |
| `periodo` | fecha | día 1 del mes |  |  |  |  |
| `centro_coste` | texto | centro |  |  |  | centros_coste.centro_coste |
| `kwh` | decimal2 | kWh comprados a la red; desde abril de 2026 ya descontada la fotovoltaica |  |  |  |  |
| `precio_kwh` | decimal4 | euros por kWh |  |  |  |  |
| `importe` | decimal2 | kwh × precio_kwh; es el apunte del mes en la 628 |  |  |  |  |

## `sucesos_mantenimiento`

Paradas de equipos: tipo, horas, pieza cambiada, coste del repuesto y producción perdida.

Clave primaria: `id_suceso`. Filas: 860.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_suceso` | entero | identificador |  |  |  |  |
| `fecha_inicio` | fecha_hora | fecha y hora de inicio |  |  |  |  |
| `activo` | texto | equipo parado |  |  |  | activos_fijos.activo |
| `centro_coste` | texto | centro del equipo |  |  |  | centros_coste.centro_coste |
| `tipo` | texto | avería, mantenimiento, corte de energía o incidencia ambiental |  |  |  |  |
| `horas_paradas` | decimal2 | horas que duró la parada |  |  |  |  |
| `familia_pieza` | texto | familia de la pieza cambiada; vacía si no hubo pieza |  |  |  |  |
| `coste_repuesto` | decimal2 | coste del repuesto; 0 si no hubo pieza. Se compra con el pedido que lo cita |  |  |  |  |
| `t_dia_equipo` | decimal2 | toneladas al día del centro; 0 en expedición, que tiene stock y no pierde producción |  |  |  |  |
| `perdida_produccion` | decimal2 | t_dia_equipo × horas ÷ 24 × ley de cabeza × recuperación del mes × 8.800,96 € por tonelada de cobre |  |  |  |  |

## `obras_solares`

Obras de autoconsumo vendidas de enero de 2023 a octubre de 2026; las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen.

Clave primaria: `id_obra`. Filas: 571.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_obra` | entero | identificador |  |  |  |  |
| `elemento_pep` | texto | elemento PEP de la obra, uno a uno [supuesto] | PS_POSID | [27] | no encontrado | elementos_pep.elemento_pep |
| `pedido_venta` | texto | pedido de venta | KDAUF | [12, 27] | no encontrado |  |
| `cliente` | texto | cliente |  |  |  | clientes.cliente |
| `comercial` | texto | comercial |  |  |  | comerciales.comercial |
| `fecha_venta` | fecha | fecha de la venta |  |  |  |  |
| `fecha_inicio` | fecha | inicio del montaje |  |  |  |  |
| `fecha_fin` | fecha | fin del montaje; vacía si no ha terminado |  |  |  |  |
| `paneles` | entero | número de paneles |  |  |  |  |
| `w_panel` | entero | potencia de un panel en W, de 450 a 500 |  |  |  |  |
| `kw` | decimal4 | paneles × w_panel ÷ 1.000 |  |  |  |  |
| `precio_kw` | decimal2 | precio por kW, de 1.100 a 1.350 € |  |  |  |  |
| `descuento` | decimal4 | descuento en tanto por uno, de 0 a 0,08 |  |  |  |  |
| `importe` | decimal2 | precio_kw × kw × (1 − descuento) |  |  |  |  |
| `dias` | entero | días de montaje: kw ÷ 3,5 redondeado hacia arriba |  |  |  |  |
| `operarios` | entero | 2 hasta 6 kW; 3 por encima |  |  |  |  |
| `horas_presupuestadas` | decimal2 | horas de montaje presupuestadas con la venta |  |  |  |  |
| `horas_reales` | decimal2 | dias × operarios × 8; vacía si no ha terminado |  |  |  |  |
| `coste_hora` | decimal2 | 22,58 € por hora |  | [19] |  |  |
| `coste_mano_obra` | decimal2 | horas_reales × coste_hora |  |  |  |  |
| `coste_materiales` | decimal2 | paneles a 0,12 €/W, inversor 400 € + 80 €/kW, estructura 109 €/kW, trámites 400 € |  |  |  |  |
| `margen_directo` | decimal2 | importe − coste_mano_obra − coste_materiales |  |  |  |  |

## `pedidos`

Pedidos de compra con lo recibido y lo facturado a 31/10/2026. El coste real nace con la entrada de mercancías; comprometido = pedido − recibido.

Clave primaria: `pedido`. Filas: 4782.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `pedido` | texto | número de pedido | EBELN | [27] | no encontrado |  |
| `fecha_pedido` | fecha | fecha del pedido |  | [10] |  |  |
| `proveedor` | texto | proveedor |  |  |  | proveedores.proveedor |
| `centro_coste` | texto | centro de coste imputado; vacío si va a un PEP o a un activo |  | [04] |  | centros_coste.centro_coste |
| `elemento_pep` | texto | elemento PEP imputado; vacío si va a un centro o a un activo |  | [04] |  | elementos_pep.elemento_pep |
| `activo` | texto | activo nuevo en la compra de reposición, o activo en curso de P2 |  |  |  | activos_fijos.activo |
| `id_suceso` | entero | suceso al que corresponde el repuesto; 0 si no es un repuesto |  |  |  |  |
| `cuenta` | texto | cuenta del PGC |  |  |  | cuentas.cuenta |
| `importe_pedido` | decimal2 | importe del pedido |  |  |  |  |
| `importe_recibido` | decimal2 | recibido a 31/10/2026; es el coste real |  | [10] |  |  |
| `importe_facturado` | decimal2 | facturado a 31/10/2026; no mueve el coste |  |  |  |  |
| `fecha_recepcion` | fecha | fecha de la entrada de mercancías; vacía si no ha llegado |  | [10] |  |  |
| `fecha_factura` | fecha | fecha de la factura; vacía si no ha llegado |  |  |  |  |
| `estado` | texto | abierto (recibido < pedido), recibido (facturado < recibido) o facturado |  |  |  |  |

## `extracto_sap`

Partidas reales con forma del diario universal (ACDOCA): gasto, ingreso, coste secundario e inmovilizado. No lleva las partidas de proveedores, bancos ni personal (400, 523, 572, 465, 476).

Clave primaria: `id_apunte`. Filas: 11067.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_apunte` | entero | identificador propio, para Access |  |  |  |  |
| `sociedad` | texto | sociedad (CV01) [supuesto en el código] | RBUKRS | [27] | sí [31, 32] |  |
| `area_costes` | texto | área de contabilidad de costes (CV00) [supuesto en el código] | KOKRS | [27] | no encontrado |  |
| `ejercicio` | entero | ejercicio | GJAHR | [27] | sí [31] |  |
| `periodo` | entero | periodo contable, de 1 a 12 | POPER | [27] | no encontrado |  |
| `documento` | texto | número de documento | BELNR | [27] | no encontrado |  |
| `posicion` | entero | posición dentro del documento | BUZEI | [27] | no encontrado |  |
| `fecha_contabilizacion` | fecha | fecha de contabilización | BUDAT | [27] | sí [30, 31] |  |
| `cuenta` | texto | cuenta | RACCT | [27] | sí [30] | cuentas.cuenta |
| `centro_coste` | texto | centro de coste; vacío si el objeto real es un PEP o la partida es de balance | RCNTR | [27] | sí [31] | centros_coste.centro_coste |
| `centro_beneficio` | texto | centro de beneficio derivado del centro o del PEP [05] | PRCTR | [27] | no encontrado |  |
| `elemento_pep` | texto | elemento PEP; vacío si el objeto real es un centro | PS_POSID | [27] | no encontrado | elementos_pep.elemento_pep |
| `proyecto` | texto | proyecto del elemento PEP | PS_PSPID | [27] | no encontrado | proyectos.proyecto |
| `activo` | texto | activo, en amortizaciones, altas, bajas e inmovilizado en curso | ANLN1 | [27] | sí [32] | activos_fijos.activo |
| `pedido` | texto | pedido de compra, si viene de uno | EBELN | [27] | no encontrado | pedidos.pedido |
| `pedido_venta` | texto | pedido de venta, en el ingreso de una obra | KDAUF | [27] | no encontrado |  |
| `texto` | texto | texto de la partida | SGTXT | [27] | no encontrado |  |
| `importe` | decimal2 | importe en moneda de la sociedad, positivo al debe [supuesto] | HSL | [27] | sí [31] |  |
| `moneda` | texto | EUR | RHCUR | [27] | sí [31] |  |
| `origen` | texto | pedido, energia, gasto_fijo, obra, horas, amortizacion, liquidacion o baja |  |  |  |  |
| `id_origen` | texto | identificador en su tabla de origen (o clave propia en gasto_fijo, horas y liquidacion) |  |  |  |  |

## `amortizaciones`

Dotaciones: área 1 contable por mes (enero de 2023 a octubre de 2026); área 15 fiscal por año cerrado (2023 a 2025). La fiscal de un año no pasa del máximo de la tabla (coste × coef_fiscal_max × meses ÷ 12) y la fiscal acumulada no pasa nunca de la contable acumulada (Ley 27/2014, art. 12.1.a y art. 11.3.1.º). Donde la contable va más deprisa que la tabla, lo no deducido se deduce en los años siguientes, aunque la contable ya haya terminado: es la reversión del ajuste positivo.

Clave primaria: `id_amortizacion`. Filas: 1978.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_amortizacion` | entero | identificador |  |  |  |  |
| `activo` | texto | activo | ANLN1 | [27] | sí [32] | activos_fijos.activo |
| `periodo` | fecha | día 1 del mes (área 1) o 1 de diciembre del año (área 15) |  |  |  |  |
| `area_amortizacion` | entero | 1 contable o 15 fiscal [supuesto, ejemplo de SAP] |  | [14] |  |  |
| `dotacion` | decimal2 | dotación del periodo |  |  |  |  |
| `acumulada` | decimal2 | acumulada al final del periodo, inicial incluida |  |  |  |  |

## `claves_reparto`

Claves para repartir los cuatro centros de apoyo y auxiliares de la planta entre los cuatro operativos, por mes.

Clave primaria: `id_clave`. Filas: 736.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_clave` | entero | identificador |  |  |  |  |
| `periodo` | fecha | día 1 del mes |  |  |  |  |
| `centro_emisor` | texto | MANT, ENER, LABO o ADMI |  |  |  | centros_coste.centro_coste |
| `centro_receptor` | texto | TRIT, MOLI, FLOT o EXPE |  |  |  | centros_coste.centro_coste |
| `base` | texto | horas (paradas de los sucesos), kwh, m2 o personas |  | [18] |  |  |
| `cantidad` | decimal2 | cantidad de la base en el receptor |  |  |  |  |
| `porcentaje` | decimal4 | parte del receptor; las cuatro de un emisor y mes suman 1 |  |  |  |  |

## `presupuesto`

Presupuesto de 2023 a 2026 por centro, cuenta y mes, sacado de la estructura de costes.

Clave primaria: `id_presupuesto`. Filas: 2292.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_presupuesto` | entero | identificador |  |  |  |  |
| `categoria_plan` | texto | categoría de plan (PLAN1) [supuesto] |  | [21] |  |  |
| `ejercicio` | entero | año |  |  |  |  |
| `periodo` | entero | mes, de 1 a 12 |  |  |  |  |
| `centro_coste` | texto | centro |  | [22] |  | centros_coste.centro_coste |
| `cuenta` | texto | cuenta |  | [22] |  | cuentas.cuenta |
| `importe` | decimal2 | importe presupuestado |  |  |  |  |

## `balance_inmovilizado`

Saldos a fin de mes del inmovilizado bruto, la amortización acumulada y el inmovilizado en curso.

Clave primaria: `periodo`. Filas: 46.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `periodo` | fecha | día 1 del mes; el saldo es a fin de ese mes |  |  |  |  |
| `inmovilizado_bruto` | decimal2 | suma del coste de los activos vivos, sin el 232 |  |  |  |  |
| `amortizacion_acumulada` | decimal2 | suma de la acumulada contable de los activos vivos |  |  |  |  |
| `inmovilizado_en_curso` | decimal2 | saldo del 232 |  |  |  |  |

## `consumos`

Kilos de reactivos (flotación) y de bolas de molienda (molienda) que entran cada mes, con su importe y su precio estándar por kilo. El importe es el 602 de ese centro y ese mes.

Clave primaria: `id_consumo`. Filas: 92.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_consumo` | entero | identificador |  |  |  |  |
| `periodo` | fecha | día 1 del mes |  |  |  |  |
| `centro_coste` | texto | FLOT o MOLI |  |  |  | centros_coste.centro_coste |
| `material` | texto | reactivos o bolas de molienda |  |  |  |  |
| `unidad` | texto | kg |  |  |  |  |
| `cantidad` | decimal4 | kilos recibidos en el mes |  |  |  |  |
| `importe` | decimal2 | importe de esos kilos; es el 602 del centro en el mes |  |  |  |  |
| `precio_estandar` | decimal4 | precio estándar del kilo, el del presupuesto |  |  |  |  |

## `mayor_contable`

Mayor de la contabilidad financiera por mes, cuenta y origen, con el mismo alcance que el extracto: gasto, ingreso e inmovilizado, sin proveedores, bancos ni personal. No lleva costes secundarios.

Clave primaria: `id_mayor`. Filas: 669.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_mayor` | entero | identificador |  |  |  |  |
| `sociedad` | texto | sociedad (CV01) | RBUKRS | [27] | sí [31, 32] |  |
| `ejercicio` | entero | ejercicio | GJAHR | [27] | sí [31] |  |
| `periodo` | entero | periodo contable, de 1 a 12 | POPER | [27] | no encontrado |  |
| `cuenta` | texto | cuenta del PGC | RACCT | [27] | sí [30] |  |
| `origen` | texto | pedido, energia, gasto_fijo, obra, amortizacion, liquidacion, baja, factura_directa o banco |  |  |  |  |
| `texto` | texto | qué recoge la línea |  |  |  |  |
| `importe` | decimal2 | suma del mes, positivo al debe | HSL | [27] | sí [31] |  |

## `presupuesto_mantenimiento`

Presupuesto de repuestos y materiales de mantenimiento (602 de MANT) partido en tres por tipo de mantenimiento. Las tres partes de un mes suman el 602 de MANT de ese mes en presupuesto.

Clave primaria: `id_presupuesto_mant`. Filas: 144.

| Columna | Tipo | Qué es | Campo de SAP | Cita | En una página actual | Relación |
|---|---|---|---|---|---|---|
| `id_presupuesto_mant` | entero | identificador |  |  |  |  |
| `ejercicio` | entero | año |  |  |  |  |
| `periodo` | entero | mes, de 1 a 12 |  |  |  |  |
| `centro_coste` | texto | MANT |  |  |  | centros_coste.centro_coste |
| `cuenta` | texto | 602 |  |  |  | cuentas.cuenta |
| `clase` | texto | correctivo (repuestos de los sucesos de tipo avería), preventivo (de los de tipo mantenimiento) o resto (lo demás, sin suceso o de otro tipo) |  |  |  |  |
| `importe` | decimal2 | importe presupuestado de esa clase en el mes |  |  |  |  |
