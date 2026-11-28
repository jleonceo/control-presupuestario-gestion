---
codigo: CV-CG-06
titulo: "Gobernanza del dato de Coureval: quién responde de cada dato, de dónde sale, qué contrato hay entre quien lo produce y quien lo usa y qué queda registrado"
version: "1.4"
fecha: 2026-11-27
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Gobernanza del dato

**En resumen.** La gobernanza del dato contesta tres preguntas sobre cada cifra del caso: de dónde salió, cuánto vale y
quién responde de ella. Este documento las contesta para Coureval y responde a las cinco preguntas que todo proyecto
de datos tiene que dejar escritas.

La gobernanza de la IA, que gobierna lo que hace la herramienta sobre estos datos, está aparte en
`07_gobernanza_de_la_ia.md`.

## 1. Los papeles

| Papel | En Coureval | Qué hace |
|---|---|---|
| Dueño del dato | administración, para el extracto, los pedidos, los activos, los consumos y el mayor de la financiera; cada responsable de centro, para lo que imputa | responde de que lo registrado es correcto |
| Dueño de las reglas | dirección financiera | decide qué significa cada campo y qué se hace con él |
| Quien consume | la dirección y los responsables de cada centro, proyecto y obra | usa el paquete mensual y puede reclamar |
| Quien procesa | control de gestión, con el equipo de análisis y su asistente de IA | aplica las reglas sin inventar ninguna |
| Quien aprueba los cambios | dirección financiera | firma un cambio de regla o de punto de corte |

Los papeles son supuestos del equipo, sacados del briefing. Se confirman con la dirección financiera.

## 2. Las cinco preguntas del proyecto

1. **¿Quién produce el dato, quién lo consume y quién decide las reglas?** Lo produce el ERP, que administra
   administración; lo consumen la dirección y los responsables; las reglas las decide la dirección financiera.
2. **¿Qué columnas son datos personales y de qué clase?** Ninguna. Clientes, proveedores y comerciales van con código;
   los responsables de centro, por su cargo. El detalle, en `08_proteccion_de_datos.md`.
3. **¿Qué nivel tiene la información y con qué herramienta se va a tratar?** Confidencial: son costes, presupuestos e
   inversiones de la empresa. Se trata con las herramientas autorizadas del apartado 5.
4. **¿Hace falta contrato de datos?** Sí, uno corto: hay un consumidor, control de gestión, que no es quien produce y
   que depende de que cada carga llegue completa y a tiempo. Está en el apartado 4.
5. **¿Qué queda registrado de cada ejecución?** El registro de transformaciones, el sello de carga de cada informe y
   el historial de las reglas (apartado 7).

## 3. De dónde sale cada cifra

Cada cifra del paquete se puede seguir hasta su fila de origen por este camino:

1. **ERP:** las partidas, los pedidos, los activos, el presupuesto, los proyectos, los consumos de materiales y el mayor
   de la financiera se registran en el ERP de Coureval.
2. **Extracción:** administración baja veintidós tablas en CSV, con su diccionario y un manifiesto con las filas y la
   huella de cada fichero. Cada tabla lleva además su copia en Excel, solo para consultarla: los cálculos leen el CSV.
3. **`data/raw/`:** los ficheros se guardan tal como llegan y no se tocan nunca. La copia del 27/11/2026 tiene sus
   veintidós huellas comprobadas contra el manifiesto. Tres tablas llegaron ese mismo día después de la primera carga:
   los consumos, el mayor de la financiera y el presupuesto de mantenimiento en tres partes. Las otras diecinueve no
   cambiaron.
4. **Transformación:** todo cambio se hace en una copia, con un script. Queda en el registro de transformaciones.
   Ningún dato derivado se edita a mano.
5. **Salidas:** el cuadro de mando y los informes leen solo de las tablas transformadas. Cada uno dice la fecha de
   los datos que usa.

## 4. El contrato de datos entre administración y control de gestión

| Parte | Qué se acuerda |
|---|---|
| Qué se entrega | las veintidós tablas del diccionario, en CSV UTF-8, coma como separador y punto decimal; con cada tabla, una copia en Excel para consultarla con doble clic, que sale de la misma extracción y dice lo mismo que su CSV |
| Dónde | la carpeta `data/raw/` del caso, una subcarpeta por fecha de carga si hay varias |
| Cuándo | el segundo día hábil de cada mes, con el mes anterior cerrado [supuesto] |
| Qué garantiza quien entrega | el manifiesto con las filas y la huella de cada tabla; el mayor de la financiera del mismo cierre, para conciliarlo con el extracto |
| Qué comprueba quien recibe | las huellas y las filas contra el manifiesto antes de usar nada; en cada cierre, la conciliación de la financiera con la analítica, con cada diferencia en su clase (reglas de negocio, D14) |
| Qué pasa si algo no cuadra | no se usa la carga; se devuelve a administración con lo que no cuadra |
| Quién responde | administración, de la carga; control de gestión, de lo que calcula con ella |

## 5. Qué dato va a qué herramienta

La información de Coureval se clasifica en cuatro niveles. El permiso lo decide la combinación del nivel y la
herramienta:

| Nivel | Qué es en Coureval | Herramientas permitidas |
|---|---|---|
| pública | lo publicado en las cuentas anuales | cualquiera |
| interna | estructura de centros, plan de cuentas, procedimientos | herramientas corporativas, incluida la IA corporativa |
| confidencial | costes, presupuestos, pedidos, inversiones y activos: todo el caso | herramientas corporativas con contrato; la IA solo la autorizada por la empresa, con su cuenta |
| restringida | datos personales y lo protegido por contrato o ley | solo los sistemas autorizados para ese tratamiento; nunca una IA externa |

Los datos del caso no salen del equipo de trabajo. Cada documento de este expediente lleva su nivel en la cabecera,
en el campo `clasificacion`.

## 6. La calidad del dato

- Se revisa con las ocho familias de la lista de calidad común del proyecto, en el paso 3.
- No se inventa ni se rellena un dato: lo que falta se marca como incidencia.
- Un vacío puede significar dos cosas, que el campo no procede o que nadie lo midió. En Coureval hay vacíos que son
  normales: la fecha de fin de una obra no terminada, la fecha de recepción de un pedido no recibido o la fecha de baja
  de un activo que sigue vivo.
- Las reglas de coherencia entre tablas que la carga tiene que cumplir son, como mínimo:
  - cada partida tiene un solo objeto real, un centro o un elemento PEP;
  - lo recibido de cada pedido coincide con sus partidas;
  - la amortización del registro coincide con la del extracto;
  - el balance del inmovilizado coincide con el registro de activos;
  - el mayor de la financiera se concilia con las partidas de la analítica, con cada diferencia en su clase;
  - el importe de cada consumo coincide con las partidas de ese material en su centro y su mes;
  - las tres partes del presupuesto de mantenimiento suman, cada mes, el presupuesto de esa cuenta.

## 7. La trazabilidad

| Qué | Dónde queda |
|---|---|
| qué hay en cada carpeta | el `README.md` de la raíz del repositorio y el de `data/raw/` |
| cada documento, con su código, versión, fecha, estado y quién lo aprueba | su cabecera y su historial de cambios |
| cada cambio a los datos | el registro de transformaciones |
| cada cambio de regla o de punto de corte | el historial al pie de las reglas de negocio |
| cada decisión de la dirección | el registro de decisiones del proyecto |
| cada informe | su sello de carga: fecha de los datos y huella del extracto |

## 8. Límites y puntos abiertos

- Confirmar los papeles y el día de entrega con la dirección financiera.
- Decidir si el contrato de datos de este caso sirve de plantilla para los demás proyectos de la empresa.

## Fuentes

- `../negocio/00_briefing.md`: la petición de la dirección financiera.
- `../../data/raw/README.md` y `../../data/raw/diccionario.md`: la entrega y el diccionario de los datos.
- `07_gobernanza_de_la_ia.md` y `08_proteccion_de_datos.md`, para lo que toca a la IA y a las personas.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | el manifiesto lleva las filas y las huellas de cada tabla, sin totales de control |
| 1.2 | 27/11/2026 | llegan los consumos y el mayor de la financiera: veintiuna tablas |
| 1.3 | 27/11/2026 | revisado y aprobado por la dirección financiera: las tablas nuevas, con su dueño, su lugar en el contrato de datos y sus reglas de coherencia; la conciliación de cada cierre |
| 1.4 | 27/11/2026 | llega el presupuesto de mantenimiento en tres partes: veintidós tablas y una regla de coherencia más |
