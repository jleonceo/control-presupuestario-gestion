# Cambios

## v1.2 · 30/11/2026

- **El cierre previsto de 2026 lleva la amortización del registro de activos.** Hasta ahora sumaba el presupuesto de
  la amortización (681) de noviembre y diciembre, que se aprobó antes de las altas de 2026 y no las llevaba. Ahora esos
  dos meses salen del calendario del registro de activos, como ya hacía el presupuesto de 2027, con los activos que
  había en octubre. La reprevisión de 2023 a 2025 se rehace con la misma regla, con los activos que había en junio de
  cada año (reglas de negocio 1.22) (`bf136f3`).
- **Lo que cambia:** el cierre previsto de la planta pasa de 17.399.390,49 € a 17.428.786,53 € (+29.396,04 €); el de
  los diez centros, de 17.929.551,94 € a 17.960.059,10 €. El error máximo de la reprevisión de la planta pasa del 1,16 %
  al 2,03 %; el de un centro sigue en el 7,14 %. La amortización de 2027 queda 541.302,27 € por debajo del cierre
  previsto de 2026 (antes, 511.906,23 €). El presupuesto de 2027 no cambia: 17.230.579,71 € la planta.
- **La energía, explicada.** D4 dice por qué la energía se ajusta entera a las toneladas aunque la tabla de cuentas la
  clasifica como semivariable: en los datos su importe es solo kilovatios hora por precio, sin término fijo
  (`62464e0`).
- **Power BI:** tres medidas nuevas y cuatro cambiadas; las 179 filas de comprobación dan diferencia cero con Python.
  Las pruebas de los scripts 07, 09 y 10 llevan sus casos nuevos (A18 y B11) (`0a5bf0f`, `bf136f3`).
- **La portada:** los dos README y la captura del resumen del mes dan el cierre nuevo (`62464e0`, `2ca83cf`).

## v1.1 · 29/11/2026

- **La captura del Power BI, en la portada.** La primera pantalla de los dos README enseña la página «Resumen del
  mes», debajo de la insignia de integración continua. Hasta ahora solo se llegaba a ella desde la tabla de páginas
  (`c009d9b`).

## v1.0 · 29/11/2026

Primera versión: el control presupuestario y de gestión de Coureval, un grupo industrial ficticio, de enero de 2023 a
octubre de 2026. Trae los datos de entrada, los scripts del 01 al 10 con sus pruebas, el informe final, el informe
ejecutivo, el modelo de Power BI y las salidas de la consulta de Access de la pregunta 3. La integración continua
rehace la cadena de los scripts 01 a 07 y comprueba que sus salidas son las del repositorio.
