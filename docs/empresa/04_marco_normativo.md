---
codigo: CV-CG-04
titulo: "Marco normativo y encaje del caso: qué parte de cada pregunta rige una norma, qué parte es criterio de gestión y qué parte es trabajo de datos"
version: "1.5"
fecha: 2026-11-27
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Marco normativo y encaje del caso

**En resumen.** El caso es híbrido, pero la norma solo entra en una parte pequeña. La rigen el Plan General de
Contabilidad (PGC) y la Ley del Impuesto sobre Sociedades (LIS) en seis puntos: a qué ejercicio va un gasto, cuándo una
compra es inmovilizado y no gasto, cómo se valora un activo, cómo se amortiza, cuándo se da de baja y cuánto de la
amortización se deduce en el impuesto. Todo lo demás es criterio de gestión, que la empresa fija y puede cambiar: el
presupuesto, el comprometido, el disponible, las desviaciones, el reparto de los auxiliares, la previsión de los
proyectos y la evaluación de inversiones. SAP no añade norma: fija cómo se registra cada dato.

Por eso el caso se trabaja en tres capas:

- **Norma:** se aplica tal cual, con su artículo citado. Nunca se elige.
- **Criterio de gestión:** lo fija la dirección financiera por escrito antes de calcular
  (`05_politicas_y_puntos_de_corte.md`) y pasa a las reglas de negocio.
- **Trabajo de datos:** cargar, limpiar, cruzar y calcular con las herramientas del caso, con cada cifra cuadrada por
  dos vías.

## 1. La norma que rige el caso

Todas las citas se han leído en el texto oficial de cada norma.

| Qué rige | Norma | Qué dice, en corto |
|---|---|---|
| a qué ejercicio va un gasto | PGC, Marco conceptual, apartado 3.º, principio 2 (devengo) | los gastos se imputan al ejercicio al que afectan, «con independencia de la fecha de su pago o de su cobro» |
| maquinaria e instalaciones técnicas | PGC, norma de registro y valoración (NRV) 3.ª, letra c | su valor comprende todos los gastos de adquisición hasta su puesta en condiciones de funcionamiento |
| renovación, ampliación o mejora | PGC, NRV 3.ª, letra f | va al activo si aumenta la capacidad, la productividad o la vida útil; el elemento sustituido se da de baja |
| valor de entrada de un activo comprado o construido por la propia empresa | PGC, NRV 2.ª, apartado 1 | se valora por su precio de adquisición o su coste de producción; el coste de producción suma los materiales, los costes directos y la parte razonable de los indirectos del periodo de construcción |
| gastos financieros del activo | PGC, NRV 2.ª, apartado 1 | se activan solo si el activo tarda más de un año en estar en condiciones de uso y hay financiación ajena |
| amortización contable | PGC, NRV 2.ª, apartado 2.1 | obligatoria, «de manera sistemática y racional en función de la vida útil de los bienes»; la vida útil la estima la empresa |
| cuándo empieza la amortización | Agencia Tributaria, manual práctico de Sociedades 2025, ejemplo de la amortización acelerada | desde la entrada en funcionamiento del elemento, en la contable y en la fiscal; cómo se cuenta el primer mes lo fija la empresa |
| baja de un activo | PGC, NRV 2.ª, apartado 3 | cuando se vende o no se esperan rendimientos; la diferencia con su valor contable va a resultados |
| un criterio elegido entre varios | PGC, Marco conceptual, apartado 3.º, principio 3 (uniformidad) | «deberá mantenerse en el tiempo y aplicarse de manera uniforme»; si cambia, se explica en la memoria con su efecto |
| lo que se explica de la amortización | PGC, tercera parte, modelo de memoria, notas 4 y 5 | los criterios de amortización del inmovilizado material; las vidas útiles o coeficientes y los métodos de cada clase |
| carácter obligatorio | PGC, segunda parte, NRV 1.ª | las normas de registro y valoración «son de aplicación obligatoria» |
| amortización deducible | LIS, art. 12.1.a | tabla con un coeficiente lineal máximo y un periodo máximo por clase de elemento |
| otros métodos fiscales | LIS, art. 12.1.b a e | porcentaje constante, números dígitos, plan aceptado por Hacienda o justificación del importe; son opcionales |
| libertad de amortización de bienes pequeños | LIS, art. 12.3.e | elementos nuevos de hasta 300 € por unidad, con un límite de 25.000 € por periodo; opcional |
| gasto no contabilizado | LIS, art. 11.3.1.º | no se deduce lo que no está en la contabilidad, salvo la libertad de amortización y la amortización acelerada |
| coste de lo producido | Resolución del ICAC de 14/04/2015 | criterios de imputación de indirectos razonables y mantenidos en el tiempo; la subactividad va a gasto |

**Lo que se sigue de ahí para el caso:**

- La amortización contable y la fiscal son dos cálculos distintos. La fiscal de un año no pasa del máximo de la tabla
  y la fiscal acumulada no pasa de la contable acumulada. Si la contable va más deprisa, el exceso es un ajuste
  positivo en el impuesto que revierte en los años siguientes (manual de Sociedades 2025 de la AEAT).
- Donde la norma deja elegir, Coureval fija su criterio en las políticas (`05_politicas_y_puntos_de_corte.md`,
  apartado 6), lo mantiene y lo explica en la memoria. El primer caso es la amortización: empieza el mes siguiente a
  la entrada en funcionamiento y va por meses enteros.
- La instalación fotovoltaica que la división solar monta para la planta entra en el activo por su coste de
  producción, sin margen.
- La Resolución del ICAC rige la valoración de lo que se fabrica. Para repartir los auxiliares en el coste por tonelada
  se usa como buena práctica, no como obligación: tratarla como obligatoria en el reparto de gestión es un error
  frecuente.

## 2. El encaje de cada pregunta

| # | Pregunta del briefing | Norma | Criterio de gestión | Trabajo de datos | Herramienta |
|---:|---|---|---|---|---|
| 1 | presupuesto de 2027 por centro | ninguna | método de presupuestación y estacionalidad | real de 2023 a 2026 por centro, cuenta y mes | Python o Excel; Power BI para enseñarlo |
| 2 | cierre de 2026 por centro | ninguna | real a octubre más lo que queda; cómo se estima lo que queda | real y presupuesto de noviembre y diciembre | Python; Power BI |
| 3 | pedidos abiertos de más de seis meses y gasto en un centro que no le toca | ninguna | el plazo de seis meses (briefing) y qué es un centro que no le toca | pedidos, extracto y presupuesto cruzados | Power Query o SQL; Python |
| 4 | disponible de cada centro en octubre | ninguna | disponible = presupuesto del año − comprometido − real | presupuesto, pedidos y extracto a 31/10/2026 | Power BI (DAX) |
| 5 | desviaciones sobre el umbral, en precio y cantidad | ninguna | el umbral (D1); el presupuesto flexible, con la desviación separada en actividad, precio y cantidad (D4); quién responde de cada parte (D15) | extracto, presupuesto, actividad, consumos de reactivos y bolas en kilos, presupuesto de mantenimiento por clase y horas de obra | Python; Power BI |
| 6 | coste por tonelada tras repartir los auxiliares | solo como buena práctica: Resolución del ICAC de 2015 | las claves de reparto y el método (directo, escalonado o recíproco) | extracto, claves de reparto y toneladas | Python |
| 7 | proyecto que acabará por encima de lo aprobado | PGC, NRV 2.ª, solo para valorar el activo propio | previsión a terminación = suma, en cada elemento del proyecto, de lo mayor entre su presupuesto y su real más su comprometido | extracto, pedidos y elementos PEP | Power BI; Python |
| 8 | si merece la pena el proyecto propuesto; si la fotovoltaica ahorra lo prometido | PGC, NRV 2.ª, para el coste de la fotovoltaica | VAN, TIR y plazo de recuperación; la tasa de descuento | flujos del proyecto propuesto; energía comprada antes y después | Python o Excel |
| 9 | registro de activos frente al balance; altas y bajas | PGC, NRV 2.ª, apartados 1 y 3 | el procedimiento de cuadre mensual | activos, amortizaciones y balance del inmovilizado | Python; Power BI |
| 10 | amortización del registro frente a la contabilidad; contable frente a fiscal | PGC, NRV 2.ª 2.1; LIS, art. 12 y art. 11.3.1.º | qué se revisa cada mes y qué al cierre | activos, amortizaciones, extracto y mayor de la financiera | Python |
| 11 | margen de cada obra y horas de más | ninguna para la obra de un cliente; PGC, NRV 2.ª, para la fotovoltaica propia | margen directo de la obra; horas reales frente a presupuestadas | obras solares | Power BI; Python |

Las tres fuentes (la normativa contable y fiscal, la bibliografía de control de gestión y la documentación de SAP)
coinciden en lo esencial: la norma está en las preguntas 6, 7, 8, 9, 10 y 11, solo en la parte de valoración y
amortización.
La documentación de SAP no aporta norma en ninguna pregunta. La bibliografía de control de gestión documenta tres
métodos: el reparto primario y secundario con la tasa de cada centro (pregunta 6), la descomposición de desviaciones
(pregunta 5) y los márgenes (pregunta 11).

La conciliación de la financiera con la analítica (D14) no es una pregunta: es la comprobación previa de todas. Dos de
sus cuatro clases de diferencia tocan norma:

- **Periodificación.** El devengo rige el ejercicio. Que la financiera apunte un gasto de una vez y la analítica lo
  reparta por meses es criterio de gestión: en el año cerrado las dos cuadran.
- **Imputación errónea.** Una compra de maquinaria cargada a una cuenta de gasto va en contra de la NRV 2.ª (apartado
  1) y de la NRV 3.ª (letra c). Se corrige con su responsable.

Las otras dos, la partida que solo está en la financiera y el coste secundario, son criterio de gestión.

## 3. Lo que aporta SAP

SAP no es norma, pero fija cómo se registra cada dato. El caso lo imita:

- cada partida de gasto tiene un solo objeto real, un centro de coste o un elemento PEP;
- el compromiso nace con el pedido y pasa a coste real con la entrada de mercancías;
- el presupuesto obliga y el plan no; el control de disponibilidad avisa antes de agotarlo;
- el plan se guarda por categoría, no por versión;
- cada activo tiene una amortización por área: la 1 para la contable y la 15 para la fiscal, como en el ejemplo de SAP.

## 4. Cómo se trabaja cada pregunta

El caso sigue el procedimiento de control presupuestario y de gestión del proyecto, escrito para las trece tareas del
puesto. Ese procedimiento fija las decisiones que se toman antes de mirar los datos y, para cada tarea, la herramienta
principal, la segunda vía de cuadre, lo que hace la IA, lo que decide la persona y el caso que tiene que salir mal.
También documenta, con su fuente, los cuatro métodos que no recogía ninguna de las fuentes de este documento: el
presupuesto (1), la previsión de cierre (2), la previsión a terminación (7) y la evaluación de inversiones (8).

En cada pregunta se reparte así:

- la norma se aplica leyendo su texto oficial, pregunta por pregunta;
- el criterio de gestión queda fijado por escrito en las políticas de la empresa (`05_politicas_y_puntos_de_corte.md`)
  y pasa a las reglas de negocio;
- el trabajo de datos lo hacen los procedimientos comunes de calidad, corrección, transformación, modelado, integración
  y análisis exploratorio, con la herramienta que pide cada tarea.

Algunas tareas pueden necesitar una pieza que hoy no existe. Las candidatas son el control del gasto y de la inversión
(preguntas 3, 4 y 7) y el registro de activos con sus amortizaciones (preguntas 9 y 10). Decidido el 27/11/2026: no se
crea ninguna. Sus cálculos están como funciones de control de gestión en `scripts/07_indicadores.py`. Una
pieza nueva solo se crea si una tarea falla con ellas; entonces se prueba con un caso que tiene que salir mal.

## 5. Límites y puntos abiertos

- Qué áreas de amortización usa una empresa española en SAP: se toman la 1 y la 15 del ejemplo de SAP.
- El vínculo exacto entre la obra, el pedido de venta y el elemento PEP en SAP.
- El tamaño de Coureval a efectos de la Ley de Sociedades de Capital: el briefing da el gasto, pero no el activo ni la
  cifra de negocios del grupo, que son los que deciden el modelo de cuentas y la auditoría.
- Si una compra de maquinaria cargada a gasto sustituye a otra máquina o se suma a las que hay: los datos pueden no
  decirlo. Decide si la NRV 3.ª, letra f, obliga a dar de baja la sustituida.
- Un método publicado de presupuestación y de previsión: los dos documentos de AECA que lo tratan son de pago y no se
  han comprado.

## Fuentes

Leídas entre el 26 y el 27/11/2026:

- Real Decreto 1514/2007, por el que se aprueba el Plan General de Contabilidad: Marco conceptual, apartado 3.º
  (principios contables); normas de registro y valoración 1.ª a 3.ª; tercera parte, modelo de memoria, notas 4 y 5.
- Ley 27/2014, del Impuesto sobre Sociedades: artículos 11 y 12.
- Resolución del ICAC de 14 de abril de 2015, sobre el coste de producción.
- Agencia Tributaria, Manual práctico de Sociedades 2025.
- CUNEF, fundamentos del cálculo de costes; Universidad de Oviedo, asignación de costes indirectos (tema 4); CEF,
  artículo sobre el análisis de desviaciones.
- Documentación oficial de SAP sobre contabilidad de costes, proyectos y activos fijos.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | el apartado 4 remite al procedimiento de control de gestión y deja abiertas las piezas que pueden faltar |
| 1.2 | 27/11/2026 | el devengo y la NRV 3.ª entran en la norma; las filas 5, 7 y 10 siguen las reglas de negocio 1.1; la conciliación de la financiera con la analítica, con su norma; la compra de maquinaria que sustituye a otra, en los límites |
| 1.3 | 27/11/2026 | la fila 5 añade el presupuesto de mantenimiento por clase |
| 1.4 | 27/11/2026 | cuándo empieza la amortización, la uniformidad y lo que la memoria explica de la amortización entran en la norma; los criterios con margen, en las políticas y en la memoria |
| 1.5 | 27/11/2026 | las dos piezas candidatas: no se crea ninguna; sus cálculos van en las funciones de control de gestión del script de indicadores |
