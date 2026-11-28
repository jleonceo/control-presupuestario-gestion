# Plan de calidad de los datos de Coureval

**Para quién y para qué.** Para la persona responsable del caso, que aprueba este plan antes de que se escriba el
script de calidad (petición 06). El plan dice qué comprobará ese script, con qué valores y sobre qué columnas. No
contiene código ni corrige nada.

**Qué se pide.** Tres cosas, marcadas en el texto con **[decide la persona responsable]**:
- aprobar el plan tal como está, o acotarlo;
- elegir una lectura en las tres preguntas que dejó abiertas el diccionario del origen (apartado 12);
- confirmar que las cuestiones que caen fuera de «Lo esperable» se preguntan a control de gestión, como dicen las
  reglas (§13).

Lo que las reglas de negocio ya deciden no se pregunta en ningún punto: se comprueba en los datos y se dice qué mide
cada comprobación (apartado 8).

## 1. De dónde parte

El script de calidad parte del diccionario del origen, `docs/fuentes/diccionario-datos-origen.json`, que
salió en estado AVISO. Describe las 22 tablas de `data/raw/`, con 25.254 filas y 180 columnas. Sus filas y sus huellas
coinciden con el manifiesto de administración y con las cifras de control de la petición. De las 180 columnas, 177 quedan
resueltas y 3 en decisión de negocio; el diccionario encontró 2 contradicciones con el diccionario de la organización.

Del diccionario se toman sin recalcular la forma de leer cada tabla, las filas y columnas, los tipos, los roles, los
nulos, los valores distintos y la clase de cada columna. Por eso los bloques 3.1 a 3.4 se limitan a lo que el
diccionario no cubre. Antes de tomar nada, el script comprueba que la huella de cada fichero es la del diccionario; si
una cambia, no toma sus cifras y lo registra.

No hubo paso de protección de datos: no existe `proteccion-datos.json`. Las reglas (§9) dicen que no hay datos
personales y el diccionario no encontró ningún patrón de correo, documento de identidad, cuenta bancaria ni teléfono en
las 84 columnas de texto.

## 2. Los bloques que se aplican

Se aplican los once. Ninguno se omite entero; dentro de cada uno se dice lo que no aplica.

- 3.1 Inspección general. Solo la cobertura temporal de cada tabla, que el diccionario no da: primer y último mes,
  meses presentes frente a los 46 cerrados (enero de 2023 a octubre de 2026) y, en el presupuesto, frente a los 48 de
  2023 a 2026.
- 3.2 Estructura. Columnas constantes, que el diccionario ya marca (quince, como `sociedad`, `moneda`, `precio_kwh` o
  `coste_hora`), registradas como evidencia sin tratarlas como fallo. Nombres de columna (§9 de comprobaciones): todos
  van en minúsculas y con guion bajo; el script calcula el nombre normalizado y busca colisiones. Forma de la tabla
  (§1): ninguna tabla reparte periodos en columnas; se señalan como columnas con dos datos `nodo_jerarquia` (empresa,
  negocio y área separados por «/») e `id_origen`, que mezcla números, códigos de pedido y claves como
  «personal-2026-10».
- 3.3 Tipos y formatos. La tabla de tipos (§6) por columna. Escala de cada magnitud (§3) en las 49 magnitudes. Dos
  de ellas mezclan unidades en la misma columna: `actividad.cantidad` (toneladas, obras o tanto por uno, según
  `medida`) y `claves_reparto.cantidad` (horas, kilovatios hora, metros cuadrados o personas, según `base`). En esas dos
  la escala se mide por unidad, porque mezclarlas daría saltos de magnitud que no son errores. Los códigos guardados
  como número (`ejercicio`, `periodo`, `grupo_pgc`, `area_amortizacion`, `anio`) llevan rol de código y quedan fuera de
  la escala.
- 3.4 Valores ausentes. El reparto de los vacíos por segmento, los códigos de ausencia (apartado 7) y los vacíos
  por fila (§8).
- 3.5 Duplicados. Filas idénticas con y sin las columnas de identificador (§5). Duplicados por la clave de negocio,
  que el diccionario ya dio únicas en las once tablas que la tienen. Casi duplicados en `pedidos` (mismo proveedor,
  fecha, cuenta e importe) y en `extracto_sap` (mismo documento salvo una cifra). Duplicados lógicos en los nombres de
  `elementos_pep`, que tiene 581 nombres para 583 elementos.
- 3.6 Claves y granularidad. El grano observado frente al documentado. En `amortizaciones` conviven dos granos: un
  mes en el área 1 y un año en el área 15.
- 3.7 Categóricas y texto. Las categorías raras del diccionario. Las de los dominios documentados quedan como
  evidencia; las de `proveedores.categoria` están en la pregunta P-01. Se señala además «ingenieria», escrita
  sin la tilde que sí llevan otras categorías como «servicios de vehículos». En el texto libre (`extracto_sap.texto`, `mayor_contable.texto`) el
  diccionario no encontró ninguna celda con forma de orden; el script lo vuelve a mirar.
- 3.8 Numéricas y atípicos. Rango intercuartílico y z robusto sobre las 49 magnitudes, con sus colas (§7). Nunca
  sobre identificadores, claves ni códigos. En las dos columnas que mezclan unidades se calcula por unidad. Si una
  magnitud tiene dispersión cero (`precio_kwh`, `coste_hora`), no se marcan atípicos y se registra.
- 3.9 Fechas. Mínimo, máximo, fechas inválidas, cobertura, fechas futuras con el horizonte del apartado 6 y
  coherencia entre fechas relacionadas (apartado 11). Todas las fechas llegan como aaaa-mm-dd, con la hora en los sucesos, así que la convención de
  día y mes no tiene ambigüedad.
- 3.10 Reglas lógicas e integridad. Las reglas de negocio del apartado 8, las afirmaciones del diccionario de la
  organización que unen dos tablas, los rangos de «Lo esperable» sobre columnas de origen y las reglas candidatas del
  apartado 11. Los riesgos para un modelo (§2 de comprobaciones) no aplican: el caso no entrena ningún modelo (ficha
  §1.6 y datos necesarios §3).
- 3.11 Cruces entre tablas. Todas las relaciones, con su recuento sin pareja en los dos sentidos (apartado 10).

## 3. Las comprobaciones de la carga

De la familia A del catálogo del pack contable entran cinco. Las demás no tienen sobre qué aplicarse en estos datos.

- Cuadre de totales (A01). El total del extracto se cuadra contra el mayor de la financiera, por año y cuenta, al
  céntimo (reglas D14). El manifiesto no sirve para esto: solo trae filas y huellas, sin importes. El cuadre por
  documento no aplica, porque el extracto no lleva las contrapartidas de proveedores, bancos ni personal: sus
  documentos no tienen por qué sumar cero. El script da cada diferencia con su importe y señala las líneas del mayor
  sin pareja en el extracto (origen `banco` y `factura_directa`) junto con la cuenta que solo existe en la analítica
  (`sec_horas_montaje`). Clasificar cada diferencia en una de las cuatro clases de D14 es la conciliación, que va
  después; lo que quede sin explicar se registra como cuestión.
- Campos vacíos (A03). La parte de partidas del extracto con centro, elemento de proyecto, activo y pedido, por
  grupo de cuenta y mes. Se da la serie mensual; ningún umbral decide por sí solo.
- Valores que no existen (A04). Cada código de un hecho frente a su maestro o a su dominio documentado: centro,
  cuenta, elemento, proyecto, activo, proveedor, cliente, comercial, `origen`, `estado` y `medida`. El diccionario ya
  comprobó los dominios dentro de cada tabla; aquí se añaden los que dependen de otra tabla.
- Referencias rotas (A05). Son los cruces del bloque 3.11 (apartado 10).
- Vistas fieles al origen (A10). En este caso no hay vistas. Lo que se compara es la lectura con lo que declara el
  origen: las filas leídas, frente al manifiesto, el README y el diccionario de la organización; la huella, frente al
  manifiesto. Las copias de `data/raw/excel/` no se leen y no se comparan.

No entran A02 (no hay asientos de cierre ni de apertura), A06 (el maestro de cuentas no trae jerarquía de cuentas), A07
(no hay tabla de periodos cerrados), A09 (no hay fechas de vencimiento ni de cobro), A11 (todavía no hay informe) ni
A12 (cada tabla llegó una sola vez). A08, los huecos de numeración, se podría medir sobre `documento`; no entra porque la petición fija
estas cinco.

## 4. El rol de cada columna

Tomado del diccionario del origen. No hay columnas binarias: ninguna tiene dos valores de sí y no. Las 180 columnas se
reparten en 49 magnitudes, 11 códigos, 30 categóricas, 23 fechas, 22 identificadores, 36 claves hacia otra tabla y 9 de
texto libre o etiqueta descriptiva.

| Tabla | Magnitudes | Códigos | Categóricas | Fechas | Identificadores | Claves | Texto |
|---|---|---|---|---|---|---|---|
| centros_coste | personas, metros_cuadrados | — | area_funcional, categoria, tipo_funcion, nodo_jerarquia, centro_beneficio | valido_desde, valido_hasta | centro_coste | — | nombre, responsable |
| cuentas | — | grupo_pgc | naturaleza, comportamiento | — | cuenta | — | nombre |
| clientes | — | — | tipo_cliente | fecha_alta | cliente | — | — |
| proveedores | — | — | categoria | — | proveedor | — | nombre |
| comerciales | — | — | — | fecha_alta | comercial | centro_coste | — |
| proyectos | importe_aprobado | — | tipo, estado | fecha_inicio, fecha_fin_prevista, fecha_fin_real | proyecto | — | nombre |
| elementos_pep | presupuesto | — | — | — | elemento_pep | proyecto | nombre |
| proyecto_flujos | flujo | anio | — | — | — | proyecto | — |
| activos_fijos | coste, vida_util_anios, coef_fiscal_max, acumulada_inicial, acumulada_fiscal_inicial | — | sociedad, clase_activo, renglon_fiscal | fecha_alta, fecha_baja | activo | centro_coste, cuenta | descripcion |
| extracto_sap | importe | ejercicio, periodo | sociedad, area_costes, centro_beneficio, moneda, origen | fecha_contabilizacion | id_apunte, documento, posicion | cuenta, centro_coste, elemento_pep, proyecto, activo, pedido, pedido_venta, id_origen | texto |
| presupuesto | importe | ejercicio, periodo | categoria_plan | — | id_presupuesto | centro_coste, cuenta | — |
| presupuesto_mantenimiento | importe | ejercicio, periodo | clase | — | id_presupuesto_mant | centro_coste, cuenta | — |
| pedidos | importe_pedido, importe_recibido, importe_facturado | — | estado | fecha_pedido, fecha_recepcion, fecha_factura | pedido | proveedor, centro_coste, elemento_pep, activo, id_suceso, cuenta | — |
| actividad | cantidad | — | medida | periodo | id_actividad | centro_coste | — |
| consumos | cantidad, importe, precio_estandar | — | material, unidad | periodo | id_consumo | centro_coste | — |
| energia | kwh, precio_kwh, importe | — | — | periodo | id_energia | centro_coste | — |
| claves_reparto | cantidad, porcentaje | — | base | periodo | id_clave | centro_emisor, centro_receptor | — |
| sucesos_mantenimiento | horas_paradas, coste_repuesto, t_dia_equipo, perdida_produccion | — | tipo, familia_pieza | fecha_inicio | id_suceso | activo, centro_coste | — |
| obras_solares | paneles, w_panel, kw, precio_kw, descuento, importe, dias, operarios, horas_presupuestadas, horas_reales, coste_hora, coste_mano_obra, coste_materiales, margen_directo | — | — | fecha_venta, fecha_inicio, fecha_fin | id_obra | elemento_pep, pedido_venta, cliente, comercial | — |
| amortizaciones | dotacion, acumulada | area_amortizacion | — | periodo | id_amortizacion | activo | — |
| balance_inmovilizado | inmovilizado_bruto, amortizacion_acumulada, inmovilizado_en_curso | — | — | periodo | — | — | — |
| mayor_contable | importe | ejercicio, periodo | sociedad, origen | — | id_mayor | cuenta | texto |

Los once identificadores numéricos van de 1 a n sin saltos. El diccionario de la organización los declara clave de
cada tabla y la clave de negocio también es única, así que se tratan como identificadores y no como índice de un
guardado anterior.

## 5. Los parámetros

| Parámetro | Valor | De dónde sale |
|---|---|---|
| límite del rango intercuartílico | 1,5 × IQR | por defecto; las reglas del caso no fijan otro |
| límite del z robusto | 3,5 | por defecto; las reglas no fijan otro |
| segmento mínimo para el reparto de vacíos | 30 filas | por defecto |
| concentración de vacíos en un segmento | el doble del porcentaje global | por defecto |
| categoría rara | menos del 2,5 % de las filas o menos de cinco apariciones | la de diccionario-datos, como manda el método |
| código de ausencia numérico candidato | un valor en un extremo del rango con el 5 % de las filas o más | por defecto; el método dice que se fijó sin fuente y se revisa con el primer caso que lo use |
| colas de cada magnitud | diez valores por cada lado | por defecto |
| fecha de Excel candidata | número entre 20.000 y 60.000 en una columna de fecha | por defecto; aquí no hay fechas guardadas como número, se comprueba igual |
| horizonte de fechas futuras | 31/10/2026 en el real, con las excepciones del apartado 6 | reglas de negocio §5: fecha de referencia |

**Dimensiones del reparto de vacíos:** año, centro de coste, cuenta y tabla. Cada columna se segmenta por las que tenga
su tabla. El año sale de `ejercicio` o de la fecha de la fila; el centro y la cuenta, de sus columnas. La tabla se usa
como dimensión al comparar el vacío de un mismo concepto en tablas distintas, como el centro en `pedidos` y en
`extracto_sap`.

**Vacíos por fila sin las columnas casi vacías (§8).** Se repite el recuento sin las columnas cuyo vacío lo explica el
objeto de la partida o del pedido, que es uno solo (reglas de negocio §3): `centro_coste`, `elemento_pep`, `proyecto`, `activo`,
`pedido` y `pedido_venta` en el extracto; `centro_coste`, `elemento_pep` y `activo` en los pedidos. Con ellas dentro,
casi todas las filas tendrían varios vacíos por construcción.

## 6. Las fechas futuras

El horizonte es el 31/10/2026 en todo lo que es real: el extracto, los pedidos, los sucesos, las obras, los clientes,
la actividad, la energía, los consumos, las claves, las amortizaciones, el balance y el mayor. No se marcan como
futuras, por las reglas (§5) y los datos necesarios (§3):
- el presupuesto y el presupuesto de mantenimiento, que llegan a diciembre de 2026;
- las fechas de los proyectos, que cubren su vida entera; el propuesto empieza el 04/01/2027;
- las fechas de los activos, con altas desde 2008;
- los años 0 a 10 de los flujos del proyecto propuesto.

`centros_coste.valido_hasta` vale 9999-12-31 en los diez centros. El diccionario de la organización y el README lo
documentan como «el centro sigue», así que se registra como código documentado y no como fecha futura (apartado 7).

Un caso que las excepciones no cubren se registra como cuestión a revisar. Las 13 obras sin terminar tienen la fecha
de inicio del montaje entre noviembre y diciembre de 2026, la última el 02/12/2026; se vendieron en septiembre y octubre
de 2026. El script las cuenta y comprueba que son las mismas 13 sin `fecha_fin`; su posible acción es preguntar.

## 7. Los códigos de ausencia

El diccionario no encontró textos de ausencia como «NA», «null», «-», «pendiente» o «desconocido», ni fechas
0000-00-00 o 1900-01-01. El único número que se repite en un extremo sin ser un dato es el suceso 0. Los demás vacíos
y ceros que hacen de «no consta» o «no aplica» están documentados. Cada uno cae en las mismas filas que la condición
que lo explica:

- `pedidos.id_suceso` = 0, 4.242 pedidos (88,7 %): el código de «no es un repuesto», documentado en el diccionario
  de la organización. Reparto: 3.617 en la 602, 448 en la 622, 96 en la 607, 46 en la 624 y 35 en cuentas de inmovilizado; por
  centro, 3.129 en mantenimiento, 610 sin centro y el resto en otros cinco centros. Los 540 pedidos con suceso son
  todos de la 602 de mantenimiento. Es un código, no un vacío: el script no lo junta con los vacíos.
- `centros_coste.valido_hasta` = 9999-12-31, los 10 centros: «el centro sigue».
- Vacíos de un pedido sin recibir o sin facturar: 73 pedidos sin `fecha_recepcion` y con `importe_recibido` 0, todos
  pedidos en 2026, 62 de mantenimiento; 170 sin `fecha_factura` y con `importe_facturado` 0, también de 2026 (97 en
  estado recibido y 73 abiertos). Vacíos normales (reglas de negocio §5).
- Vacíos de una obra sin terminar: 13 obras sin `fecha_fin`, `horas_reales`, `coste_mano_obra` ni `margen_directo`,
  vendidas en septiembre y octubre de 2026. Vacíos normales (reglas de negocio §5). `coste_materiales` sí viene en las 13: es la
  pregunta P-03.
- Vacíos de un activo vivo: 48 activos sin `fecha_baja`. Vacío normal (reglas de negocio §5).
- Ceros que dicen «no aplica», documentados: `metros_cuadrados` 0 en los 6 centros que no reciben reparto del
  laboratorio; `vida_util_anios` y `coef_fiscal_max` 0 en los 2 activos en curso; `acumulada_inicial` y
  `acumulada_fiscal_inicial` 0 en los 21 activos dados de alta después de 2022; `coste_repuesto` 0 en las 320 paradas
  sin pieza, que son las 320 sin `familia_pieza`; `t_dia_equipo` y `perdida_produccion` 0 en las 70 paradas de
  expedición.
- Otros vacíos documentados: `cuentas.comportamiento` en las 10 cuentas de balance, coste secundario y trabajos
  para el inmovilizado; `renglon_fiscal` en los 2 activos en curso; `fecha_fin_real` en los 3 proyectos sin terminar.
- Ceros con significado de negocio: `presupuesto.importe` 0 en 7 filas, que D10 trata igual que sin presupuesto;
  `balance_inmovilizado.inmovilizado_en_curso` 0 en 33 meses de 2023 a 2025, sin inversión en curso;
  `claves_reparto.cantidad` 0 en 15 filas, todas de mantenimiento repartido por horas (14 a expedición y 1 a
  flotación), en meses de los cuatro años.
- Vacíos de estructura: el objeto de una partida o de un pedido es uno solo, así que los demás quedan vacíos. En el
  extracto, 3.641 partidas sin centro, 9.328 sin elemento ni proyecto, 9.150 sin activo, 6.358 sin pedido y 10.509 sin
  pedido de venta; en los pedidos, 610 sin centro, 4.190 sin elemento y 4.747 sin activo. El script comprueba que cada
  vacío corresponde a otro objeto informado (apartado 8).

El script recalcula estos recuentos con su reparto por año, centro, cuenta y tabla. Escribe `documentado: true` solo en
los que nombran las reglas o el diccionario de la organización, que hoy son todos los de esta lista.

## 8. Las reglas de negocio que se comprueban

Cada regla se mide en los datos; ninguna se aplica ni se pregunta.

- Un vacío no consta y no se rellena (§5). El script cuenta los vacíos fuera de los casos normales: una
  `fecha_recepcion` vacía en un pedido con algo recibido; una `fecha_fin`, unas horas, unos costes o un margen vacíos en
  una obra terminada; dotaciones de un activo después de su `fecha_baja`.
- Noviembre y diciembre de 2026 sin real (§5 y D8). Que ninguna partida, entrada de pedido, suceso, actividad,
  energía, consumo, amortización ni línea del mayor pase del 31/10/2026. En los meses cerrados, cuántas combinaciones
  de centro, cuenta y mes con presupuesto no tienen ninguna partida: su real es cero, no un vacío.
- Una partida, un solo objeto real (§3). Partidas de gasto con centro y elemento de proyecto a la vez, o sin
  ninguno de los dos, según la naturaleza de su cuenta en el maestro. Lo mismo en ingresos y costes secundarios.
- Partida dentro de la validez de su centro (§5). `fecha_contabilizacion` frente a `valido_desde` y `valido_hasta`
  de su centro.
- Los gastos de contrato no pasan por pedido (§5). Pedidos en personal, Seguridad Social, seguros y suministros
  (640, 642, 625 y 628); también las partidas de origen `gasto_fijo` o `energia` con pedido. Los dos recuentos tienen que dar cero.
- Euros y sin IVA (§6). `moneda` distinta de EUR y partidas o líneas del mayor en cuentas de IVA.
- Fechas fuera del horizonte (§5 y datos necesarios §3). Con las excepciones del apartado 6.
- Gasto en un centro y una cuenta sin presupuesto (D10). Partidas de gasto en un centro y una cuenta sin presupuesto,
  o con presupuesto cero, ese año: número, euros y reparto por centro, cuenta y año. Es un punto de revisión con su
  responsable, no un error.
- Pedidos antiguos (D3). Pedidos abiertos a 31/10/2026 y pedidos el 30/04/2026 o antes: número, comprometido y
  reparto por centro y cuenta. Se revisan con su responsable; no se corrigen.
- La financiera frente a la analítica (D14). El cuadre por año y cuenta del apartado 3. Una cuenta del mayor que no
  está en el maestro de cuentas se registra con su importe, sin darla por error.
- El presupuesto de mantenimiento en tres partes (D16). Que las tres partes de cada mes sumen el presupuesto de la
  602 de mantenimiento de ese mes, en los 48 meses.
- El reparto solo va de auxiliar a principal (D5). Que ninguna clave lleve coste de un auxiliar a otro auxiliar y
  que las cuatro partes de cada auxiliar y mes sumen 1.

Se comprueban también las afirmaciones del diccionario de la organización que unen dos tablas o llevan una fórmula:
- el importe de los consumos es la 602 de ese centro y mes en el extracto;
- el importe de la energía es kilovatios hora por precio y es la partida de la 628 de ese centro y mes;
- la pérdida de producción es toneladas al día por horas entre 24, por la ley de cabeza, por la recuperación del mes y
  por 8.800,96 € la tonelada de cobre;
- las ocho fórmulas de las obras: kilovatios, importe, días, operarios, horas reales, mano de obra, materiales y margen;
- la amortización fiscal de un año no pasa del máximo de la tabla y la fiscal acumulada no pasa de la contable;
- lo recibido de cada pedido es su partida del extracto;
- las horas de montaje cargadas a las obras y abonadas a montaje suman cero.

**Los rangos de «Lo esperable» sobre columnas de origen.** Se aplican a las toneladas tratadas al mes, la ley de
cabeza, la recuperación y la ley del concentrado de `actividad`; a la potencia, el precio por kilovatio y las horas
de montaje de cada obra. Lo que caiga fuera se registra con su cifra y su fila de la tabla. Su posible acción es
preguntar, nunca quitar: las filas «criterio propio» las confirma control de gestión (reglas de negocio §13).
**[decide la persona responsable: confirmar que estas preguntas van a control de gestión]**. Los rangos de cifras
calculadas (desviaciones, coste por tonelada, margen, energía por tonelada) no son de columnas de origen y no entran en
este paso.

## 9. Lo que el reconocimiento dejó para este paso

Cada punto va como cuestión a revisar, con la medida que hará el script. Si quitarlo o corregirlo cambia alguna
respuesta lo mide la corrección.

- Porcentajes de −0,0001 en la clave de mantenimiento (5 filas, cantidad cero). El script cuenta las filas con
  porcentaje negativo y las filas con cantidad cero y porcentaje distinto de cero; el diccionario ve, además de las 5,
  otras 2 con +0,0001. Las da por emisor, receptor y mes, con la suma de cada emisor y mes. Es la pregunta P-02.
- Presupuesto a cero en la amortización de montaje (7 filas, de junio a diciembre de 2024) y ninguna fila de esa
  combinación en 2025. Cuenta las filas a cero, los meses sin fila y las partidas y euros de esa combinación en 2024 y
  2025. D10 ya dice cómo se trata: punto de revisión.
- 49 partidas de gasto en un centro y una cuenta sin presupuesto ese año. Número, euros y reparto por año, centro y
  cuenta (D10).
- 46 líneas del mayor en la cuenta 662, que no está en el maestro. Líneas y euros por año, con su origen. D14 dice
  que no es un error por sí sola.
- Una factura sin pedido de una bomba nueva cargada a reparaciones. La línea, su cuenta, su mes y su importe; si
  tiene pareja en el extracto. D14 la clasifica después.
- 11 obras sin terminar con coste de materiales y sin partida en el extracto. El diccionario ve 13 obras sin
  terminar con `coste_materiales`, contra lo que dice el diccionario de la organización. El script separa las que
  tienen partida de la 602 en el extracto de las que no. Es la pregunta P-03.
- Toneladas distintas entre trituración, molienda y flotación los 46 meses. Diferencia mensual en toneladas y en
  porcentaje entre cada par de centros, frente a «Lo esperable», que marca como sospechoso «toneladas distintas sin
  explicación». Se pregunta a control de gestión (apartado 8).
- 26 pedidos abiertos de más de seis meses, sin estado de anulado. Número y comprometido, por centro, cuenta y mes de
  pedido; el dominio de `estado` solo admite abierto, recibido y facturado (D3).
- 4.242 pedidos con suceso 0 sin ser repuesto. Se registra como código documentado, con el reparto del apartado 7.

## 10. Los cruces entre tablas

El reconocimiento (sección 14) contó los valores distintos de cada clave sin pareja en cada sentido. El script repite
el recuento y añade las filas y los euros que arrastra cada clave sin pareja, el formato de la clave a los dos lados y
la unicidad en el maestro. Ninguna clave sin pareja se da por error.

| Relación | Sin pareja a la derecha | Sin pareja a la izquierda | Lectura del reconocimiento |
|---|---:|---:|---|
| extracto.cuenta → cuentas | 0 | 1 | una cuenta del maestro sin partidas |
| extracto.centro_coste → centros_coste | 0 | 0 | — |
| extracto.elemento_pep → elementos_pep | 0 | 15 | los 4 del proyecto propuesto y 11 obras sin terminar |
| extracto.proyecto → proyectos | 0 | 1 | el proyecto propuesto |
| extracto.activo → activos_fijos | 0 | 0 | — |
| extracto.pedido → pedidos | 0 | 73 | pedidos sin recibir |
| extracto.pedido_venta → obras (supuesta) | 0 | 13 | obras sin terminar, sin ingreso |
| mayor.cuenta → cuentas (supuesta) | 1 | 2 | la 662 fuera del maestro; 2 cuentas del maestro sin línea en el mayor |
| presupuesto.centro_coste → centros_coste | 0 | 0 | — |
| presupuesto.cuenta → cuentas | 0 | 11 | las 7 de balance, las 3 de ingreso y la de coste secundario |
| pedidos.proveedor → proveedores | 0 | 4 | proveedores sin pedidos |
| pedidos.elemento_pep → elementos_pep | 0 | 7 | elementos sin pedidos |
| pedidos.activo → activos_fijos | 0 | 47 | activos sin compra en el periodo |
| pedidos.id_suceso → sucesos (supuesta) | 1 | 320 | el 1 es el código 0; 320 paradas sin repuesto |
| sucesos.activo → activos_fijos | 0 | 43 | activos sin paradas |
| obras.elemento_pep → elementos_pep | 0 | 12 | elementos de inversión, que no son obras |
| obras.cliente → clientes | 0 | 0 | — |
| obras.comercial → comerciales | 0 | 0 | — |
| elementos_pep.proyecto → proyectos | 0 | 0 | — |
| amortizaciones.activo → activos_fijos | 0 | 9 | 2 en curso y 7 amortizados antes de 2023 |
| activos_fijos.centro_coste → centros_coste | 0 | 0 | — |
| claves.centro_receptor → centros_coste | 0 | 6 | los centros que no reciben reparto |
| actividad.centro_coste → centros_coste | 0 | 5 | centros sin medida de actividad |
| energia.centro_coste → centros_coste | 0 | 2 | los dos de la división solar |
| consumos.centro_coste → centros_coste | 0 | 8 | solo flotación y molienda consumen |
| proyecto_flujos.proyecto → proyectos | 0 | 6 | solo el propuesto tiene flujos |

Se añaden las relaciones que el reconocimiento no cruzó: `claves_reparto.centro_emisor`, `sucesos.centro_coste`,
`pedidos.centro_coste`, `pedidos.cuenta`, `comerciales.centro_coste`, `activos_fijos.cuenta`, las dos claves de
`presupuesto_mantenimiento` (que llegó después del reconocimiento) y `extracto.centro_beneficio` frente al centro de
beneficio del maestro. También las relaciones de varias columnas: la partida frente al presupuesto por centro, cuenta y
año (D10); la actividad, la energía y los consumos frente al extracto por centro y mes; el presupuesto de mantenimiento
frente al presupuesto por mes.

## 11. Las reglas candidatas

Solo se señalan. El script cuenta cuántas filas incumpliría cada una y las deja con `aprobada: false`; ninguna se
ejecuta como comprobación del caso hasta que la persona responsable la apruebe y pase a las reglas por la cascada.

- RC-01 · `pedidos`: la fecha de recepción no va antes de la fecha de pedido.
- RC-02 · `pedidos`: la fecha de factura no va antes de la de recepción.
- RC-03 · `pedidos`: lo recibido no pasa de lo pedido y lo facturado no pasa de lo recibido.
- RC-04 · `pedidos`: el importe pedido es mayor que cero.
- RC-05 · `obras_solares`: la venta va antes del inicio del montaje y el inicio antes del fin.
- RC-06 · `activos_fijos`: la baja no va antes del alta; la acumulada inicial no pasa del coste.
- RC-07 · `amortizaciones`: la acumulada de un activo no baja de un periodo al siguiente dentro de su área.
- RC-08 · `extracto_sap`: `ejercicio` y `periodo` son el año y el mes de `fecha_contabilizacion`.
- RC-09 · `proyectos`: el inicio va antes del fin previsto y del fin real.
- RC-10 · `balance_inmovilizado`: la amortización acumulada no pasa del inmovilizado bruto.
- RC-11 · `sucesos_mantenimiento`: las horas de parada son mayores que cero.
- RC-12 · `claves_reparto`: una cantidad cero lleva porcentaje cero.

## 12. Las decisiones que tiene que tomar la persona responsable

**[decide la persona responsable]** Las tres preguntas que dejó el diccionario del origen. Las reglas no las fijan. El
script de calidad las diagnostica igual y deja su posible acción como pregunta.

- P-01 · `proveedores.categoria`. Siete de las once categorías tienen menos de cinco proveedores: reactivos,
  laboratorio, servicios de vehículos, bolas de molienda, transporte, contratista e ingenieria. Lecturas: (a) son
  categorías propias y se usan tal como vienen; (b) se agrupan con otra o en «otras» cuando un análisis las use.
  Ninguna de las once preguntas del caso usa esta columna.
- P-02 · `claves_reparto.porcentaje`. Cinco porcentajes de −0,0001 con cantidad cero en la clave de mantenimiento,
  donde el diccionario de la organización dice que es la parte del receptor. Lecturas: (a) un residuo del redondeo a
  cuatro decimales para que las cuatro partes sumen 1, que vale cero; (b) un error del dato que se pregunta a
  administración.
- P-03 · `obras_solares.coste_materiales`. Las 13 obras sin terminar traen coste de materiales; el diccionario de la
  organización dice que una obra sin terminar lleva los costes vacíos. Lecturas: (a) es el coste de materiales de la
  venta, calculado con la fórmula del diccionario, que ya consta antes de terminar; (b) es un coste que no debería
  constar hasta que la obra termine.

## 13. Límites del plan

- Las cifras de los apartados 7, 9 y 10 salen del diccionario del origen y del reconocimiento, que se hicieron sobre los
  datos sin limpiar. El script de calidad las recalcula; si alguna no sale igual, manda la del script y se dice.
- Los recuentos del reconocimiento son de valores distintos de cada clave, no de filas. Las filas y los euros los da el
  script.
- Los umbrales del código de ausencia numérico (5 %) y de la fecha de Excel (20.000 a 60.000) se fijaron sin fuente al
  definir el método. Aquí no hay fechas guardadas como número y el único código numérico es el suceso 0, ya documentado.
- El script no decide ningún tratamiento: cada hallazgo lleva su posible acción y la corrección la hace otra petición.

## 14. Decisiones propuestas

- Aprobar el plan, o acotar los bloques, los parámetros o las comprobaciones antes de que se escriba el script.
- Elegir una lectura en P-01, P-02 y P-03, o dejarlas abiertas para la corrección.
- Confirmar que lo que caiga fuera de «Lo esperable» se pregunta a control de gestión.
