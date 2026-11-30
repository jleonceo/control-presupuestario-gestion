# Cambios

## v1.3 · 30/11/2026

Esta versión explica por qué crece el error de la reprevisión desde la v1.2 y ordena la portada y la documentación
para quien llega por primera vez. No cambia ninguna cifra.

- El error máximo de la reprevisión de la planta subió en la v1.2 del 1,16 % al 2,03 %. De julio a diciembre, el
  presupuesto de la amortización se quedaba corto y compensaba el menor gasto de las demás cuentas; el registro de
  activos acierta la amortización casi entera. La página 6 del informe final y los planteamientos lo dicen ahora; la
  prueba B12 lo comprueba (`00b607b`).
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
- D4 explica por qué la energía se ajusta entera a las toneladas aunque la tabla de cuentas la clasifica como
  semivariable: en los datos su importe es solo kilovatios hora por precio, sin término fijo (`62464e0`).
- En Power BI hay tres medidas nuevas y cuatro cambiadas; las 179 filas de comprobación dan diferencia cero con Python
  (`0a5bf0f`). Las pruebas de los scripts 07, 09 y 10 llevan sus casos nuevos, A18 y B11 (`bf136f3`).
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
