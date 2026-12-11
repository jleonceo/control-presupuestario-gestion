---
codigo: CV-CG-02
titulo: "Estudio previo del contexto de negocio de Coureval: la petición, la empresa, sus procesos, sus datos y lo que queda por confirmar"
version: "1.3"
fecha: 2026-11-27
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: confidencial
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Estudio previo del contexto de negocio

**En resumen.** Este estudio fija qué se va a construir antes de tocar los datos. Ordena en dieciocho apartados lo que
se sabe de la petición, de la empresa, de sus procesos y de sus datos. Marca qué está confirmado y qué falta. Cada dato
lleva una de cuatro marcas:

- **[C] confirmado:** lo ha dicho o validado la dirección financiera, con fecha;
- **[S] supuesto:** lo interpreta el equipo y nadie lo ha confirmado;
- **[H] hipótesis:** una relación que los datos podrán confirmar o tumbar;
- **[P] pendiente:** falta un dato o una decisión y se sabe a quién pedirlo.

El apartado 19 resume qué apartados están cerrados y qué falta en cada uno.

## 1. La petición y la decisión que apoya

- **Quién lo pide:** la dirección financiera de Coureval [C, briefing].
- **Qué decide con el resultado:** cada mes, antes de que llegue la factura, si aprueba o para un pedido, si amplía el
  presupuesto de un proyecto o recorta su alcance y qué explica a la dirección general de cada desviación [C, briefing].
  Una vez al año, el presupuesto del año siguiente y la aprobación de las inversiones propuestas [C, briefing].
- **Qué pasa si no se hace:** el sobrecoste de un proyecto se conoce cuando se recibe lo pedido y el gasto mal
  imputado esconde desviaciones reales [C, dirección financiera].
- **Criterio de éxito del proyecto:** el paquete de cierre de octubre de 2026 se puede repetir con los datos de
  noviembre sin rehacer nada. Cada cifra cuadra con la contabilidad antes de enseñarse [C, briefing, «Contexto» y
  «Cómo se trabaja»]. Cuánto dinero tiene que proteger para darse por bueno no consta [P, dirección financiera].

## 2. La empresa y su forma de ganar dinero

- **Actividad:** dos negocios. Una planta concentradora de cobre de unas 100 personas que trata 1,2 millones de
  toneladas de mineral al año y vende el concentrado a fundiciones. Una división que vende y monta instalaciones
  solares de autoconsumo, unas 150 al año, con operarios propios [C, briefing y dirección financiera].
- **Cómo gana dinero la planta:** vende el cobre que contiene el concentrado. La venta del concentrado no está en los
  datos del caso, así que la planta se analiza como centro de coste [C, briefing, «Alcance»].
- **Cómo gana dinero la división solar:** cobra cada obra por su potencia instalada a precio de mercado, con descuento.
  Gana la diferencia con su coste directo y sus gastos generales [C, dirección financiera].
- **Ciclo del negocio:** en la división solar pasan días o semanas entre la venta, el inicio del montaje y el fin de la
  obra; el ingreso se registra el mes en que la obra termina [C, dirección financiera]. En las compras, el pedido
  precede a la entrada de mercancías, que hace nacer el coste real; la entrada precede a la
  factura [C, decisión de la dirección financiera del 26/11/2026].
- **Estacionalidad:** una parada programada larga al año, siempre en el mismo mes, que lleva más mantenimiento; la
  energía sigue a la producción [C, dirección financiera]. Qué mes es se verá en los datos.

## 3. Las personas

| Papel | Quién | Marca |
|---|---|---|
| Patrocina y decide el alcance | dirección financiera | [S, briefing] |
| Usa el resultado | la dirección y los responsables de cada centro, proyecto y obra | [S, briefing] |
| Es dueño de cada dato | administración, que lo baja del ERP; cada responsable de centro, de lo que imputa | [S, briefing] |
| Valida cada regla y cada cifra | control de gestión | [S, briefing] |

Los responsables de centro aparecen en los datos por su cargo, no por su nombre: jefe de trituración, jefe de molienda,
director de la división solar [C, `centros_coste`].

## 4. El vocabulario de la empresa

Las palabras que más se confunden, con lo que significan en Coureval. Su glosario completo pasa a las reglas de negocio.

| Término | Qué significa aquí | Marca |
|---|---|---|
| comprometido | lo pedido que todavía no se ha recibido: pedido menos recibido | [C, decisión del 26/11/2026] |
| real | el gasto con la mercancía ya recibida, aunque no haya llegado la factura | [C, ídem] |
| disponible | presupuesto del año menos comprometido menos real | [C, briefing, pregunta 4] |
| previsión a terminación | lo que costará un proyecto al acabar: por cada elemento, lo mayor entre su presupuesto y su real más su comprometido, sin las liquidaciones | [C, reglas de negocio, apartado 6] |
| centro principal | trituración, molienda, flotación o expedición: los que tratan toneladas | [C, dirección financiera] |
| centro auxiliar o de apoyo | mantenimiento, energía y servicios, laboratorio y administración: su coste se reparte | [C, ídem] |
| elemento PEP | cada parte de un proyecto con su presupuesto; cada obra solar es uno | [C, dirección financiera] |
| obra | instalación solar vendida a un cliente | [C, ídem] |
| margen directo de una obra | importe menos mano de obra menos materiales, sin gastos generales | [C, diccionario] |
| inmovilizado en curso | lo invertido en un proyecto que aún no ha terminado; no se amortiza | [C, dirección financiera] |

## 5. Los procesos y los estados de cada cosa

| Objeto | Estados | Cuáles cuentan en cada cifra | Marca |
|---|---|---|---|
| pedido | abierto (recibido < pedido), recibido (facturado < recibido), facturado | lo recibido es real; lo no recibido es comprometido; la factura no mueve el coste | [C, diccionario] |
| proyecto | creado, liberado, completo | en «creado» no admite costes reales; en «liberado» sí | [C, diccionario y documentación de SAP] |
| obra | vendida sin terminar, terminada | solo la terminada lleva ingreso, horas reales y margen | [C, diccionario] |
| activo | vivo, dado de baja | solo el vivo amortiza y está en el balance | [C, dirección financiera] |
| centro de coste | válido desde y hasta una fecha | solo recibe gasto dentro de su validez | [C, diccionario] |

## 6. Preguntas de negocio priorizadas

Las once preguntas de partida del briefing, con la decisión que apoyan, quién las hace y cada cuánto. La prioridad
sigue el calendario del departamento: lo mensual antes que lo anual [S].

| Prioridad | Pregunta (número del briefing) | Decisión | Frecuencia |
|---:|---|---|---|
| 1 | disponible de cada centro con comprometido (4) | aprobar o parar un pedido | mensual |
| 2 | desviaciones que pasan del umbral, en precio y cantidad (5) | pedir la explicación a quien responde | mensual |
| 3 | pedidos abiertos antiguos y gasto mal imputado (3) | limpiar el comprometido y corregir la imputación | semanal |
| 4 | proyecto que acabará por encima de lo aprobado (7) | ampliar presupuesto o recortar alcance | mensual |
| 5 | coste por tonelada tras repartir los auxiliares (6) | fijar la clave de reparto | mensual |
| 6 | margen y horas de cada obra solar (11) | corregir cómo se presupuesta una obra | mensual |
| 7 | cierre previsto de 2026 por centro (2) | corregir a tiempo | trimestral |
| 8 | registro de activos frente al balance (9) | cerrar el mes con el inmovilizado correcto | mensual |
| 9 | amortización del registro frente a la contabilidad; contable frente a fiscal (10) | calcular el ajuste del impuesto | mensual; la fiscal, al cierre |
| 10 | si merece la pena el proyecto propuesto; si la fotovoltaica cumple (8) | aprobar la inversión | a demanda |
| 11 | presupuesto de 2027 por centro (1) | aprobar el presupuesto | anual |

Las preguntas definitivas se fijan en el paso 1, con los datos ya vistos [C, briefing].

## 7. Hipótesis

Se escriben antes de mirar los datos, para que el análisis no las fabrique después. Salen de las cuatro costumbres que
describe la dirección [C, briefing, «El problema»]:

- **H1.** El mantenimiento correctivo explica la mayor parte de la desviación de los centros auxiliares [H].
- **H2.** El sobrecoste del proyecto en curso se veía en el comprometido antes de llegar la mercancía [H].
- **H3.** Parte del gasto de un centro está apuntado en otro. Eso fabrica un ahorro aparente en uno y una
  desviación en el otro [H].
- **H4.** Las obras solares llevan más horas reales que presupuestadas; la diferencia crece con el tamaño de la obra
  [H].

## 8. KPIs y métricas

La definición completa de cada indicador, con su cálculo, su dirección buena y su punto de corte, está en la ficha del
caso, apartado 5 [C, aprobada el 27/11/2026]. Los principales, nombrados en el briefing [C]: ejecución del presupuesto, desviación, disponible, previsión a
terminación, coste por tonelada, margen por obra y amortización sobre gasto total. Los umbrales de cada uno están en
`05_politicas_y_puntos_de_corte.md`.

## 9. Dimensiones y jerarquías

- **Organización:** sociedad, centro de beneficio (planta o división solar), nodo de la jerarquía estándar, centro de
  coste [C, diccionario].
- **Proyectos:** proyecto, elemento PEP; cada obra es un elemento PEP [C].
- **Cuentas:** grupo del PGC, cuenta, naturaleza (gasto, ingreso, balance, coste secundario) y comportamiento (fijo,
  variable, semivariable o mixto) [C, diccionario; el comportamiento es criterio de gestión].
- **Activos:** clase de activo, renglón de la tabla fiscal, centro del activo [C].
- **Tiempo:** ejercicio, periodo y fecha de contabilización (apartado 10).

Una relación que el negocio da por hecha y hay que comprobar: cada partida tiene un solo objeto real, un centro o un
elemento PEP, nunca los dos [C, documentación de SAP; se comprueba en el paso 3].

## 10. El tiempo

- **Periodo de los datos:** de enero de 2023 a octubre de 2026, 46 meses [C, decisión del 26/11/2026].
- **Mes que se cierra:** octubre de 2026. Cualquier «hoy» del caso es el 31/10/2026 [C, briefing].
- **Año:** el ejercicio coincide con el año natural [S].
- **2026 está incompleto:** diez meses. Compararlo con un año entero engaña; se compara contra el presupuesto de los
  mismos meses [S].
- **Qué fecha usa cada cifra:** el gasto, la fecha de contabilización, que es la de la entrada de mercancías; el
  ingreso de una obra, el mes en que termina; la amortización fiscal, el año cerrado (2023 a 2025) [C, diccionario].

## 11. Fuentes y datos que faltan

- **Fuente:** veintidós tablas bajadas del ERP en CSV, con su diccionario y una copia de cada una en Excel para
  consultarla [C, `data/raw/`]. Dos llegaron después de la primera carga: los kilos de reactivos y de bolas de
  molienda consumidos cada mes; el mayor de la contabilidad financiera [C, 27/11/2026].
- **Lo que no está en ningún sistema del caso:** la venta y el cobro del concentrado; la tesorería; el IVA [C,
  briefing, «Alcance»].
- **Lo que hará falta pedir:** el coste de capital de Coureval, para confirmar la tasa de descuento de la pregunta 8,
  que mientras tanto es el 8,20 % del sector [S, `05_politicas_y_puntos_de_corte.md`]; el umbral de desviación de la
  empresa, si no se acepta el propuesto [P, dirección financiera].

## 12. Informes actuales y cifras de control

Coureval compara cada mes el gasto con el presupuesto [C, briefing], pero el informe que usa hoy no se ha entregado
[P, control de gestión]. Mientras tanto, las cifras de control son las de la propia carga, que cualquier informe nuevo
tiene que reproducir:

| Cifra | Valor | Comprobada con |
|---|---:|---|
| partidas del extracto | 11.067 | Python sobre el CSV y DAX en Power BI, 27/11/2026 |
| suma de los importes del extracto, con signo | 66.245.899,53 € | ídem |
| tablas entregadas | 21 | huellas SHA-256 iguales a las del manifiesto, 27/11/2026 |

## 13. Calidad de datos conocida

- Lo que es normal aunque lo parezca: las obras no terminadas a 31/10/2026 llevan vacíos la fecha de fin, las horas
  reales, los costes y el margen; un pedido sin recibir lleva vacía la fecha de recepción [C, diccionario].
- La dirección sabe que parte del gasto está en un centro equivocado [C, briefing]. Cuánto, no consta [P].
- El resto lo dirá el reconocimiento de los datos (paso 2c).

## 14. Requerimientos del informe

- Tres salidas como mínimo: informe ejecutivo de dos o tres páginas, informe final y cuadro de mando [C, briefing].
- El cuadro de mando filtra por centro, cuenta, proyecto, obra y mes [C, briefing].
- Se repite cada mes con los datos del mes siguiente [C, briefing].
- Idioma y formato de números: español, coma decimal y punto de miles en las salidas [S].
- Cada página del cuadro de mando y la portada de cada informe se entienden en cinco segundos: la historia y la cifra
  que importa van delante, y el detalle después [C, dirección financiera, 27/11/2026].

## 15. Quién ve qué y qué se enseña a una IA

- Los datos no tienen personas; clientes, proveedores y comerciales van con código [C, briefing].
- Los responsables de cada centro solo necesitan ver su centro; si el cuadro se comparte con ellos, lleva seguridad por
  filas [S].
- Qué se le enseña a una IA y con qué herramienta lo fija `07_gobernanza_de_la_ia.md`.

## 16. Restricciones

- Herramientas: Excel, Power Query, Power BI, Access y Python [C, decisión del 26/11/2026].
- Los ficheros llegan en CSV y no se tocan; todo cambio se hace en una copia y queda registrado [C, briefing].
- Plazos: no constan [P, dirección financiera].

## 17. Fuera de alcance

- La venta del concentrado, el cobro a clientes, la tesorería y el IVA [C, briefing].
- El detalle técnico del proceso de concentración [C, dirección financiera].
- La contabilización de asientos: el caso lee el extracto, no lo escribe [S].

## 18. Mantenimiento y cambios

- El paquete lo mantiene control de gestión [S].
- Un cambio de regla se pide a la dirección financiera y sigue el procedimiento de cambios del proyecto: se apunta en el
  historial de las reglas y se rehace lo que depende de ella [C, método del proyecto].
- Los datos se pueden regenerar desde su especificación hasta que se apruebe el problema en el paso 1; después, ya no
  [C, método del proyecto, paso 1].

## 19. Límites y puntos abiertos

| Apartado | Estado | Qué falta | A quién se pide |
|---|---|---|---|
| 1. Petición y decisión | amarillo | cuánto dinero tiene que proteger el proyecto | dirección financiera |
| 2. La empresa | verde | | |
| 3. Las personas | amarillo | confirmar los papeles | dirección financiera |
| 4. Vocabulario | verde | | |
| 5. Procesos y estados | verde | | |
| 6. Preguntas | amarillo | se fijan en el paso 1 | dirección financiera |
| 7. Hipótesis | verde | se contrastan con los datos | |
| 8. KPIs | verde | | |
| 9. Dimensiones | verde | | |
| 10. El tiempo | amarillo | confirmar que el ejercicio es el año natural | administración |
| 11. Fuentes | amarillo | confirmar la tasa de descuento con el coste de capital de la empresa | dirección financiera |
| 12. Cifras de control | amarillo | el informe que usa hoy la empresa | control de gestión |
| 13. Calidad conocida | amarillo | cuánto gasto está mal imputado | lo medirá el paso 2c |
| 14. Requerimientos | amarillo | formato de números | dirección financiera |
| 15. Quién ve qué | verde | | |
| 16. Restricciones | amarillo | plazos | dirección financiera |
| 17. Fuera de alcance | verde | | |
| 18. Mantenimiento | amarillo | confirmar quién mantiene el paquete | dirección financiera |

Verde: todo confirmado. Amarillo: hay supuestos. Rojo: falta algo que bloquea una pregunta.

## Fuentes

- `../negocio/00_briefing.md`: la petición de la dirección financiera, aprobada el 26/11/2026.
- La descripción de la empresa validada por la dirección financiera el 26/11/2026.
- `../../data/raw/diccionario.md`: el diccionario de los datos.
- Las decisiones de la dirección financiera del 26 y el 27/11/2026, en el registro de decisiones del proyecto.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | llegan dos tablas: los consumos y el mayor de la financiera; las tablas entregadas pasan de 19 a 21 |
| 1.2 | 27/11/2026 | revisado y aprobado por la dirección financiera: previsión a terminación y KPIs confirmados por las reglas y la ficha; la regla de los cinco segundos en los requerimientos; vocabulario y KPIs en verde |
| 1.3 | 27/11/2026 | llega el presupuesto de mantenimiento en tres partes: veintidós tablas |
