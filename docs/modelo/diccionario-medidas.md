---
titulo: Diccionario de medidas · las 126 medidas de Power BI, una por una, con su etiqueta, su regla y la cifra de Python con la que cuadran
estado: vigente a 11/12/2026, con las 126 medidas cuadradas; los cambios, en el historial de cambios
fecha_documento: 2026-12-11
dueno: dirección financiera (decide) · equipo de análisis (mantiene)
---

# Diccionario de medidas de Power BI

Las medidas viven en la tabla `_Medidas` del modelo de `powerbi/`, que no tiene datos.
Son 126. Las 28 de la carpeta `04 Paquete mensual` alimentan las cinco páginas del informe y tienen su apartado al final de las fichas. Las 18 de `05 Textos de las páginas` escriben sus títulos y notas, también con su apartado. «Mes de cierre», en `99 Auxiliares`, da a las demás la fecha del cierre. Para las otras 79, cada cifra de `informes/indicadores.json` de las once preguntas y de la cifra que mide valor tiene su medida, salvo
las cinco que son una diferencia entre vías. Las diez cifras de la sensibilidad del valor actual neto comparten una sola
medida, que toma la tasa de la tabla `sensibilidad_tasas`; las tres de los escenarios de la inversión, otra, que
toma sus factores de la tabla `escenarios_inversion`. Las nueve de la subactividad comparten también una, que toma el año
y el mes del Calendario. Cada una calcula su cifra desde las tablas del modelo. Ninguna lee el JSON ni
redondea dentro de la fórmula.

Este documento es la fuente de la etiqueta de cada medida. Si cambia una explicación, se cambia aquí primero y después en
el modelo. Si cambia la fórmula en el modelo, la ficha queda obsoleta hasta que se actualice.

## Cómo están ordenadas

- Carpetas por nivel: `01 Estratégicas` para la dirección, `02 Tácticas` y `03 Operativas`. La carpeta `99 Auxiliares`
  tiene una sola medida, «Mes de cierre»: las que dependen del cierre toman de ella sus fechas.
- El paquete mensual: la carpeta `04 Paquete mensual` reúne las 28 medidas de las páginas del informe. Responden a
  los filtros de año y de centro, porque el lector elige qué mes y qué centro mira; las demás no cambian con ellos.
- Los textos de las páginas: la carpeta `05 Textos de las páginas` reúne las 18 medidas que escriben los títulos, las
  notas, los rótulos y los textos alternativos. Devuelven una frase y no una cifra.
- **Una subcarpeta por pregunta,** con su tema, por ejemplo `Pregunta 4 · disponible`. La cifra que mide valor tiene la suya.
- **Cada medida en una sola carpeta,** la del nivel donde nace.
- El signo en el nombre: € para los importes y % para los porcentajes. Un nombre corto. El «nombre» de la cifra en el
  JSON va al principio de la etiqueta, entre comillas francesas, para enlazar las dos.
- **La etiqueta** dice qué se suma o se cuenta, de qué columna, con qué filtro y la regla.
- Nivel dudoso: las medidas de conteo de filas y de cuadre (preguntas 3, 5, 9 y 10) podrían ser tácticas. Se pusieron en
  `03 Operativas` por la norma de la duda. Las de importe de esas mismas preguntas están en `02 Tácticas`.

## Cómo se comprueban

Cada medida tiene su fila en la tabla `comprobaciones`, grupo `indicadores`, con su cifra de Python en `esperado`, que sale de
`control_python`. La diferencia cuenta como cero si es menor de 0,005 en euros, exacta en recuentos y menor de 1e-9 en
porcentajes, ratios y plazos. Las 92 filas de indicadores de `comprobaciones` y las 6 de `comprobaciones_amortizacion` dan cero. La diferencia que aparece abajo es la cruda: valor de Power BI menos valor de
Python, sin tolerancia.

Las 28 del paquete mensual no tienen fila en `comprobaciones`, porque su valor depende del filtro. Se
cuadraron con consultas DAX contra un cálculo de pandas sobre `data/processed/`, en el corte de cada página: por centro,
por mes cerrado de 2026, por proyecto, por centro principal y mes y en el total de cada tabla. Las cuatro que solo dan un
color o el final de un eje no tienen cifra que cuadrar. Sin filtros dan las cifras de
`informes/indicadores.json` que repiten: el disponible de los diez centros, las filas sobre el umbral y la previsión de
cada proyecto.

## El mes de cierre

Ninguna medida lleva escrita la fecha del cierre. La medida «Mes de cierre» toma del Calendario el último mes con
`mes_cerrado` verdadero, que marca Python al construirlo (D8). Hoy es octubre de 2026. Las medidas que dependen del cierre
declaran al principio las variables que usan; las fichas y las fórmulas largas de abajo las dan por declaradas:

| Variable | Fórmula | Con el cierre de octubre de 2026 |
|---|---|---|
| `_mc` | `[Mes de cierre]` | 01/10/2026 |
| `_ac` | `YEAR(_mc)` | 2026 |
| `_fc` | `EOMONTH(_mc, 0)` | 31/10/2026 |
| `_ma` | `EDATE(_mc, 1)` | 01/11/2026, el primer mes sin cerrar |
| `_fa` | `EOMONTH(_mc, -6)` | 30/04/2026, el límite del pedido antiguo (D3) |
| `_mq` | `12 - MONTH(_mc)` | 2, los meses que quedan del año |

Son 58 medidas. En las que usaban la columna `real_presupuesto_mes[mes_cerrado]`, la comparación pasa a ser
`real_presupuesto_mes[mes] <= _mc`, para que todo salga del mismo dato. Su etiqueta acaba con la frase «Las fechas salen
de la medida «Mes de cierre», el último mes cerrado del Calendario (hoy, octubre de 2026)».

Se quedan con sus años las medidas cuyas fechas fija una regla y no el cierre, igual que en Python:
- «kWh por tonelada abr a oct 2026» y «% Variación kWh por tonelada»: la fotovoltaica se mide de abril a octubre de 2025
  y de 2026 (reglas, apartado 7, «La fotovoltaica»);
- los años 2023 a 2025 del rendimiento (D4) dentro del presupuesto del año siguiente, de la reprevisión y de los dos
  errores de la amortización de julio a diciembre.

La prueba con otro cierre está en `tests/probar_powerbi_otro_cierre.py`. Con «Mes de cierre» cambiada en memoria a
septiembre de 2026, siete medidas dan lo mismo que Python para ese cierre: el real hasta el cierre, el presupuesto de los
meses abiertos, los pedidos antiguos, las altas del año, las obras terminadas, la amortización de los meses abiertos de la
planta y el cierre previsto de la planta, que pasa a 17.517.213,36 €. Antes del cambio, seis de las siete seguían dando la
cifra de octubre.

## Las medidas y su cuadre

| Medida | Carpeta | Python | Diferencia cruda |
|---|---|---|---|
| Presupuesto del año siguiente diez centros € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 17.760.407,67871593 | 0 |
| Presupuesto del año siguiente planta € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 17.230.579,708715927 | 0 |
| Amortización del año siguiente diez centros € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 2.210.591,56 | 0 |
| Amortización del año siguiente planta € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 2.181.313,80 | 0 |
| Ampliación en curso sin fecha € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 1.930.000,00 | 0 |
| Gasto pendiente de revisar € | 01 Estratégicas\Pregunta 1 · presupuesto 2027 | 37.414,64 | 0 |
| Presupuesto de los meses abiertos € | 02 Tácticas\Pregunta 2 · cierre del año | 3.157.930,60 | 0 |
| Amortización de los meses abiertos planta € | 02 Tácticas\Pregunta 2 · cierre del año | 412.765,67 | 0 |
| Amortización de los meses abiertos diez centros € | 02 Tácticas\Pregunta 2 · cierre del año | 418.349,03 (sin cifra propia en el JSON: entra en el cierre de los diez centros) | — |
| Presupuesto amortización de los meses abiertos planta € | 02 Tácticas\Pregunta 2 · cierre del año | 383.369,63 | 0 |
| Cierre previsto planta € | 01 Estratégicas\Pregunta 2 · cierre del año | 17.428.786,53 | 0 |
| Cierre previsto diez centros € | 01 Estratégicas\Pregunta 2 · cierre del año | 17.960.059,10 | 0 |
| % Error máximo reprevisión planta | 02 Tácticas\Pregunta 2 · cierre del año | 2,0271952841537284 | 1,5e-14 |
| % Error máximo reprevisión centro | 02 Tácticas\Pregunta 2 · cierre del año | 7,138843261972368 | −2,0e-14 |
| % Error amortización jul a dic 2023 a 2025 presupuesto | 02 Tácticas\Pregunta 2 · cierre del año | −8,711948247686571 | −1,1e-14 |
| % Error amortización jul a dic 2023 a 2025 registro | 02 Tácticas\Pregunta 2 · cierre del año | −1,009951639183435 | −2,0e-14 |
| Mes de cierre | 99 Auxiliares | sin cifra propia en el JSON: es la fecha de los datos, octubre de 2026 | — |
| Pedidos abiertos | 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto | 98 | 0 |
| Pedidos antiguos | 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto | 26 | 0 |
| Comprometido antiguos € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 962.470,92 | 0 |
| Comprometido total € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 1.165.514,67 | 0 |
| % Comprometido en pedidos antiguos | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 82,57904810413069 | −1,4e-14 |
| Comprometido centros € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 331.094,10 | −5,8e-11 |
| Comprometido proyectos € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 834.420,57 | 0 |
| Comprometido antiguos centros € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 262.470,92 | 0 |
| Comprometido antiguos proyectos € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 700.000,00 | 0 |
| % Comprometido en pedidos antiguos de centros | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 79,27381369828093 | 0 |
| Partidas sin presupuesto | 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto | 49 | 0 |
| Gasto sin presupuesto € | 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto | 120.244,61 | 1,5e-11 |
| Combinaciones sin presupuesto | 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto | 9 | 0 |
| Disponible diez centros € | 02 Tácticas\Pregunta 4 · disponible | 3.083.308,37 | 4,7e-10 |
| Centros con disponible negativo | 02 Tácticas\Pregunta 4 · disponible | 1 | 0 |
| Centros con aviso | 02 Tácticas\Pregunta 4 · disponible | 1 | 0 |
| Filas con presupuesto | 03 Operativas\Pregunta 5 · desviaciones | 2.189 | 0 |
| Filas sobre el umbral | 03 Operativas\Pregunta 5 · desviaciones | 297 | 0 |
| Filas sobre el umbral D | 03 Operativas\Pregunta 5 · desviaciones | 96 | 0 |
| Filas sobre el umbral F | 03 Operativas\Pregunta 5 · desviaciones | 201 | 0 |
| Reactivos y bolas, suma de las tres partes € | 02 Tácticas\Pregunta 5 · desviaciones | −1.463.500,61 | −2,3e-10 |
| Correctivo de mantenimiento € | 02 Tácticas\Pregunta 5 · desviaciones | 115.307,10 | 2,9e-11 |
| Horas de más de las obras € | 02 Tácticas\Pregunta 5 · desviaciones | 47.380,0656 | −1,5e-11 |
| Coste de los principales tras el reparto € | 02 Tácticas\Pregunta 6 · coste por tonelada | 65.988.712,60 | −1,5e-08 |
| Coste por tonelada TRIT del mes de cierre € | 02 Tácticas\Pregunta 6 · coste por tonelada | 2,4163062505250874 | 0 |
| Coste por tonelada MOLI del mes de cierre € | 02 Tácticas\Pregunta 6 · coste por tonelada | 5,9882698605279865 | 0 |
| Coste por tonelada FLOT del mes de cierre € | 02 Tácticas\Pregunta 6 · coste por tonelada | 4,625067606078462 | 8,9e-16 |
| Coste por tonelada EXPE del mes de cierre € | 02 Tácticas\Pregunta 6 · coste por tonelada | 149,07372607678246 | 0 |
| Coste de subactividad € | 02 Tácticas\Pregunta 6 · coste por tonelada | nueve cifras: 2.106.634,824743607 en los 46 meses y 497.987,89164018515 en 2026, de ellos 134.643,6946191471 en agosto | 4,7e-10 como mucho |
| Meses sin toneladas presupuestadas | 02 Tácticas\Pregunta 6 · coste por tonelada | 0 | 0 |
| Previsión a terminación P1 € | 01 Estratégicas\Pregunta 7 · proyectos | 1.520.644 | 0 |
| Previsión a terminación P2 € | 01 Estratégicas\Pregunta 7 · proyectos | 2.750.000 | 0 |
| Previsión a terminación P3 € | 01 Estratégicas\Pregunta 7 · proyectos | 1.800.000 | 0 |
| Proyectos por encima de lo aprobado | 01 Estratégicas\Pregunta 7 · proyectos | 1 | 0 |
| VAN al 8,20 % € | 01 Estratégicas\Pregunta 8 · inversión | 324.173,1386389488 | 3,5e-10 |
| % TIR | 01 Estratégicas\Pregunta 8 · inversión | 0,11982509832973276 | 1,9e-16 |
| Plazo sin descontar años | 01 Estratégicas\Pregunta 8 · inversión | 5,7407407407407405 | 0 |
| Plazo descontado años | 01 Estratégicas\Pregunta 8 · inversión | 7,975860618837497 | −1,8e-15 |
| Suma de flujos sin descontar € | 01 Estratégicas\Pregunta 8 · inversión | 1.420.000 | 0 |
| VAN a la tasa seleccionada € | 01 Estratégicas\Pregunta 8 · inversión | diez cifras, de 555.875,7491143016 al 6 % a −142.338,6277809068 al 14 % | 2,3e-11 como mucho |
| VAN del escenario seleccionado € | 01 Estratégicas\Pregunta 8 · inversión | tres cifras: 61.373,13863894905, 111.755,82477505412 y −151.044,17522494562 | 3,2e-10 como mucho |
| kWh por tonelada abr a oct 2025 | 02 Tácticas\Pregunta 8 · fotovoltaica | 24,929706148318534 | 0 |
| kWh por tonelada abr a oct 2026 | 02 Tácticas\Pregunta 8 · fotovoltaica | 21,925610608076195 | 0 |
| % Variación kWh por tonelada | 02 Tácticas\Pregunta 8 · fotovoltaica | −12,050264541304912 | 0 |
| Meses que cuadran | 03 Operativas\Pregunta 9 · inmovilizado | 46 | 0 |
| Altas del año | 03 Operativas\Pregunta 9 · inmovilizado | 4 | 0 |
| Bajas del año | 03 Operativas\Pregunta 9 · inmovilizado | 3 | 0 |
| Parejas activo y mes sin cuadrar | 03 Operativas\Pregunta 10 · amortización | 0 | 0 |
| Ajuste del impuesto 2023 a 2025 € | 03 Operativas\Pregunta 10 · amortización | −380.271,75 | −1,2e-10 |
| Activo-años fiscal sin tabla | 03 Operativas\Pregunta 10 · amortización | 0 | 0 |
| Obras terminadas | 02 Tácticas\Pregunta 11 · obras | 558 | 0 |
| Margen directo € | 02 Tácticas\Pregunta 11 · obras | 1.824.293,30 | 4,7e-10 |
| % Margen directo | 02 Tácticas\Pregunta 11 · obras | 48,38204649515035 | 2,1e-14 |
| % Horas de más | 02 Tácticas\Pregunta 11 · obras | 10,07757299122838 | 0 |
| Obras en revisión | 02 Tácticas\Pregunta 11 · obras | 320 | 0 |
| Descuento € | 02 Tácticas\Pregunta 11 · obras | 112.538,3329 | 1,5e-11 |
| Mano de obra € | 02 Tácticas\Pregunta 11 · obras | 517.533,60 | 1,2e-10 |
| % Sobrecoste avisado | 01 Estratégicas\Cifra que mide valor | 38,938525316367404 | 0 |
| Sobrecoste con pedidos € | 01 Estratégicas\Cifra que mide valor | 394.487,19 | 5,8e-11 |
| Sobrecoste avisado € | 01 Estratégicas\Cifra que mide valor | 153.607,49434797635 | 2,9e-11 |
| Sobrecoste sin pedidos € | 01 Estratégicas\Cifra que mide valor | 71.144,98 | 1,3e-10 |
| Desviación neta planta € | 01 Estratégicas\Cifra que mide valor | −261.343,48 | 2,0e-10 |
| % Falsas alarmas | 01 Estratégicas\Cifra que mide valor | 4,536279739582917 | 0 |
| Real € | 04 Paquete mensual | 14.771.621,34 en 2026 | 0 |
| Presupuesto € | 04 Paquete mensual | 15.028.093,21 en 2026 | 0 |
| Desviación € | 04 Paquete mensual | −256.471,87 en 2026 | 0 |
| % Desviación | 04 Paquete mensual | −0,017066161782210557 en 2026 | 3e-18 |
| Comprometido € | 04 Paquete mensual | 331.094,10; centro a centro, la tabla de la pregunta 4 | 0 |
| Disponible € | 04 Paquete mensual | 3.083.308,37; centro a centro, la tabla de la pregunta 4 | 0 |
| Presupuesto anual € | 04 Paquete mensual | 18.186.023,81 | 0 |
| Aviso del disponible | 04 Paquete mensual | el aviso de cada centro en la tabla de la pregunta 4 | igual en los diez |
| Desviaciones sobre el umbral | 04 Paquete mensual | 297; 84 en 2026 | 0 |
| Desviaciones sobre el umbral D | 04 Paquete mensual | 96; 27 en 2026 | 0 |
| Desviaciones sobre el umbral F | 04 Paquete mensual | 201; 57 en 2026 | 0 |
| Desviación sobre el umbral € | 04 Paquete mensual | −233.671,54 en 2026 | 0 |
| Previsión a terminación € | 04 Paquete mensual | 1.520.644, 2.750.000 y 1.800.000 por proyecto | 0 |
| Importe aprobado € | 04 Paquete mensual | 1.600.000, 2.400.000 y 1.800.000 por proyecto | 0 |
| Coste por tonelada € | 04 Paquete mensual | 40 cifras de 2026; las de octubre, las cuatro de la pregunta 6 | 0 en octubre; menos de 0,0001 en el resto |
| Presupuesto hasta el cierre € | 04 Paquete mensual | 15.028.093,21; centro a centro, el de pandas | 0 |
| Real hasta el cierre € | 04 Paquete mensual | 14.771.621,34; centro a centro, el de pandas | 0 |
| % Disponible sobre el anual | 04 Paquete mensual | de −0,028231 en mantenimiento a 0,262230 en expedición | menos de 1e-6 |
| Comprometido antiguo del pedido € | 04 Paquete mensual | 962.470,92 de 26 pedidos | 0 |
| Previsión por encima de lo aprobado € | 04 Paquete mensual | 350.000 en la ampliación de la flotación; en blanco en los otros dos | 0 |
| Desviación D sobre el umbral € | 04 Paquete mensual | 768.680,98 en 2026 | 0 |
| Desviación F sobre el umbral € | 04 Paquete mensual | −1.002.352,52 en 2026 | 0 |
| % Desviación sobre el umbral | 04 Paquete mensual | de −0,417 a 1,396776 en 2026 | menos de 1e-6 |
| Color de la desviación | 04 Paquete mensual | un color por fila; no tiene cifra | no se cuadra |
| Color del aviso | 04 Paquete mensual | un color por centro; no tiene cifra | no se cuadra |
| Máximo del eje de las desviaciones | 04 Paquete mensual | solo fija el eje; no tiene cifra que cuadrar | no se cuadra |
| Máximo del eje del coste por tonelada | 04 Paquete mensual | solo fija el eje; no tiene cifra que cuadrar | no se cuadra |
| Coste por tonelada destacado € | 04 Paquete mensual | 11 puntos de 2026: los meses más barato y más caro y octubre de cada centro principal | los mismos meses que pandas |

Las cinco diferencias entre vías del JSON no tienen medida: «diferencia mayor entre las dos vías en un centro» (P4), «entre
las partes y la desviación total» (P5), «entre el reparto y el producto de matrices» (P6), «en el bruto» (P9) y «entre
registro y extracto en un año» (P10).

## Cómo se tratan los decimales

Ninguna medida redondea. Dos precauciones salieron de la comprobación:
- **El tipo decimal de Power BI guarda cuatro decimales.** Un producto o un cociente de una columna de importes por un
  número con decimales los pierde. La primera versión del presupuesto de 2027 daba 18.310.062,0288 en lugar de
  18.310.062,028715923. Se corrigió pasando el importe a doble precisión con `CONVERT(…, DOUBLE)` antes de multiplicar.
  Lo mismo en la separación de precio y cantidad de los reactivos, que perdía 97,13 €.
- **Los totales de importes** son sumas de céntimos exactos y no necesitan la conversión.

## Las fichas

Cada ficha lleva la carpeta, la etiqueta que está en el modelo, la fórmula, la regla y el cuadre. Las fórmulas largas están
al final, en «Fórmulas largas»; la ficha dice cuál usa. El resto está copiado de
`powerbi/control_presupuestario.SemanticModel/definition/tables/_Medidas.tmdl`.

### Pregunta 1 · presupuesto de 2027

**Presupuesto del año siguiente diez centros €**
- Carpeta: 01 Estratégicas\Pregunta 1 · presupuesto 2027.
- Etiqueta: «Cifra «presupuesto de 2027 de los diez centros». Suma por centro y cuenta el cierre previsto de 2026,
  multiplicado por 1,2 millones de toneladas × rendimiento del centro ÷ toneladas del cierre previsto donde la cuenta se
  flexibiliza. D7, sin subida de precios. Quedan fuera las combinaciones de centro y cuenta sin presupuesto, o con
  presupuesto cero, en 2026 (D10): van aparte en 'Gasto pendiente de revisar €' (reglas 1.15, CP-010)».
- Fórmula: L1.
- Regla: D7 y reglas 1.15. El perfil mensual suma 1 en cada combinación, así que la suma de los doce meses es el total
  anual. Una combinación se queda fuera si la suma de su presupuesto de 2026 es cero o está en blanco.
- Cuadre: Python 17.760.407,67871593; diferencia 0. Con el cierre previsto copiado para la 681 eran 18.272.647,39: la diferencia
  son los 512.239,71 € de amortización (reglas 1.20). La fórmula excluye la 681 de `combos` y suma `[Amortización del año siguiente diez centros €]`.

**Presupuesto del año siguiente planta €**
- Carpeta: 01 Estratégicas\Pregunta 1 · presupuesto 2027.
- Etiqueta: «Cifra «presupuesto de 2027 de la planta». Lo mismo que el presupuesto de 2027 de los diez centros, sin los
  centros de clase_centro division_solar. D7».
- Fórmula: L1 con `&& real_presupuesto_mes[clase_centro] <> "division_solar"` en el filtro de `combos0`.
- Regla: D7 y reglas 1.15.
- Cuadre: Python 17.230.579,708715927; diferencia 0. Con el cierre previsto copiado para la 681 eran 17.742.485,94. Suma `[Amortización del año siguiente planta €]`.

**Amortización del año siguiente diez centros €** y **Amortización del año siguiente planta €** (reglas 1.20, CP-012)
- Carpeta: 01 Estratégicas\Pregunta 1 · presupuesto 2027.
- Etiqueta: cifra «amortización (681) de 2027 con el registro de activos». Para cada activo que no es inmovilizado en
  curso y que no se da de baja antes de 2027: lo que queda por amortizar (coste − acumulada inicial − dotaciones del registro
  hasta octubre de 2026), con el tope de la cuota (coste ÷ meses de vida, redondeada al céntimo) por los meses hasta diciembre de
  2027, menos lo mismo hasta diciembre de 2026. El mes de baja cuenta (D11). La de la planta deja fuera los centros de la
  división solar con `LOOKUPVALUE` a `dim_centro_coste[clase_centro]`.
- Regla: D7 y D11, reglas 1.20. La 681 de 2027 no sale del cierre previsto de 2026. Las dos medidas de presupuesto 2027
  excluyen la 681 del cálculo incremental y suman esta.
- Cuadre: Python 2.210.591,56 € los diez centros y 2.181.313,80 € la planta; diferencia 0. Frente al cierre previsto
  de 2026 de la 681, la planta baja 541.302,27 € (511.906,23 € antes de las reglas 1.22).

**Ampliación en curso sin fecha €**
- Carpeta: 01 Estratégicas\Pregunta 1 · presupuesto 2027.
- Etiqueta: cifra «coste del inmovilizado en curso sin fecha de entrada en servicio»: coste de los activos de la cuenta 232 sin
  baja (la ampliación de la flotación). No se presupuesta: no hay vida útil ni cuota.
- Cuadre: Python 1.930.000,00 €; diferencia 0.

**Gasto pendiente de revisar €**
- Carpeta: 01 Estratégicas\Pregunta 1 · presupuesto 2027.
- Etiqueta: «Cifra «gasto de 2026 pendiente de revisar, fuera del presupuesto de 2027 (D10)». Cierre previsto de 2026
  (real de enero a octubre más presupuesto que queda) de las combinaciones de centro y cuenta sin presupuesto, o con
  presupuesto cero, en 2026. No pasa a 2027 hasta revisarlo con su responsable. D7, reglas 1.15, CP-010».
- Fórmula: la de `combos0` de L1 (`_cierre` y `_pres`) sin el factor de toneladas, y
  `SUMX(FILTER(combos0, ISBLANK([_pres]) || [_pres] = 0), CONVERT([_cierre], DOUBLE))`.
- Regla: D7 (reglas 1.15) y D10.
- Cuadre: Python 37.414,64, que son flotación 23.623,67 € y molienda 13.790,97 €, las dos en la cuenta 622; diferencia 0.

### Pregunta 2 · cierre del año

**Presupuesto de los meses abiertos €**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «presupuesto de noviembre y diciembre de 2026». Suma real_presupuesto_mes[presupuesto] de las filas de
  2026 con mes_cerrado falso. Esos meses entran en el cierre previsto con su presupuesto y nunca con un real (D8)».
- Fórmula: `SUMX(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac && NOT (real_presupuesto_mes[mes] <= _mc)), real_presupuesto_mes[presupuesto])`
- Regla: D8.
- Cuadre: Python 3.157.930,60; diferencia 0.

**Amortización de los meses abiertos planta €** y **Amortización de los meses abiertos diez centros €**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «amortización (681) de noviembre y diciembre de 2026 de la planta, con el registro de activos». Para cada
  activo de la planta que no es inmovilizado en curso, dado de alta hasta octubre de 2026 y sin baja hasta octubre (una baja
  posterior no se sabía al corte): lo menor entre lo que queda por amortizar y dos cuotas». La de los diez centros, igual con
  todos los centros.
- Fórmula: SUMX sobre `dim_activo` sin la cuenta 232, dados de alta antes del corte y sin baja antes del corte, de `MAX(0, MIN(coste − acumulada_inicial − dotaciones del registro antes del corte, meses × cuota))`, con la cuota `ROUND(coste ÷ (vida × 12), 2)`; el corte es el 01/11/2026 y los meses, 2. La de la planta deja fuera la división solar con
  `LOOKUPVALUE` a `dim_centro_coste[clase_centro]`.
- Regla: reglas, apartado 7, «La reprevisión», versión 1.22; D11.
- Cuadre: Python 412.765,67 la planta (la forma cerrada de Python, con las dotaciones de la 681 del extracto); diferencia 0.
  La de los diez centros, 418.349,03, cuadra dentro del cierre de los diez centros.

**Presupuesto amortización de los meses abiertos planta €**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «presupuesto de la amortización (681) de noviembre y diciembre de 2026 de la planta, que no se usa».
  Suma real_presupuesto_mes[presupuesto] de la cuenta 681 en los meses sin cerrar de 2026, sin la división solar».
- Regla: reglas 1.22. El cierre previsto la cambia por la amortización del registro.
- Cuadre: Python 383.369,63; diferencia 0.

**Cierre previsto planta €**
- Carpeta: 01 Estratégicas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «cierre previsto de 2026 de la planta». Suma real_presupuesto_mes[real] de los meses cerrados de 2026 y
  [presupuesto] de los que quedan, salvo la cuenta 681, sin los centros de clase_centro division_solar; más la amortización
  de noviembre y diciembre del registro de activos. Reglas 7, La reprevisión, versión 1.22».
- Fórmula: `SUMX(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[clase_centro] <> "division_solar"), IF((real_presupuesto_mes[mes] <= _mc), real_presupuesto_mes[real], IF(real_presupuesto_mes[cuenta] = "681", 0, real_presupuesto_mes[presupuesto]))) + [Amortización de los meses abiertos planta €]`
- Regla: reglas, apartado 7, «La reprevisión», versión 1.22.
- Cuadre: Python 17.428.786,53; diferencia 0. Antes de las reglas 1.22, 17.399.390,49.

**Cierre previsto diez centros €**
- Carpeta: 01 Estratégicas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «cierre previsto de 2026 de los diez centros». Lo mismo en todos los centros, con la amortización de
  noviembre y diciembre de los diez centros. Reglas 7, La reprevisión, versión 1.22».
- Fórmula: la anterior sin la condición de `clase_centro` y con `[Amortización de los meses abiertos diez centros €]`.
- Regla: reglas, apartado 7, «La reprevisión», versión 1.22.
- Cuadre: Python 17.960.059,10; diferencia 0. Antes de las reglas 1.22, 17.929.551,94.

**% Error máximo reprevisión planta**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «error máximo de la reprevisión de la planta, sin signo». Mayor valor absoluto de (previsto − real) ÷
  real de 2023, 2024 y 2025, con previsto = real hasta junio más presupuesto del resto, salvo la cuenta 681, cuyos seis
  meses salen del registro de activos con los activos que había en junio, en la planta sin división solar. Reglas 7, La
  reprevisión, versión 1.22».
- Fórmula:
  ```
  VAR planta = FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[clase_centro] <> "division_solar")
  VAR t = ADDCOLUMNS(GENERATESERIES(2023, 2025, 1), "_e",
      VAR a = [Value]
      VAR f = FILTER(planta, YEAR(real_presupuesto_mes[mes]) = a)
      VAR corte = DATE(a, 7, 1)
      VAR amort = {la amortización que queda: SUMX sobre `dim_activo` sin la cuenta 232, dados de alta antes del corte y sin baja antes del corte, de `MAX(0, MIN(coste − acumulada_inicial − dotaciones del registro antes del corte, meses × cuota))`, con la cuota `ROUND(coste ÷ (vida × 12), 2)`, con este corte, 6 meses y sin la división solar}
      VAR previsto = SUMX(f, IF(MONTH(real_presupuesto_mes[mes]) <= 6, real_presupuesto_mes[real], IF(real_presupuesto_mes[cuenta] = "681", 0, real_presupuesto_mes[presupuesto]))) + amort
      VAR realanio = SUMX(f, real_presupuesto_mes[real])
      RETURN ABS(100 * DIVIDE(previsto - realanio, realanio)))
  RETURN MAXX(t, [_e])
  ```
- Regla: reglas, apartado 7, «La reprevisión».
- Cuadre: Python 2,0271952841537284; diferencia 1,5e-14, dentro de la tolerancia. Antes de las reglas 1.22, 1,16 %.

**% Error máximo reprevisión centro**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: «Cifra «error máximo de la reprevisión de un centro, sin signo». Mayor valor absoluto de (previsto − real) ÷
  real de cada uno de los ocho centros de la planta en 2023, 2024 y 2025, rehecha a junio; la cuenta 681 de julio a
  diciembre, del registro de activos con los activos que había en junio. Reglas 7, La reprevisión, versión 1.22».
- Fórmula: la anterior, con un `CROSSJOIN` de los tres años y los ocho centros de la planta y el filtro por año y centro;
  la amortización que queda, de los activos del centro.
- Regla: reglas, apartado 7, «La reprevisión».
- Cuadre: Python 7,138843261972368; diferencia −2,0e-14, dentro de la tolerancia.

**% Error amortización jul a dic 2023 a 2025 presupuesto** y **% Error amortización jul a dic 2023 a 2025 registro**
- Carpeta: 02 Tácticas\Pregunta 2 · cierre del año.
- Etiqueta: cifras «error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el presupuesto»
  y «…, con el registro de activos». (previsto − real) ÷ real de la cuenta 681 de la planta, sumados julio a diciembre de
  2023, 2024 y 2025. El registro es, cada año, lo menor entre lo que queda por amortizar y seis cuotas de los activos
  que había en junio, como en la reprevisión. Negativo: se queda corto.
- Fórmula: la del presupuesto suma `real_presupuesto_mes[presupuesto]` y `[real]` de la 681 de la planta en esos meses;
  la del registro repite, año a año con `GENERATESERIES(2023, 2025, 1)`, el cálculo de la amortización que queda con el
  corte en julio.
- Regla: reglas, apartado 7, «La reprevisión», versión 1.22. Explican por qué el error de la reprevisión pasó del 1,16 %
  al 2,03 %: el presupuesto de la amortización se quedaba corto y tapaba el menor gasto de las demás cuentas.
- Cuadre: Python −8,711948247686571 y −1,009951639183435; diferencias −1,1e-14 y −2,0e-14, dentro de la tolerancia.

**Mes de cierre**
- Carpeta: 99 Auxiliares.
- Etiqueta: «Último mes cerrado: el mayor inicio de mes del Calendario con mes_cerrado verdadero (D8)».
- Fórmula: `CALCULATE(MAX(Calendario[inicio_mes]), Calendario[mes_cerrado] = TRUE(), REMOVEFILTERS(Calendario))`.
- Regla: D8. Ver «El mes de cierre», arriba.
- Cuadre: da 01/10/2026, el mes de `fecha_datos` de `informes/indicadores.json`.

### Pregunta 3 · pedidos y gasto sin presupuesto

**Pedidos abiertos**
- Carpeta: 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Etiqueta: «Cifra «pedidos abiertos». Cuenta las filas de hechos_pedidos con importe_recibido menor que importe_pedido.
  Reglas 5, el pedido y la entrada».
- Fórmula: `COUNTROWS(FILTER(ALL(hechos_pedidos), hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido]))`
- Regla: reglas, apartado 5. Un pedido está abierto mientras lo recibido sea menor que lo pedido.
- Cuadre: Python 98; diferencia 0.

**Pedidos antiguos**
- Carpeta: 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Etiqueta: «Cifra «pedidos antiguos (más de seis meses)». Cuenta los pedidos abiertos de hechos_pedidos con fecha_pedido
  del 30/04/2026 o antes, aunque se haya recibido una parte. D3».
- Fórmula: la anterior con `&& hechos_pedidos[fecha_pedido] <= _fa`.
- Regla: D3.
- Cuadre: Python 26; diferencia 0.

**Comprometido antiguos €**
- Carpeta: 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Etiqueta: «Cifra «comprometido de los pedidos antiguos». Suma importe_pedido − importe_recibido de hechos_pedidos en los
  pedidos abiertos con fecha_pedido del 30/04/2026 o antes. D2 y D3».
- Fórmula: `SUMX(FILTER(ALL(hechos_pedidos), hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido] && hechos_pedidos[fecha_pedido] <= _fa), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido])`
- Regla: D2 y D3.
- Cuadre: Python 962.470,92; diferencia 0.

**Comprometido total €**
- Carpeta: 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Etiqueta: «Cifra «comprometido total». Suma importe_pedido − importe_recibido de hechos_pedidos en todos los pedidos
  abiertos, antiguos incluidos. D2».
- Fórmula: la anterior sin la condición de fecha.
- Regla: D2.
- Cuadre: Python 1.165.514,67; diferencia 0.

**% Comprometido en pedidos antiguos**
- Carpeta: 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Etiqueta: «Cifra «parte del comprometido en pedidos antiguos». Comprometido de los pedidos antiguos ÷ comprometido total
  de hechos_pedidos, por 100, con los totales. D3».
- Fórmula: `100 * DIVIDE(comprometido antiguos, comprometido total)`, con las dos sumas como variables.
- Regla: D3. Un porcentaje se calcula con totales.
- Cuadre: Python 82,57904810413069; diferencia −1,4e-14.

**Partidas sin presupuesto**, **Gasto sin presupuesto €** y **Combinaciones sin presupuesto**
- Carpetas: las partidas y las combinaciones en 03 Operativas\Pregunta 3 · pedidos y gasto sin presupuesto; el gasto en
  02 Tácticas, misma subcarpeta.
- Etiquetas: «Cifra «partidas sin presupuesto en su centro y cuenta (D10)». Cuenta las partidas de gasto con centro de
  hechos_partidas cuyo centro y cuenta tienen presupuesto cero o ninguno en hechos_presupuesto en el año de su mes. D10,
  punto de revisión» · «Cifra «gasto sin presupuesto en su centro y cuenta (D10)». Suma hechos_partidas[importe] de las
  partidas de gasto con centro cuyo centro y cuenta no tienen presupuesto en el año de su mes. D10, ni ahorro ni error» ·
  «Cifra «combinaciones de año, centro y cuenta sin presupuesto (D10)». Cuenta las combinaciones de año, centro y cuenta
  con gasto en hechos_partidas y presupuesto cero o ninguno en hechos_presupuesto. D10».
- Fórmula: L2. La primera devuelve `SUMX(sin, [gn])`, la segunda `SUMX(sin, [gi])` y la tercera `COUNTROWS(sin)`.
- Regla: D10. Es un punto de revisión: ni ahorro ni error hasta hablarlo con su responsable.
- Cuadre: Python 49, 120.244,61 y 9; diferencias 0, 1,5e-11 y 0.

**Comprometido centros €**, **Comprometido proyectos €**, **Comprometido antiguos centros €**, **Comprometido antiguos proyectos €** y **% Comprometido en pedidos antiguos de centros**
- Carpeta: 02 Tácticas\Pregunta 3 · pedidos y gasto sin presupuesto.
- Para qué: el comprometido de los pedidos antiguos mezcla las compras de los centros con un pedido de un proyecto de
  inversión. Estas cinco lo parten según quién pide. El pedido lleva `centro_coste` o `elemento_pep`, nunca los dos.
- Etiquetas: «Cifra «comprometido de los pedidos de centros de coste». Suma importe_pedido − importe_recibido de
  hechos_pedidos en los pedidos abiertos que llevan centro_coste. D2» · «Cifra «comprometido de los pedidos de proyectos».
  La misma suma en los que llevan elemento_pep, sean de inversión o de obras solares. D2» · «Cifra «comprometido antiguo de
  los pedidos de centros de coste». La suma de centros con fecha_pedido del 30/04/2026 o antes. D2 y D3» · «Cifra
  «comprometido antiguo de los pedidos de proyectos». La suma de proyectos con la misma fecha. D2 y D3» · «Cifra «parte del
  comprometido de los centros de coste en pedidos antiguos». Comprometido antiguo de centros ÷ comprometido de centros, por
  100, con los totales. D3».
- Fórmula: la de `Comprometido total €` con `&& NOT ISBLANK(hechos_pedidos[centro_coste])` en las de centros y
  `&& NOT ISBLANK(hechos_pedidos[elemento_pep])` en las de proyectos; las antiguas añaden
  `&& hechos_pedidos[fecha_pedido] <= _fa`. El porcentaje usa tres variables como el de todos los pedidos.
- Regla: D2 y D3. Un porcentaje se calcula con totales.
- Cuadre: Python 331.094,10, 834.420,57, 262.470,92, 700.000,00 y 79,27381369828093; diferencias −5,8e-11, 0, 0, 0 y 0.
  Centros más proyectos suman el comprometido total (1.165.514,67 €). El 79,3 % de los centros frente al 82,6 % de todos los
  pedidos se explica por el pedido de 700.000 € del elemento P2.02, de la cuenta 232 y sin recibir.
- Aviso: de los 4.782 pedidos del modelo, 18 no llevan centro ni elemento (pedidos con activo). Ninguno está abierto, y
  Python para si un pedido abierto cae en ese caso.

### Pregunta 4 · disponible

**Disponible diez centros €**
- Carpeta: 02 Tácticas\Pregunta 4 · disponible.
- Etiqueta: «Cifra «disponible de los diez centros». Suma real_presupuesto_mes[presupuesto] de los doce meses de
  2026 menos el comprometido de todos los pedidos abiertos con centro menos [real] de enero a octubre. Reglas 6, Disponible».
- Fórmula:
  ```
  VAR pres = SUMX(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac), real_presupuesto_mes[presupuesto])
  VAR rea = SUMX(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[mes] <= _mc), real_presupuesto_mes[real])
  VAR comp = SUMX(FILTER(ALL(hechos_pedidos), NOT ISBLANK(hechos_pedidos[centro_coste]) && hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido]), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido])
  RETURN pres - comp - rea
  ```
- Regla: reglas, apartado 6, «Disponible».
- Cuadre: Python 3.083.308,37; diferencia 4,7e-10.

**Centros con disponible negativo** y **Centros con aviso**
- Carpeta: 02 Tácticas\Pregunta 4 · disponible.
- Etiquetas: «Cifra «centros con disponible negativo (D)». Cuenta los centros de dim_centro_coste cuyo disponible de
  2026 es menor o igual que −0,005: desfavorables (D). Reglas 6, F o D» · «Cifra «centros con aviso». Cuenta
  los centros con disponible negativo o menor del 5 % de su presupuesto anual de 2026. Políticas, apartado 4».
- Fórmula: L3. La primera cuenta `[_d] <= -0.005` y la segunda `[_d] < 0 || [_d] < 5 / 100 * [_a]`.
- Regla: reglas, apartado 6 (F o D); políticas, apartado 4.
- Cuadre: Python 1 y 1; diferencia 0 en las dos. Con `ALL(dim_centro_coste)` sin más salía uno de más en cada una por la fila en blanco
  que Power BI añade a la tabla de centros: 3.641 partidas y 610 pedidos no llevan centro porque son de un proyecto, de
  un activo o de una cuenta de balance (EX-03 del diseño del modelo). Ninguno trae un centro que no exista. El filtro
  `NOT ISBLANK(...)` la quita.

### Pregunta 5 · desviaciones

**Filas con presupuesto**
- Carpeta: 03 Operativas\Pregunta 5 · desviaciones.
- Etiqueta: «Cifra «filas con presupuesto». Cuenta las filas de real_presupuesto_mes con mes_cerrado verdadero y
  presupuesto distinto de cero. Es la población de D1».
- Fórmula: `COUNTROWS(FILTER(ALL(real_presupuesto_mes), (real_presupuesto_mes[mes] <= _mc) && NOT ISBLANK(real_presupuesto_mes[presupuesto]) && real_presupuesto_mes[presupuesto] <> 0))`
- Regla: D1, D8.
- Cuadre: Python 2.189; diferencia 0.

**Filas sobre el umbral**, **Filas sobre el umbral D** y **Filas sobre el umbral F**
- Carpeta: 03 Operativas\Pregunta 5 · desviaciones.
- Etiquetas: «Cifra «filas que pasan el umbral de D1». Cuenta las filas cerradas con presupuesto cuya desviación real −
  presupuesto, sin signo, es mayor que el 5 % del presupuesto y mayor que 5.000 € a la vez. D1» · «Cifra «de ellas,
  desfavorables (D)». Cuenta las filas que pasan el umbral de D1 con real_presupuesto_mes[real] por encima del presupuesto:
  en un gasto, D. Reglas 6, F o D» · «Cifra «de ellas, favorables (F)». Igual con el real por debajo: F».
- Fórmula: a la de «Filas con presupuesto» se le añade
  `&& ABS(real - presupuesto) * 100 > 5 * ABS(presupuesto) && ABS(real - presupuesto) > 5000`, escritas con las columnas
  `real_presupuesto_mes[real]` y `[presupuesto]`. Para D, `&& real > presupuesto`; para F, `&& real < presupuesto`. La
  comparación va en céntimos exactos, sin pasar por decimales binarios.
- Regla: D1; reglas, apartado 6 (F o D).
- Cuadre: Python 297, 96 y 201; diferencia 0.

**Reactivos y bolas, suma de las tres partes €**
- Carpeta: 02 Tácticas\Pregunta 5 · desviaciones.
- Etiqueta: «Cifra «reactivos y bolas: actividad + precio + cantidad». Suma, en las filas de la cuenta 602 que se
  flexibilizan y tienen consumo en hechos_consumos, actividad + precio + cantidad calculadas con kilos y precio estándar.
  D4 y D15».
- Fórmula: L4.
- Regla: D4 (cuadro de las desviaciones) y D15. La cantidad se compara con los kilos de las toneladas reales.
- Cuadre: Python −1.463.500,61; diferencia −2,3e-10.

**Correctivo de mantenimiento €**
- Carpeta: 02 Tácticas\Pregunta 5 · desviaciones.
- Etiqueta: «Cifra «correctivo de mantenimiento en 2026 (D16)». Suma hechos_partidas[importe] de MANT y la 602 de enero a
  octubre de 2026 con clase_d16 correctivo, menos hechos_presupuesto_mantenimiento[importe] de la clase correctivo. D16».
- Fórmula: `SUMX(FILTER(ALL(hechos_partidas), hechos_partidas[centro_coste] = "MANT" && hechos_partidas[cuenta] = "602" && YEAR(hechos_partidas[mes]) = _ac && hechos_partidas[mes] <= _mc && hechos_partidas[clase_d16] = "correctivo"), hechos_partidas[importe]) - SUMX(FILTER(ALL(hechos_presupuesto_mantenimiento), YEAR(hechos_presupuesto_mantenimiento[mes]) = _ac && hechos_presupuesto_mantenimiento[mes] <= _mc && hechos_presupuesto_mantenimiento[clase] = "correctivo"), hechos_presupuesto_mantenimiento[importe])`
- Regla: D16. Positiva es D.
- Cuadre: Python 115.307,10; diferencia 2,9e-11.

**Horas de más de las obras €**
- Carpeta: 02 Tácticas\Pregunta 5 · desviaciones.
- Etiqueta: «Cifra «horas de más de las obras terminadas, en euros». Suma (horas_reales − horas_presupuestadas) × 22,58 de
  hechos_obras con fecha_fin a 31/10/2026 o antes. Reglas 6, la tarifa es fija».
- Fórmula: `SUMX(FILTER(ALL(hechos_obras), NOT ISBLANK(hechos_obras[fecha_fin]) && hechos_obras[fecha_fin] <= _fc), (hechos_obras[horas_reales] - hechos_obras[horas_presupuestadas]) * 22.58)`
- Regla: reglas, apartado 6. Toda la desviación de las horas es de cantidad.
- Cuadre: Python 47.380,0656; diferencia −1,5e-11.

### Pregunta 6 · coste por tonelada

**Coste de los principales tras el reparto €**
- Carpeta: 02 Tácticas\Pregunta 6 · coste por tonelada.
- Etiqueta: «Cifra «coste de los principales tras el reparto, 46 meses». Suma el real de los centros principales más, cada
  mes, el real de cada auxiliar por su porcentaje en claves_reparto, de enero de 2023 a octubre de 2026. D5, método directo».
- Fórmula:
  ```
  VAR prop = CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[clase_centro] = "principal" && (real_presupuesto_mes[mes] <= _mc)), real_presupuesto_mes[real]), DOUBLE)
  VAR rec = SUMX(FILTER(ALL(claves_reparto), claves_reparto[mes] <= _mc),
      claves_reparto[porcentaje] * CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = claves_reparto[centro_emisor] && real_presupuesto_mes[mes] = claves_reparto[mes]), real_presupuesto_mes[real]), DOUBLE))
  RETURN prop + rec
  ```
- Regla: D5.
- Cuadre: Python 65.988.712,60; diferencia −1,5e-08.

**Coste por tonelada TRIT, MOLI, FLOT y EXPE oct 2026 €**
- Carpeta: 02 Tácticas\Pregunta 6 · coste por tonelada.
- Etiqueta: «Cifra «coste por tonelada de TRIT en 2026-10». Real de TRIT más lo que recibe de cada auxiliar con la clave de
  octubre de 2026, ÷ toneladas_reales del mes. D5. € por tonelada tratada». Las de MOLI y FLOT cambian el centro. La de
  EXPE dice «€ por tonelada de concentrado».
- Fórmula: L5, con el centro de cada una.
- Regla: D5. Expedición se divide entre toneladas de concentrado y no se compara con los otros tres.
- Cuadre: Python 2,4163062505250874, 5,9882698605279865, 4,625067606078462 y 149,07372607678246; diferencias 0, 0, 8,9e-16
  y 0.

**Coste de subactividad €**
- Carpeta: 02 Tácticas\Pregunta 6 · coste por tonelada.
- Etiqueta: «Cifras «coste de subactividad de los principales» de los 46 meses, de un año o de un mes del año: el año y el
  mes salen del Calendario si el contexto elige uno. En cada centro principal y mes cerrado, coste fijo × (1 −
  toneladas_reales ÷ toneladas_presupuestadas) cuando las reales son menores; si no, cero. El coste fijo es el real de las
  filas que no se flexibilizan (flexibiliza falso o sin medida de actividad), las del centro más las de cada auxiliar por
  su porcentaje en claves_reparto. Un mes sin toneladas presupuestadas no entra. Reglas 1.24, apartado 6».
- Fórmula: en «Fórmulas largas», L-subactividad.
- Por qué una medida y no nueve: igual que la sensibilidad, una medida de DAX no recibe parámetros. Toma el año y el mes
  del Calendario; la fila de comprobaciones de agosto de 2026 usa `CALCULATE([Coste de subactividad €], Calendario[anio] =
  2026, Calendario[mes] = 8)`. Sin año ni mes elegidos da los 46 meses.
- Regla: reglas 1.24, apartado 6. La capacidad normal son las toneladas presupuestadas de cada mes, que ya llevan la
  parada de agosto (decisión 52).
- Cuadre: Python 2.106.634,824743607 en los 46 meses; 569.770,44, 609.659,40, 429.217,09 y 497.987,89 de 2023 a 2026;
  agosto, de 256.860,69 en 2023 a 134.643,69 en 2026. Diferencia de 4,7e-10 como mucho.

**Meses sin toneladas presupuestadas**
- Carpeta: 02 Tácticas\Pregunta 6 · coste por tonelada.
- Etiqueta: «Cifra «meses de un principal sin toneladas presupuestadas, fuera de la subactividad». Parejas de centro
  principal y mes cerrado sin toneladas_presupuestadas o con cero, que la medida 'Coste de subactividad €' deja fuera.
  Reglas 1.24».
- Regla: reglas 1.24. Da cero: todos los meses de los cuatro principales tienen toneladas presupuestadas.
- Cuadre: Python 0; diferencia 0.

### Pregunta 7 · proyectos

**Previsión a terminación P1 €, P2 € y P3 €**
- Carpeta: 01 Estratégicas\Pregunta 7 · proyectos.
- Etiqueta: «Cifra «previsión a terminación de P1». Por cada elemento de dim_proyecto de tipo inversión del proyecto P1,
  si está completo, su real (no admite costes nuevos); si no, lo mayor entre su presupuesto y el real de hechos_partidas
  sin origen liquidación más su comprometido; suma de los elementos. Reglas 6 (1.14, CP-009), D9». Igual para P2 y P3.
- Fórmula:
  ```
  SUMX(FILTER(ALL(dim_proyecto), dim_proyecto[tipo] = "inversión" && dim_proyecto[proyecto] = "P1"),
      VAR e = dim_proyecto[elemento_pep]
      VAR r = SUMX(FILTER(ALL(hechos_partidas), hechos_partidas[elemento_pep] = e && hechos_partidas[origen] <> "liquidacion"), hechos_partidas[importe])
      VAR c = SUMX(FILTER(ALL(hechos_pedidos), hechos_pedidos[elemento_pep] = e && hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido]), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido])
      RETURN IF(dim_proyecto[estado] = "completo", r, MAX(dim_proyecto[presupuesto], r + c)))
  ```
- Regla: reglas, apartado 6, «Previsión a terminación» (1.14: un proyecto completo acaba en su real); D9. Las obras
  solares no entran.
- Cuadre: Python 1.520.644, 2.750.000 y 1.800.000; diferencia 0. P1 está completo y acaba 79.356 € por debajo de lo
  aprobado (F); con la regla anterior eran 1.600.000.

**Proyectos por encima de lo aprobado**
- Carpeta: 01 Estratégicas\Pregunta 7 · proyectos.
- Etiqueta: «Cifra «proyectos que acaban por encima de lo aprobado (D)». Cuenta los proyectos de inversión cuya previsión a
  terminación (un elemento completo acaba en su real) supera en 0,005 o más su importe_aprobado: desfavorables (D). Reglas 6, D9».
- Fórmula: la anterior (con su `IF` de proyecto completo) por proyecto, con `MAXX(..., dim_proyecto[importe_aprobado])` como techo, y
  `COUNTROWS(FILTER(t, [_prev] - [_ap] >= 0.005))`.
- Regla: reglas, apartado 6 (F o D) y D9.
- Cuadre: Python 1; diferencia 0.

### Pregunta 8 · inversión y fotovoltaica

**VAN al 8,20 % €**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiqueta: «Cifra «valor actual neto al 8,20 %». Suma hechos_flujos_proyecto[flujo] ÷ 1,082 elevado al año, de los años 0
  a 10. D6, tasa del 8,20 %».
- Fórmula: `SUMX(ALL(hechos_flujos_proyecto), CONVERT(hechos_flujos_proyecto[flujo], DOUBLE) / POWER(1 + 0.082, VALUE(hechos_flujos_proyecto[anio])))`
- Regla: D6.
- Cuadre: Python 324.173,1386389488; diferencia 3,5e-10.

**VAN a la tasa seleccionada €**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiqueta: «Cifra «sensibilidad del valor actual neto a cada tasa». Suma hechos_flujos_proyecto[flujo] ÷ (1 + tasa)
  elevado al año, de los años 0 a 10, con la tasa de sensibilidad_tasas[tasa] elegida en el contexto. Sin tasa elegida, usa
  la de D6, 8,20 %. D6, reglas 1.18».
- Fórmula:
  ```
  VAR r = IF(HASONEVALUE(sensibilidad_tasas[tasa]), VALUES(sensibilidad_tasas[tasa]), 0.082)
  RETURN SUMX(ALL(hechos_flujos_proyecto), CONVERT(hechos_flujos_proyecto[flujo], DOUBLE) / POWER(1 + r, VALUE(hechos_flujos_proyecto[anio])))
  ```
- Por qué una medida con la tasa como parámetro y no diez medidas: una medida de DAX no recibe parámetros. La tabla
  `sensibilidad_tasas` (calculada, sin relaciones, con `DATATABLE`) lleva las diez tasas de D6: 6, 7, 8, 8,20, 9, 10, 11, 12,
  13 y 14 %. Puesta en una tabla visual con la medida, da la tabla de sensibilidad entera; la fila de comprobaciones de
  cada tasa usa `CALCULATE([VAN a la tasa seleccionada €], sensibilidad_tasas[tasa] = 0.06)`.
- Regla: D6 y reglas 1.18.
- Cuadre: Python, de 555.875,7491143016 al 6 % a −142.338,6277809068 al 14 %; en la tasa interna, cerca de cero:
  −1.315,84 al 12 %. Al 8,20 % da 324.173,1386389488. Diferencia de 2,3e-11 como mucho.

**VAN del escenario seleccionado €**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiqueta: «Cifras «valor actual neto al 8,20 % con …», una por fila de escenarios_inversion. Suma
  hechos_flujos_proyecto[flujo] por el factor de la inversión en el año 0 y por el de los ahorros en los demás, ÷ 1,082
  elevado al año. Sin escenario elegido, los dos factores valen 1 y da el valor actual neto al 8,20 %. D6, reglas 1.24».
- Fórmula:
  ```
  VAR fi = IF(HASONEVALUE(escenarios_inversion[orden]), MAX(escenarios_inversion[factor_inversion]), 1.0)
  VAR fa = IF(HASONEVALUE(escenarios_inversion[orden]), MAX(escenarios_inversion[factor_ahorros]), 1.0)
  RETURN SUMX(ALL(hechos_flujos_proyecto), VAR n = VALUE(hechos_flujos_proyecto[anio]) RETURN CONVERT(hechos_flujos_proyecto[flujo], DOUBLE) * IF(n = 0, fi, fa) / POWER(1 + 0.082, n))
  ```
- La tabla `escenarios_inversion` (calculada, sin relaciones, con `DATATABLE`) lleva los tres escenarios de D6: la
  inversión un 14,6 % más alta (factor 1,146 en el año 0), los ahorros un 10 % más bajos (0,9 en los años 1 a 10) y los
  dos a la vez. La fila de comprobaciones de cada uno usa `CALCULATE([VAN del escenario seleccionado €],
  escenarios_inversion[orden] = 1)`.
- Regla: D6 y reglas 1.24.
- Cuadre: Python 61.373,13863894905, 111.755,82477505412 y −151.044,17522494562; diferencia de 3,2e-10 como mucho.

**% TIR**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiqueta: «Cifra «tasa interna de rentabilidad». Tasa que anula la suma de hechos_flujos_proyecto[flujo] ÷ (1 + tasa)
  elevado al año, hallada con nueve pasos de Newton desde el 10 %. Va en tanto por uno. D6. Como en Python, solo se
  calcula con un único cambio de signo en los flujos; si los nueve pasos no dejan el VAN a menos de medio céntimo y la tasa
  quieta, o el cálculo se dispara, sale en blanco y no da una tasa falsa».
- Fórmula: L6. Formato `0.00%`: el valor es un tanto por uno y se enseña como porcentaje.
- Regla: D6. DAX no tiene una función de tasa interna para flujos anuales e XIRR cuenta días y no años.
- Cuadre: Python 0,11982509832973276; diferencia 1,9e-16. Probada el 02/12/2026 con flujos escritos en la consulta: dos
  cambios de signo, ningún cambio y un caso que no llega en nueve pasos salen en blanco. Tres casos de tasa conocida dan
  10 %, 7,71 % y 25,89 %.

**Plazo sin descontar años** y **Plazo descontado años**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiquetas: «Cifra «plazo de recuperación sin descontar». Años hasta que la suma acumulada de
  hechos_flujos_proyecto[flujo] deja de ser negativa, con interpolación lineal dentro del año. D6» · el descontado divide
  cada flujo entre 1,082 elevado al año.
- Fórmula: L6.
- Regla: D6. Se dicen por separado, como pide «Lo esperable».
- Cuadre: Python 5,7407407407407405 y 7,975860618837497; diferencia 0 y −1,8e-15.

**Suma de flujos sin descontar €**
- Carpeta: 01 Estratégicas\Pregunta 8 · inversión.
- Etiqueta: «Cifra «suma de los flujos sin descontar (no es el VAN)». Suma hechos_flujos_proyecto[flujo] de los años 0 a 10
  sin descontar. Es el caso en rojo de la pregunta, no el VAN».
- Fórmula: `SUMX(ALL(hechos_flujos_proyecto), hechos_flujos_proyecto[flujo])`
- Regla: planteamientos, caso en rojo de la pregunta 8.
- Cuadre: Python 1.420.000; diferencia 0.

**kWh por tonelada abr a oct 2025**, **kWh por tonelada abr a oct 2026** y **% Variación kWh por tonelada**
- Carpeta: 02 Tácticas\Pregunta 8 · fotovoltaica.
- Etiquetas: «Cifra «kWh comprados por tonelada, abril a octubre de 2025». Suma hechos_energia[kwh] de abril a octubre de
  2025 ÷ suma hechos_actividad[cantidad] de TRIT con medida toneladas_tratadas en los mismos meses. Reglas 7, la
  fotovoltaica» · lo mismo en 2026 · «Cifra «variación de los kWh por tonelada». 100 × (kWh por tonelada de 2026 − el de 2025)
  ÷ el de 2025, abril a octubre. Menos kWh por tonelada es F».
- Fórmula:
  ```
  VAR kwh = SUMX(FILTER(ALL(hechos_energia), YEAR(hechos_energia[mes]) = 2025 && MONTH(hechos_energia[mes]) >= 4 && MONTH(hechos_energia[mes]) <= 10), hechos_energia[kwh])
  VAR ton = SUMX(FILTER(ALL(hechos_actividad), hechos_actividad[centro_coste] = "TRIT" && hechos_actividad[medida] = "toneladas_tratadas" && YEAR(hechos_actividad[mes]) = 2025 && MONTH(hechos_actividad[mes]) >= 4 && MONTH(hechos_actividad[mes]) <= 10), hechos_actividad[cantidad])
  RETURN DIVIDE(kwh, ton)
  ```
  La variación calcula las dos razones como variables y devuelve `100 * (d - a) / a`.
- Regla: reglas, apartado 7, «La fotovoltaica de la planta» (CP-001). Es una revisión adelantada.
- Cuadre: Python 24,929706148318534, 21,925610608076195 y −12,050264541304912; diferencia 0 en las tres.

### Pregunta 9 · inmovilizado

**Meses que cuadran**
- Carpeta: 03 Operativas\Pregunta 9 · inmovilizado.
- Etiqueta: «Cifra «meses que cuadran al céntimo». Cuenta los meses de hechos_balance_inmovilizado cuyo bruto,
  amortización acumulada e inmovilizado en curso coinciden, con menos de medio céntimo, con los activos vivos de
  dim_activo, su última acumulada y la cuenta 232 de hechos_partidas. Reglas 7, el cuadre del inmovilizado».
- Fórmula: L7.
- Regla: reglas, apartado 7, «El cuadre del inmovilizado».
- Cuadre: Python 46; diferencia 0.

**Altas del año** y **Bajas del año**
- Carpeta: 03 Operativas\Pregunta 9 · inmovilizado.
- Etiquetas: «Cifra «altas de 2026». Cuenta los activos de dim_activo, sin el inmovilizado en curso (cuenta 232), con
  fecha_alta entre el 01/01/2026 y el 31/10/2026. Reglas 7, el cuadre del inmovilizado» · lo mismo con fecha_baja.
- Fórmula: `COUNTROWS(FILTER(ALL(dim_activo), dim_activo[cuenta] <> "232" && NOT ISBLANK(dim_activo[fecha_alta]) && dim_activo[fecha_alta] >= DATE(_ac, 1, 1) && dim_activo[fecha_alta] <= _fc))`; la de bajas usa `fecha_baja`.
- Regla: reglas, apartado 7.
- Cuadre: Python 4 y 3; diferencia 0.

### Pregunta 10 · amortización

**Parejas activo y mes sin cuadrar**
- Carpeta: 03 Operativas\Pregunta 10 · amortización.
- Etiqueta: «Cifra «parejas de activo y mes en que registro y extracto no coinciden». Cuenta las parejas con diferencia de
  medio céntimo o más entre hechos_amortizacion_contable[dotacion] y las partidas de la 681 de origen amortización, con el
  activo de su contrapartida de la 281 en el mismo documento. D11».
- Fórmula: L8.
- Regla: D11. En Python el valor es el recuento de D11 rehecha frente al registro, con el mismo resultado.
- Cuadre: Python 0; diferencia 0. Las dos listas tienen 1.844 filas cada una y ninguna sin activo.

**Ajuste del impuesto 2023 a 2025 €**
- Carpeta: 03 Operativas\Pregunta 10 · amortización.
- Etiqueta: «Cifra «ajuste del impuesto de 2023 a 2025 (fiscal − contable)». Suma hechos_amortizacion_fiscal[dotacion] de
  2023 a 2025 menos hechos_amortizacion_contable[dotacion] de esos años, en base y sin cuota. Reglas 6, ajuste del impuesto».
- Fórmula: `SUMX(FILTER(ALL(hechos_amortizacion_fiscal), hechos_amortizacion_fiscal[anio] >= 2023 && hechos_amortizacion_fiscal[anio] <= 2025), hechos_amortizacion_fiscal[dotacion]) - SUMX(FILTER(ALL(hechos_amortizacion_contable), YEAR(hechos_amortizacion_contable[mes]) >= 2023 && YEAR(hechos_amortizacion_contable[mes]) <= 2025), hechos_amortizacion_contable[dotacion])`
- Regla: reglas, apartado 6.
- Cómo se lee: el signo negativo no es una deducción. La amortización fiscal es menor que la contable, así que la base
  imponible de 2023 a 2025 aumenta en 380.271,75 €.
- Cuadre: Python −380.271,75; diferencia −1,2e-10.

**Activo-años fiscal sin tabla**
- Carpeta: 03 Operativas\Pregunta 10 · amortización.
- Etiqueta: «Cifra «activo-años de la fiscal que no siguen la tabla (D11)». Rehace D11 por activo y año con una sola
  lectura: el mes de baja cuenta como mes de uso, en la contable y en la fiscal (cuota contable, tope fiscal con el
  coeficiente máximo) y cuenta los que difieren de hechos_amortizacion_fiscal en medio céntimo o más. D11, reglas 1.19,
  CP-006».
- Fórmula: L9.
- Regla: D11 (1.19). Antes eran dos medidas, una por cada lectura del mes de baja; queda la que cuenta el mes de baja.
- Cuadre: Python 0; diferencia 0.

### Pregunta 11 · obras

**Obras terminadas**
- Carpeta: 02 Tácticas\Pregunta 11 · obras.
- Etiqueta: «Cifra «obras terminadas». Cuenta las filas de hechos_obras con fecha_fin a 31/10/2026 o antes. Reglas 6, solo
  las obras terminadas».
- Fórmula: `COUNTROWS(FILTER(ALL(hechos_obras), NOT ISBLANK(hechos_obras[fecha_fin]) && hechos_obras[fecha_fin] <= _fc))`
- Regla: reglas, apartados 5 y 6. Una obra sin terminar no tiene horas ni margen.
- Cuadre: Python 558; diferencia 0.

**Margen directo €** y **% Margen directo**
- Carpeta: 02 Tácticas\Pregunta 11 · obras.
- Etiquetas: «Cifra «margen directo de la división». Suma importe − horas_reales × 22,58 − coste_materiales de las obras de
  hechos_obras con fecha_fin a 31/10/2026 o antes. Reglas 6, margen directo» · «Cifra «margen directo sobre el importe».
  Margen directo ÷ suma de hechos_obras[importe] de las obras terminadas, por 100, con los totales».
- Fórmula: `SUMX(obras terminadas, CONVERT(importe, DOUBLE) - horas_reales * 22.58 - CONVERT(coste_materiales, DOUBLE))`; el porcentaje es
  `100 * DIVIDE(margen, importe)` con las dos sumas como variables.
- Regla: reglas, apartado 6. Los gastos generales de la división no entran.
- Cuadre: Python 1.824.293,30 y 48,38204649515035; diferencia 4,7e-10 y 2,1e-14.

**% Horas de más** y **Obras en revisión**
- Carpeta: 02 Tácticas\Pregunta 11 · obras.
- Etiquetas: «Cifra «horas de más con los totales». Suma horas_reales ÷ suma horas_presupuestadas de hechos_obras terminadas,
  menos 1, por 100. Positivo es D. Reglas 6, F o D» · «Cifra «obras en revisión (más del 10 % de horas de más)». Cuenta las
  obras terminadas de hechos_obras con horas_reales ÷ horas_presupuestadas − 1 mayor que 0,10. Ficha, indicadores».
- Fórmula: `100 * (DIVIDE(SUMX(t, horas_reales), SUMX(t, horas_presupuestadas)) - 1)` y
  `COUNTROWS(FILTER(obras terminadas, DIVIDE(horas_reales, horas_presupuestadas) - 1 > 0.1))`.
- Regla: reglas, apartado 6 (F o D); ficha, indicadores.
- Cuadre: Python 10,07757299122838 y 320; diferencia 0.

**Descuento €** y **Mano de obra €**
- Carpeta: 02 Tácticas\Pregunta 11 · obras.
- Etiquetas: «Cifra «margen que se va en el descuento». Suma precio_kw × kw − importe de las obras terminadas de
  hechos_obras. Reglas 6, importe de una obra» · «Cifra «mano de obra». Suma hechos_obras[horas_reales] × 22,58 de las obras
  terminadas. Reglas 6, mano de obra de una obra».
- Fórmula: `SUMX(obras terminadas, precio_kw * kw - CONVERT(importe, DOUBLE))` y `SUMX(obras terminadas, horas_reales * 22.58)`.
- Regla: reglas, apartado 6.
- Cuadre: Python 112.538,3329 y 517.533,60; diferencia 1,5e-11 y 1,2e-10.

### Cifra que mide valor

**% Sobrecoste avisado**, **Sobrecoste con pedidos €**, **Sobrecoste avisado €** y **Sobrecoste sin pedidos €**
- Carpeta: 01 Estratégicas\Cifra que mide valor.
- Etiquetas: «Cifra «cifra que mide valor de 2026». Sobrecoste avisado ÷ sobrecoste de los centros de la planta con
  pedidos, por 100, de enero a octubre de 2026. El pedido avisado es el de hechos_partidas[avisado] verdadero. D17» ·
  «Cifra «sobrecoste de los centros con pedidos de 2026». Suma, en los centros de la planta con partidas de pedido, la
  desviación real − presupuesto de enero a octubre de 2026 cuando es positiva. D17» · «Cifra «sobrecoste avisado de 2026».
  Suma, en los centros con pedidos, el sobrecoste por la parte avisada: importe de hechos_partidas con avisado verdadero ÷
  importe de sus partidas de pedido. D17» · «Cifra «sobrecoste sin pedidos de 2026». Suma el sobrecoste de los centros de la
  planta sin partidas de pedido en enero a octubre de 2026: contratos, nóminas, seguros y amortización. No entra en la
  cifra y se da aparte. D17».
- Fórmula: L10. Cambia solo el `RETURN`.
- Regla: D17. Un centro sin pedidos no entra en la cifra, que no puede verlo.
- Cuadre: Python 38,938525316367404, 394.487,19, 153.607,49434797635 y 71.144,98; diferencia 0, 5,8e-11, 2,9e-11 y 1,3e-10.

**% Falsas alarmas**
- Carpeta: 01 Estratégicas\Cifra que mide valor.
- Etiqueta: «Cifra «falsas alarmas de 2026». Real de los pedidos avisados (hechos_partidas[avisado] verdadero) de los
  centros de la planta sin sobrecoste de enero a octubre de 2026 ÷ real de todos los pedidos avisados de los centros de la
  planta, por 100. Va al lado de la cifra que mide valor. D17, reglas 1.16, CP-011».
- Fórmula: L10 con `_des` y `_av` por centro; `den = SUMX(t, [_av])`, `num = SUMX(FILTER(t, MAX([_des], 0) < 0.005), [_av])`
  y `RETURN 100 * DIVIDE(num, den)`.
- Regla: D17 (1.16). Un centro está sin sobrecoste si su desviación acumulada del año es menor de medio céntimo.
- Cuadre: Python 4,536279739582917; diferencia 0. Son los pedidos avisados de molienda y flotación, 46.290,36 €, entre
  los 1.020.447,65 € avisados en toda la planta.

**Desviación neta planta €**
- Carpeta: 01 Estratégicas\Cifra que mide valor.
- Etiqueta: «Cifra «desviación neta de la planta de 2026». Suma real_presupuesto_mes[real] − [presupuesto] de enero a octubre
  de 2026 en los centros de la planta, sin la división solar. Negativa es F. Reglas 6, F o D».
- Fórmula: `SUMX(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac && (real_presupuesto_mes[mes] <= _mc) && real_presupuesto_mes[clase_centro] <> "division_solar"), real_presupuesto_mes[real] - real_presupuesto_mes[presupuesto])`
- Regla: reglas, apartado 6 (F o D).
- Cuadre: Python −261.343,48; diferencia 2,0e-10.

### Paquete mensual

Las 28 medidas de la carpeta `04 Paquete mensual` alimentan las cinco páginas del informe de Power BI. Responden a los
filtros de año y de centro de coste, salvo las del disponible, que son a 31/10/2026. Cuadran con un cálculo de pandas
sobre `data/processed/` en el mismo corte que usa cada página.

**Real €**, **Presupuesto €**, **Desviación €** y **% Desviación**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. Suma real_presupuesto_mes[real] de las filas con mes_cerrado verdadero que dejan pasar
  los filtros (año, centro, cuenta, mes)» · «Paquete mensual. Suma real_presupuesto_mes[presupuesto] de las mismas filas que
  'Real €': solo meses cerrados, para comparar lo mismo con lo mismo» · «Paquete mensual. Real menos presupuesto de los meses
  cerrados: positiva es desfavorable (D), negativa es favorable (F)» · «Paquete mensual. Desviación sobre el valor absoluto
  del presupuesto de los meses cerrados».
- Fórmula: `SUMX(FILTER(real_presupuesto_mes, (real_presupuesto_mes[mes] <= _mc)), real_presupuesto_mes[real])`; la misma
  con `[presupuesto]`; `[Real €] - [Presupuesto €]`; `DIVIDE([Desviación €], ABS([Presupuesto €]))`.
- Regla: reglas, apartado 6 (F o D).
- Cuadre: los diez meses cerrados de 2026 coinciden uno a uno al céntimo. En el año suman 14.771.621,34 € de real y
  15.028.093,21 € de presupuesto. La desviación del año es −256.471,87 €, con diferencia 0. El porcentaje del año,
  −0,017066161782210557, difiere en 3e-18.

**Comprometido €**, **Disponible €**, **Presupuesto anual €** y **Aviso del disponible**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. Importe pedido menos recibido de los pedidos abiertos con centro de coste, a 31/10/2026.
  No depende del año ni del mes elegidos: el comprometido es el de la fecha de corte. Un centro sin pedidos abiertos da 0.
  Reglas 6, Disponible» · «Paquete
  mensual. Presupuesto de los doce meses de 2026 menos el comprometido menos el real de enero a octubre, del centro o
  centros elegidos. Con todos los centros da 'Disponible diez centros €'. No depende del año ni del mes elegidos. Reglas 6,
  Disponible» · «Paquete mensual. Presupuesto de los doce meses de 2026 del centro o centros elegidos. Es el primer
  término del disponible y la base del aviso del 5 %» · «Paquete mensual. Para un solo centro; en blanco en la fila sin centro de los hechos que no van a ninguno:
  «Negativo» si su disponible es de −0,005 € o menos; «Menos del 5 % del anual» si queda por debajo del 5 % de su
  presupuesto de 2026; si no, «Sin aviso». Políticas, apartado 4».
- Fórmula:
  ```
  'Comprometido €' =
  VAR v = CALCULATE(SUMX(FILTER(hechos_pedidos, NOT ISBLANK(hechos_pedidos[centro_coste]) && hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido]), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido]), REMOVEFILTERS(Calendario))
  RETURN IF(ISBLANK(v) && NOT ISBLANK(SELECTEDVALUE(dim_centro_coste[centro_coste])), 0, v)
  'Disponible €' =
  VAR presMenosReal = CALCULATE(SUMX(FILTER(real_presupuesto_mes, YEAR(real_presupuesto_mes[mes]) = _ac), real_presupuesto_mes[presupuesto] - IF(real_presupuesto_mes[mes] <= _mc, real_presupuesto_mes[real])), REMOVEFILTERS(Calendario))
  RETURN presMenosReal - [Comprometido €]
  'Presupuesto anual €' = CALCULATE(SUMX(FILTER(real_presupuesto_mes, YEAR(real_presupuesto_mes[mes]) = _ac), real_presupuesto_mes[presupuesto]), REMOVEFILTERS(Calendario))
  'Aviso del disponible' =
  IF(NOT ISBLANK(SELECTEDVALUE(dim_centro_coste[centro_coste])),
      VAR d = [Disponible €]
      VAR a = [Presupuesto anual €]
      RETURN IF(d <= -0.005, "Negativo", IF(d < 5 / 100 * a, "Menos del 5 % del anual", "Sin aviso")))
  ```
- Regla: reglas, apartado 6, «Disponible»; políticas, apartado 4.
- Cuadre: los diez centros coinciden al céntimo con la tabla por centro de la pregunta 4 en el comprometido, el
  disponible y el aviso. Sin filtro dan 331.094,10 €, 3.083.308,37 € y 18.186.023,81 €. Mantenimiento sale en «Negativo» y
  los otros nueve en «Sin aviso», como el 1 y el 1 de las medidas de la pregunta 4. La primera versión del
  aviso usaba `HASONEVALUE` y ponía «Sin aviso» en la fila sin centro; se cambió por un `SELECTEDVALUE` que no esté en blanco.
  El comprometido de un centro sin pedidos abiertos salía en blanco en la tabla del disponible; ahora da 0.

**Desviaciones sobre el umbral**, **Desviaciones sobre el umbral D**, **Desviaciones sobre el umbral F** y **Desviación sobre el umbral €**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. Cuenta las filas de centro, cuenta y mes cerrado con presupuesto cuya desviación pasa a
  la vez del 5 % y de 5.000 €, dentro de los filtros. Con todos los años da 'Filas sobre el umbral'. D1» · «Paquete mensual.
  Las desviaciones sobre el umbral en que el real supera al presupuesto: desfavorables (D). D1» · «Paquete mensual. Las
  desviaciones sobre el umbral en que el real queda por debajo del presupuesto: favorables (F). D1» · «Paquete mensual. Real
  menos presupuesto solo de las filas que pasan el umbral; en blanco en las demás, para que la tabla de desviaciones enseñe
  solo esas. D1».
- Fórmula: la de 'Filas sobre el umbral' sin `ALL`, para que respete los filtros. Las de D y F añaden
  `real_presupuesto_mes[real] > real_presupuesto_mes[presupuesto]` o `<`. La del importe cambia `COUNTROWS` por un `SUMX` de
  real menos presupuesto sobre las mismas filas.
- Regla: D1.
- Cuadre: sin filtro dan 297, 96 y 201, como las tres medidas de la pregunta 5. En 2026 dan 84, 27 y 57; mes a mes, las
  mismas que pandas. La desviación de esas 84 filas suma −233.671,54 €, con diferencia 0.

**Previsión a terminación €** e **Importe aprobado €**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. La previsión a terminación de los proyectos de inversión elegidos, con la misma regla que
  'Previsión a terminación P1 €': un elemento completo acaba en su real; uno abierto, en lo mayor entre su presupuesto y su
  real sin liquidación más su comprometido. D9» · «Paquete mensual. El importe aprobado de cada proyecto de inversión
  elegido, una vez por proyecto: dim_proyecto lo repite en cada elemento. D9».
- Fórmula: la de 'Previsión a terminación P1 €' con `FILTER(dim_proyecto, dim_proyecto[tipo] = "inversión")` en lugar de
  `FILTER(ALL(dim_proyecto), …)`. El aprobado es
  `SUMX(VALUES(dim_proyecto[proyecto]), CALCULATE(MAX(dim_proyecto[importe_aprobado]), dim_proyecto[tipo] = "inversión"))`.
- Regla: D9.
- Cuadre: por proyecto dan 1.520.644, 2.750.000 y 1.800.000, iguales a las tres medidas de la pregunta 7. El aprobado es
  1.600.000, 2.400.000 y 1.800.000. Los proyectos de obras quedan en blanco.

**Coste por tonelada €**
- Carpeta: 04 Paquete mensual.
- Etiqueta: «Paquete mensual. Para un centro principal y un mes cerrado: su real más lo que recibe de cada auxiliar con
  la clave de ese mes, ÷ toneladas_reales del mes. La misma regla que 'Coste por tonelada TRIT del mes de cierre €', para cualquier
  centro principal y mes. En blanco para un auxiliar, un mes abierto o varios a la vez. D5».
- Fórmula:
  ```
  VAR c = SELECTEDVALUE(dim_centro_coste[centro_coste])
  VAR m = IF(HASONEVALUE(Calendario[inicio_mes]), VALUES(Calendario[inicio_mes]))
  VAR principal = LOOKUPVALUE(dim_centro_coste[clase_centro], dim_centro_coste[centro_coste], c) = "principal"
  VAR cerrado = LOOKUPVALUE(Calendario[mes_cerrado], Calendario[fecha], m)
  VAR propio = CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE)
  VAR recibido = SUMX(FILTER(ALL(claves_reparto), claves_reparto[mes] = m && claves_reparto[centro_receptor] = c),
      claves_reparto[porcentaje] * CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = claves_reparto[centro_emisor] && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE))
  VAR ton = MAXX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_reales])
  RETURN IF(ISBLANK(c) || ISBLANK(m) || NOT principal || NOT cerrado, BLANK(), DIVIDE(propio + recibido, ton))
  ```
- Regla: D5.
- Cuadre: las 40 cifras de 2026, cuatro centros principales por diez meses, coinciden con pandas a cuatro decimales. Las de
  octubre son iguales, sin diferencia, a las cuatro medidas de la pregunta 6.

**Presupuesto hasta el cierre €**, **Real hasta el cierre €** y **% Disponible sobre el anual**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. Presupuesto de enero a octubre de 2026 del centro o centros elegidos, el
  que se compara con el real. No depende del año ni del mes elegidos» · «Paquete mensual. Real de enero a
  octubre de 2026 del centro o centros elegidos. Es el tercer término del disponible. No depende del año ni del mes
  elegidos. Reglas 6, Disponible» · «Paquete mensual. El disponible sobre el presupuesto anual de 2026 del centro o centros
  elegidos. Por debajo del 5 % hay aviso. Políticas, apartado 4».
- Fórmula:
  ```
  'Presupuesto hasta el cierre €' = CALCULATE(SUMX(FILTER(real_presupuesto_mes, YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[mes] <= _mc), real_presupuesto_mes[presupuesto]), REMOVEFILTERS(Calendario))
  'Real hasta el cierre €' = la misma con real_presupuesto_mes[real]
  '% Disponible sobre el anual' = DIVIDE([Disponible €], [Presupuesto anual €])
  ```
- Regla: reglas, apartado 6, «Disponible»; políticas, apartado 4.
- Cuadre: los diez centros coinciden al céntimo con pandas. Sin filtro dan 15.028.093,21 € de presupuesto y
  14.771.621,34 € de real. El porcentaje va de −0,028231 en mantenimiento a 0,262230 en expedición, igual que pandas a seis
  decimales.

**Comprometido antiguo del pedido €**
- Carpeta: 04 Paquete mensual.
- Etiqueta: «Paquete mensual. Importe pedido menos recibido de los pedidos abiertos con fecha de pedido del 30/04/2026 o
  anterior, dentro de los filtros. Con todos los pedidos da 'Comprometido antiguos €'. D3».
- Fórmula: `SUMX(FILTER(hechos_pedidos, hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido] && hechos_pedidos[fecha_pedido] <= _fa), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido])`.
- Regla: D3.
- Cuadre: 26 pedidos que suman 962.470,92 €, igual que pandas. Es el 82,58 % del comprometido de todos los pedidos
  abiertos, 1.165.514,67 €.

**Previsión por encima de lo aprobado €**
- Carpeta: 04 Paquete mensual.
- Etiqueta: «Paquete mensual. Lo que la previsión a terminación pasa de lo aprobado en los proyectos de inversión
  elegidos, si pasa en medio céntimo o más; en blanco si no. D9».
- Fórmula:
  ```
  SUMX(VALUES(dim_proyecto[proyecto]),
      VAR d = [Previsión a terminación €] - [Importe aprobado €]
      RETURN IF(d >= 0.005, d))
  ```
- Regla: D9.
- Cuadre: 350.000 € en la ampliación de la flotación y en blanco en los otros dos proyectos, como pandas. La primera
  versión restaba la previsión y lo aprobado de todos los proyectos a la vez: en el total, los proyectos que quedan por
  debajo compensaban al que se pasa y daba 270.644 €. Ahora suma proyecto a proyecto.

**Desviación D sobre el umbral €**, **Desviación F sobre el umbral €** y **% Desviación sobre el umbral**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. La desviación sobre el umbral cuando es positiva, desfavorable (D); en blanco si no. Es
  la columna naranja de la tabla de desviaciones. D1» · «Paquete mensual. La desviación sobre el umbral cuando es negativa,
  favorable (F); en blanco si no. Es la columna azul de la tabla de desviaciones. D1» · «Paquete mensual. La desviación
  sobre el valor absoluto del presupuesto, solo en las filas que pasan el umbral; en blanco en las demás, para que la
  tabla de desviaciones no enseñe otras filas. D1».
- Fórmula:
  ```
  'Desviación D sobre el umbral €' =
  SUMX(real_presupuesto_mes,
      VAR d = CALCULATE([Desviación sobre el umbral €])
      RETURN IF(d > 0, d))
  'Desviación F sobre el umbral €' = la misma con d < 0
  '% Desviación sobre el umbral' = IF(NOT ISBLANK([Desviación sobre el umbral €]), [% Desviación])
  ```
- Regla: D1.
- Cuadre: en 2026 dan 768.680,98 € de desviación desfavorable y −1.002.352,52 € de favorable, igual que pandas. Juntas
  dan los −233.671,54 € de 'Desviación sobre el umbral €'. El porcentaje va de −0,417 a 1,396776, también igual. La
  primera versión de D y F miraba el signo del total: en una fila daba bien, pero en un total se compensaban y solo quedaba
  el neto. Ahora separan fila a fila; `real_presupuesto_mes` tiene 2.336 filas y ninguna clave repetida de centro, cuenta y
  mes.

**Color de la desviación** y **Color del aviso**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. El color de la barra de cada mes en el resumen: naranja si la desviación es positiva,
  desfavorable (D); azul si es negativa o cero, favorable (F)» · «Paquete mensual. El color de la barra de cada centro en
  el disponible: naranja si su aviso es «Negativo», ámbar si es «Menos del 5 % del anual», gris si no tiene aviso.
  Políticas, apartado 4».
- Fórmula: `IF([Desviación €] > 0, "#eb6834", "#2a78d6")`;
  `SWITCH([Aviso del disponible], "Negativo", "#eb6834", "Menos del 5 % del anual", "#eda100", "#898781")`.
- Regla: reglas, apartado 6 (F o D); políticas, apartado 4.
- Uso: la primera colorea las barras del resumen y la columna de porcentaje de la tabla de desviaciones, fila a fila.
  La segunda colorea las barras del disponible. No tienen cifra que cuadrar; se comprobó en cada página que el color sigue
  al signo o al aviso.

**Máximo del eje de las desviaciones** y **Máximo del eje del coste por tonelada**
- Carpeta: 04 Paquete mensual.
- Etiquetas: «Paquete mensual. El máximo del eje del gráfico de desviaciones por mes: el mayor número de desviaciones
  D o F de un mes, más un 25 %, para que la cifra de la columna más alta no se corte» · «Paquete mensual. El máximo del eje
  de los gráficos de coste por tonelada: el mayor coste de un mes del año elegido para ese centro, más un 15 %, para que la
  cifra del pico no se corte. Cambia con el año».
- Fórmula:
  `1.25 * MAXX(VALUES(Calendario[inicio_mes]), MAX([Desviaciones sobre el umbral D], [Desviaciones sobre el umbral F]))`;
  `1.15 * MAXX(VALUES(Calendario[inicio_mes]), [Coste por tonelada €])`.
- Uso: solo fijan el final del eje de valores. No tienen cifra que cuadrar.

**Coste por tonelada destacado €**
- Carpeta: 04 Paquete mensual.
- Etiqueta: «Paquete mensual. El coste por tonelada solo en el mes más barato, el más caro y el último mes cerrado del
  año elegido; en blanco en los demás. Lleva las cifras del gráfico para que no se amontonen diez. D5».
- Fórmula:
  ```
  VAR v = [Coste por tonelada €]
  VAR m = SELECTEDVALUE(Calendario[inicio_mes])
  VAR meses = FILTER(ADDCOLUMNS(CALCULATETABLE(VALUES(Calendario[inicio_mes]), ALLSELECTED(Calendario)), "_v", [Coste por tonelada €]), NOT ISBLANK([_v]))
  VAR maximo = MAXX(meses, [_v])
  VAR minimo = MINX(meses, [_v])
  VAR ultimo = MAXX(meses, Calendario[inicio_mes])
  RETURN IF(NOT ISBLANK(v) && (v = maximo || v = minimo || m = ultimo), v)
  ```
- Regla: D5.
- Cuadre: en 2026 marca 11 puntos, los mismos meses que pandas. Trituración: julio, agosto y octubre. Molienda: enero,
  agosto y octubre. Expedición: febrero, agosto y octubre. Flotación solo lleva dos, marzo y octubre, porque octubre es a
  la vez su mes más barato y el último.

### Textos de las páginas

Las 18 medidas de la carpeta `05 Textos de las páginas` escriben los títulos, las notas, los rótulos y los textos
alternativos del informe. Antes eran texto fijo con las conclusiones del cierre de octubre de 2026. Al cerrar noviembre
habrían seguido diciendo «de enero a octubre» y sus cifras. Cada una devuelve una frase que toma el periodo, la fecha y
las cifras del cierre de «Mes de cierre». Las cifras van en euros enteros y los recuentos de meses, en palabras.

Los títulos y las notas de cada página son cuadros de texto vacíos que muestran la medida en su título, que se parte en
varias líneas y no pinta marco. Los títulos de los gráficos y de las tablas, el subtítulo de los proyectos, el rótulo de
la tarjeta y los textos alternativos toman la medida en lugar del literal. Las dos primeras cabeceras de cifras de la tabla del
disponible dicen «Ppto. del año» y «Real hasta el cierre», sin meses.

| Medida | Dónde se ve | De qué sale |
|---|---|---|
| Texto periodo del año | dentro de otros textos: «enero a octubre de 2026» | Mes de cierre |
| Texto fecha de cierre | dentro de otros textos: «31/10/2026» | Mes de cierre |
| Título resumen del mes | título de la página 1 | Desviación neta planta € |
| Texto encabezado de las tarjetas | nota de las tarjetas de la página 1 | el periodo |
| Rótulo cierre previsto | rótulo y texto alternativo de la tarjeta del cierre previsto | el año del cierre |
| Título meses por debajo | título del gráfico de la página 1 | real y presupuesto por mes, en los diez centros |
| Título disponible | título de la página 2 | disponible por centro, con el comprometido de los pedidos abiertos |
| Texto nota del disponible | nota de la página 2 | la fecha y el periodo |
| Texto alternativo del disponible | texto alternativo del gráfico de la página 2 | la fecha |
| Texto alternativo de la tabla del disponible | texto alternativo de la tabla de la página 2 | el periodo |
| Título desviaciones del año | título de la página 3 | las desviaciones sobre el umbral de D1 del año |
| Título favorables y desfavorables por mes | título del gráfico de la página 3 | los meses en que pasan el umbral más favorables que desfavorables |
| Título pedidos y proyectos | título de la página 4 | Pedidos antiguos y Previsión por encima de lo aprobado € |
| Texto nota de los pedidos | nota de la página 4 | la fecha y el límite del pedido antiguo (D3) |
| Subtítulo de los proyectos | subtítulo del gráfico de proyectos | lo aprobado y la previsión a terminación |
| Título tabla de pedidos antiguos | título de la tabla de la página 4 | Pedidos antiguos |
| Título coste por tonelada | título de la página 5 | el coste por tonelada de los centros principales en el último mes y en el más caro |
| Texto nota de los cuadres | nota de los cuadres de la página 5 | los meses del balance del inmovilizado hasta el cierre |

La fórmula de cada una está en el modelo, con su descripción.

- **Cuadre con el cierre de octubre.** Las 16 que sustituyen un texto que ya estaba en las páginas dan, carácter a
  carácter (`EXACT`), el texto que había. La consulta de control con un texto cambiado sale en falso.
- **Cuadre con otro cierre.** Con «Mes de cierre» cambiada en memoria a septiembre de 2026, los textos llevan el periodo,
  la fecha y las cifras que Python calcula para ese cierre. Por ejemplo, «La planta gasta 187.615 € menos de lo
  presupuestado de enero a septiembre de 2026» y «Las favorables pasan el umbral más que las desfavorables en ocho de
  los nueve meses». Lo comprueba `tests/probar_powerbi_otro_cierre.py`. Con los textos de octubre fallan 13 de sus 14
  casos; el que pasa es el número de centros en negativo, que es cinco en los dos cierres.
- **Ningún texto fijo con el cierre.** `tests/probar_powerbi_textos.py` lee las páginas y para si un texto escrito lleva
  un mes, un año, una fecha o una cifra de tres dígitos o más. También para si una página nombra una medida que no está
  en el modelo. Sobre las páginas anteriores al cambio encuentra 17 textos. El umbral de D1 («5 % del presupuesto y
  5.000 €») se queda escrito porque lo fija una regla y no cambia con el cierre.

## Fórmulas largas

**L1 · Presupuesto del año siguiente diez centros €**
```
VAR R = ALL(real_presupuesto_mes)
VAR tm = ADDCOLUMNS(
    SUMMARIZE(FILTER(R, NOT ISBLANK(real_presupuesto_mes[medida_actividad])), real_presupuesto_mes[centro_coste], real_presupuesto_mes[mes], real_presupuesto_mes[mes_cerrado]),
    "_tr", VAR c = real_presupuesto_mes[centro_coste] VAR m = real_presupuesto_mes[mes] RETURN MAXX(FILTER(R, real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_reales]),
    "_tp", VAR c = real_presupuesto_mes[centro_coste] VAR m = real_presupuesto_mes[mes] RETURN MAXX(FILTER(R, real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_presupuestadas]))
VAR tritReal = SUMX(FILTER(tm, real_presupuesto_mes[centro_coste] = "TRIT" && YEAR(real_presupuesto_mes[mes]) >= 2023 && YEAR(real_presupuesto_mes[mes]) <= 2025 && (real_presupuesto_mes[mes] <= _mc)), [_tr])
VAR fac = ADDCOLUMNS(DISTINCT(SELECTCOLUMNS(tm, "c", real_presupuesto_mes[centro_coste])), "_f",
    VAR cc = [c]
    VAR rend = DIVIDE(SUMX(FILTER(tm, real_presupuesto_mes[centro_coste] = cc && YEAR(real_presupuesto_mes[mes]) >= 2023 && YEAR(real_presupuesto_mes[mes]) <= 2025 && (real_presupuesto_mes[mes] <= _mc)), [_tr]), tritReal)
    VAR tcierre = SUMX(FILTER(tm, real_presupuesto_mes[centro_coste] = cc && YEAR(real_presupuesto_mes[mes]) = _ac), IF((real_presupuesto_mes[mes] <= _mc), [_tr], [_tp]))
    RETURN 1200000 * rend / tcierre)
VAR combos0 = ADDCOLUMNS(
    SUMMARIZE(FILTER(R, YEAR(real_presupuesto_mes[mes]) = _ac), real_presupuesto_mes[centro_coste], real_presupuesto_mes[cuenta], real_presupuesto_mes[flexibiliza], real_presupuesto_mes[medida_actividad]),
    "_cierre", VAR c = real_presupuesto_mes[centro_coste] VAR k = real_presupuesto_mes[cuenta] RETURN SUMX(FILTER(R, YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[cuenta] = k), IF((real_presupuesto_mes[mes] <= _mc), real_presupuesto_mes[real], real_presupuesto_mes[presupuesto])),
    "_pres", VAR c = real_presupuesto_mes[centro_coste] VAR k = real_presupuesto_mes[cuenta] RETURN SUMX(FILTER(R, YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[cuenta] = k), real_presupuesto_mes[presupuesto]))
VAR combos = FILTER(combos0, NOT (ISBLANK([_pres]) || [_pres] = 0))
RETURN SUMX(combos, VAR cc = real_presupuesto_mes[centro_coste] RETURN CONVERT([_cierre], DOUBLE) * IF(real_presupuesto_mes[flexibiliza] && NOT ISBLANK(real_presupuesto_mes[medida_actividad]), MAXX(FILTER(fac, [c] = cc), [_f]), 1.0))
```

**L2 · base de las tres de D10**
```
VAR cg = SELECTCOLUMNS(FILTER(ALL(dim_cuenta), dim_cuenta[naturaleza] = "gasto"), "cu", dim_cuenta[cuenta])
VAR g0 = ADDCOLUMNS(FILTER(ALL(hechos_partidas), NOT ISBLANK(hechos_partidas[centro_coste]) && hechos_partidas[cuenta] IN cg), "_anio", YEAR(hechos_partidas[mes]))
VAR g = SELECTCOLUMNS(GROUPBY(g0, [_anio], hechos_partidas[centro_coste], hechos_partidas[cuenta], "_n", COUNTX(CURRENTGROUP(), 1), "_imp", SUMX(CURRENTGROUP(), hechos_partidas[importe])), "ga", [_anio], "gc", hechos_partidas[centro_coste], "gk", hechos_partidas[cuenta], "gn", [_n], "gi", [_imp])
VAR sin = FILTER(g, SUMX(FILTER(ALL(hechos_presupuesto), YEAR(hechos_presupuesto[mes]) = [ga] && hechos_presupuesto[centro_coste] = [gc] && hechos_presupuesto[cuenta] = [gk]), hechos_presupuesto[importe]) = 0)
RETURN SUMX(sin, [gn])
```

**L3 · disponible por centro (las dos de recuento)**
```
VAR t = ADDCOLUMNS(DISTINCT(SELECTCOLUMNS(FILTER(ALL(dim_centro_coste), NOT ISBLANK(dim_centro_coste[centro_coste])), "c", dim_centro_coste[centro_coste])), "_d",
    VAR cv = [c]
    RETURN SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = cv && YEAR(real_presupuesto_mes[mes]) = _ac), real_presupuesto_mes[presupuesto])
        - SUMX(FILTER(ALL(hechos_pedidos), hechos_pedidos[centro_coste] = cv && hechos_pedidos[importe_recibido] < hechos_pedidos[importe_pedido]), hechos_pedidos[importe_pedido] - hechos_pedidos[importe_recibido])
        - SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = cv && YEAR(real_presupuesto_mes[mes]) = _ac && real_presupuesto_mes[mes] <= _mc), real_presupuesto_mes[real]))
RETURN COUNTROWS(FILTER(t, [_d] <= -0.005))
```
La de aviso añade la columna `_a`, el presupuesto anual de 2026 del centro. Cuenta `[_d] < 0 || [_d] < 5 / 100 * [_a]`.

**L4 · reactivos y bolas**
```
SUMX(
    FILTER(ALL(real_presupuesto_mes), (real_presupuesto_mes[mes] <= _mc) && real_presupuesto_mes[cuenta] = "602" && real_presupuesto_mes[flexibiliza] && real_presupuesto_mes[presupuesto] <> 0 && NOT ISBLANK(real_presupuesto_mes[toneladas_reales]) && NOT ISBLANK(real_presupuesto_mes[toneladas_presupuestadas])),
    VAR c = real_presupuesto_mes[centro_coste]
    VAR m = real_presupuesto_mes[mes]
    VAR p = CONVERT(real_presupuesto_mes[presupuesto], DOUBLE)
    VAR tr = real_presupuesto_mes[toneladas_reales]
    VAR tp = real_presupuesto_mes[toneladas_presupuestadas]
    VAR cons = FILTER(ALL(hechos_consumos), hechos_consumos[centro_coste] = c && hechos_consumos[mes] = m)
    VAR kilos = SUMX(cons, hechos_consumos[cantidad])
    VAR imp = CONVERT(SUMX(cons, hechos_consumos[importe]), DOUBLE)
    VAR pe = AVERAGEX(cons, hechos_consumos[precio_estandar])
    VAR actividad = p * tr / tp - p
    VAR precio = (imp / kilos - pe) * kilos
    VAR cantidad = (kilos - p / tp / pe * tr) * pe
    RETURN IF(COUNTROWS(cons) > 0, actividad + precio + cantidad))
```

**L5 · coste por tonelada de un principal (TRIT)**
```
VAR m = _mc
VAR propio = CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = "TRIT" && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE)
VAR recibido = SUMX(FILTER(ALL(claves_reparto), claves_reparto[mes] = m && claves_reparto[centro_receptor] = "TRIT"),
    claves_reparto[porcentaje] * CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = claves_reparto[centro_emisor] && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE))
VAR ton = MAXX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = "TRIT" && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_reales])
RETURN DIVIDE(propio + recibido, ton)
```

**L6 · tasa interna y plazos**

La tasa interna cuenta primero los cambios de signo de los flujos distintos de cero, como Python. Solo con uno encadena
nueve pasos de Newton: cada paso resta a la tasa anterior el valor de la suma de flujos descontados dividido por su
derivada. Si al final el VAN no queda a menos de medio céntimo con la tasa quieta, o un paso se dispara, sale en blanco:
```
VAR fl = ADDCOLUMNS(ALL(hechos_flujos_proyecto), "_n", VALUE(hechos_flujos_proyecto[anio]), "_f", CONVERT(hechos_flujos_proyecto[flujo], DOUBLE))
VAR nz = FILTER(fl, [_f] <> 0)
VAR cambios = COUNTROWS(FILTER(nz, VAR n = [_n] VAR s = SIGN([_f]) VAR ant = MAXX(FILTER(nz, [_n] < n), [_n]) RETURN NOT ISBLANK(ant) && SIGN(SUMX(FILTER(nz, [_n] = ant), [_f])) <> s))
RETURN IF(cambios = 1, IFERROR(
    VAR r0 = 0.1
    VAR r1 = r0 - SUMX(fl, [_f] / POWER(1 + r0, [_n])) / SUMX(fl, -[_n] * [_f] / POWER(1 + r0, [_n] + 1))
    … (r2 a r8 igual, cada una con la anterior)
    VAR r9 = r8 - SUMX(fl, [_f] / POWER(1 + r8, [_n])) / SUMX(fl, -[_n] * [_f] / POWER(1 + r8, [_n] + 1))
    VAR van9 = SUMX(fl, [_f] / POWER(1 + r9, [_n]))
    RETURN IF(ABS(van9) < 0.005 && ABS(r9 - r8) < 1E-9, r9),
    BLANK()))
```
Los plazos construyen la suma acumulada de los flujos (descontados en el segundo) y buscan el primer año con acumulado no
negativo:
```
VAR fl = ADDCOLUMNS(ALL(hechos_flujos_proyecto), "_n", VALUE(hechos_flujos_proyecto[anio]), "_f", CONVERT(hechos_flujos_proyecto[flujo], DOUBLE))
VAR fl2 = SELECTCOLUMNS(fl, "kk", [_n], "gg", [_f])
VAR t = ADDCOLUMNS(fl, "_acum", VAR n = [_n] RETURN SUMX(FILTER(fl2, [kk] <= n), [gg]))
VAR kmin = MINX(FILTER(t, [_acum] >= 0), [_n])
VAR aprev = SUMX(FILTER(fl2, [kk] <= kmin - 1), [gg])
VAR fk = SUMX(FILTER(fl2, [kk] = kmin), [gg])
RETURN IF(kmin > 0, (kmin - 1) + DIVIDE(-aprev, fk))
```
En el plazo descontado, `_f` es `CONVERT(flujo, DOUBLE) / POWER(1 + 0.082, VALUE(anio))`.

**L7 · meses que cuadran**
```
COUNTROWS(FILTER(ALL(hechos_balance_inmovilizado),
    VAR m = hechos_balance_inmovilizado[mes]
    VAR fin = EOMONTH(m, 0)
    VAR vivos = FILTER(ALL(dim_activo), dim_activo[cuenta] <> "232" && dim_activo[fecha_alta] <= fin && (ISBLANK(dim_activo[fecha_baja]) || dim_activo[fecha_baja] > fin))
    VAR bruto = SUMX(vivos, dim_activo[coste])
    VAR acum = SUMX(vivos,
        VAR a = dim_activo[activo]
        VAR am = FILTER(ALL(hechos_amortizacion_contable), hechos_amortizacion_contable[activo] = a && hechos_amortizacion_contable[mes] <= m)
        VAR ult = MAXX(am, hechos_amortizacion_contable[mes])
        RETURN IF(ISBLANK(ult), dim_activo[acumulada_inicial], SUMX(FILTER(am, hechos_amortizacion_contable[mes] = ult), hechos_amortizacion_contable[acumulada])))
    VAR curso = SUMX(FILTER(ALL(hechos_partidas), hechos_partidas[cuenta] = "232" && hechos_partidas[fecha_contabilizacion] <= fin), hechos_partidas[importe])
    RETURN ABS(hechos_balance_inmovilizado[inmovilizado_bruto] - bruto) < 0.005 && ABS(hechos_balance_inmovilizado[amortizacion_acumulada] - acum) < 0.005 && ABS(hechos_balance_inmovilizado[inmovilizado_en_curso] - curso) < 0.005))
```

**L8 · parejas de activo y mes**
```
VAR cont = SELECTCOLUMNS(ALL(hechos_amortizacion_contable), "a", hechos_amortizacion_contable[activo], "m", hechos_amortizacion_contable[mes], "v", CONVERT(hechos_amortizacion_contable[dotacion], DOUBLE))
VAR p681 = FILTER(ALL(hechos_partidas), hechos_partidas[origen] = "amortizacion" && hechos_partidas[cuenta] = "681")
VAR ext = SELECTCOLUMNS(p681, "a", LOOKUPVALUE(hechos_partidas[activo], hechos_partidas[documento], hechos_partidas[documento], hechos_partidas[id_origen], hechos_partidas[id_origen], hechos_partidas[cuenta], "281", hechos_partidas[origen], "amortizacion"), "m", hechos_partidas[mes], "v", -CONVERT(hechos_partidas[importe], DOUBLE))
VAR g = GROUPBY(UNION(cont, ext), [a], [m], "s", SUMX(CURRENTGROUP(), [v]))
RETURN COUNTROWS(FILTER(g, ABS([s]) >= 0.005)) + 0
```
El registro suma con signo más y el extracto con signo menos. La pareja que no cuadra deja un resto de medio céntimo o más.
El `+ 0` evita que un recuento vacío salga en blanco en lugar de cero.

**L9 · D11 rehecha por activo y año**
```
SUMX(FILTER(ALL(dim_activo), dim_activo[cuenta] <> "232" && NOT ISBLANK(dim_activo[activo])),
    VAR a = dim_activo[activo]
    VAR coste = CONVERT(dim_activo[coste], DOUBLE)
    VAR cuota = ROUND(coste / (dim_activo[vida_util_anios] * 12), 2)
    VAR ma = YEAR(dim_activo[fecha_alta]) * 12 + MONTH(dim_activo[fecha_alta])
    VAR mb = IF(ISBLANK(dim_activo[fecha_baja]), 999999, YEAR(dim_activo[fecha_baja]) * 12 + MONTH(dim_activo[fecha_baja]))
    VAR coef = dim_activo[coef_fiscal_max]
    VAR ini = CONVERT(dim_activo[acumulada_inicial], DOUBLE)
    VAR fini = CONVERT(dim_activo[acumulada_fiscal_inicial], DOUBLE)
    VAR v23 = MAX(0, MIN(2023 * 12 + 12, mb) - MAX(2023 * 12 + 1, ma + 1) + 1)   (v24 y v25 igual con su año)
    VAR c23 = ROUND(MIN(coste, ini + cuota * v23), 2)   (c24 con v23 + v24; c25 con v23 + v24 + v25)
    VAR t23 = ROUND(coste * coef * v23 / 12, 2)         (t24, t25 igual)
    VAR f23 = MAX(0, MIN(t23, c23 - fini))
    VAR f24 = MAX(0, MIN(t24, c24 - (fini + f23)))
    VAR f25 = MAX(0, MIN(t25, c25 - (fini + f23 + f24)))
    VAR r23 = SUMX(FILTER(ALL(hechos_amortizacion_fiscal), hechos_amortizacion_fiscal[activo] = a && hechos_amortizacion_fiscal[anio] = 2023), hechos_amortizacion_fiscal[dotacion])   (r24, r25 igual)
    RETURN IF(ABS(f23 - r23) >= 0.005, 1, 0) + IF(ABS(f24 - r24) >= 0.005, 1, 0) + IF(ABS(f25 - r25) >= 0.005, 1, 0))
```
El mes de baja cuenta como mes de uso, en la cuota contable y en el tope fiscal: `v23` llega hasta `mb` y no hasta
`mb - 1`. Antes había dos fórmulas, una por lectura; queda la que cuenta el mes de baja (reglas 1.19).

**L10 · cifra que mide valor (base común)**
```
VAR cg = SELECTCOLUMNS(FILTER(ALL(dim_cuenta), dim_cuenta[naturaleza] = "gasto"), "cu", dim_cuenta[cuenta])
VAR pp = FILTER(ALL(hechos_partidas), NOT ISBLANK(hechos_partidas[pedido]) && NOT ISBLANK(hechos_partidas[centro_coste]) && hechos_partidas[cuenta] IN cg && YEAR(hechos_partidas[mes]) = _ac && hechos_partidas[mes] <= _mc)
VAR centros = DISTINCT(SELECTCOLUMNS(FILTER(ALL(real_presupuesto_mes), YEAR(real_presupuesto_mes[mes]) = _ac && (real_presupuesto_mes[mes] <= _mc) && real_presupuesto_mes[clase_centro] <> "division_solar"), "c", real_presupuesto_mes[centro_coste]))
VAR t = ADDCOLUMNS(centros,
    "_des", VAR cv = [c] RETURN CONVERT(SUMX(FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[centro_coste] = cv && YEAR(real_presupuesto_mes[mes]) = _ac && (real_presupuesto_mes[mes] <= _mc)), real_presupuesto_mes[real] - real_presupuesto_mes[presupuesto]), DOUBLE),
    "_n", VAR cv = [c] RETURN COUNTROWS(FILTER(pp, hechos_partidas[centro_coste] = cv)),
    "_rp", VAR cv = [c] RETURN CONVERT(SUMX(FILTER(pp, hechos_partidas[centro_coste] = cv), hechos_partidas[importe]), DOUBLE),
    "_av", VAR cv = [c] RETURN CONVERT(SUMX(FILTER(pp, hechos_partidas[centro_coste] = cv && hechos_partidas[avisado] = TRUE()), hechos_partidas[importe]), DOUBLE))
VAR con = FILTER(t, [_n] > 0 && ABS([_rp]) >= 0.005)
VAR den = SUMX(con, MAX([_des], 0))
VAR num = SUMX(con, MAX([_des], 0) * DIVIDE([_av], [_rp]))
RETURN 100 * DIVIDE(num, den)
```
«Sobrecoste con pedidos €» devuelve `den`; «Sobrecoste avisado €» devuelve `num`; «Sobrecoste sin pedidos €» sustituye `con` por
`FILTER(t, NOT ([_n] > 0 && ABS([_rp]) >= 0.005))` y devuelve la suma de `MAX([_des], 0)`.

### L-subactividad · Coste de subactividad €

```
VAR _mc = [Mes de cierre]
VAR anioSel = IF(HASONEVALUE(Calendario[anio]), VALUES(Calendario[anio]))
VAR mesSel = IF(HASONEVALUE(Calendario[mes]), VALUES(Calendario[mes]))
VAR R = FILTER(ALL(real_presupuesto_mes), real_presupuesto_mes[mes] <= _mc && real_presupuesto_mes[clase_centro] <> "division_solar")
VAR Fijas = FILTER(R, NOT (real_presupuesto_mes[flexibiliza] && NOT ISBLANK(real_presupuesto_mes[medida_actividad])))
VAR PM = SUMMARIZE(FILTER(R, real_presupuesto_mes[clase_centro] = "principal" && (ISBLANK(anioSel) || YEAR(real_presupuesto_mes[mes]) = anioSel) && (ISBLANK(mesSel) || MONTH(real_presupuesto_mes[mes]) = mesSel)), real_presupuesto_mes[centro_coste], real_presupuesto_mes[mes])
VAR T = ADDCOLUMNS(PM,
    "_tr", VAR c = real_presupuesto_mes[centro_coste] VAR m = real_presupuesto_mes[mes] RETURN MAXX(FILTER(R, real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_reales]),
    "_tp", VAR c = real_presupuesto_mes[centro_coste] VAR m = real_presupuesto_mes[mes] RETURN MAXX(FILTER(R, real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[toneladas_presupuestadas]),
    "_fijo", VAR c = real_presupuesto_mes[centro_coste] VAR m = real_presupuesto_mes[mes] RETURN
        CONVERT(SUMX(FILTER(Fijas, real_presupuesto_mes[centro_coste] = c && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE)
        + SUMX(FILTER(ALL(claves_reparto), claves_reparto[mes] = m && claves_reparto[centro_receptor] = c),
            claves_reparto[porcentaje] * CONVERT(SUMX(FILTER(Fijas, real_presupuesto_mes[centro_coste] = claves_reparto[centro_emisor] && real_presupuesto_mes[mes] = m), real_presupuesto_mes[real]), DOUBLE)))
RETURN SUMX(FILTER(T, [_tp] > 0), [_fijo] * MAX(0, 1 - [_tr] / [_tp]))
```

## Historial de cambios

| Fecha | Cambio |
|---|---|
| 28/11/2026 | las 71 medidas de las once preguntas, con las reglas 1.14 a 1.19: creadas, refrescadas y cuadradas con las cifras de `informes/indicadores.json` |
| 28/11/2026 | las 28 medidas del paquete mensual de cinco páginas, cuadradas por centro, por mes, por proyecto y por fila |
| 30/11/2026 | con las reglas 1.22, la amortización que queda del cierre previsto sale del registro de activos: tres medidas nuevas y cuatro cambiadas, cuadradas |
| 30/11/2026 | las fechas del cierre salen de la medida «Mes de cierre» (58 medidas); 21 medidas sin el año en el nombre; dos medidas nuevas para el error de la amortización de julio a diciembre; prueba con otro cierre |
| 30/11/2026 | 18 medidas nuevas en `05 Textos de las páginas`: los títulos, las notas, los rótulos y los textos alternativos de las cinco páginas salen del cierre y no llevan escritas las conclusiones de octubre; comprobadas con el cierre de octubre y con el de septiembre |
| 02/12/2026 | tras una revisión externa: la tasa interna solo se calcula con un único cambio de signo y sale en blanco si no llega a la tasa; las 76 medidas de las once preguntas y de la cifra que mide valor, probadas con siete filtros de dimensión sin que cambie ninguna; la fila en blanco de los centros, explicada por su causa |
| 05/12/2026 | reglas 1.24: tres medidas nuevas, «Coste de subactividad €», «Meses sin toneladas presupuestadas» y «VAN del escenario seleccionado €», con la tabla `escenarios_inversion`; las 13 cifras nuevas del JSON, cuadradas con 4,7e-10 como mucho; las 92 filas de indicadores y las 6 de amortización dan cero |
| 11/12/2026 | reglas 1.25: el disponible, los centros en negativo y los que llevan aviso se calculan con el presupuesto del año; cambian cinco medidas y tres textos de la página 2, y la tabla de esa página enseña «Ppto. del año» |
