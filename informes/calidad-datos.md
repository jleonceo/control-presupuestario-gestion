# Diagnóstico de calidad de los datos de Coureval

Para la persona responsable del caso y para quien haga la corrección. Dice qué se comprobó en las 22 tablas, qué salió y qué queda por decidir. Nada de lo que aquí se describe se ha corregido.

## 1. Fuente analizada

- Carpeta: `data/raw/`, 22 tablas CSV con 25.254 filas y 2.362.764 bytes. La huella SHA-256 de cada una va en el JSON, en `entradas`.
- Fecha de ejecución: 2026-11-28T20:24:53. Fecha de los datos: 2026-10-31.
- Python 3.13.15 y pandas 3.0.6.
- Diccionario del origen: se partió de él; su estado era AVISO. Las huellas de las 22 tablas coinciden con las suyas en 22.
- Plan aprobado por la persona responsable del proyecto el 2026-11-27.
- Teoría aplicada: el orden del diagnóstico, del diccionario del origen a los estadísticos; vacíos por columna, por fila sin las casi vacías y códigos de ausencia; duplicados exactos, por clave y casi duplicados; valores únicos y categorías raras, solo como diagnóstico; escala, colas y atípicos por rango intercuartílico y z robusto; atípico no es error; lo que el diagnóstico automático no ve (semántica, tiempo y cruces) y qué se entrega.

## 2. Resumen

El diagnóstico deja 35 problemas para valorar y 15 decisiones pendientes de la persona responsable: 12 reglas candidatas y 3 lecturas con más de una opción que las reglas no fijan.

- La financiera y la analítica difieren en 6 de 68 combinaciones de año y cuenta, por -606.433,34 € en total; cada diferencia va sin clasificar.
- Quedan 98 pedidos abiertos. De ellos, 26 se pidieron el 30/04/2026 o antes y suman 962.470,92 € de comprometido.
- Hay 49 partidas de gasto en un centro y una cuenta sin presupuesto ese año, por 120.244,61 €: son un punto de revisión (D10).
- 4 filas de «Lo esperable» tienen valores fuera de su rango; van a control de gestión.
- Las 3 preguntas del diccionario del origen quedaron cerradas con las reglas el 2026-11-27; van en sus problemas con lo decidido.

## 3. Inspección general

Las filas, las columnas, los tipos y los roles salen del diccionario del origen y no se recalculan. Aquí va la cobertura temporal, que el diccionario no da.

- `clientes`: de 2023-01 a 2026-10.
- `comerciales`: de 2019-03 a 2022-04.
- `proyectos`: de 2023-01 a 2027-01.
- `activos_fijos`: de 2008-01 a 2026-05.
- `extracto_sap`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `presupuesto`: de 2023-01 a 2026-12; 48 de 48 meses esperados.
- `presupuesto_mantenimiento`: de 2023-01 a 2026-12; 48 de 48 meses esperados.
- `pedidos`: de 2023-01 a 2026-10.
- `actividad`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `consumos`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `energia`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `claves_reparto`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `sucesos_mantenimiento`: de 2023-01 a 2026-10.
- `obras_solares`: de 2023-01 a 2026-10.
- `amortizaciones`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `balance_inmovilizado`: de 2023-01 a 2026-10; 46 de 46 meses esperados.
- `mayor_contable`: de 2023-01 a 2026-10; 46 de 46 meses esperados.

## 4. Estructura

Hay 15 columnas constantes. Se registran como evidencia y no como fallo: `centros_coste.valido_desde`, `centros_coste.valido_hasta`, `comerciales.centro_coste`, `proyecto_flujos.proyecto`, `activos_fijos.sociedad`, `extracto_sap.sociedad`, `extracto_sap.area_costes`, `extracto_sap.moneda`, `presupuesto.categoria_plan`, `presupuesto_mantenimiento.centro_coste`, `presupuesto_mantenimiento.cuenta`, `consumos.unidad`, `energia.precio_kwh`, `obras_solares.coste_hora`, `mayor_contable.sociedad`.

- Nombres de columna: 180 revisados; 0 cambiarían al normalizar y 0 chocarían con otro de su tabla.
- `centros_coste.nodo_jerarquia` lleva «/» en el 100,0 % de los valores: guarda varios datos en una columna.
- `extracto_sap.id_origen` tiene 16 formas de clave según el origen de la partida.
- Columnas con un periodo en el nombre: 0.

## 5. Tipos y formatos

Se revisaron 180 columnas. 0 tienen valores que no convierten al tipo de su rol. Hay 30 códigos guardados como número, que se tratan como código.

- Booleanos enmascarados: ninguno.
- Fechas de Excel: ninguno.
- Texto con un número dentro: ninguno.
- Texto ordenado: ninguno.
- Escala: 57 magnitudes o unidades medidas. 2 tienen un hueco en sus cifras enteras: `extracto_sap.importe`, 12 valores por debajo del hueco, el grupo bajo son los céntimos del redondeo que recoge el último mes de amortización de un activo (D11); `amortizaciones.dotacion`, 6 valores por debajo del hueco, el grupo bajo son los céntimos del redondeo que recoge el último mes de amortización de un activo (D11).
- El criterio de escala marca un hueco entre números de cifras; un decimal que perdió la coma sin dejar hueco no se ve con él.

## 6. Valores ausentes

Tienen vacíos 20 columnas. Su reparto por año, centro de coste y cuenta da este veredicto:

- `cuentas.comportamiento`: 50,0 % global, no se puede saber.
- `proyectos.fecha_fin_real`: 42,9 % global, no se puede saber.
- `activos_fijos.renglon_fiscal`: 3,0 % global, no se puede saber.
- `activos_fijos.fecha_baja`: 72,7 % global, no se puede saber.
- `extracto_sap.centro_coste`: 32,9 % global, concentrados; lo explican cuenta 281 con 100,0 % en 1.861 filas; cuenta 705 con 100,0 % en 558 filas; cuenta sec_horas_montaje con 92,8 % en 635 filas.
- `extracto_sap.elemento_pep`: 84,3 % global, repartidos.
- `extracto_sap.proyecto`: 84,3 % global, repartidos.
- `extracto_sap.activo`: 82,7 % global, repartidos.
- `extracto_sap.pedido`: 57,5 % global, repartidos.
- `extracto_sap.pedido_venta`: 95,0 % global, repartidos.
- `pedidos.centro_coste`: 12,8 % global, repartidos.
- `pedidos.elemento_pep`: 87,6 % global, repartidos.
- `pedidos.activo`: 99,3 % global, repartidos.
- `pedidos.fecha_recepcion`: 1,5 % global, concentrados; lo explican año 2026 con 6,6 % en 1.103 filas.
- `pedidos.fecha_factura`: 3,6 % global, concentrados; lo explican año 2026 con 15,4 % en 1.103 filas.
- `sucesos_mantenimiento.familia_pieza`: 37,2 % global, repartidos.
- `obras_solares.fecha_fin`: 2,3 % global, concentrados; lo explican año 2026 con 8,7 % en 150 filas.
- `obras_solares.horas_reales`: 2,3 % global, concentrados; lo explican año 2026 con 8,7 % en 150 filas.
- `obras_solares.coste_mano_obra`: 2,3 % global, concentrados; lo explican año 2026 con 8,7 % en 150 filas.
- `obras_solares.margen_directo`: 2,3 % global, concentrados; lo explican año 2026 con 8,7 % en 150 filas.

El mismo concepto vacío en las dos tablas que lo llevan:

- `centro_coste`: extracto_sap 32,9 %; pedidos 12,8 %.
- `elemento_pep`: extracto_sap 84,3 %; pedidos 87,6 %.
- `activo`: extracto_sap 82,7 %; pedidos 99,3 %.

Códigos de ausencia documentados: 25. Los que tienen una condición que los explica dicen si caen en sus mismas filas.

- `pedidos.id_suceso` = 0: 4.242 filas (88,7 %), no es un repuesto.
- `centros_coste.valido_hasta` = 9999-12-31: 10 filas (100,0 %), el centro sigue.
- `pedidos.fecha_recepcion` = vacío: 73 filas (1,5 %), pedido sin recibir: importe_recibido 0 en las mismas filas que su condición.
- `pedidos.fecha_factura` = vacío: 170 filas (3,5 %), pedido sin facturar: importe_facturado 0 en las mismas filas que su condición.
- `obras_solares.fecha_fin` = vacío: 13 filas (2,3 %), obra sin terminar en las mismas filas que su condición.
- `obras_solares.horas_reales` = vacío: 13 filas (2,3 %), obra sin terminar en las mismas filas que su condición.
- `obras_solares.coste_mano_obra` = vacío: 13 filas (2,3 %), obra sin terminar en las mismas filas que su condición.
- `obras_solares.margen_directo` = vacío: 13 filas (2,3 %), obra sin terminar en las mismas filas que su condición.
- `activos_fijos.fecha_baja` = vacío: 48 filas (72,7 %), activo vivo.
- `centros_coste.metros_cuadrados` = 0: 6 filas (60,0 %), centro que no recibe reparto del laboratorio en las mismas filas que su condición.
- `activos_fijos.vida_util_anios` = 0: 2 filas (3,0 %), inmovilizado en curso en las mismas filas que su condición.
- `activos_fijos.coef_fiscal_max` = 0: 2 filas (3,0 %), inmovilizado en curso en las mismas filas que su condición.
- `activos_fijos.renglon_fiscal` = vacío: 2 filas (3,0 %), inmovilizado en curso en las mismas filas que su condición.
- `activos_fijos.acumulada_inicial` = 0: 21 filas (31,8 %), alta después de 2022 en las mismas filas que su condición.
- `activos_fijos.acumulada_fiscal_inicial` = 0: 21 filas (31,8 %), alta después de 2022 en las mismas filas que su condición.
- `sucesos_mantenimiento.coste_repuesto` = 0: 320 filas (37,2 %), parada sin pieza en las mismas filas que su condición.
- `sucesos_mantenimiento.familia_pieza` = vacío: 320 filas (37,2 %), parada sin pieza en las mismas filas que su condición.
- `sucesos_mantenimiento.t_dia_equipo` = 0: 70 filas (8,1 %), parada de expedición, que no pierde producción en las mismas filas que su condición.
- `sucesos_mantenimiento.perdida_produccion` = 0: 70 filas (8,1 %), parada de expedición, que no pierde producción en las mismas filas que su condición.
- `cuentas.comportamiento` = vacío: 10 filas (50,0 %), cuentas de balance, coste secundario y trabajos para el inmovilizado en las mismas filas que su condición.
- `proyectos.fecha_fin_real` = vacío: 3 filas (42,9 %), proyecto sin terminar en las mismas filas que su condición.
- `presupuesto.importe` = 0: 7 filas (0,3 %), D10: presupuesto cero se trata igual que sin presupuesto.
- `balance_inmovilizado.inmovilizado_en_curso` = 0: 33 filas (71,7 %), sin inversión en curso ese mes.
- `claves_reparto.cantidad` = 0: 15 filas (2,0 %), receptor sin horas de parada de mantenimiento ese mes.
- `obras_solares.descuento` = 0: 196 filas (34,3 %), obra sin descuento.

Códigos posibles sin documentar: 1.

- `activos_fijos.vida_util_anios` = 50: 6 filas (9,1 %).

Vacíos por fila, sin las columnas que vacía el objeto de la partida o del pedido:

- `extracto_sap`: con todas las columnas, 15 filas con 2, 1.124 filas con 3, 4.728 filas con 4, 5.200 filas con 5; sin ellas, 11.067 con 0.
- `pedidos`: con todas las columnas, 12 filas con 1, 4.603 filas con 2, 96 filas con 3, 71 filas con 4; sin ellas, 4.612 con 0, 97 con 1, 73 con 2.

## 7. Duplicados

Filas idénticas en todas sus columnas: 0. Tablas con la clave repetida: 0.

- `clientes`: filas que repiten otra al quitar sus identificadores: 44.
- `elementos_pep`: 4 filas con un nombre que coincide al normalizar.
- `extracto_sap`: filas que repiten otra al quitar sus identificadores: 1; 1 casi duplicado (todas las columnas iguales salvo el identificador, el documento, la posición y el importe, con importe distinto).
- `pedidos`: 16 casi duplicados (mismo proveedor, fecha de pedido, cuenta e importe pedido).

## 8. Claves y granularidad

De las 22 tablas, 0 tienen repetida su clave o su clave de negocio.

- `amortizaciones` lleva dos granos. El área 1 tiene 1.844 filas en 12 meses distintos del año; el área 15, 134 filas en 1 mes.

## 9. Categóricas y texto

El diccionario del origen da 36 categorías raras. Las de los dominios documentados quedan como evidencia.

- `proveedores.categoria`: «ingenieria» va sin tilde en 1 fila.
- Columnas con espacios al borde o variantes de escritura: 0.
- Celdas de texto libre con forma de instrucción: 0.

## 10. Numéricas y outliers

Se midieron 57 magnitudes o unidades con el rango intercuartílico (1,5 veces) y el z robusto (límite 3,5). Los límites solo señalan valores para mirar.

- `proyectos.importe_aprobado`: 0 por el rango intercuartílico, 3 por el z robusto y 0 por los dos.
- `elementos_pep.presupuesto`: 18 por el rango intercuartílico, 17 por el z robusto y 17 por los dos.
- `proyecto_flujos.flujo`: 1 por el rango intercuartílico, 1 por el z robusto y 1 por los dos.
- `activos_fijos.coste`: 2 por el rango intercuartílico, 2 por el z robusto y 2 por los dos.
- `activos_fijos.vida_util_anios`: 6 por el rango intercuartílico, 6 por el z robusto y 6 por los dos.
- `activos_fijos.coef_fiscal_max`: 12 por el rango intercuartílico, 12 por el z robusto y 12 por los dos.
- `activos_fijos.acumulada_inicial`: 4 por el rango intercuartílico, 7 por el z robusto y 4 por los dos.
- `activos_fijos.acumulada_fiscal_inicial`: 4 por el rango intercuartílico, 8 por el z robusto y 4 por los dos.
- `extracto_sap.importe`: 1.520 por el rango intercuartílico, 1.366 por el z robusto y 1.277 por los dos.
- `presupuesto.importe`: 104 por el rango intercuartílico, 316 por el z robusto y 104 por los dos.
- `presupuesto_mantenimiento.importe`: 4 por el rango intercuartílico, 4 por el z robusto y 4 por los dos.
- `pedidos.importe_pedido`: 677 por el rango intercuartílico, 1.324 por el z robusto y 677 por los dos.
- `pedidos.importe_recibido`: 665 por el rango intercuartílico, 1.321 por el z robusto y 665 por los dos.
- `pedidos.importe_facturado`: 716 por el rango intercuartílico, 1.328 por el z robusto y 716 por los dos.
- `actividad.cantidad` (obras_terminadas): 2 por el rango intercuartílico, 0 por el z robusto y 0 por los dos.
- `actividad.cantidad` (toneladas_concentrado): 4 por el rango intercuartílico, 3 por el z robusto y 3 por los dos.
- `actividad.cantidad` (toneladas_tratadas): 12 por el rango intercuartílico, 10 por el z robusto y 10 por los dos.
- `consumos.cantidad`: 9 por el rango intercuartílico, 7 por el z robusto y 7 por los dos.
- `energia.kwh`: 45 por el rango intercuartílico, 137 por el z robusto y 45 por los dos.
- `energia.precio_kwh`: dispersión cero, sin atípicos.
- `energia.importe`: 45 por el rango intercuartílico, 137 por el z robusto y 45 por los dos.
- `claves_reparto.cantidad` (horas): 7 por el rango intercuartílico, 4 por el z robusto y 4 por los dos.
- `claves_reparto.cantidad` (kwh): 42 por el rango intercuartílico, 0 por el z robusto y 0 por los dos.
- `claves_reparto.porcentaje`: 57 por el rango intercuartílico, 52 por el z robusto y 52 por los dos.
- `sucesos_mantenimiento.horas_paradas`: 54 por el rango intercuartílico, 43 por el z robusto y 43 por los dos.
- `sucesos_mantenimiento.coste_repuesto`: 18 por el rango intercuartílico, 8 por el z robusto y 8 por los dos.
- `sucesos_mantenimiento.t_dia_equipo`: 197 por el rango intercuartílico, 160 por el z robusto y 160 por los dos.
- `sucesos_mantenimiento.perdida_produccion`: 38 por el rango intercuartílico, 26 por el z robusto y 26 por los dos.
- `obras_solares.paneles`: 3 por el rango intercuartílico, 0 por el z robusto y 0 por los dos.
- `obras_solares.importe`: 4 por el rango intercuartílico, 0 por el z robusto y 0 por los dos.
- `obras_solares.dias`: dispersión cero, sin atípicos.
- `obras_solares.horas_presupuestadas`: 22 por el rango intercuartílico, 22 por el z robusto y 22 por los dos.
- `obras_solares.coste_hora`: dispersión cero, sin atípicos.
- `obras_solares.coste_mano_obra`: 109 por el rango intercuartílico, no se puede calcular por el z robusto y no se puede calcular por los dos.
- `obras_solares.margen_directo`: 8 por el rango intercuartílico, 2 por el z robusto y 2 por los dos.
- `amortizaciones.dotacion`: 137 por el rango intercuartílico, 137 por el z robusto y 137 por los dos.
- `amortizaciones.acumulada`: 86 por el rango intercuartílico, 119 por el z robusto y 86 por los dos.
- `balance_inmovilizado.inmovilizado_en_curso`: 10 por el rango intercuartílico, no se puede calcular por el z robusto y no se puede calcular por los dos.
- `mayor_contable.importe`: 23 por el rango intercuartílico, 19 por el z robusto y 19 por los dos.

Las colas de cada magnitud, con sus diez valores por lado, están en el JSON, en `colas`.

## 11. Fechas

De 23 columnas de fecha, 23 llegan enteras como aaaa-mm-dd, con el año delante: día y mes no se pueden intercambiar. El horizonte de fechas futuras es el 2026-10-31.

- `centros_coste.valido_desde`: de 2008-01-01 a 2008-01-01, 0 inválidas, validez del centro.
- `centros_coste.valido_hasta`: de 9999-12-31 a 9999-12-31, 0 inválidas, 9999-12-31 es el código documentado de «el centro sigue».
- `clientes.fecha_alta`: de 2023-01-10 a 2026-10-31, 0 inválidas, 0 futuras.
- `comerciales.fecha_alta`: de 2019-03-01 a 2022-04-01, 0 inválidas, 0 futuras.
- `proyectos.fecha_inicio`: de 2023-01-01 a 2027-01-04, 0 inválidas, las fechas de los proyectos cubren su vida entera.
- `proyectos.fecha_fin_prevista`: de 2023-12-31 a 2027-12-31, 0 inválidas, las fechas de los proyectos cubren su vida entera.
- `proyectos.fecha_fin_real`: de 2024-02-29 a 2026-03-31, 0 inválidas, las fechas de los proyectos cubren su vida entera.
- `activos_fijos.fecha_alta`: de 2008-01-31 a 2026-05-29, 0 inválidas, las fechas de los activos, con altas desde 2008.
- `activos_fijos.fecha_baja`: de 2023-05-31 a 2026-05-29, 0 inválidas, las fechas de los activos, con altas desde 2008.
- `extracto_sap.fecha_contabilizacion`: de 2023-01-03 a 2026-10-31, 0 inválidas, 0 futuras.
- `pedidos.fecha_pedido`: de 2023-01-01 a 2026-10-31, 0 inválidas, 0 futuras.
- `pedidos.fecha_recepcion`: de 2023-01-03 a 2026-10-31, 0 inválidas, 0 futuras.
- `pedidos.fecha_factura`: de 2023-01-17 a 2026-10-31, 0 inválidas, 0 futuras.
- `actividad.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.
- `consumos.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.
- `energia.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.
- `claves_reparto.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.
- `sucesos_mantenimiento.fecha_inicio`: de 2023-01-01 a 2026-10-31, 0 inválidas, 0 futuras.
- `obras_solares.fecha_venta`: de 2023-01-10 a 2026-10-31, 0 inválidas, 0 futuras.
- `obras_solares.fecha_inicio`: de 2023-01-30 a 2026-12-02, 0 inválidas, 13 futuras.
- `obras_solares.fecha_fin`: de 2023-01-31 a 2026-10-30, 0 inválidas, 0 futuras.
- `amortizaciones.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.
- `balance_inmovilizado.periodo`: de 2023-01-01 a 2026-10-01, 0 inválidas, 0 futuras.

## 12. Reglas lógicas e integridad

Cada regla de negocio se midió en los datos; ninguna se aplicó.

- R-01 · vacíos fuera de los casos normales (reglas de negocio §5): pedido con recibido sin fecha recepción 0; pedido con facturado sin fecha factura 0; obra terminada con horas costes o margen vacíos 0; obra sin terminar con horas mano de obra o margen 0; dotaciones contables después del mes de baja 0.
- R-02 · nada real después del 31/10/2026; combinaciones con presupuesto sin partidas en un mes cerrado (reglas de negocio §5 y D8): combinaciones con presupuesto sin partida 0; su presupuesto 0,00.
- R-03 · una partida va a un solo objeto real: centro o elemento de proyecto (reglas de negocio §3): detalle en el JSON.
- R-04 · partida dentro de las fechas de validez de su centro (reglas de negocio §5): 0.
- R-05 · los gastos de contrato no pasan por pedido (reglas de negocio §5): pedidos en 640 642 625 628 0; partidas gasto fijo o energía con pedido 0.
- R-06 · todo en euros y sin IVA (reglas de negocio §6): partidas moneda no EUR 0; partidas en cuentas de IVA 0; líneas mayor en cuentas de IVA 0.
- R-07 · fechas fuera del horizonte, con las excepciones del plan (reglas de negocio §5 y datos necesarios §3): ver el apartado Fechas.
- R-08 · D10: partidas de gasto en un centro y una cuenta sin presupuesto o con cero ese año (reglas D10): partidas 49; importe 120.244,61.
- R-09 · D3: pedidos abiertos a 31/10/2026 y pedidos antiguos (pedidos el 30/04/2026 o antes) (reglas D3): abiertos 98; comprometido abiertos 1.165.514,67; antiguos 26; comprometido antiguos 962.470,92; estado abierto sin recibido menor que pedido 0.
- R-10 · D14: extracto menos mayor por ejercicio y cuenta, al céntimo (reglas D14): combinaciones 68; con diferencia 6; suma diferencias -606.433,34.
- R-11 · D16: correctivo, preventivo y resto suman el presupuesto de la 602 de mantenimiento (reglas D16): meses 48; descuadrados 0.
- R-12 · D5: ningún auxiliar reparte a otro auxiliar; las cuatro partes suman 1 (reglas D5): filas con un emisor como receptor 0; grupos emisor mes 184; grupos que no suman 1 0.

Afirmaciones del diccionario de la organización:

- A-01 · consumos.importe es la 602 de ese centro y mes en el extracto: filas 92; distintas 0; suma diferencias 0,00.
- A-02 · energia.importe = kwh × precio_kwh y es la partida de la 628 (origen energía) del centro y mes: filas 368; fórmula distinta 0; sin partida o distinta 0.
- A-03 · perdida_produccion = t_dia_equipo × horas ÷ 24 × ley de cabeza × recuperación del mes × 8.800,96: filas 860; distintas más de un céntimo 0; distintas más de un euro 0; mayor diferencia 0,00.
- A-04 · las ocho fórmulas de las obras: kW, importe, días, operarios, horas reales, mano de obra, materiales y margen: detalle en el JSON.
- A-05 · fiscal del año ≤ coste × coef_fiscal_max × meses ÷ 12; fiscal acumulada ≤ contable acumulada: filas fiscales 134; dotación fiscal por encima del máximo 0; acumulada fiscal por encima de la contable 0.
- A-06 · importe_recibido de cada pedido = la suma de sus partidas del extracto: pedidos 4.782; distintos 0; suma diferencias 0,00; recibido sin partida 0.
- A-07 · las horas de montaje (sec_horas_montaje) suman cero: partidas 635; suma 0,00; meses que no suman cero 0.

Lo esperable de las reglas de negocio §7, sobre columnas de origen:

- toneladas tratadas al mes (actividad.cantidad (toneladas_tratadas)): 43 valores fuera; de 75.182,5479 a 104.715,1762.
- toneladas distintas entre trituración, molienda y flotación: TRIT-MOLI, 46 de 46 meses distintos y hasta 28,05 %; MOLI-FLOT, 45 de 46 meses distintos y hasta 58,88 %; TRIT-FLOT, 46 de 46 meses distintos y hasta 65,17 %.
- ley de cabeza (actividad.cantidad (ley_cabeza)): 0 valores fuera; de 0,0035 a 0,0041.
- recuperación (actividad.cantidad (recuperacion)): 8 valores fuera; de 0,8206 a 0,8683.
- ley del concentrado (actividad.cantidad (ley_concentrado)): 0 valores fuera; de 0,1806 a 0,2081.
- potencia de una obra solar (obras_solares.kw): 0 valores fuera; de 3,0000 a 10,0000.
- precio por kilovatio de una obra (obras_solares.precio_kw): 0 valores fuera; de 1.100,3400 a 1.349,6900.
- horas de montaje de una obra (obras_solares.horas_reales (obras terminadas)): 34 valores fuera; de 4,5714 a 10,2128.

Lo que dejó el reconocimiento:

- RK-01 · porcentajes negativos y cantidades cero con porcentaje distinto de cero en las claves: negativos 5; cantidad cero con porcentaje 7.
- RK-02 · presupuesto de MONT y 681: filas a cero, meses sin fila y partidas de esa combinación: filas a cero 7.
- RK-03 · líneas del mayor en la 662, que no está en el maestro de cuentas: líneas 46; importe 460.000,00.
- RK-04 · la factura sin pedido de una bomba nueva: 1 fila, detalle en el JSON.
- RK-05 · obras sin terminar con coste de materiales: con partida de la 602 en el extracto y sin ella: sin terminar 13; con coste materiales 13; con partida 602 2; sin partida 602 11; con alguna partida 2; coste materiales sin terminar 35.187,98.
- RK-06 · obras con inicio del montaje después del 31/10/2026 y si son las mismas sin fecha_fin: inicio después del corte 13; mismas que sin fecha fin sí; último inicio 2026-12-02.

## 13. Cruces entre tablas

Se revisaron 40 relaciones. La izquierda es la tabla que lleva la clave y la derecha la tabla con la que se cruza. Una clave sin pareja no es un error por sí sola.

- extracto_sap.cuenta → cuentas.cuenta (N:1): 0 claves sin pareja a la izquierda (0 filas); 1 a la derecha.
- extracto_sap.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- extracto_sap.elemento_pep → elementos_pep.elemento_pep (N:1): 0 claves sin pareja a la izquierda (0 filas); 15 a la derecha.
- extracto_sap.proyecto → proyectos.proyecto (N:1): 0 claves sin pareja a la izquierda (0 filas); 1 a la derecha.
- extracto_sap.activo → activos_fijos.activo (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- extracto_sap.pedido → pedidos.pedido (N:1): 0 claves sin pareja a la izquierda (0 filas); 73 a la derecha.
- extracto_sap.pedido_venta → obras_solares.pedido_venta (N:1, supuesta): 0 claves sin pareja a la izquierda (0 filas); 13 a la derecha.
- mayor_contable.cuenta → cuentas.cuenta (N:1, supuesta): 1 clave sin pareja a la izquierda (46 filas, 460.000,00 €); 2 a la derecha; es la 662, que va en lo que dejó el reconocimiento (RK-03) y en D14.
- presupuesto.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- presupuesto.cuenta → cuentas.cuenta (N:1): 0 claves sin pareja a la izquierda (0 filas); 11 a la derecha.
- pedidos.proveedor → proveedores.proveedor (N:1): 0 claves sin pareja a la izquierda (0 filas); 4 a la derecha.
- pedidos.elemento_pep → elementos_pep.elemento_pep (N:1): 0 claves sin pareja a la izquierda (0 filas); 7 a la derecha.
- pedidos.activo → activos_fijos.activo (N:1): 0 claves sin pareja a la izquierda (0 filas); 47 a la derecha.
- pedidos.id_suceso → sucesos_mantenimiento.id_suceso (N:1, supuesta): 1 clave sin pareja a la izquierda (4.242 filas, 33.200.300,86 €); 320 a la derecha; es el código 0 documentado, «no es un repuesto» (códigos de ausencia).
- sucesos_mantenimiento.activo → activos_fijos.activo (N:1): 0 claves sin pareja a la izquierda (0 filas); 43 a la derecha.
- obras_solares.elemento_pep → elementos_pep.elemento_pep (1:1): 0 claves sin pareja a la izquierda (0 filas); 12 a la derecha.
- obras_solares.cliente → clientes.cliente (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- obras_solares.comercial → comerciales.comercial (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- elementos_pep.proyecto → proyectos.proyecto (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- amortizaciones.activo → activos_fijos.activo (N:1): 0 claves sin pareja a la izquierda (0 filas); 9 a la derecha.
- activos_fijos.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- claves_reparto.centro_receptor → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 6 a la derecha.
- actividad.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 5 a la derecha.
- energia.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 2 a la derecha.
- consumos.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 8 a la derecha.
- proyecto_flujos.proyecto → proyectos.proyecto (N:1): 0 claves sin pareja a la izquierda (0 filas); 6 a la derecha.
- claves_reparto.centro_emisor → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 6 a la derecha.
- sucesos_mantenimiento.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 6 a la derecha.
- pedidos.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 4 a la derecha.
- pedidos.cuenta → cuentas.cuenta (N:1): 0 claves sin pareja a la izquierda (0 filas); 11 a la derecha.
- comerciales.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 9 a la derecha.
- activos_fijos.cuenta → cuentas.cuenta (N:1): 0 claves sin pareja a la izquierda (0 filas); 14 a la derecha.
- presupuesto_mantenimiento.centro_coste → centros_coste.centro_coste (N:1): 0 claves sin pareja a la izquierda (0 filas); 9 a la derecha.
- presupuesto_mantenimiento.cuenta → cuentas.cuenta (N:1): 0 claves sin pareja a la izquierda (0 filas); 19 a la derecha.
- extracto_sap (gasto con centro) → presupuesto (N:N, supuesta): 9 claves sin pareja a la izquierda (49 filas, 120.244,61 €); 0 a la derecha.
- energia → extracto_sap (628, origen energía) (1:1, supuesta): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- consumos → extracto_sap (602 de FLOT y MOLI) (1:N, supuesta): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- actividad → extracto_sap (partidas con centro) (N:N, supuesta): 0 claves sin pareja a la izquierda (0 filas); 230 a la derecha.
- presupuesto_mantenimiento → presupuesto (MANT, 602) (N:1, supuesta): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.
- extracto_sap.centro_beneficio → centros_coste.centro_beneficio (por centro) (N:1, supuesta): 0 claves sin pareja a la izquierda (0 filas); 0 a la derecha.

## 14. Reglas candidatas para aprobar

Ninguna se ha aplicado. Cada una espera la aprobación de la persona responsable.

- RC-01 · `pedidos` (fecha_recepcion, fecha_pedido): la fecha de recepción no va antes de la fecha de pedido. La incumplen 0 filas.
- RC-02 · `pedidos` (fecha_factura, fecha_recepcion): la fecha de factura no va antes de la de recepción. La incumplen 0 filas.
- RC-03 · `pedidos` (importe_recibido, importe_pedido, importe_facturado): lo recibido no pasa de lo pedido y lo facturado no pasa de lo recibido. La incumplen 0 filas.
- RC-04 · `pedidos` (importe_pedido): el importe pedido es mayor que cero. La incumplen 0 filas.
- RC-05 · `obras_solares` (fecha_venta, fecha_inicio, fecha_fin): la venta va antes del inicio del montaje y el inicio antes del fin. La incumplen 0 filas.
- RC-06 · `activos_fijos` (fecha_baja, fecha_alta, acumulada_inicial, coste): la baja no va antes del alta; la acumulada inicial no pasa del coste. La incumplen 0 filas.
- RC-07 · `amortizaciones` (acumulada): la acumulada de un activo no baja de un periodo al siguiente dentro de su área. La incumplen 0 filas.
- RC-08 · `extracto_sap` (ejercicio, periodo, fecha_contabilizacion): ejercicio y periodo son el año y el mes de fecha_contabilizacion. La incumplen 0 filas.
- RC-09 · `proyectos` (fecha_inicio, fecha_fin_prevista, fecha_fin_real): el inicio va antes del fin previsto y del fin real. La incumplen 0 filas.
- RC-10 · `balance_inmovilizado` (amortizacion_acumulada, inmovilizado_bruto): la amortización acumulada no pasa del inmovilizado bruto. La incumplen 0 filas.
- RC-11 · `sucesos_mantenimiento` (horas_paradas): las horas de parada son mayores que cero. La incumplen 0 filas.
- RC-12 · `claves_reparto` (cantidad, porcentaje): una cantidad cero lleva porcentaje cero. La incumplen 7 filas.

## 15. Resumen de problemas detectados

- C-01 · `centros_coste.nodo_jerarquia` (bloque 3.2): el 100,0 % de los valores lleva «/» y se parte en 3 partes.
- C-02 · `extracto_sap.id_origen` (bloque 3.2): 16 formas de clave distintas según el origen.
- C-03 · `extracto_sap.centro_coste` (bloque 3.4): vacíos concentrados: 32,9 % global; cuenta 281, 100,0 % en 1.861 filas; cuenta 705, 100,0 % en 558 filas; cuenta sec_horas_montaje, 92,8 % en 635 filas.
- C-04 · `pedidos.fecha_recepcion` (bloque 3.4): vacíos concentrados: 1,5 % global; año 2026, 6,6 % en 1.103 filas.
- C-05 · `pedidos.fecha_factura` (bloque 3.4): vacíos concentrados: 3,6 % global; año 2026, 15,4 % en 1.103 filas.
- C-06 · `obras_solares.fecha_fin` (bloque 3.4): vacíos concentrados: 2,3 % global; año 2026, 8,7 % en 150 filas.
- C-07 · `obras_solares.horas_reales` (bloque 3.4): vacíos concentrados: 2,3 % global; año 2026, 8,7 % en 150 filas.
- C-08 · `obras_solares.coste_mano_obra` (bloque 3.4): vacíos concentrados: 2,3 % global; año 2026, 8,7 % en 150 filas.
- C-09 · `obras_solares.margen_directo` (bloque 3.4): vacíos concentrados: 2,3 % global; año 2026, 8,7 % en 150 filas.
- C-10 · `activos_fijos.vida_util_anios` (bloque 3.4): el valor 50 aparece en 6 filas en un extremo del rango, sin estar en la lista de códigos documentados del plan.
- C-11 · `clientes` (bloque 3.5): filas que repiten otra al quitar cliente: 44; 86 filas en esos grupos.
- C-12 · `extracto_sap` (bloque 3.5): filas que repiten otra al quitar id_apunte, documento, posicion: 1; 2 filas en esos grupos.
- C-13 · `pedidos.pedido` (bloque 3.5): 16 pedidos en 6 grupos con el mismo proveedor, fecha, cuenta e importe.
- C-14 · `extracto_sap.importe` (bloque 3.5): 1 partida iguales a otras en todo salvo el importe.
- C-15 · `elementos_pep.nombre` (bloque 3.5): 4 filas en 2 nombres que coinciden al normalizar; en 2 de los 2 grupos cada elemento es de un proyecto distinto.
- C-16 · `amortizaciones.area_amortizacion` (bloque 3.6): dos granos en la misma tabla: área 1 en 12 meses del año; área 15 en 1 mes (diciembre).
- C-17 · `proveedores.categoria` (bloque 3.7): «ingenieria» en 1 fila, sin la tilde de «ingeniería».
- C-18 · `extracto_sap.centro_coste` (bloque 3.10): 49 partidas, 120.244,61 €, en 9 combinaciones de año, centro y cuenta sin presupuesto o con presupuesto cero.
- C-19 · `pedidos.estado` (bloque 3.10): 26 pedidos abiertos pedidos el 30/04/2026 o antes, con 962.470,92 € de comprometido, de 98 abiertos con 1.165.514,67 €.
- C-20 · `mayor_contable.importe` (bloque 3.10): cuenta 622 en 2026: extracto menos mayor = -85.000,00 €.
- C-21 · `mayor_contable.importe` (bloque 3.10): cuenta 625 en 2026: extracto menos mayor = -61.433,34 €.
- C-22 · `mayor_contable.importe` (bloque 3.10): cuenta 662 en 2023: extracto menos mayor = -120.000,00 €.
- C-23 · `mayor_contable.importe` (bloque 3.10): cuenta 662 en 2024: extracto menos mayor = -120.000,00 €.
- C-24 · `mayor_contable.importe` (bloque 3.10): cuenta 662 en 2025: extracto menos mayor = -120.000,00 €.
- C-25 · `mayor_contable.importe` (bloque 3.10): cuenta 662 en 2026: extracto menos mayor = -100.000,00 €.
- C-26 · `obras_solares.importe` (bloque 3.10): 2 obras no cumplen la fórmula del diccionario de la organización; mayor diferencia 0,01.
- C-27 · `actividad.cantidad (toneladas_tratadas)` (bloque 3.10): fuera del rango 43; fuera de la sospecha 5; fuera por centro FLOT 30, MOLI 13.
- C-28 · `actividad.toneladas distintas entre trituración, molienda y flotación` (bloque 3.10): TRIT-MOLI: 46 de 46 meses distintos, hasta 19.130 t (28,1 %); MOLI-FLOT: 45 de 46 meses distintos, hasta 34.283 t (58,9 %); TRIT-FLOT: 46 de 46 meses distintos, hasta 44.796 t (65,2 %).
- C-29 · `actividad.cantidad (recuperacion)` (bloque 3.10): fuera del rango 8.
- C-30 · `obras_solares.horas_reales (obras terminadas)` (bloque 3.10): fuera horas vivienda 34.
- C-31 · `claves_reparto.porcentaje` (bloque 3.10): 5 porcentajes de −0,0001 y 2 de +0,0001, todos con cantidad cero.
- C-32 · `presupuesto.importe` (bloque 3.10): MONT y 681: 7 meses a cero en 2024 y 12 meses sin fila en 2025.
- C-33 · `mayor_contable.cuenta` (bloque 3.11): la 662 tiene 46 líneas y 460.000,00 € en el mayor y no está en el maestro de cuentas.
- C-34 · `obras_solares.coste_materiales` (bloque 3.4): 13 obras sin terminar traen coste de materiales; 2 con partida de la 602 en el extracto.
- C-35 · `obras_solares.fecha_inicio` (bloque 3.9): 13 obras con el inicio del montaje después del 31/10/2026, hasta el 2026-12-02.

## 16. Posibles acciones

Ninguna se ha ejecutado. Cada una sale del problema que cita.

- C-01: si un análisis usa el área, separarla en la preparación; no cambia ninguna cifra.
- C-02: cruzar por id_origen solo dentro de un mismo origen.
- C-03: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-04: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-05: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-06: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-07: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-08: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-09: tenerlo en cuenta al comparar segmentos; no se rellena (reglas de negocio §5).
- C-10: la corrección mide si tratarlo como código cambia alguna respuesta; si es una lectura con varias opciones, decide la persona responsable.
- C-11: mirar si son el mismo hecho repetido o hechos distintos iguales antes de quitar nada; la corrección mide si cambia alguna respuesta.
- C-12: mirar si son el mismo hecho repetido o hechos distintos iguales antes de quitar nada; la corrección mide si cambia alguna respuesta.
- C-13: comprobar con su responsable si son pedidos distintos; la corrección mide si cambia alguna respuesta.
- C-14: mirarlo junto con las partidas idénticas del mismo documento.
- C-15: no se juntan: es un nombre repetido, no una entidad repetida, si cada uno es de un proyecto distinto.
- C-16: separar las dos áreas antes de sumar dotaciones; no mezclar contable y fiscal (reglas de negocio §10).
- C-17: escribirla con tilde en la corrección si se usa la columna; P-01, cerrada el 27/11/2026 con las reglas: las categorías se quedan como vienen; ninguna de las once preguntas del caso usa esta columna.
- C-18: revisar con el responsable de cada centro antes de corregir la imputación (D10).
- C-19: revisar con su responsable; no se corrigen (D3).
- C-20: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-21: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-22: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-23: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-24: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-25: clasificarla en la conciliación (D14) y preguntar a control de gestión lo que quede sin clase.
- C-26: preguntar a control de gestión qué valor vale; la corrección mide si cambia alguna respuesta.
- C-27: preguntar a control de gestión (reglas de negocio §13: las filas «criterio propio» las confirma control de gestión); no se quita ni se corrige.
- C-28: preguntar a control de gestión (reglas de negocio §13: las filas «criterio propio» las confirma control de gestión); no se quita ni se corrige.
- C-29: preguntar a control de gestión (reglas de negocio §13: las filas «criterio propio» las confirma control de gestión); no se quita ni se corrige.
- C-30: preguntar a control de gestión (reglas de negocio §13: las filas «criterio propio» las confirma control de gestión); no se quita ni se corrige.
- C-31: ponerlos a cero en la corrección.
- C-32: revisar con el responsable de montaje (D10).
- C-33: clasificarla en la conciliación (D14).
- C-34: ninguna: no entran en el margen ni en las horas (reglas de negocio §7, población).
- C-35: preguntar a control de gestión si es la fecha prevista; no se quita.

## 17. Parámetros usados

- Límite del rango intercuartílico: 1,5. Origen: por defecto; las reglas del caso no fijan otro.
- Límite del z robusto: 3,5. Origen: por defecto; las reglas no fijan otro.
- Segmento mínimo para el reparto de nulos: 30. Origen: por defecto.
- Concentración de nulos en un segmento: 2,0. Origen: por defecto: el doble del porcentaje global.
- Categoría rara: menos del 2,5 % de las filas o menos de 5 apariciones. Origen: la de diccionario-datos, como manda el método.
- Código de ausencia numérico candidato: 5,0. Origen: por defecto; el método dice que se fijó sin fuente y se revisa con el primer caso que lo use.
- Colas de cada magnitud: 10. Origen: por defecto.
- Fecha de Excel candidata: 20.000 a 60.000. Origen: por defecto; aquí no hay fechas guardadas como número.
- Horizonte de fechas futuras: 2026-10-31. Origen: reglas de negocio §5, fecha de referencia; con las excepciones del apartado 6 del plan.
- Dimensiones del reparto de vacíos: año, centro_coste, cuenta, tabla. Origen: plan aprobado, apartado 5.

## 18. Datos personales

No existe `docs/fuentes/proteccion-datos.json`: los datos no pasaron por la protección. Las reglas de negocio (§9) dicen que no hay datos personales: clientes, proveedores y comerciales llegan con código y los responsables de cada centro, por su cargo. El diccionario del origen no encontró ningún patrón de correo, documento de identidad, cuenta bancaria ni teléfono. Este paso no usa ni deja ninguna columna de datos personales.

## 19. Límites de esta revisión

- Relaciones entre tablas revisadas en el bloque 3.11: 40, las del plan y las de varias columnas.
- Dimensiones del reparto de vacíos: año, centro de coste y cuenta, más la tabla para comparar un mismo concepto. Un segmento no revisado puede esconder una concentración.
- Riesgos para un modelo (comprobaciones §2): el caso no entrena ningún modelo (ficha §1.6 y datos necesarios §3).
- Huecos de numeración (A08 del pack contable): la petición fija cinco comprobaciones de la carga y esta no entra.
- A02, A06, A07, A09, A11 y A12 del pack contable: no tienen sobre qué aplicarse en estos datos (plan, apartado 3).
- Copias de data/raw/excel/: no se leen ni se comparan (plan, apartado 3).
- Rangos de «Lo esperable» de cifras calculadas: desviaciones, coste por tonelada, margen y energía por tonelada no son columnas de origen (plan, apartado 8).
- Cuadre del inmovilizado (reglas de negocio §7): no está en el plan; es un cálculo de la fase de análisis.
- Clasificación de las diferencias de D14: es la conciliación, que va después.
- Escala de un decimal que perdió la coma sin dejar hueco en las cifras: el criterio del script marca huecos entre números de cifras; un valor como −34 por −3,4 no deja hueco.
- Casi duplicados del extracto: se miden como el mismo apunte con otro importe; un documento con una cifra cambiada en el número no se mide.
