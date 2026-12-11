---
titulo: Las medidas de Power BI · segunda vía de las once preguntas y de la cifra que mide valor, del 28/11/2026
estado: hecho y cuadrado; con el paquete mensual de cinco páginas desde el 28/11/2026; con las reglas 1.22, el mes de cierre y los textos de las páginas desde el 30/11/2026; con la tasa interna protegida y la prueba con filtros desde el 02/12/2026; con la subactividad y los escenarios de la inversión (reglas 1.24) desde el 05/12/2026
fecha_documento: 2026-12-05
dueno: dirección financiera (decide) · equipo de análisis (redacta)
---

# Las medidas de Power BI

El modelo `powerbi/control_presupuestario.pbip` tiene 126 medidas. Las 28 del paquete mensual y las 18 de los textos de las páginas se explican más abajo; «Mes de cierre» da a todas la fecha del cierre. Cada una de las otras 79 calcula en
Power BI una cifra de
`informes/indicadores.json`, desde las tablas del modelo y sin leer el JSON; la de la sensibilidad calcula diez cifras, una
por tasa; la de los escenarios, tres; la de la subactividad, nueve. Las 98 filas de indicadores dan la misma cifra que Python: cero de diferencia con la tolerancia de cada unidad.
Con eso queda hecha la segunda vía que pide D13 para las once preguntas y la cifra que mide valor.

## Qué cambió con las reglas 1.24 (05/12/2026)

Dos auditorías externas del repositorio publicado señalaron tres omisiones; dos de ellas llevan cifra.
- **Pregunta 6.** Una medida nueva, `Coste de subactividad €`: en cada centro principal y mes, su coste fijo tras el
  reparto por la parte de las toneladas presupuestadas que no trató. Toma el año y el mes del Calendario, así que una sola
  medida da las nueve cifras del JSON. En 2026 suma 497.987,89 €, de ellos 134.643,69 € en agosto. Otra,
  `Meses sin toneladas presupuestadas`, cuenta los meses que quedan fuera: cero.
- **Pregunta 8.** Una tabla nueva, `escenarios_inversion`, con los tres escenarios de D6, y una medida,
  `VAN del escenario seleccionado €`, que toma sus factores. Con la inversión un 14,6 % más alta y los ahorros un 10 % más
  bajos a la vez, el valor actual neto baja a −151.044,18 €.
- **El cuadre.** Las 13 cifras nuevas dan lo mismo que Python, con 4,7e-10 € de diferencia como mucho. Las 92 filas de
  indicadores de `comprobaciones` y las 6 de `comprobaciones_amortizacion` dan cero tras actualizar el modelo.

## Qué cambió tras la revisión externa (02/12/2026)

- **La tasa interna ya no puede dar una tasa falsa.** Sigue con nueve pasos de Newton desde el 10 %. Como en Python, solo
  se calcula si los flujos cambian de signo una vez. Si los nueve pasos no dejan el VAN a menos de medio céntimo con la
  tasa quieta, o el cálculo se dispara, la medida sale en blanco. Con los flujos del caso da lo mismo que antes,
  0,1198250983.
- **Cómo se probó la tasa interna.** Con flujos escritos en la consulta: dos cambios de signo y ningún cambio salen en
  blanco, igual que un caso que no llega a la tasa en nueve pasos. Tres casos de tasa conocida dan su valor: 10 %, 7,71 %
  y 25,89 %. Antes de la protección, los flujos sin un único cambio de signo hacían fallar la medida.
- **Las medidas con filtros.** Las 76 medidas de las once preguntas y de la cifra que mide valor se calcularon con siete
  filtros, uno cada vez: el centro TRIT, el año 2025, la cuenta 628, un proyecto, un proveedor, un activo y el centro con
  el año. Ninguna cambia. La misma consulta sobre un recuento de partidas o de pedidos cambia con cada filtro, así que la
  prueba distingue.
- **Comprobación.** Refrescado el 02/12/2026: las 181 filas de las dos tablas de comprobación dan diferencia cero.

## Qué cambió con el disponible (11/12/2026)

- **El disponible se mide con el presupuesto del año** (reglas 1.25). Cambian «Disponible diez centros €», «Centros con
  disponible negativo», «Centros con aviso», «Disponible €» y los textos de la página 2. La tabla de esa página enseña
  «Ppto. del año».
- **Comprobación.** Refrescado el 11/12/2026: las 188 filas de `comprobaciones` dan diferencia cero. Con el cierre puesto
  en septiembre ningún centro queda en negativo, y el título lo dice.

## Qué cambió con los textos de las páginas (30/11/2026)

- **Los textos salen del cierre.** Los títulos, las notas, los rótulos y los textos alternativos de las cinco páginas
  llevaban escritas las conclusiones de octubre de 2026, por ejemplo «La planta gasta 261.343 € menos de lo
  presupuestado de enero a octubre de 2026». Ahora los escriben 18 medidas nuevas de la carpeta `05 Textos de las
  páginas`, que toman el periodo, la fecha y las cifras de «Mes de cierre». Al cerrar noviembre dirán lo de noviembre.
- **Dos cabeceras sin meses.** En la tabla del disponible, «Ppto. ene-oct» y «Real ene-oct» pasan a «Ppto. hasta el
  cierre» y «Real hasta el cierre».
- **El cuadre.** Con el cierre de octubre, las 16 medidas que sustituyen un texto que ya estaba dan el mismo texto,
  carácter a carácter. Con el cierre cambiado en memoria a septiembre, los textos llevan las cifras que Python calcula
  para ese mes (`tests/probar_powerbi_otro_cierre.py`). Una prueba nueva, `tests/probar_powerbi_textos.py`, para si
  vuelve a aparecer un texto fijo con un mes, un año, una fecha o una cifra.

## Qué cambió con el mes de cierre (30/11/2026)

- **Ninguna medida lleva escrita la fecha del cierre.** La medida «Mes de cierre», en `99 Auxiliares`, toma del
  Calendario el último mes cerrado, que marca Python (D8). Las 58 medidas que dependen del cierre sacan de ella el año,
  el fin de mes, los meses que quedan y el límite del pedido antiguo. Las que usaban la columna `mes_cerrado` de la tabla
  de trabajo la comparan ahora con el mes de cierre. El diccionario de medidas lo explica en «El mes de cierre».
- **Se quedan con sus años** las dos de la fotovoltaica, que se mide de abril a octubre de 2025 y de 2026, y los años
  2023 a 2025 que fija una regla dentro de otras medidas. Python los tiene igual de fijos.
- **21 medidas cambian de nombre:** pierden el año o el mes, por ejemplo «Cierre previsto 2026 planta €» pasa a «Cierre
  previsto planta €». Se cambiaron también en las tablas de comprobación y en las páginas del informe; las 32 medidas
  que nombran las páginas existen en el modelo.
- **Dos medidas nuevas** en la pregunta 2: el error de la amortización de julio a diciembre de 2023 a 2025, con el
  presupuesto (−8,71 %) y con el registro de activos (−1,01 %). Tienen su fila en `comprobaciones`.
- **La prueba con otro cierre.** Con «Mes de cierre» cambiada en memoria a septiembre de 2026, siete medidas dan lo mismo
  que Python para ese cierre (`tests/probar_powerbi_otro_cierre.py`). Antes del cambio, seis de las siete daban la cifra
  de octubre.
- **Comprobación.** Refrescado el 30/11/2026: las 181 filas de las dos tablas de comprobación dan diferencia cero.

## Qué cambió con el paquete mensual (28/11/2026)

- **Cinco páginas en el informe,** que antes tenía una vacía: el resumen del mes, el disponible por centro, las
  desviaciones, los pedidos y proyectos y el coste con los cuadres. Llevan segmentadores de año y de centro de coste;
  el de año sale en 2026.
- **28 medidas** en la carpeta `04 Paquete mensual`. A diferencia de las 71, responden a los filtros: real,
  presupuesto y desviación por mes; comprometido, disponible y aviso por centro; las desviaciones sobre el umbral; la
  previsión y lo aprobado por proyecto; el coste por tonelada de cada centro principal y mes. Trece entraron en la
  revisión de las páginas: el presupuesto y el real de enero a octubre con el disponible sobre el anual, el
  comprometido de los pedidos antiguos, lo que la previsión pasa de lo aprobado, las desviaciones D y F con su
  porcentaje, dos colores, dos finales de eje y los tres puntos con cifra de cada gráfico del coste por tonelada.
- **El cuadre.** Por centro, por mes, por proyecto y por centro y mes, contra pandas sobre `data/processed/`: coinciden
  al céntimo; el coste por tonelada, a cuatro decimales. Sin filtros dan las cifras de las preguntas 4, 5, 6 y 7. Las
  desviaciones D y F y lo que la previsión pasa de lo aprobado se comprobaron también en el total: la primera versión
  compensaba unas filas con otras y daba el neto. Ahora suman fila a fila y proyecto a proyecto.
- **Los nombres de proyecto,** con la primera letra en mayúscula en Power Query, para el eje de la página de
  proyectos. No cambia ninguna cifra; está en el registro de transformaciones, ficha R-010.
- **Las tarjetas fijas.** Las cifras del año de las tarjetas son medidas de las 71 y no cambian con los filtros; cada
  página lo dice debajo de las tarjetas.

## Qué cambió con las reglas 1.22 (30/11/2026)

- **Pregunta 2.** El cierre previsto ya no suma el presupuesto de la amortización (681) de noviembre y diciembre: suma la
  del registro de activos, con los activos que había en octubre. Tres medidas nuevas en `02 Tácticas\Pregunta 2 · cierre
  del año`: `Amortización nov y dic 2026 planta €` (412.765,67 €), la misma de los diez centros (418.349,03 €) y
  `Presupuesto amortización nov y dic 2026 planta €` (383.369,63 €, la que deja de usarse). Cambian cuatro: los dos
  cierres previstos, 17.428.786,53 € la planta y 17.960.059,10 € los diez centros, y los dos errores de la reprevisión,
  rehecha a junio con la misma regla: 2,03 % la planta y 7,14 % un centro.
- **Pregunta 1.** La fila de comprobación de la amortización de 2027 menos el cierre previsto pasa a −541.302,27 €. El
  presupuesto de 2027 no cambia: ya sacaba la 681 del registro.
- **Comprobación.** Dos filas nuevas en `comprobaciones_amortizacion`. Refrescado el 30/11/2026: las 179 filas de las dos
  tablas de comprobación dan diferencia cero.

## Qué cambió con la regla 1.20 (28/11/2026)

- **\Pregunta 1 (1.20, CP-012).** La amortización (681) de 2027 sale del registro de activos y no del cierre previsto de 2026.
  Tres medidas nuevas: `Amortización 2027 diez centros €` (2.210.591,56 €), `Amortización 2027 planta €` (2.181.313,80 €) y
  `Ampliación en curso sin fecha €` (1.930.000,00 €, aparte porque no tiene fecha de entrada en servicio). Las dos medidas del
  presupuesto de 2027 dejan la 681 fuera del cálculo incremental y suman la nueva: 17.760.407,68 € los diez centros y
  17.230.579,71 € la planta, 512.239,71 € y 511.906,23 € menos que antes.
- **Filas de comprobación.** `comprobaciones` es un cálculo de unas 240 líneas que no se pudo reenviar entero al modelo desde la
  herramienta: las cuatro filas nuevas del grupo `indicadores` están en una tabla hermana, `comprobaciones_amortizacion`, con las
  mismas columnas y la misma regla de diferencia: las cuatro dan cero. Mover esas filas a `comprobaciones` es un cambio de forma.
- **Sin medida.** Las cifras nuevas de las preguntas 3, 5 y 11 y la de las altas sin presupuestar (19 cifras de Python) no tienen
  medida en Power BI: no se pidieron.

## Qué cambió con las reglas 1.14 a 1.19 (28/11/2026)

- **Pregunta 1 (1.15, CP-010).** El presupuesto de 2027 deja fuera el gasto de 2026 en un centro y una cuenta sin
  presupuesto: 18.272.647,39 € los diez centros y 17.742.485,94 € la planta. Los 37.414,64 € que no pasan van en una medida
  nueva, `Gasto 2026 pendiente de revisar €`: 23.623,67 € de flotación y 13.790,97 € de molienda, en la cuenta 622.
- **Pregunta 7 (1.14, CP-009).** Un elemento de un proyecto completo acaba en su real. P1 pasa de 1.600.000 € a 1.520.644 €,
  79.356 € por debajo de lo aprobado (F). Se cambiaron las tres medidas de previsión y la de proyectos por encima de lo
  aprobado, que sigue en 1.
- **Pregunta 8 (1.18, CP-007).** Una tabla nueva, `sensibilidad_tasas`, con las diez tasas de D6 y una medida con la tasa
  como parámetro, `VAN a la tasa seleccionada €`. Se eligió una medida y no diez porque una medida de DAX no recibe
  parámetros y así la tabla de sensibilidad sale de un solo cálculo. Al 8,20 % da 324.173,14 €; cerca de la tasa interna,
  al 12 %, da −1.315,84 €.
- **Pregunta 10 (1.19, CP-006).** Queda una sola medida, `Activo-años fiscal sin tabla`, con el mes de baja como mes de uso.
  Da 0. La medida de la lectura contraria se borró.
- **Cifra que mide valor (1.16, CP-011).** Medida nueva `% Falsas alarmas`: 4,5 % en 2026. Son los pedidos avisados de
  molienda y flotación, los centros sin sobrecoste con pedidos avisados, entre todo lo avisado de la planta.

## Qué medidas hay

Están en la tabla `_Medidas`, que no tiene datos. Cada una está en una sola carpeta:
- 01 Estratégicas, para la dirección: presupuesto de 2027 (pregunta 1), cierre previsto de 2026 (pregunta 2), previsión a
  terminación de los tres proyectos (pregunta 7), valor actual neto, tasa interna y plazos de la inversión (pregunta 8) y las
  cinco de la cifra que mide valor.
- 02 Tácticas, para los responsables de centro: el presupuesto de noviembre y diciembre, el error de la reprevisión, el
  comprometido, el gasto sin presupuesto, el disponible, las desviaciones en euros, el coste por tonelada, la fotovoltaica y
  las obras.
- 03 Operativas, para el día a día: los recuentos de pedidos, partidas y filas sobre el umbral, el cuadre del inmovilizado
  y la amortización.
- 05 Textos de las páginas: las frases de los títulos, las notas, los rótulos y los textos alternativos del informe.
- 99 Auxiliares: «Mes de cierre», de la que las demás toman la fecha del cierre.

Cada nivel tiene una subcarpeta por pregunta, como `Pregunta 4 · disponible`. El signo del nombre dice qué es la cifra: €
para los importes y % para los porcentajes. El «nombre» de la cifra del JSON va al principio de la etiqueta de cada medida.

Las cinco cifras que son una diferencia entre vías no tienen medida. Son las de las preguntas 4, 5, 6, 9 y 10 cuyo nombre
empieza por «diferencia mayor».

## Cómo se ordenaron

La norma de orden: carpetas por nivel, cada medida en una sola, el signo en el nombre y la etiqueta con lo que se suma o
se cuenta. Cuando el nivel era dudoso se puso en `03 Operativas`. Eso afecta a los recuentos de las preguntas 3, 5, 9 y 10,
que podrían ser tácticos. Está dicho en el diccionario.

## Cómo se comprobaron

- Tabla `control_python`: lee también `informes/indicadores.json`. Tiene una fila por cada cifra, 105 en total, con
  su control («P2 · cierre previsto de 2026 de la planta»), su valor y su unidad.
- Tabla `comprobaciones`: tiene un grupo, `indicadores`, con 77 filas, más 4 en `comprobaciones_amortizacion`. Cada una toma el valor de su medida y el
  esperado de `control_python`.
- Diferencia: cero si es menor de 0,005 en euros, exacta en recuentos y menor de 1e-9 en porcentajes, ratios y plazos. Un
  valor en blanco no cuenta como cero: da una diferencia de 999.999.999 para que se vea.
- Refresco: completo del modelo por XMLA, con las tablas nuevas.
- Resultado: 77 filas de indicadores, las 77 con diferencia cero. Las 173 filas de `comprobaciones` no tienen ninguna
  diferencia ni valor en blanco. La mayor diferencia cruda es 1,5e-08, en el coste de los principales tras el reparto, que
  suma 65,9 millones de euros: es ruido de coma flotante. Los demás grupos de `comprobaciones` siguen en cero.

## Lo que se corrigió al comprobar

- **El tipo decimal guarda cuatro decimales.** La primera versión del presupuesto de 2027 daba 18.310.062,0288 en lugar de
  18.310.062,028715923. Cabía en la tolerancia de 0,005, pero rompía la regla de no redondear dentro de una medida. Se pasó
  el importe a doble precisión antes de multiplicar.
- **La separación de precio y cantidad perdía 97,13 €** por la misma razón. Con la conversión da −1.463.500,61, igual que
  Python.
- **La fila en blanco de los centros.** No viene de la tabla de centros: Power BI la añade porque 3.641 partidas y 610
  pedidos no llevan centro. Son apuntes de un proyecto, de un activo o de una cuenta de balance, como dice la exclusión
  EX-03 del diseño del modelo. Ninguno trae un centro que no exista. Con esa fila, los centros con disponible negativo
  y los centros con aviso salían con uno de más. Las dos medidas la dejan fuera.

## Qué no se pudo comprobar

- **El presupuesto de 2027 se mide por su total anual.** Los doce meses de cada combinación suman ese total porque los pesos
  del perfil suman 1. La medida no reparte por meses. Si una combinación no tuviera real de 2023 a 2025, Python para y la
  medida daría su total sin avisar.
- **La medida de D11 solo rehace los años 2023 a 2025 con las fechas escritas en la fórmula.** Si cambian los años de la
  fiscal, hay que cambiar la fórmula.
- **La tabla `sensibilidad_tasas` lleva las tasas escritas.** Si D6 cambia las tasas, hay que cambiar la tabla y las filas
  de `comprobaciones`, una por tasa. Lo mismo con `escenarios_inversion` y sus factores.
## Dónde está cada cosa

- La ficha de cada medida, con su fórmula, su etiqueta y su cuadre: `docs/modelo/diccionario-medidas.md`.
- Las medidas en el modelo: `powerbi/control_presupuestario.SemanticModel/definition/tables/_Medidas.tmdl`.
- El grupo de control: `powerbi/control_presupuestario.SemanticModel/definition/tables/comprobaciones.tmdl` y `control_python.tmdl`.
