---
codigo: CV-CG-10
titulo: "Ficha del caso: qué pide la dirección financiera de Coureval, en qué punto está la empresa, por qué es buen momento y qué palancas e indicadores mueven su gasto"
version: "1.16"
fecha: 2026-12-11
estado: vigente (v1.16); aprobada entera por la dirección financiera el 27/11/2026; cada versión, en el historial de cambios
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Ficha del caso

**En resumen.** Coureval compara cada mes lo gastado con lo presupuestado, pero se entera del sobrecoste cuando ya ha
recibido lo pedido. El caso la lleva de describir lo que pasó a ver a tiempo dónde se va el dinero y cómo cerrará el
año. Propone dos palancas de ahorro: decidir cada gasto mientras todavía es un pedido y presupuestar cada obra solar con
las horas que lleva. La cifra que dirá si sirve es la parte del sobrecoste que se avisó antes de recibir lo pedido.

## 1. El problema

Aprobado por la dirección financiera el 27/11/2026, con las cifras del reconocimiento de los datos. Con él quedaron
confirmados los supuestos de las políticas tal como están, D1, D6, D9, D10 y D12 incluidos. Desde ese día los datos no
se cambian.

### 1.1 La situación

Coureval compara cada mes el gasto con el presupuesto por centro y cuenta. No mira el comprometido ni la actividad de la
planta: se entera del sobrecoste cuando ya ha recibido lo pedido. Los datos lo confirman:
- de enero a octubre de 2026, la planta cerró con una desviación neta favorable de 261.343 € (1,8 % de su
  presupuesto). Dentro, mantenimiento, energía y administración acumulan 465.632 € de desviación desfavorable, el
  sobrecoste de D17. Los otros cinco centros la compensan con 726.976 € de desviación favorable. De los 394.487 € de
  sobrecoste que pasan por pedidos, todos de mantenimiento, el 38,9 % se veía antes en el comprometido (D17). Los
  71.145 € de energía y administración no pasan por pedidos. Los explica entera la amortización de los activos dados
  de alta el 31/03/2026 (la fotovoltaica y los servidores): 98.025 € que el presupuesto no recogía, compensados en
  parte por sus otras cuentas;
- el 82,6 % del comprometido a 31/10/2026 está en 26 pedidos de más de seis meses: 962.471 € de 1.165.515 €. Uno
  de ellos es de un proyecto de inversión, con 700.000 €. Sin él, los centros tienen el 79,3 % de su comprometido en
  pedidos antiguos: 262.471 € de 331.094 €;
- seis combinaciones de centro y cuenta pasan el umbral de explicación en 24 meses o más de 46. Son desviaciones que se
  repiten, de signo distinto. Mantenimiento se pasa: en reparaciones y conservación (622), 23 meses D y 22 F; en
  otros aprovisionamientos (602), 30 D y 12 F. Las otras cuatro pasan el umbral por gastar de menos, F en 143 de sus 144
  meses: flotación y molienda en otros aprovisionamientos (602), expedición en transportes (624) y molienda en suministros (628);
- el mantenimiento correctivo se pasa de su presupuesto en 115.307 € (D) de enero a octubre de 2026;
- las obras solares dejan un margen directo del 48,4 %. La división se queda entre el −1,7 % y el 7,4 % de resultado
  de 2023 a 2025, por debajo del 9,87 % del sector.

### 1.2 Lo que necesita la empresa

Decidir antes de la factura: parar o recortar un pedido, ampliar o recortar un proyecto, presupuestar 2027 y cada obra
con las horas que lleva. Cerrar cada mes con el gasto explicado por su causa y el inmovilizado cuadrado.

### 1.3 Las preguntas

Las once de la petición se mantienen, en su orden. Ninguna sale ni se añade: el descuento de las obras entra en la 11.
Ninguna acaba en un modelo que decida: todas se calculan con las reglas de negocio. Por eso no hay importes económicos
que decidir: la cifra que mide valor es la del apartado 6.

| # | Pregunta | Tarea | Una fila es | Método | Lo que exige, medido | Veredicto |
|---:|---|---|---|---|---|---|
| 1 | ¿Cuántos euros hay que presupuestar en 2027 para cada centro y cuenta, por mes? | CU01 | centro, cuenta y mes | D7, incremental desde el cierre previsto | la reprevisión rehecha a junio acertó la planta con un 2,0 % de error como mucho (2023 a 2025) | se contesta, sin subida de precios (D7) |
| 2 | ¿En cuántos euros cerrará 2026 cada centro? | CU02 | centro, cuenta y mes | reprevisión: real a octubre + presupuesto de noviembre y diciembre, salvo la amortización, que sale del registro de activos | real y presupuesto sin vacíos; por centro, la reprevisión falló hasta un 7,1 % | se contesta |
| 3 | ¿Qué pedidos llevan más de seis meses abiertos y por cuántos euros? ¿Cuánto gasto hay en un centro y una cuenta sin presupuesto? | CU03 | pedido abierto; partida | D3 y D10 | 26 pedidos antiguos con 962.471 €; 49 partidas sin presupuesto | se contesta; ningún pedido trae estado de anulado |
| 4 | ¿Cuántos euros le quedan disponibles a cada centro a 31/10/2026? | CU04 | centro | disponible (reglas, apartado 6) | presupuesto, comprometido y real sin vacíos | se contesta |
| 5 | ¿Qué desviaciones pasan del umbral? ¿Cuántos euros de cada una se deben a la actividad, al precio y a la cantidad? | CU05 | centro, cuenta y mes; obra | D1, D4, D15 y D16 | 297 de 2.189 combinaciones pasan el umbral (13,6 %): 96 D y 201 F; kilos y precio de reactivos y bolas; horas de 558 obras | solo con un límite: los demás aprovisionamientos, los trabajos y los transportes se separan en actividad y desviación global |
| 6 | ¿Cuántos euros cuesta la tonelada en cada centro principal después del reparto? | CU06 | centro principal y mes | D5 | claves y toneladas de los 46 meses | se contesta |
| 7 | ¿Qué proyecto acabará por encima de lo aprobado y por cuántos euros? | CU07 | elemento de proyecto y fin de mes | previsión a terminación y D9 | ampliación de la flotación: 2.750.000 € previstos frente a 2.400.000 € aprobados (D) | se contesta; el estado del proyecto solo está a 31/10/2026 |
| 8 | ¿Qué valor actual neto, tasa interna de rentabilidad y plazo de recuperación tiene el proyecto propuesto? ¿Cuántos kilovatios hora por tonelada ahorra la fotovoltaica? | CU08 | año del proyecto; mes | D6; fotovoltaica (reglas, apartado 7) | flujos de los años 0 a 10; siete meses de fotovoltaica | se contesta el proyecto; la fotovoltaica, solo como revisión adelantada |
| 9 | ¿Cuadra al céntimo el registro de activos con el balance cada mes? ¿Qué activos se dieron de alta y de baja? | CU09 | activo y mes | cuadre del inmovilizado | cuadra al céntimo los 46 meses | se contesta |
| 10 | ¿Cuadra la amortización del registro con la contabilidad? ¿Cuántos euros separan la contable de la fiscal en cada clase? | CU10 | activo y año | D11 | registro, extracto y mayor coinciden al céntimo; fiscal de 2023 a 2025 | se contesta de 2023 a 2025; la fiscal de 2026 no existe hasta cerrar el año |
| 11 | ¿Qué margen directo deja cada obra, en euros y en porcentaje? ¿Cuántas horas de más lleva? ¿Cuánto margen se va en el descuento? | CU07 y CU05 | obra terminada | margen directo (reglas, apartado 6); horas a 22,58 € | 558 obras terminadas con todas sus columnas | se contesta |

CU11 monta el paquete mensual con estas respuestas, CU12 carga y cuadra los datos de los que salen todas. CU13 atiende
las consultas.

### 1.4 En qué ayuda

- **La dirección financiera** aprueba el presupuesto de 2027 y las inversiones; decide si se amplía el proyecto en curso.
- **Cada responsable de centro** para o recorta un pedido con el disponible a la vista; explica su desviación.
- **Compras** responde de la desviación en precio.
- **El jefe de montaje** presupuesta cada obra con las horas que lleva.
- **Administración** cierra el mes con el inmovilizado cuadrado y el ajuste del impuesto calculado.

### 1.5 El alcance

De enero de 2023 a octubre de 2026; el mes que se cierra es octubre de 2026 (D8). Las veintidós tablas del ERP en
`data/raw/`, tal como llegaron. Entran el gasto, las inversiones, los activos y las obras solares. La población de
cada pregunta es la de las reglas (apartado 7).

### 1.6 Las restricciones de método

- Técnicas que se puedan explicar a quien usa el resultado; ninguna cifra sale de un modelo que aprende de los datos.
- Cada cifra se calcula por dos vías que coinciden al céntimo: la herramienta del puesto y Python (D13).
- La financiera se concilia con la analítica antes de dar el cierre por bueno (D14).
- Desde la aprobación, los datos no se cambian.

### 1.7 Cuándo está contestado

Cada pregunta tiene su cifra en euros, su base (centros, meses, pedidos, activos u obras) y su cuadre por dos vías. La 5
lleva su límite escrito; la 8, la fotovoltaica como revisión adelantada de siete meses; la 10, los años 2023 a 2025.
Contestado no quiere decir que esté bien: cada cifra se comprueba aparte.

### 1.8 Lo que no se pide

La venta y el margen de la planta; la tesorería, los cobros y el IVA; la cuota del impuesto; un modelo predictivo; la
evaluación de personas: la desviación se asigna por cargo (D15).

## 2. Dónde está la empresa

**Business analytics**, el segundo de los cinco peldaños de la analítica de negocio (supuesto). Tiene el primero: un ERP
del que baja el extracto, los pedidos, el presupuesto, los activos y las paradas de los equipos. Sobre él compara cada
mes el gasto con el presupuesto, que es describir lo que pasó. No lo junta con los pedidos abiertos ni con la actividad
de la planta. Por eso el sobrecoste de un proyecto se conoce cuando se recibe lo pedido.

El caso la sube a **data analytics**. Cruza el extracto con los pedidos, los proyectos, los activos y las toneladas en
un modelo de datos cuadrado con la contabilidad. Con él explica cada desviación por su causa y calcula con reglas cómo
acabará cada proyecto y el año. No llega a data science, porque ninguna cifra sale de un modelo que aprende de los
datos.

## 3. Por qué es buen momento

| Condición | Lo que la sostiene |
|---|---|
| Caso de uso | En la agenda: el cierre de octubre de 2026 y un proyecto cuya previsión ya pasa de lo aprobado. Accionable: el disponible decide si se aprueba o se para un pedido. Medible: cada cifra se cuadra al céntimo con la contabilidad. Rápido: los veintidós ficheros del ERP ya están cargados y cuadrados con sus cifras de control |
| Usuario | La dirección y los responsables de cada centro, proyecto y obra (supuesto). Su interés no se puede comprobar; la petición pide un paquete pensado para cada responsable |
| Sponsor | La dirección financiera, que encarga el caso (supuesto). Tiene poder, porque decide si se para un pedido, si se amplía un proyecto y qué inversiones se aprueban. Tiene visibilidad, porque el paquete llega cada mes a la dirección |

Las tres condiciones se dan a la vez. El usuario y el sponsor se dan por supuestos.

## 4. Objetivo y palancas

**Objetivo.** Saber antes de cada factura dónde se va el dinero y cómo cerrará el año, con un paquete de control que se
repita cada mes con las mismas cifras para la dirección y para cada responsable.

| Palanca | A qué coste sirve | Indicador | Referencia del sector |
|---|---|---|---|
| **Decidir cada gasto mientras todavía es un pedido** (principal) | el gasto de la planta y de los proyectos de inversión, que se para o se corrige antes de que nazca el coste real | disponible; previsión a terminación; desviación | el gasto de una concentradora sigue a las toneladas: cada centro se compara consigo mismo y con su presupuesto |
| **Presupuestar cada obra con las horas que lleva** (secundaria) | la mano de obra de la división solar, que hoy se come el margen sin que cambie el precio | horas sobre las presupuestadas; margen directo | unos 1.200 € por kilovatio de precio de mercado; 22,58 € la hora de montaje |

El correctivo y el gasto mal imputado entran por la primera palanca: son causas de desviación que se explican cada mes y
se limpian cada semana. Las preguntas 6, 9 y 10 no mueven ninguna palanca. Dejan cuadrados el coste por tonelada y el
inmovilizado, que son la base sobre la que se leen las dos.

## 5. Indicadores

| Indicador | Cómo se calcula | Mejor si | Punto de corte | D, desfavorable, si |
|---|---|---|---|---|
| Ejecución del presupuesto | real acumulado entre presupuesto acumulado de los mismos meses cerrados | cerca del 100 % | ninguno | pasa del 100 % en un gasto |
| Desviación | real menos presupuesto, en euros y en %, por centro, cuenta y mes, con su palabra: favorable o desfavorable | cerca de 0 | se explica si pasa a la vez del 5 % y de 5.000 € | es positiva en un gasto |
| Disponible | presupuesto del año menos comprometido menos real, a 31/10/2026 | por encima del aviso | aviso si es negativo o menor del 5 % del presupuesto anual | es negativo |
| Previsión a terminación | real más comprometido más lo pendiente de contratar, por proyecto | por debajo de lo aprobado | vigilancia si real más comprometido pasa del 90 % de lo aprobado; aviso si la previsión pasa de lo aprobado | pasa de lo aprobado |
| Coste por tonelada | coste del centro principal tras el reparto entre las toneladas tratadas | baja | ninguno | no se compara con un presupuesto: no hay coste por tonelada presupuestado |
| Coste de subactividad | coste fijo del centro principal tras el reparto por la parte de sus toneladas presupuestadas que no trató; la parada de agosto está presupuestada y no cuenta | cerca de 0 | ninguno | es mayor que cero: el mes trató menos de lo presupuestado |
| Margen directo por obra | importe menos mano de obra menos materiales, en euros y sobre el importe | sube | ninguno | queda por debajo del presupuestado, si se compara |
| Horas sobre las presupuestadas | horas reales entre horas presupuestadas, menos uno, por obra terminada | cerca de 0 | revisión si pasa del 10 % | es positivo |
| Amortización sobre gasto total | amortización entre gasto total | se mide; describe y no decide | ninguno | no se compara con un presupuesto |

Un porcentaje de varios meses se calcula con los totales, nunca como media de los porcentajes de cada mes. Cada
comparación con el presupuesto lleva su F o su D (reglas, apartado 6).

## 6. La cifra que mide valor

**De cada 100 € que un centro de la planta con pedidos gasta por encima de su presupuesto, cuántos estaban ya avisados
por el comprometido antes de recibir lo pedido.** Se mide cada mes. El sobrecoste de los centros sin pedidos, que
gastan en contratos, nóminas, seguros y amortización, se da aparte con su importe. Un pedido está avisado si se pidió antes del mes en que
se recibe; el cálculo está en las reglas de negocio (D17).

| Pregunta | Respuesta |
|---|---|
| ¿Qué consigue quien la recibe? | Decide sobre un sobrecoste cuando todavía se puede parar o corregir |
| ¿De quién? | De la dirección financiera y de cada responsable de centro |
| ¿Se mide cada periodo? | Sí, cada mes, con las fechas de pedido y de recepción de cada pedido |
| ¿Se puede actuar en semanas? | Sí: un pedido se para o se recorta antes de recibirse |
| ¿Puede subir sin más valor? | Sí. Con un umbral de aviso muy bajo casi todo queda avisado y los avisos dejan de leerse. Por eso va con la parte de avisos que no acabaron en sobrecoste |

**Cifras que vigilan el camino:**
- el porcentaje de avisos de cada mes que no acabaron en sobrecoste;
- el porcentaje del comprometido que está en pedidos abiertos de más de seis meses;
- el porcentaje del gasto del mes apuntado en un centro y una cuenta sin presupuesto ese año.

## 7. Preguntas semilla

Se contestan en el reconocimiento de los datos, antes de aprobar el problema.

**El gasto antes de que llegue** (primera palanca)
- ¿Cuántos pedidos están abiertos a 31/10/2026? ¿Cuánto comprometido suman y cuántos llevan más de seis meses?
- ¿Se puede reconstruir el comprometido de cada mes pasado con las fechas de pedido y de recepción?
- ¿El sobrecoste del proyecto en curso se veía en el comprometido antes de recibir lo pedido?
- ¿Qué parte de la desviación de los auxiliares es mantenimiento correctivo?
- ¿Cuánto gasto hay en un centro y una cuenta sin presupuesto ese año? ¿En qué centros?

**Las obras** (segunda palanca)
- ¿Cuántas obras están terminadas y cuántas pasan del 10 % de horas sobre las presupuestadas?
- ¿Crece la diferencia de horas con el tamaño de la obra?
- ¿Dónde queda el precio por kilovatio de cada obra frente al del mercado?

**La base**
- ¿Tiene cada mes las toneladas de cada centro principal?
- ¿Cuadra el registro de activos con el balance del inmovilizado en los meses cerrados?

## 8. Límites y puntos abiertos

- El peldaño, el usuario y el sponsor son supuestos: el informe que usa hoy la empresa no se ha entregado.
- El procedimiento de control de gestión no tiene una tarea propia para las obras solares. Aquí se reparten entre el
  seguimiento de proyectos (CU07) y las desviaciones en horas (CU05).
- Los puntos de corte de las políticas eran supuestos: quedaron confirmados al aprobar el problema.
- Los ocho indicadores cambian entre meses o entre centros: la ejecución va del 66 % (F) al 174 % (D) por centro y mes; el
  margen directo de las obras, del 31 % al 58 %; la amortización sobre el gasto, del 11,6 % al 19,6 % al mes. Ninguno
  se quita.

## 9. Lo que falta para empezar

Nada.

## Fuentes

- `00_briefing.md`: la petición de la dirección financiera.
- `../empresa/02_estudio_previo.md`: la decisión que apoya cada pregunta, las hipótesis y las cifras de control.
- `../empresa/03_el_sector.md`: las referencias del sector.
- `../empresa/05_politicas_y_puntos_de_corte.md`: los puntos de corte de cada indicador.
- El procedimiento de control presupuestario y de gestión del proyecto: las trece tareas y sus indicadores.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión: problema de partida, dónde está la empresa, por qué es buen momento, objetivo, palancas, indicadores, cifra que mide valor y preguntas semilla |
| 1.1 | 27/11/2026 | aprobados dónde está la empresa, por qué es buen momento, objetivo, palancas, indicadores, cifra que mide valor y preguntas semilla |
| 1.2 | 27/11/2026 | los ficheros del ERP pasan de diecinueve a veintiuno; llegan los consumos y el mayor de la financiera |
| 1.3 | 27/11/2026 | los ficheros del ERP pasan a veintidós; llega el presupuesto de mantenimiento en tres partes |
| 1.4 | 27/11/2026 | la cifra que mide valor se mide en los centros de la planta y remite a D17 (pedido avisado); sale el límite del comprometido de cada mes, que el reconocimiento de los datos reconstruyó al céntimo |
| 1.5 | 27/11/2026 | el problema, propuesto con las cifras del reconocimiento de los datos: situación, necesidad, las once preguntas con su método, lo que exigen y su veredicto, en qué ayuda, alcance, restricciones, cuándo está contestado y lo que no se pide |
| 1.6 | 27/11/2026 | el problema, aprobado por la dirección financiera; confirmados los supuestos de las políticas |
| 1.7 | 27/11/2026 | los ocho indicadores, medidos: todos cambian entre meses o entre centros; ninguno se quita |
| 1.8 | 27/11/2026 | la desviación se enseña con su palabra, favorable o desfavorable (reglas 1.6) |
| 1.9 | 28/11/2026 | la situación separa la desviación neta de la planta (261.343 € favorable) del sobrecoste de los tres centros que se pasan (465.632 €); antes se leía como si la planta entera se hubiera pasado |
| 1.10 | 28/11/2026 | la cifra que mide valor se calcula solo con el sobrecoste que pasa por pedidos; el resto se da aparte (reglas 1.10, CP-004). En 2026, el 38,9 % con 71.145 € aparte; antes, el 33,0 % |
| 1.11 | 28/11/2026 | cada comparación con el presupuesto lleva su F o su D (reglas 1.11): las seis combinaciones que se repiten, con su signo (cuatro son F); los 297 del umbral, 96 D y 201 F; columna de la D en los indicadores; «desviación global» en lugar de «eficiencia» |
| 1.12 | 28/11/2026 | la situación separa del comprometido antiguo el pedido de inversión de 700.000 €: los centros, el 79,3 %. Lo encontró la auditoría sin memoria del análisis |
| 1.13 | 28/11/2026 | la situación da la causa del sobrecoste de energía y administración: la amortización de las altas del 31/03/2026, sin presupuestar; el coste por tonelada no lleva F ni D porque no tiene presupuesto. Lo encontró la segunda auditoría sin memoria |
| 1.14 | 30/11/2026 | preguntas 1 y 2: la amortización de los meses que quedan sale del registro de activos (reglas 1.22); el error de la reprevisión de la planta pasa del 1,2 % al 2,0 % como mucho. Lo encontró una auditoría técnica externa del repositorio |
| 1.15 | 05/12/2026 | nuevo indicador, el coste de subactividad de los centros principales (reglas 1.24). Lo pidieron dos auditorías externas del repositorio publicado: agosto salía el mes más caro por tonelada sin separar la capacidad sin usar |
| 1.16 | 11/12/2026 | el indicador del disponible se mide con el presupuesto del año (reglas 1.25) |
