---
titulo: El briefing · controlar cada mes el gasto, las inversiones y los activos de Coureval
estado: aprobado por la dirección financiera el 26/11/2026; las preguntas son de partida y se fijan al aprobar el problema
fecha_documento: 2026-11-26
dueno: dirección financiera (decide) · equipo de análisis de datos (redacta)
fuentes: la dirección financiera, 26/11/2026; cómo funciona la empresa, validado por la dirección; las trece tareas de partida
---

# Briefing · Control presupuestario y de gestión de Coureval

| De: | Dirección financiera (supuesto) |
|---|---|
| Para: | Equipo de análisis de datos |
| Fecha: | 26/11/2026 |

## La empresa
| Empresa | Coureval, grupo industrial español (supuesto) |
|---|---|
| Sector | Concentración de mineral de cobre en una planta propia; montaje de instalaciones solares de autoconsumo para clientes |
| Tamaño | Unas 100 personas en la planta, que trata 1,2 millones de toneladas de mineral al año; unas 150 obras solares al año; de 15 a 20 millones de euros de gasto anual de la planta (supuesto) |
| Clientes y mercado | El concentrado se vende a fundiciones; las obras solares, a una cartera estable de clientes (supuesto). La venta del concentrado no está en los datos |
| Sistemas | Un ERP del que se baja un extracto de partidas por centro de coste, elemento de proyecto u obra; pedidos de compra, registro de activos, presupuesto y registro de paradas de los equipos (supuesto) |

## El problema
La planta trata el mineral en cuatro centros (trituración, molienda, flotación y expedición) que sostienen otros cuatro
(mantenimiento, energía y servicios, laboratorio y administración). La división solar vende y monta obras con sus
propios operarios. Cada mes se compara lo gastado con lo presupuestado, pero cuatro costumbres cuestan dinero (supuesto):
- el mantenimiento correctivo gasta más de lo presupuestado en los centros auxiliares;
- nadie revisa el comprometido, así que el sobrecoste de un proyecto aparece cuando llega la factura;
- parte del gasto se apunta en un centro distinto del que lo tenía presupuestado;
- las obras solares se presupuestan con menos horas de las que llevan.

Lo que cuesta hoy no consta.

## Contexto
La dirección financiera quiere saber antes de cada factura dónde se va el dinero y cómo cerrará el año (supuesto). Hay
un proyecto en curso cuya previsión ya pasa de lo aprobado, otro pendiente de aprobar y una instalación fotovoltaica en
la propia planta, montada por la división solar, que se terminó en 2026. Empieza por el cierre de octubre de 2026. Si
sale bien, el paquete de control se repetiría cada mes con las mismas cifras para la dirección y para cada responsable.

## Objetivos
1. Medir cada mes el gasto de cada centro frente a su presupuesto y explicar las desviaciones por sus causas.
2. Detectar antes de la factura los proyectos y los centros que se van a pasar de lo aprobado.
3. Conocer el coste por tonelada de cada centro y el margen de cada obra solar.
4. Llevar el registro de activos y sus amortizaciones cuadrado con el balance.

## Preguntas de partida
Son las preguntas que la empresa quiere contestar. Se revisan con los datos y se fijan al aprobar el problema.
1. ¿Cuánto hay que presupuestar en 2027 para cada centro? (decidir el presupuesto del año siguiente)
2. ¿En cuántos euros cerrará 2026 cada centro, con el real a octubre más lo que queda? (corregir a tiempo lo que se va
   a pasar)
3. ¿Qué pedidos llevan más de seis meses abiertos y qué gasto está apuntado en un centro que no le toca? (limpiar el
   comprometido y corregir la imputación)
4. ¿Cuántos euros le quedan disponibles a cada centro en octubre, contando el comprometido? (aprobar o parar un pedido)
5. ¿Qué desviaciones pasan del umbral? ¿Cuánto de cada una se debe al precio y cuánto a la cantidad, en la planta y en
   las horas de las obras? (pedir la explicación a quien responde de cada causa)
6. ¿Cuántos euros cuesta la tonelada en cada centro principal después de repartir los auxiliares? (fijar la clave de
   reparto y vigilar la eficiencia)
7. ¿Qué proyecto acabará por encima de lo aprobado y por cuántos euros? (ampliar el presupuesto o recortar alcance)
8. ¿Merece la pena el proyecto propuesto (valor actual neto, tasa interna de rentabilidad y plazo de recuperación)? ¿La
   fotovoltaica ahorra la energía que prometió? (aprobar la inversión y aprender de la anterior)
9. ¿Cuadra el registro de activos con el balance? ¿Qué activos se dieron de alta y de baja? (cerrar el mes con el
   inmovilizado correcto)
10. ¿Cuadra la amortización del registro con la contabilidad? ¿En qué clases se separa la contable de la fiscal?
    (calcular el ajuste del impuesto)
11. ¿Qué margen deja cada obra solar y cuántas horas de más llevan frente a las presupuestadas? (corregir cómo se
    presupuesta una obra)

Las conclusiones tienen que poder convertirse en pasos concretos que adelanten cada decisión de gasto e inversión a
antes de la factura.

## Alcance
- Periodo: de enero de 2023 a octubre de 2026, mes a mes; el mes que se cierra es octubre de 2026.
- Fuentes: los ficheros que baja el ERP (extracto de partidas, pedidos, presupuesto, activos y amortizaciones,
  proyectos, paradas de los equipos, obras, actividad, energía y claves de reparto).
- Qué entra y qué queda fuera: entran el gasto, las inversiones, los activos y las obras solares. Quedan fuera la venta
  del concentrado, el cobro a clientes, la tesorería y el IVA.
- Indicadores principales: ejecución del presupuesto, desviación, disponible, previsión a terminación, coste por
  tonelada, margen por obra y amortización sobre gasto total.

## Entregables
- Informe ejecutivo para el equipo directivo, de dos páginas y tres como mucho, con las conclusiones, el plan de acción
  y el trabajo realizado.
- Informe final con la respuesta a cada pregunta, sus límites y las decisiones propuestas.
- Cuadro de mando para seguir el gasto, las inversiones y los activos de cada mes, con filtros por centro, cuenta,
  proyecto, obra y mes.
- El paquete de cierre de cada mes, que se repite con los datos del mes siguiente.
- Plazos: no consta.

## Cómo se trabaja
- Acceso a los datos: los ficheros llegan en CSV y no se tocan; todo cambio se hace en una copia y queda registrado.
- Método: técnicas que se puedan explicar a quien va a usar el resultado. Las cifras se calculan con código o con las
  herramientas de datos (Excel, Power Query, Power BI, Access y Python) y cuadran con la contabilidad antes de
  enseñarse.
- Confidencialidad: los datos no tienen personas. Clientes, proveedores y comerciales van con código.
- Transparencia: los métodos y las herramientas se explican en la documentación técnica.
- Acciones: cada conclusión acaba en una propuesta práctica, o en lo que faltaría saber para proponerla.

## Quién está
| Papel | Quién |
|---|---|
| Encarga y decide | Dirección financiera (supuesto) |
| Usa el resultado | La dirección y los responsables de cada centro, proyecto y obra (supuesto) |
| Da los datos | Administración, desde el ERP (supuesto) |
| Valida las cifras | Control de gestión (supuesto) |
