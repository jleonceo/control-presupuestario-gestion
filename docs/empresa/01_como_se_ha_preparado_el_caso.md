---
codigo: CV-CG-01
titulo: "Cómo se ha preparado el proyecto: el trabajo de contexto hecho antes de analizar los datos, dónde está cada parte y qué queda abierto"
version: "1.17"
fecha: 2026-11-28
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Cómo se ha preparado el caso

**En resumen.** Antes de calcular una sola cifra, el caso ha documentado Coureval como lo haría un equipo que entra en
una empresa real. Primero la petición, después los datos y por último nueve documentos de contexto: la empresa y sus
procesos, el sector, la norma que rige cada pregunta, las políticas internas con sus puntos de corte, la gobernanza del
dato y de la IA, la protección de datos y el sistema de gestión ISO. Con ellos, cada pregunta sabe qué parte decide la
ley, qué parte decide la empresa y qué parte es trabajo de datos. Ninguna pregunta queda bloqueada.

## 1. El orden del trabajo

| Cuándo | Qué se hizo | Resultado |
|---|---|---|
| 26/11/2026 | la petición de la dirección financiera, pasada a briefing | once preguntas de partida con la decisión que apoya cada una; aprobado |
| 26/11/2026 | las decisiones que fijan cómo registra la empresa sus datos | el coste real nace con la entrada de mercancías; los proyectos propios se liquidan cada mes al activo en curso |
| 27/11/2026 | la carga de los datos | diecinueve tablas en `data/raw/`, con sus huellas iguales a las del manifiesto y sus cifras de control reproducidas en Power BI; aceptada por la dirección |
| 27/11/2026 | la copia en Excel de cada tabla | cada tabla se abre con doble clic en Excel con sus tildes y sus columnas correctas |
| 27/11/2026 | los nueve documentos de contexto | esta carpeta |
| 27/11/2026 | dos tablas más: los consumos de reactivos y de bolas; el mayor de la financiera | veintiuna tablas en `data/raw/`, las diecinueve anteriores sin cambios. Con ellas la desviación se separa en precio, cantidad y actividad. La financiera se concilia con la analítica |
| 27/11/2026 | el presupuesto de mantenimiento en tres partes: correctivo, preventivo y resto | veintidós tablas en `data/raw/`, las veintiuna anteriores sin cambios. Con él la desviación de mantenimiento se separa por clase (D16) |

El orden importa. Los documentos de contexto se escriben antes de mirar los datos, para que las hipótesis, las reglas y
los puntos de corte no se elijan a la vista de los resultados.

## 2. Qué contesta cada documento

Se leen de lo general a lo concreto. Todos llevan el mismo control documental, como pide ISO 9001 en su apartado 7.5:
código, versión, fecha, quién lo elabora, quién lo revisa, quién lo aprueba y su historial de cambios.

| Código | Documento | Qué contesta |
|---|---|---|
| CV-CG-01 | `01_como_se_ha_preparado_el_caso.md` | este: qué se ha hecho, dónde está y qué queda abierto |
| CV-CG-02 | `02_estudio_previo.md` | quién encarga, qué decide con el resultado, cómo gana dinero cada negocio, qué preguntas van primero, qué hipótesis se contrastan y qué falta por confirmar |
| CV-CG-03 | `03_el_sector.md` | cómo funcionan una concentradora de cobre y una instaladora de autoconsumo, con las cifras públicas que sirven de referencia |
| CV-CG-04 | `04_marco_normativo.md` | qué parte de cada pregunta rige una norma, qué parte es criterio de gestión y qué parte es trabajo de datos; si hace falta una herramienta nueva |
| CV-CG-05 | `05_politicas_y_puntos_de_corte.md` | el calendario de cierre, quién aprueba qué y a partir de qué cifra algo se explica, se avisa o se para |
| CV-CG-06 | `06_gobernanza_del_dato.md` | quién responde de cada dato, de dónde sale cada cifra, qué contrato hay entre quien entrega y quien usa los datos y qué queda registrado |
| CV-CG-07 | `07_gobernanza_de_la_ia.md` | qué IA se usa, cómo se clasifica según el Reglamento europeo de IA, qué dato puede entrar en ella y qué decide siempre una persona |
| CV-CG-08 | `08_proteccion_de_datos.md` | qué columnas tocarían a una persona si los datos fueran reales y qué se haría con ellas |
| CV-CG-09 | `09_sistema_de_gestion_iso.md` | qué piden ISO 9001 e ISO 14001 al proceso y qué registros deja cada mes |

El briefing, que es la petición con las palabras de la empresa, está en `../negocio/00_briefing.md`.

## 3. Las tres capas de cada pregunta

El encaje del documento CV-CG-04 ordena todo el caso. En cada pregunta separa tres cosas:

- **la norma:** el PGC y la Ley del Impuesto sobre Sociedades entran en la valoración y la amortización de los
  activos, en las preguntas 6 a 11. El PGC rige también a qué ejercicio va un gasto y cuándo una compra es
  inmovilizado, lo que se comprueba al conciliar la financiera con la analítica. Se aplica con su artículo y nunca se
  elige;
- **el criterio de gestión:** el presupuesto, el comprometido, el disponible, las desviaciones, el reparto de los
  auxiliares y la evaluación de inversiones. Lo fija la empresa por escrito antes de calcular;
- **el trabajo de datos:** cargar, cruzar y calcular, con cada cifra cuadrada por dos vías.

Cómo se trabaja cada pregunta con ese reparto lo dice el documento CV-CG-04, en su apartado 4: sigue el procedimiento
de control presupuestario y de gestión, con dos piezas posibles que se deciden si una tarea las necesita. Los métodos
de las cuatro preguntas que no tenían uno escrito (el presupuesto, la previsión de cierre, la previsión a terminación y
la evaluación de inversiones) ya están fijados en las reglas de negocio.

## 4. Las reglas de negocio y los puntos de corte

Las reglas internas que el caso necesita están en el documento CV-CG-05. Pasan a las reglas de negocio del caso en el
paso E del método. Cada una lleva su marca:

- **[C] confirmada** por la dirección, con su fecha;
- **[S] supuesto** del equipo, que se puede cambiar hasta que se apruebe el problema en el paso 1;
- **[P] pendiente**, con la persona a quien se pide.

De los ocho puntos de corte, dos están confirmados: el pedido abierto más de seis meses y el cuadre al céntimo. Los
otros seis eran supuestos del equipo y quedaron confirmados al aprobar el problema, el 27/11/2026: el umbral de desviación, el aviso de disponible, la vigilancia y el aviso de los
proyectos, las horas de más de una obra y la tasa de descuento, el 8,20 % que da Damodaran como coste de capital del
sector de metales y minería.

## 5. Las decisiones que ya ha tomado la dirección

| Fecha | Decisión |
|---|---|
| 26/11/2026 | el periodo de análisis va de enero de 2023 a octubre de 2026; el mes que se cierra es octubre de 2026 |
| 26/11/2026 | la planta trata 1,2 millones de toneladas de mineral al año |
| 26/11/2026 | la producción perdida se valora al precio medio del cobre de 2025 |
| 26/11/2026 | las obras solares se venden a precio de mercado; los gastos generales de la división van a su propio centro |
| 26/11/2026 | el criterio contable: siete cuentas que la norma deja elegir, con la recomendación del equipo |
| 26/11/2026 | la amortización contable y la fiscal se calculan por separado, cada una con su norma; Coureval no se acoge a la libertad de amortización |
| 26/11/2026 | las herramientas: Excel, Power Query, Power BI, Access y Python |
| 27/11/2026 | los datos se aceptan como entrega para el caso |
| 27/11/2026 | el contexto se documenta dentro del sistema de gestión de Coureval, certificado en ISO 9001 e ISO 14001 |
| 27/11/2026 | el CSV es la entrega oficial de cada tabla; la copia en Excel, solo para consultar |
| 27/11/2026 | las inversiones se descuentan al coste de capital del sector, el 8,20 %, hasta que la empresa dé el suyo |
| 27/11/2026 | se reciben los consumos y el mayor de la financiera; las reglas añaden la conciliación (D14) y quién responde de cada parte de la desviación (D15) |
| 27/11/2026 | el presupuesto de mantenimiento se parte en correctivo (35 %), preventivo (42 %) y resto; nueva D16 |
| 27/11/2026 | un pedido cuenta como avisado si se pidió antes del mes en que se recibe; nueva D17 |
| 27/11/2026 | la amortización empieza el mes siguiente a la entrada en funcionamiento, por meses enteros; donde la norma deja elegir, un criterio fijo explicado en la memoria |
| 27/11/2026 | cada desviación que se enseña lleva al lado si es favorable o desfavorable; el cálculo sigue siendo real − presupuesto |
| 27/11/2026 | el diseño del modelo de datos, aprobado; en expedición, 17.560 t de concentrado presupuestadas al año; la fotovoltaica, con las toneladas de trituración |
| 27/11/2026 | las reglas de transformación, aprobadas: la transformación hace los cruces que dejan las tablas del análisis y el análisis de cada pregunta, los que calculan su respuesta |
| 28/11/2026 | molienda y flotación se presupuestan con su propio rendimiento sobre trituración; trituración y los auxiliares siguen con 1,2 millones de toneladas |
| 28/11/2026 | el presupuesto de 2027 se reparte por meses con el peso de cada mes en el real de 2023 a 2025 |
| 28/11/2026 | la cifra que mide valor se calcula solo con el sobrecoste que pasa por pedidos; el resto se da aparte |
| 28/11/2026 | cada comparación entre presupuesto y real lleva F o D, también los indicadores, los recuentos y las conclusiones; la diferencia real − presupuesto flexible se llama «desviación global» |
| 28/11/2026 | se calcula siempre con todos los decimales y solo se redondea al enseñar, con los decimales fijados por magnitud; el peso de agosto sale de la energía de la planta sin la división solar, 73,00 % |

## 6. Límites y puntos abiertos

Ninguna pregunta queda bloqueada. Lo que se confirma con la dirección financiera:

- el coste de capital de Coureval, que sustituiría a la tasa de descuento del sector;
- cuánto dinero tiene que proteger el proyecto para darse por bueno;
- los papeles de cada persona y quién mantiene el paquete mensual;
- el informe de gasto frente a presupuesto que la empresa usa hoy;
- los plazos de entrega;
- el día en que administración entrega cada mes los datos.

Lo que se ha consultado y no consta:

- el texto de las normas ISO, que es de pago;
- el anexo III y el artículo 4 modificado del Reglamento de IA en su texto oficial;
- el tamaño de Coureval a efectos de la Ley de Sociedades de Capital;
- un método publicado de presupuestación y de previsión: los dos documentos de AECA que lo tratan son de pago.

## 7. Lo que sigue

Ya están hechos la ficha del caso (dónde está la empresa, el momento, el objetivo, las palancas y los indicadores), la
estructura de trabajo, las reglas de negocio y los datos necesarios. El paso 2a, proteger los datos personales, no se
aplica, porque los datos no tienen personas. La dirección financiera revisó y aprobó estos nueve documentos el 27/11/2026.
El reconocimiento de los datos (2c) y la aprobación del problema (1) se hicieron el 27/11/2026. Sigue la revisión de
los procedimientos del caso (2b).

## Fuentes

- `../negocio/00_briefing.md`: la petición de la dirección financiera.
- Los documentos CV-CG-02 a CV-CG-09 de esta carpeta.
- `../../data/raw/README.md`: la entrega de los datos.
- `../negocio/registro-de-decisiones.md` (CV-CG-13): cada decisión de la dirección con su fecha.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | la llegada de los consumos y del mayor de la financiera, en el orden del trabajo y en las decisiones |
| 1.2 | 27/11/2026 | revisado y aprobado por la dirección financiera: el apartado 3 remite al CV-CG-04 y a las reglas; el 7 dice lo que sigue |
| 1.3 | 27/11/2026 | el apartado 3 sigue a la versión 1.2 del CV-CG-04: la norma, en las preguntas 6 a 11 y en la conciliación; aprobado por la dirección financiera |
| 1.4 | 27/11/2026 | el apartado 7 dice que los nueve documentos están revisados y aprobados |
| 1.5 | 27/11/2026 | el presupuesto de mantenimiento en tres partes, en el orden del trabajo y en las decisiones |
| 1.6 | 27/11/2026 | el pedido avisado (D17), en las decisiones |
| 1.7 | 27/11/2026 | el inicio de la amortización, en las decisiones |
| 1.8 | 27/11/2026 | el problema aprobado; los seis supuestos, confirmados |
| 1.9 | 27/11/2026 | las fuentes enlazan el registro de decisiones (CV-CG-13) |
| 1.10 | 27/11/2026 | la desviación con su palabra, favorable o desfavorable, en las decisiones |
| 1.11 | 27/11/2026 | el diseño del modelo y las dos cuestiones que resolvió, en las decisiones |
| 1.12 | 27/11/2026 | las reglas de transformación, en las decisiones |
| 1.13 | 28/11/2026 | las toneladas de molienda y flotación, en las decisiones |
| 1.14 | 28/11/2026 | el perfil mensual del presupuesto de 2027, en las decisiones |
| 1.15 | 28/11/2026 | la cifra que mide valor sin los centros que no compran con pedidos, en las decisiones |
| 1.16 | 28/11/2026 | F o D en toda comparación con el presupuesto y la desviación global, en las decisiones |
| 1.17 | 28/11/2026 | el redondeo y los decimales, en las decisiones |
