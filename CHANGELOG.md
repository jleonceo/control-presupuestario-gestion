# Cambios

## v1.9.2 · 11/12/2026

Revisión del concepto de cada cifra, pregunta a pregunta. Las respuestas de las once preguntas no cambian.

- **Mantenimiento (página 3).** El titular daba como desviación del cierre previsto la de enero a octubre, 394.487 €.
  La del cierre es 395.876 €. El informe dice ahora que el centro pasa de su presupuesto los cuatro años.
- **El inmovilizado (página 12).** El informe no contaba que la contabilidad financiera cargó a reparaciones una bomba
  nueva de 85.000 €. Falta en el registro y en el balance, que por eso cuadran entre sí.
- **Los avisos (página 4).** El 38,9 % es una estimación, y ahora se dice.
- **Reglas 1.26.** Siete límites nuevos en el apartado 13.

## v1.9.1 · 11/12/2026

Completa la corrección de la 1.9 en `informes/indicadores.json`. El porcentaje gastado y comprometido de cada centro se
medía todavía contra el presupuesto de enero a octubre, y ahora va contra el del año: en mantenimiento, del 123,4 % al
102,8 %. No lo usa ningún informe, ni el README, ni el modelo de Power BI.

## v1.9 · 11/12/2026

Corrige cómo se mide el disponible de cada centro (pregunta 4). Las cifras de las otras diez preguntas no cambian. Las
reglas de negocio pasan a la versión 1.25.

- **El error.** El disponible restaba todos los pedidos abiertos del presupuesto de enero a octubre. Esos pedidos se
  reciben en los meses que quedan, así que consumen el presupuesto del año: la cuenta mezclaba dos plazos. Daba
  −74.622 € en los diez centros y cinco centros en negativo.
- **La corrección.** El disponible es ahora el presupuesto del año menos lo gastado y lo comprometido: 3.083.308 € en
  los diez centros, con mantenimiento como único centro en negativo, −101.015 €. La recomendación sobre mantenimiento
  no cambia: sigue en negativo.
- **El margen.** La cifra de antes se conserva con ese nombre, porque dice otra cosa: lo que faltaría al acabar el año
  si noviembre y diciembre gastan su presupuesto entero y además llegan todos los pedidos abiertos.
- **El cierre previsto.** Las reglas explican por qué no suma los pedidos abiertos: caben en el presupuesto que queda,
  salvo 7.571 € de reparaciones de mantenimiento.
- **Power BI.** Cambian las medidas del disponible y los textos de la página 2. El título de esa página sirve también
  para un cierre sin ningún centro en negativo o con uno solo. Las 188 comprobaciones del modelo dan cero.

## v1.8 · 05/12/2026

Cierra tres omisiones que señalaron dos revisiones externas de la versión 1.7.1. Ninguna encontró un error de cálculo:
las cifras de las once preguntas no cambian. Las reglas de negocio pasan a la versión 1.24.

- **El coste de subactividad (pregunta 6).** Separa del coste por tonelada lo que paga capacidad sin usar: el coste
  fijo de cada centro principal por la parte de sus toneladas presupuestadas que no trató. La capacidad normal son las
  toneladas presupuestadas de cada mes, que ya cuentan con la parada de agosto, así que la parada no es subactividad. En
  2026 suma 497.988 €, de ellos 134.644 € en agosto (`52d36a2`).
- **Los escenarios de la inversión (pregunta 8).** Al 8,20 %, con la inversión un 14,6 % más alta, con los ahorros un
  10 % más bajos y con las dos cosas a la vez. Solo el tercero deja el valor actual neto en negativo, −151.044 €, así que
  la decisión queda condicionada a confirmar el coste y los ahorros. Los flujos no tienen valor residual y no dicen si
  llevan impuestos (`52d36a2`).
- **El impuesto diferido (pregunta 10).** La amortización fiscal menor que la contable da un activo por impuesto
  diferido; se nombra sin importe porque los datos no traen el tipo del impuesto (`52d36a2`, `1affff5`).
- **Power BI.** Una tabla de escenarios y tres medidas nuevas, hasta 126. Las 13 cifras nuevas dan lo mismo que Python
  (`0cb1867`).
- **El README.** Las respuestas de las preguntas 8 y 10 con su frase nueva; los enlaces a las funciones del script de
  indicadores apuntan a su línea nueva (`54e1b70`).
- **Lo que encontró la revisión de esta versión.** La tabla de la página 2 del informe final daba lo recibido de los
  equipos de flotación con la fecha del pedido pendiente. El README contaba las medidas de antes de esta versión y daba
  los 350.000 € de la ampliación sin la condición del pedido de 700.000 € (`18276e1`).

## v1.7.1 · 02/12/2026

- El registro de transformaciones anota, en la ficha R-011, que las 15 cuestiones decididas llevan la fecha en que se
  tomaron y no la del día en que se ejecuta el script (`9db594d`, `2e499df`).

## v1.7 · 02/12/2026

Arreglos que pidió una revisión externa del código y del modelo de Power BI. No cambia ninguna cifra de las respuestas.

- El script de indicadores termina en ERROR si una comprobación de una pregunta sale falsa. Antes quedaba apuntada en
  el JSON y el estado seguía en OK; hoy no hay ninguna falsa (`b5c2244`).
- El presupuesto de 2027 para si un centro que se flexibiliza no tiene toneladas en el cierre previsto o en el centro
  base. Antes el factor salía infinito y el JSON lo escribía vacío (`b5c2244`).
- La segunda vía del presupuesto de 2027 recorre sus combinaciones en orden: cambiaba en la octava decimal de una
  ejecución a otra (`b5c2244`).
- La prueba de la fecha del pedido antiguo lee el script que se prueba. Leía siempre el original, así que un script
  mutado con la fecha escrita a mano pasaba (`b5c2244`).
- La corrección de los datos fecha las decisiones el 27/11/2026, el día en que se tomaron. El JSON publicado llevaba
  el día en que se ejecutó el script. Las huellas de `data/raw/` se buscan por su ruta, también en una subcarpeta
  (`f27f481`).
- En Power BI, la tasa interna solo se calcula con un único cambio de signo en los flujos y sale en blanco si no llega
  a la tasa. Las 76 medidas de las preguntas se probaron con siete filtros de dimensión: no cambia ninguna (`99f3d9f`).
- El README dice el tamaño de los datos y cuánto tardaría la corrección con un extracto de SAP de un millón de líneas,
  como estimación. Los enlaces a las funciones de los indicadores apuntan a su línea nueva (`8d2157e`).

## v1.6.1 · 30/11/2026

- La portada de los README deja de presentar los datos sintéticos como límite; se dice una vez, en «Los datos».
- La tabla de las páginas de Power BI nombra cada pregunta por su número, sin el código que se explica más abajo.

## v1.6 · 30/11/2026

Los títulos, las notas y los textos alternativos de las cinco páginas de Power BI dejan de llevar escritas las
conclusiones del cierre de octubre de 2026. No cambia ninguna cifra.

- 18 medidas nuevas en la carpeta «05 Textos de las páginas» escriben cada texto con el periodo, la fecha y las cifras
  de «Mes de cierre». Con el cierre de octubre dan el mismo texto que había, carácter a carácter.
- Los títulos y las notas de cada página muestran su medida y se parten en varias líneas. Las dos cabeceras de la
  tabla del disponible pasan a «Ppto. hasta el cierre» y «Real hasta el cierre».
- La prueba del otro cierre compara también los textos con Python, con el cierre en septiembre de 2026. Con los
  textos de octubre fallan 13 de sus 14 casos.
- Una prueba nueva lee las páginas y para si un texto escrito lleva un mes, un año, una fecha o una cifra del cierre,
  o si una página nombra una medida que no existe. Entra en la integración continua.
- La descripción del modelo de datos cita las toneladas de 2027 como las del briefing, igual que las reglas.

## v1.5 · 30/11/2026

La portada y los dos informes se leen sin conocer el proyecto: sin códigos internos y con una idea por frase. No
cambia ninguna cifra.

- Fuera de las tablas, los informes escriben «favorable» y «desfavorable» enteras. La letra F o D se queda en las
  tablas, los gráficos y la documentación técnica (reglas de negocio 1.23) (`03c32cc`, `bb269e6`).
- El informe final reescribe el resumen de las páginas 1, 6, 7 y 8. La página 6, por ejemplo, cambia «A junio de 2023
  a 2025 erró como mucho un 2,0 %» por una frase entera. Todas las páginas siguen cabiendo en pantalla (`bb269e6`).
- El informe ejecutivo parte la frase de los límites. Cada recomendación dice de qué hallazgo sale, con su cifra
  (`bb269e6`).
- La tabla de las once preguntas de los README queda con la pregunta y su respuesta. El indicador y la función de
  cada una pasan al apartado «Para revisar el código», que explica los códigos (`0a190d5`).
- Este registro de cambios deja de citar las pruebas por su código.

## v1.4 · 30/11/2026

El modelo de Power BI deja de estar atado al cierre de octubre de 2026: ninguna medida lleva la fecha escrita. Las
cifras de las once preguntas no cambian. Se añaden dos que explican el error de la reprevisión.

- La medida «Mes de cierre» toma del calendario el último mes cerrado, que marca Python. De ella sacan sus fechas 58
  medidas: el año, el fin de mes, los meses que quedan y el límite del pedido antiguo. Se quedan con sus años las dos de
  la fotovoltaica y los años 2023 a 2025 que fija una regla, igual que en Python (`c5ffcb3`).
- 21 medidas pierden el año o el mes del nombre, por ejemplo «Cierre previsto planta €». Las tablas de comprobación y
  las páginas del informe usan ya los nombres nuevos; las 181 filas de comprobación dan diferencia cero (`c5ffcb3`).
- Una prueba nueva pone el cierre en septiembre de 2026 y compara siete medidas con Python para ese mes. Antes del
  cambio fallaban seis; ahora coinciden las siete (`c5ffcb3`).
- El error de la amortización de julio a diciembre de 2023 a 2025 es del −8,7 % con el presupuesto y del −1,0 % con el
  registro de activos. Son dos cifras nuevas de la pregunta 2, con su segunda vía y su medida en Power BI (`9d324e5`).
- La página 6 del informe final recupera el error máximo de un centro (7,1 %) y da esas dos cifras, leídas del JSON
  (`00eb4b9`).
- En Python, la fecha del pedido antiguo se calcula desde la fecha de referencia y deja de ir escrita. Con un
  cierre a final de septiembre da el 31 de marzo (`9d324e5`).
- El diccionario de medidas explica el mes de cierre y sus variables; los README dicen que el modelo sirve para
  cualquier cierre y dónde se fija en Python (`b03951a`, `6664343`).

## v1.3 · 30/11/2026

Esta versión explica por qué crece el error de la reprevisión desde la v1.2 y ordena la portada y la documentación
para quien llega por primera vez. No cambia ninguna cifra.

- El error máximo de la reprevisión de la planta subió en la v1.2 del 1,16 % al 2,03 %. De julio a diciembre, el
  presupuesto de la amortización se quedaba corto y compensaba el menor gasto de las demás cuentas; el registro de
  activos acierta la amortización casi entera. La página 6 del informe final y los planteamientos lo dicen ahora; una
  prueba nueva del informe final lo comprueba (`00b607b`).
- Los dos README ponen las once preguntas y los informes antes de cómo se ejecuta. Avisan de que el Power BI está
  fijado al cierre de octubre de 2026: 49 de sus 102 medidas llevan el año escrito en la fórmula. Las cifras del modelo
  y los enlaces a cada función de `scripts/07_indicadores.py` quedan al día; desde la v1.2 apuntaban a líneas
  anteriores (`f253bb6`).
- El índice de la documentación separa en un apartado propio los cuatro documentos de gobierno: datos, IA, protección
  de datos e ISO. Las versiones de la tabla quedan al día (`3e51142`).
- La cabecera de cinco documentos dice la versión vigente. El detalle de cada versión está en su historial de cambios,
  que el modelo de datos y el diccionario de medidas estrenan (`c5182d8`).

## v1.2 · 30/11/2026

El cierre previsto de 2026 lleva ahora la amortización del registro de activos. Hasta esta versión sumaba el
presupuesto de la amortización (681) de noviembre y diciembre, que se aprobó antes de las altas de 2026 y no las
llevaba. Esos dos meses salen ahora del calendario del registro de activos, con los activos que había en octubre, como
ya hacía el presupuesto de 2027. La reprevisión de 2023 a 2025 se rehace con la misma regla y con los activos que había
en junio de cada año (reglas de negocio 1.22) (`bf136f3`).

- El cierre previsto de la planta pasa de 17.399.390,49 € a 17.428.786,53 € (+29.396,04 €); el de los diez centros, de
  17.929.551,94 € a 17.960.059,10 €. El error máximo de la reprevisión de la planta pasa del 1,16 % al 2,03 %; el de un
  centro sigue en el 7,14 %.
- La amortización de 2027 queda 541.302,27 € por debajo del cierre previsto de 2026 (antes, 511.906,23 €). El
  presupuesto de 2027 no cambia: 17.230.579,71 € la planta.
- Las reglas de negocio explican por qué la energía se ajusta entera a las toneladas aunque la tabla de cuentas la clasifica como
  semivariable: en los datos su importe es solo kilovatios hora por precio, sin término fijo (`62464e0`).
- En Power BI hay tres medidas nuevas y cuatro cambiadas; las 179 filas de comprobación dan diferencia cero con Python
  (`0a5bf0f`). Las pruebas de los scripts 07, 09 y 10 llevan un caso nuevo cada una (`bf136f3`).
- Los dos README y la captura del resumen del mes dan el cierre nuevo (`62464e0`, `2ca83cf`).

## v1.1 · 29/11/2026

- **La captura del Power BI, en la portada.** La primera pantalla de los dos README enseña la página «Resumen del
  mes», debajo de la insignia de integración continua. Hasta ahora solo se llegaba a ella desde la tabla de páginas
  (`c009d9b`).

## v1.0 · 29/11/2026

Primera versión: el control presupuestario y de gestión de Coureval, un grupo industrial ficticio, de enero de 2023 a
octubre de 2026. Trae los datos de entrada, los scripts del 01 al 10 con sus pruebas, el informe final, el informe
ejecutivo, el modelo de Power BI y las salidas de la consulta de Access de la pregunta 3. La integración continua
rehace la cadena de los scripts 01 a 07 y comprueba que sus salidas son las del repositorio.
