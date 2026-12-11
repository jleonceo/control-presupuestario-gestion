---
codigo: CV-CG-11
titulo: "Reglas de negocio de Coureval para el control presupuestario y de gestión: qué es cada objeto de coste, cada importe y cada fecha; las decisiones que se toman antes de mirar los datos"
version: "1.26"
fecha: 2026-12-11
estado: vigente (v1.26); aprobado por la dirección financiera el 27/11/2026; cada versión, con su fecha y quién la decidió, en el historial de cambios
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Reglas de negocio de Coureval

**En resumen.** Coureval es una empresa ficticia con datos fabricados para el caso. Este documento dice qué significa
cada término que usan las preguntas del caso y fija, antes de mirar los datos, las diecisiete decisiones del control
presupuestario y de gestión. Lo que no sale de la empresa ni de los datos va marcado **(supuesto)**. Las políticas
internas y los puntos de corte están en `../empresa/05_politicas_y_puntos_de_corte.md`; aquí se recogen como reglas
para que quien calcule no tenga que interpretarlas.

## 1. La petición

La petición de la dirección financiera está en `00_briefing.md`: el problema, los objetivos, las preguntas de partida, el
alcance y lo que se entrega. Este documento no lo repite. Las preguntas que se contestan son las que se aprueben en el
paso 1, en «El problema» de `01_ficha_del_caso.md`.

## 2. Contexto del negocio

Coureval tiene dos negocios. Una planta concentradora de cobre trata unos 1,2 millones de toneladas de mineral al año y
vende el concentrado a fundiciones; la venta no está en los datos, así que la planta se analiza como centro de coste.
Una división monta instalaciones solares de autoconsumo, unas 150 obras al año, con operarios propios. La planta para
una vez al año, siempre en agosto, para su mantenimiento programado: ese mes trata menos mineral y gasta menos energía.
Por eso un mes se compara con su presupuesto y con el mismo mes de otro año, nunca con el mes anterior.

### Personas

| Papel | Quién | Qué hace en el proyecto |
|---|---|---|
| Patrocinador | dirección financiera (supuesto) | encarga el caso, decide las reglas y aprueba lo que sale |
| Usuario | la dirección y los responsables de cada centro, proyecto y obra (supuesto) | usan el paquete mensual y explican sus desviaciones |
| Dueño de los datos | administración, que los baja del ERP (supuesto) | entrega los ficheros de cada cierre |
| Quien valida | control de gestión (supuesto) | comprueba cada cifra antes de que salga |

La persona responsable del proyecto es quien resuelve las cuestiones pendientes.

Este documento recoge el contexto funcional, las definiciones y los criterios acordados para el proyecto. No define
la estructura técnica de los datos, las relaciones entre tablas ni las decisiones de implementación.

## 3. Los objetos de coste

### El centro de coste

Un **centro de coste** es una unidad de la empresa que recibe gasto y tiene un responsable, nombrado por su cargo. Cada
centro tiene unas fechas de validez y solo recibe gasto dentro de ellas. Hay tres clases:
- **principal:** trituración, molienda, flotación y expedición, los que tratan el mineral o mueven el concentrado;
- **auxiliar o de apoyo:** mantenimiento, energía y servicios, laboratorio y administración. Su coste se reparte entre
  los cuatro principales (apartado 7);
- **de la división solar:** montaje y gastos generales de la división. No entran en el reparto de la planta.

No implica: un centro auxiliar no es un centro sin importancia; su coste acaba en el coste por tonelada.

### El proyecto y el elemento de proyecto

Un **proyecto** es una inversión o una obra con un importe aprobado. Se divide en **elementos de proyecto**, cada uno
con su presupuesto. Cada obra solar es un elemento de proyecto.

Un proyecto pasa por tres estados:
- **creado:** existe, pero no admite costes reales;
- **liberado:** admite costes; empieza cuando se aprueba;
- **completo:** terminado; ya no admite costes nuevos.

Un proyecto no vuelve a un estado anterior.

### La partida

Una **partida** es un apunte del ERP con su importe. Cada partida va a un solo objeto real: un centro de coste o un
elemento de proyecto, nunca a los dos. Una partida con los dos, o con ninguno siendo de gasto, es un error de los datos
y se pregunta.

### El activo

Un **activo** es un bien de inmovilizado con su clase, su centro y su fecha de alta. Está **vivo** desde el mes de alta
hasta el mes de baja; solo el vivo está en el balance. Amortiza desde el mes siguiente al de alta (D11). El **inmovilizado en curso** es lo invertido en un
proyecto que no ha terminado: no se amortiza y pasa al activo definitivo al terminar.

## 4. Agrupaciones

- **Organización:** sociedad, centro de beneficio (la planta o la división solar) y centro de coste.
- **Proyectos:** proyecto y elemento de proyecto.
- **Cuentas:** grupo del plan contable y cuenta. Cada cuenta de gasto tiene un **comportamiento**: fija, variable,
  semivariable o mixta. El comportamiento es criterio de gestión de la empresa y viene en los datos.
- **Activos:** clase de activo y renglón de la tabla fiscal.

Cuando una petición dice «la planta» sin más, son los ocho centros de la planta. Cuando dice «el centro», es el centro
de coste, no el de beneficio. No existe un nivel de «área» o «departamento» por encima de los centros, salvo el centro
de beneficio.

## 5. Operaciones y tiempo

### Del pedido a la factura

Todo gasto de compra pasa por un **pedido**. No pasan por pedido los gastos de contrato, que se apuntan cada mes: el
personal y su Seguridad Social, la electricidad, los seguros, el gasóleo y el resto de los suministros fijos. Un gasto
de contrato no tiene comprometido. Un pedido pasa por tres momentos: se pide, se recibe y se factura. Puede recibirse
en varias veces: está **abierto** mientras lo recibido sea menor que lo pedido.

**El coste real nace con la entrada de mercancías,** no con la factura (decisión de la dirección financiera,
26/11/2026). La factura no mueve el coste.

- **Real** = lo recibido, aunque no haya llegado la factura.
- **Comprometido** = lo pedido menos lo recibido.

No implica: un pedido facturado no es más real que uno recibido sin factura.

### Las demás operaciones

- **Gasto fijo de contrato:** personal, Seguridad Social, seguros y parte de los suministros, apuntados cada mes.
- **Energía:** la partida apuntada cada mes en cada centro. Los kilovatios hora y su precio sirven para separar el
  consumo del precio; el real es la partida.
- **Consumos de reactivos y de bolas de molienda:** los kilos que entran cada mes en flotación y en molienda, con su
  importe y su precio estándar. El importe es el real de otros aprovisionamientos de ese centro y ese mes; los kilos
  sirven para separar el precio de la cantidad.
- **Mayor de la financiera:** lo que la contabilidad financiera apunta en cada cuenta y cada mes. Se concilia con las
  partidas de la analítica (D14).
- **Presupuesto de mantenimiento por clase:** el presupuesto de repuestos y materiales de mantenimiento, partido cada
  mes en correctivo, preventivo y resto. Las tres partes suman el presupuesto de esa cuenta y ese mes (D16).
- **Amortización:** la dotación de cada activo vivo, cada mes.
- **Horas de montaje:** las horas de los operarios cargadas a cada obra, como coste interno.
- **Obra terminada:** el ingreso de una obra, que se apunta el mes en que termina.
- **Liquidación:** el paso de lo invertido en un proyecto propio al activo, cada mes al activo en curso y al terminar al
  definitivo.

### Fechas

- Cada partida vale en su **fecha de contabilización**, que en el gasto es la de la entrada de mercancías.
- La **fecha de referencia** es el **31/10/2026**, el último día del mes que se cierra. «Hoy», «a la fecha» o «este
  año» se cuentan desde ella, nunca desde la fecha en que se calcula.
- El ejercicio coincide con el año natural (supuesto).
- **2026 es un año parcial:** diez meses. No se compara con un año entero: se compara con el presupuesto de los mismos
  meses.
- Un **cierre de mes** es la foto de todos los datos a su último día. El paquete se repite con cada cierre.
- Un proyecto o un pedido se mira en el estado que tiene a la fecha de referencia.

### Datos vacíos y valores especiales

- Un vacío significa que no consta y no se rellena.
- Son vacíos normales: la fecha de recepción de un pedido sin recibir; la fecha de fin, las horas reales, los costes y
  el margen de una obra sin terminar; la fecha de baja de un activo vivo.
- Noviembre y diciembre de 2026 no tienen real porque están sin cerrar: no son un gasto de cero ni una desviación del
  −100 %. En un mes cerrado, un centro y una cuenta sin partidas tienen un real de cero.
- Una partida fuera de las fechas de validez de su centro es un error de los datos y se pregunta.

## 6. Información económica

Todos los importes van en euros, sin IVA. El IVA queda fuera del caso.

| Importe | Qué representa | Con qué se confunde |
|---|---|---|
| presupuesto | lo aprobado por centro, cuenta y mes | el presupuesto de un proyecto, que es por elemento y para toda su vida |
| real | lo recibido o apuntado, por su fecha de contabilización | lo facturado |
| comprometido | lo pedido sin recibir | lo pedido en total |
| importe aprobado de un proyecto | el techo de toda la inversión | lo gastado en el año |
| importe de una obra | el precio cobrado al cliente, con su descuento | el margen |

### Las métricas

- **Desviación** = real − presupuesto, en euros y en porcentaje del presupuesto. Positiva es gastar de más.
- **Favorable o desfavorable, siempre.** Toda comparación entre lo presupuestado y lo real lleva al lado F
  (favorable) o D (desfavorable): una desviación en euros o en porcentaje, un indicador, un recuento y una conclusión.
  Se decide por el efecto en el resultado, como en la práctica profesional. Un recuento se da partido: cuántas F y
  cuántas D. Una diferencia de cero se escribe «sin desviación».
- **En el texto, la palabra entera.** En el README, el informe ejecutivo y el texto del informe final se escribe
  «favorable» o «desfavorable». La letra se queda en las tablas, en los gráficos y en la documentación técnica, donde se
  lee con la tabla de abajo al lado. Lo lee alguien que llega sin conocer el proyecto (versión 1.23).

| Comparación | D, desfavorable | F, favorable |
|---|---|---|
| desviación de un gasto, en euros y en % | real por encima del presupuesto | real por debajo |
| desviación de un ingreso o de un margen | real por debajo | real por encima |
| desviación por actividad de un gasto (D4) | se trató más mineral del previsto; no es un error (D15) | se trató menos |
| desviación en precio (D4) | precio real por encima del estándar | por debajo |
| desviación en cantidad (D4) | más cantidad de la que tocaba para lo producido | menos |
| ejecución de un gasto | por encima del 100 % | por debajo del 100 % |
| disponible | negativo | cero o positivo |
| previsión a terminación | por encima de lo aprobado | por debajo |
| toneladas reales frente a las presupuestadas | por debajo | por encima |
| coste por tonelada real frente al presupuestado | por encima | por debajo |
| horas reales de una obra frente a las presupuestadas | por encima | por debajo |

- **Redondeo y decimales.** Se calcula siempre con todos los decimales. Ninguna cifra intermedia se redondea ni se
  escribe a mano en un cálculo: un rendimiento, un perfil o unas toneladas presupuestadas se calculan con los datos.
  Solo se redondea al enseñar la cifra, con la mitad hacia arriba, como Excel. Lo que se enseña:
  - euros, con 2 decimales; las cifras grandes de las tarjetas del informe a la dirección, sin decimales;
  - porcentajes, con 1 decimal;
  - ratios por unidad (euros, kilovatios hora o kilos por tonelada), con 4 decimales;
  - toneladas, sin decimales.

- **Ejecución** = real acumulado desde enero de cada año ÷ presupuesto de los mismos meses cerrados. El real es todo
  el del centro, también el de cuentas sin presupuesto.
- **Disponible** de un centro = presupuesto de los doce meses de 2026 − comprometido de todos sus pedidos abiertos,
  antiguos incluidos − real de enero a octubre de 2026. Un pedido abierto se recibe en los meses que quedan, así que
  consume el presupuesto del año; restarlo del presupuesto de los meses cerrados mezclaría dos plazos. Del disponible
  sale también el gasto fijo de noviembre y diciembre, que no pasa por pedidos (versión 1.25).
- **Margen** de un centro = presupuesto de enero a octubre de 2026 − comprometido − real de esos meses. Es lo que
  sobraría al acabar el año si los meses que quedan gastan su presupuesto entero y además llegan todos los pedidos
  abiertos: el caso más desfavorable. No lleva aviso (versión 1.25).
- **Previsión a terminación** de un proyecto de inversión = la suma, en cada elemento de proyecto, de lo mayor entre su
  presupuesto y su real más su comprometido. El real de un elemento son sus partidas sin las de liquidación. Lo que
  queda por contratar es esa diferencia cuando el presupuesto es mayor. Un proyecto completo no admite costes nuevos (apartado 3): su previsión es su real. Un proyecto creado, sin costes, tiene de
  previsión su presupuesto. Las obras solares no entran: se miden por su margen.
- **Coste por tonelada** de un centro principal = su coste real después del reparto, amortización incluida, ÷ sus
  toneladas del mismo periodo: tratadas en trituración, molienda y flotación; de concentrado en expedición. Se da por
  mes y acumulado del año.
- **Coste de subactividad** de un centro principal en un mes = su coste fijo × (1 − toneladas reales ÷ toneladas
  presupuestadas del mes), solo cuando las reales son menores; si no, cero. La capacidad normal de cada mes son sus
  toneladas presupuestadas (D4, punto 3), que ya cuentan con la parada de agosto: una parada planificada forma parte de
  la capacidad normal, como en la NIC 2, y no es subactividad. Lo que agosto trata por debajo de su presupuesto sí lo
  es, igual que en cualquier otro mes. El coste fijo es el real de las cuentas que D4 no flexibiliza, amortización
  incluida: las del propio centro más la parte de esas cuentas que le reparten los auxiliares, con la clave del mes
  (D5). Un mes sin toneladas presupuestadas queda fuera y se dice cuántos son. Es un criterio de gestión: separa del
  coste por tonelada lo que paga capacidad sin usar; no cambia la valoración de existencias (versión 1.24).
- **Mano de obra de una obra** = sus horas reales × 22,58 €; es la que trae cada obra terminada.
- **Margen directo de una obra** = importe − mano de obra − materiales. Los gastos generales de la división van a su
  centro y no entran.
- **Amortización sobre gasto total** = amortización ÷ gasto total de la planta del mismo periodo, amortización
  incluida.
- **Ajuste del impuesto por amortización** = amortización fiscal − amortización contable del año cerrado, en base. No
  se calcula la cuota: el tipo del impuesto queda fuera del caso. Cuando la fiscal es menor, la diferencia es
  temporaria y deducible: la base sube hoy y bajará cuando la fiscal alcance a la contable. Da un activo por impuesto
  diferido (Plan General Contable, norma 13.ª; cuenta 4740), que se nombra sin importe porque sin tipo no lo tiene
  (versión 1.24).
- Un porcentaje de varios meses se calcula con los totales, nunca como media de los porcentajes de cada mes.

### Lo que no se puede calcular

- La venta y el margen de la planta: la venta del concentrado no está en los datos.
- La tesorería, los cobros y el IVA: quedan fuera del caso.
- Una reprevisión guardada: el presupuesto solo trae la versión inicial de cada año. La reprevisión se rehace con las
  reglas del apartado 7.
- El importe del activo por impuesto diferido: el tipo del impuesto no está en el caso.
- El coste C1 por libra de cobre pagable, propio del sector: los datos no traen la ley del mineral, la recuperación ni
  la venta del concentrado.

## 7. Criterios analíticos acordados

Las diecisiete decisiones del control de gestión, cada una con su capa y su origen.

| # | Decisión | Regla | Origen |
|---|---|---|---|
| D1 | umbral de desviación | se explica la desviación de un centro y una cuenta en un mes cuyo valor, sin signo, sea mayor que el 5 % de su presupuesto y mayor que 5.000 € a la vez: las de gasto de menos también, porque pueden ser gasto apuntado en otro centro. Las demás se miden con el mismo umbral en el acumulado del año. Sin presupuesto no hay porcentaje y va a D10 | políticas, apartado 3 (supuesto confirmado el 27/11/2026) |
| D2 | cuándo nace el coste | con la entrada de mercancías; comprometido = pedido − recibido | dirección financiera, 26/11/2026 |
| D3 | pedido antiguo | abierto a la fecha de referencia y pedido el 30/04/2026 o antes, más de seis meses naturales antes; la antigüedad se cuenta desde la fecha de pedido, aunque se haya recibido una parte | petición, pregunta 3 |
| D4 | presupuesto flexible | las cuentas, la medida de actividad, la actividad presupuestada y los estándares de abajo | dirección financiera, 27/11/2026 |
| D5 | reparto de los auxiliares | cada mes, el real de cada auxiliar se reparte entre los cuatro principales con la clave de ese mes: mantenimiento por horas, energía por kilovatios hora, laboratorio por metros cuadrados y administración por personas. Método directo | políticas, apartado 7; el método, por medición (abajo) |
| D6 | tasa de descuento y escenarios | 8,20 %, con una tabla de sensibilidad al 6, 7, 8, 8,20, 9, 10, 11, 12, 13 y 14 %: centrada en el coste de capital y hasta más allá de la tasa interna, para que se vea dónde el valor pasa a negativo. Al 8,20 %, tres escenarios de negocio: la inversión un 14,6 % más alta, lo que la previsión a terminación del proyecto P2 pasa de lo aprobado; los ahorros un 10 % más bajos; y las dos cosas a la vez. La recomendación de aprobar queda condicionada a los escenarios en que el valor sigue positivo (versión 1.24) | políticas, apartado 5 (supuesto confirmado el 27/11/2026); los escenarios, dirección financiera, 05/12/2026 |
| D7 | presupuesto del año siguiente | incremental desde el cierre previsto de 2026, con el perfil mensual de abajo | dirección financiera, 27/11/2026 |
| D8 | meses cerrados | un mes está cerrado si es octubre de 2026 o anterior. Noviembre y diciembre de 2026 no tienen real | petición |
| D9 | aviso de un proyecto | vigilancia cuando real + comprometido pasa del 90 % de lo aprobado; aviso a la dirección financiera ese mismo mes cuando la previsión a terminación pasa de lo aprobado | políticas, apartado 5 (supuesto confirmado el 27/11/2026) |
| D10 | gasto en un centro que no le toca | una partida en un centro y una cuenta sin presupuesto, o con presupuesto cero, en el año de su fecha de contabilización es un punto de revisión: o el presupuesto estaba en otro centro, o es un gasto no previsto. Se revisa con su responsable antes de corregir la imputación; hasta entonces no se da por error ni por ahorro | políticas, apartado 3 (supuesto confirmado el 27/11/2026) |
| D11 | vida útil y tabla fiscal | la contable, lineal y mensual, por meses enteros desde el mes siguiente al de alta, con la vida útil de cada clase de las políticas y sin valor residual; el último mes recoge los céntimos del redondeo. La fiscal cuenta los meses igual; la fiscal, con el coeficiente máximo de la tabla del artículo 12.1.a de la Ley del Impuesto sobre Sociedades y sus dos límites (`../empresa/04_marco_normativo.md`). Sin libertad de amortización. Es el criterio que Coureval mantiene y explica en la memoria. El mes de baja cuenta como mes de uso, en la contable y en la fiscal: con el alta contada desde el mes siguiente, así los meses amortizados son el tiempo de uso (CP-006) | políticas, apartado 6; marco normativo; registro de activos |
| D12 | quién aprueba cada salida | control de gestión comprueba cada cifra; el responsable de cada centro explica su desviación; la dirección financiera aprueba el paquete mensual, el informe ejecutivo y la evaluación de una inversión | estudio previo, apartado 3; políticas, apartado 3 (supuesto confirmado el 27/11/2026) |
| D13 | segunda vía | cada cifra que sale se calcula por dos vías que coinciden al céntimo: la herramienta del puesto y Python | petición, «Cómo se trabaja» |
| D14 | conciliación de la financiera con la analítica | cada cierre, por año y cuenta, el mayor de la financiera frente a las partidas de la analítica, al céntimo. Cada diferencia se clasifica en una de cuatro clases: partida solo en la financiera, periodificación, coste secundario o imputación errónea (abajo). Una diferencia sin explicar se investiga antes de dar el cierre por bueno | dirección financiera, 27/11/2026 |
| D15 | desviación controlable | cada parte de la desviación tiene su responsable: el precio, compras; la cantidad, el responsable del centro; la actividad se explica y no se imputa a nadie. Con 8 meses seguidos del mismo signo, la desviación es estructural (abajo) | dirección financiera, 27/11/2026; lo estructural, 28/11/2026 |
| D16 | correctivo de mantenimiento | la desviación de los repuestos de mantenimiento se separa en correctivo, preventivo y resto, cada uno frente a su parte del presupuesto (abajo) | dirección financiera, 27/11/2026 |
| D17 | pedido avisado | un pedido está avisado si se pidió antes del primer día del mes en que se recibe: estuvo en el comprometido de un cierre anterior. Con él se mide qué parte del sobrecoste que pasa por pedidos se vio antes de recibir lo pedido (abajo) | dirección financiera, 27/11/2026 |

**D5, por qué el método no se pregunta.** Las claves de los cuatro años solo llevan coste de un auxiliar a los
principales; ningún auxiliar reparte a otro auxiliar. Con claves así, el método directo, el escalonado y el recíproco
dan las mismas cifras. Si un año las claves repartieran entre auxiliares, se pregunta.

### D4 · Presupuesto flexible (aprobado por la dirección financiera el 27/11/2026)

El presupuesto va en euros, sin cantidades. Para separar en la planta lo que se gastó de más por tratar más mineral de
lo que se gastó de más por tonelada, hacen falta tres reglas:
1. **Cuentas que se flexibilizan:** las de comportamiento variable de los datos (otros aprovisionamientos, trabajos de
   otras empresas y transportes) y la energía de los suministros. Las fijas, las mixtas (reparaciones) y el resto de
   suministros no se flexibilizan: su desviación se explica por su causa. La energía se flexibiliza entera aunque la
   tabla de cuentas la clasifica como semivariable: en los datos su importe es solo kilovatios hora × 0,12 €, sin un
   término fijo de potencia, así que la factura entera sigue al consumo (versión 1.22). Si una parte del consumo no
   dependiera de las toneladas, los datos no permiten separarla.
2. **Medida de actividad:** toneladas tratadas en trituración, molienda y flotación; toneladas de concentrado en
   expedición; en los auxiliares, las toneladas tratadas en trituración, que son las que entran en la planta.
3. **Actividad presupuestada:** 1,2 millones de toneladas al año (briefing), repartidas por meses con el perfil del
   presupuesto de energía de la planta: la cuenta 628 de sus ocho centros, sin la división solar. Agosto pesa el
   73,00 % de un mes normal. Molienda, flotación y expedición, con su propio rendimiento sobre trituración de 2023 a
   2025: sus toneladas reales de esos tres años ÷ las de trituración. Da unas 1.117.315 toneladas al año en molienda
   (93,11 %), 1.044.154 en flotación (87,01 %) y 17.560 de concentrado en expedición (1,46 %). Las tres, con el mismo
   perfil mensual. El perfil, los rendimientos y las toneladas de cada mes se calculan con los datos y todos sus
   decimales; las cifras de este punto están redondeadas para leerlas.

Los once meses distintos de agosto pesan lo mismo; el perfil es igual en los cuatro años. Con eso:
- **presupuesto flexible** de un centro y una cuenta = su presupuesto × toneladas reales del mes ÷ toneladas
  presupuestadas del mes;
- **desviación por actividad** = presupuesto flexible − presupuesto;
- **desviación global** = real − presupuesto flexible.

En la energía, el estándar es el que lleva el presupuesto: kilovatios hora por tonelada implícitos en él, a 0,12 €/kWh,
el único precio que traen los datos en los cuatro años. Con un solo precio, la desviación en precio de la energía es
cero y toda la desviación es de actividad o de consumo por tonelada.

En los reactivos de flotación y las bolas de molienda los datos traen los kilos de cada mes y su precio estándar. Ahí
la desviación global se separa en dos (versión 1.1, 27/11/2026):
- **desviación en precio** = (precio real del kilo − precio estándar) × kilos reales; el precio real del kilo es el
  importe del mes ÷ sus kilos;
- **desviación en cantidad** = (kilos reales − kilos estándar de las toneladas reales) × precio estándar. Los kilos
  estándar por tonelada son el presupuesto por tonelada del centro ÷ el precio estándar.

Las tres partes, actividad, precio y cantidad, suman real − presupuesto. La cantidad se compara siempre con los kilos
que tocaban para las toneladas que se trataron de verdad, nunca con los del presupuesto: si no, se mezcla la cantidad
con la actividad. En el resto de aprovisionamientos, los trabajos de otras empresas y los transportes no hay
cantidades: su desviación se separa en actividad y desviación global, no en precio y cantidad. En las obras, las horas
presupuestadas y las reales de cada obra, a 22,58 € la hora. La tarifa es fija, así que la desviación de las horas es
toda de cantidad.

**El cuadro de las desviaciones.** Es la plantilla que se usa siempre. Todas las fórmulas restan lo real menos lo
presupuestado o lo estándar; en un gasto, positiva es D y negativa, F (apartado 6).

| Desviación | Fórmula | Quién responde (D15) |
|---|---|---|
| total | real − presupuesto | se explica por sus partes |
| por actividad | presupuesto flexible − presupuesto | nadie: se explica |
| global | real − presupuesto flexible | se parte en precio y cantidad donde hay cantidades |
| en precio | (precio real − precio estándar) × cantidad real | compras |
| en cantidad | (cantidad real − cantidad estándar de las toneladas reales) × precio estándar | el responsable del centro |

Comprobación: actividad + precio + cantidad = total. Donde no hay cantidades: actividad + global = total.

### D14 · Conciliación de la financiera con la analítica (aprobada por la dirección financiera el 27/11/2026)

La financiera y la analítica parten de los mismos apuntes, pero no tienen por qué dar lo mismo en cada cuenta y cada
mes. Las cuatro clases de diferencia:
- **partida solo en la financiera:** un gasto que no lleva objeto de coste y no pasa a la analítica;
- **periodificación:** un gasto que la financiera apunta de una vez y la analítica reparte por meses; en el año
  cerrado cuadra, en el mes no;
- **coste secundario:** existe solo en la analítica, como las horas de montaje cargadas a las obras; suma cero;
- **imputación errónea:** un apunte en una cuenta que no le toca, como una compra de inmovilizado cargada a gasto. Se
  corrige con su responsable.

La conciliación se da por buena cuando cada diferencia tiene su clase y su importe. Lo que quede sin clase es un punto
de revisión.

### D15 · Desviación controlable (aprobada por la dirección financiera el 27/11/2026)

Cada parte de la desviación se explica a quien puede actuar sobre ella:
- **precio:** compras. Una subida del mercado no es controlable para el centro, pero se explica y se tiene en cuenta en
  la reprevisión;
- **cantidad:** el responsable del centro; donde no hay cantidades, la desviación global también;
- **actividad:** no se imputa a nadie. Gastar más por tratar más mineral es la consecuencia de producir más.

**Desviación estructural (versión 1.21, CP-013).** Una desviación es estructural cuando lleva 8 meses cerrados
seguidos con el mismo signo, contados desde el último mes cerrado hacia atrás. Un mes sin desviación o con el signo
contrario corta la racha. Es la regla de rachas del control estadístico de procesos: 8 puntos seguidos al mismo lado
de la línea central (reglas de Western Electric, manual de ingeniería estadística del NIST, apartado 6.3.2). Por azar,
eso sale menos del 1 % de las veces. La regla viene del control de calidad y se aplica a las desviaciones por
analogía: ninguna fuente de control de gestión consultada fija un número de meses. Una desviación estructural ya no se
explica como suceso del mes. Se busca su causa: un estándar o un presupuesto mal puesto, una mejora o un empeoramiento
real, o un error de registro. Si es el estándar, se corrige el estándar y el presupuesto. La desviación pasa entonces a
la reprevisión del año. No se presenta como ahorro ni como exceso del centro.

### D16 · Correctivo de mantenimiento (aprobada por la dirección financiera el 27/11/2026)

El presupuesto de repuestos y materiales de mantenimiento se parte cada mes en tres: preventivo, el 42 %; correctivo,
el 35 %; resto, lo que queda. El real se parte igual, por el suceso del pedido:
- **correctivo:** los repuestos de un pedido ligado a una parada de tipo avería;
- **preventivo:** los de un pedido ligado a una parada de tipo mantenimiento;
- **resto:** todo lo demás de esa cuenta en mantenimiento, sin suceso o de otro tipo.

La desviación de cada clase es su real menos su presupuesto. Las tres suman la desviación de esa cuenta en
mantenimiento. Las reparaciones no llevan suceso: su desviación no se separa y se dice.

### D17 · Pedido avisado (aprobada por la dirección financiera el 27/11/2026)

La cifra que mide valor de la ficha cuenta qué parte del sobrecoste que pasa por pedidos se vio en el comprometido
antes de recibir lo pedido. Se calcula así:
- **pedido avisado:** el que se pidió antes del primer día del mes en que se recibe. Estuvo abierto en el cierre de un
  mes anterior. Un pedido que se pide y se recibe en el mismo mes no está avisado;
- **sobrecoste** de un centro de la planta: su desviación acumulada del año cuando es positiva;
- **parte avisada:** el real de sus pedidos avisados ÷ el real de todos sus pedidos del mismo periodo;
- **sobrecoste avisado** = sobrecoste × parte avisada;
- **la cifra** = la suma del sobrecoste avisado ÷ la suma del sobrecoste de los centros con pedidos en el periodo, en
  cada cierre y con el acumulado del año;
- **sobrecoste sin pedidos:** el de un centro sin ningún pedido en el periodo, porque su gasto es de contratos, nóminas,
  seguros o amortización. No entra en la cifra, que no puede verlo: se da aparte, con su importe y su causa.
- **falsas alarmas,** la cifra que vigila la anterior: el real de los pedidos avisados de los centros de la planta
  sin sobrecoste en el periodo ÷ el real de todos los pedidos avisados de los centros de la planta, en cada cierre y
  con el acumulado del año. Se enseñan juntas: la cifra puede subir sola si se avisa de casi todo, y entonces suben las
  falsas alarmas. El detalle por cuenta de un centro se enseña como explicación; la cifra se queda por centro.

Un gasto de contrato no lleva pedido, así que no entra en la parte avisada. Los proyectos de inversión y las obras
solares no entran: los proyectos tienen su aviso (D9); las obras, sus horas y su margen.

### D7 · Presupuesto del año siguiente (aprobado por la dirección financiera el 27/11/2026)

**Incremental:** se parte del cierre previsto de 2026 de cada centro y cuenta. Las cuentas que se flexibilizan (D4) se
multiplican por las toneladas previstas para 2027 (1,2 millones, las del briefing) ÷ las toneladas del cierre previsto
de 2026; en molienda, flotación y expedición, las de su rendimiento (D4, punto 3), cada una ÷ las del cierre previsto
de 2026 de su centro. Las demás, los centros
de la división solar incluidos, quedan en su cierre previsto. No se añade ninguna
subida de precios (supuesto). Se reparte por meses con el peso de cada mes en el real de 2023 a 2025, con agosto en su
parada. La amortización (681) no sale del cierre previsto: se presupuesta con el calendario del registro de activos, la cuota de
cada activo vivo hasta que termina de amortizarse; un activo sin fecha de entrada en servicio, como la ampliación de la
flotación, se dice aparte. El gasto de 2026 en un centro y una cuenta sin presupuesto (D10) no pasa a 2027 hasta que se revise con su
responsable: se enseña aparte, como pendiente de revisar. El presupuesto base cero no se propone: pide justificar cada gasto desde cero
con planes de actividad que los datos no traen.

### La reprevisión

**Cierre previsto de un año** = real de los meses cerrados + presupuesto de los meses que quedan, salvo la amortización
(681): la de los meses que quedan sale del calendario del registro de activos, como en D7, con los activos que existen
en el último mes cerrado (versión 1.22). El presupuesto de la 681 se aprobó antes de las altas del año y no las lleva.
No suma los pedidos abiertos: lo que llegue en los meses que quedan sale de su presupuesto. A 31/10/2026 cabe en él en
todos los centros y cuentas menos en las reparaciones de mantenimiento, donde lo pedido lo supera en 7.571 €.
Para medir cuánto acierta, se rehace a junio de 2023, 2024 y 2025 con la misma regla, con los activos que había en
junio, y se compara con el real de cada año.

### La fotovoltaica de la planta

Terminó el 31/03/2026. A la fecha de referencia lleva siete meses, menos del año que piden las políticas para la
revisión posterior. Se compara la energía comprada por tonelada tratada en trituración, las que entran en la planta
(D4), de abril a octubre de 2026 con la de los mismos meses de 2025. Se dice que es una revisión adelantada.

### El cuadre del inmovilizado

El registro de activos se cuadra cada mes con el balance del inmovilizado que entrega administración: el bruto con el
coste de los activos vivos, la amortización acumulada con la suma de la de cada activo; el inmovilizado en curso
aparte, con lo invertido en los proyectos sin terminar. Las altas y las bajas se dan del mes que se cierra y del
acumulado del año.

### Población del análisis

- El gasto de la planta y de la división solar, con sus partidas de 2023 a octubre de 2026.
- Las desviaciones, solo en meses cerrados (D8) y con el presupuesto de los mismos meses.
- El coste por tonelada, solo en los centros principales y en meses con toneladas.
- Las obras, para el margen y las horas, solo las terminadas.
- Los activos, los vivos en cada mes; las bajas, en el mes de baja.

Cada exclusión se cuenta y se dice. Ninguna se elige mirando el resultado.

### Lo esperable

Escrita el 27/11/2026 por un revisor que no había visto las cifras de los datos, solo con la petición, la ficha, estas
reglas, el documento del sector y las políticas. Una fila «criterio propio» es una pregunta, no una verdad: lo que caiga
fuera no se corrige ni se quita, se pregunta.

| Magnitud o indicador | Rango esperable, con su unidad | Qué haría sospechar | Con qué tiene que ser coherente | Qué no se mezcla | Fuente |
|---|---|---|---|---|---|
| gasto mensual de los centros de la planta | de 1,25 a 1,67 millones de € al mes sumando los ocho centros; por centro, de 0,03 a 0,45 millones | un centro con gasto cero en un mes cerrado; un centro con más de la mitad del gasto de la planta; un agosto sin bajada en los centros que tratan mineral | las toneladas tratadas; el presupuesto del mismo mes; el mismo mes de otro año | un mes sin cerrar no es gasto cero; un mes no se compara con el anterior | criterio propio: de 15 a 20 millones al año del briefing, entre 12 meses y ocho centros |
| peso de cada clase de cuenta en el gasto de la planta | personal del 25 al 35 %; energía del 10 al 25 %; aprovisionamientos (602 y 607, subgrupo 60 del Plan General Contable) del 10 al 25 %; reparaciones del 8 al 20 %; transportes del 3 al 10 %; seguros del 1 al 4 %; amortización del 8 al 20 % | una clase por encima del 40 %; seguros por encima del 5 %; personal por debajo del 15 % con unas 100 personas | el comportamiento de cada cuenta; todas las partes sobre el mismo total | el peso de varios meses se calcula con los totales; en agosto sube el peso de lo fijo sin que cambie el gasto fijo | criterio propio: unas 100 personas con un coste de 40.000 a 50.000 € cada una dan del 25 al 30 % |
| toneladas tratadas al mes | de 90.000 a 110.000 t en un mes normal; agosto por debajo, por la parada | un mes normal por debajo de 80.000 o por encima de 120.000; un agosto sin parada; toneladas distintas entre trituración, molienda y flotación sin explicación | 1,2 millones al año; la energía y las horas de parada | toneladas tratadas no son toneladas de concentrado | sector, apartado 1: unas 3.300 t al día |
| ley de cabeza | del 0,30 al 0,45 % de cobre | por encima del 0,6 % o por debajo del 0,2 %; la misma todos los meses | concentrado = tratadas × ley de cabeza × recuperación ÷ ley del concentrado | la ley de varios meses se pondera por toneladas | sector, apartado 1: 0,35 % en 2024 y 0,41 % en el cuarto trimestre de 2024 en Riotinto |
| recuperación | del 83 al 87 % | por encima del 92 % o por debajo del 75 % | las dos leyes; de 1.400 a 1.700 t de concentrado al mes | es del cobre, no del mineral | sector, apartado 1: 86,62 % y 83,06 % en Riotinto |
| ley del concentrado | del 18 al 21 % de cobre | por debajo del 15 % o por encima del 28 % | el concentrado, en torno al 1,5 % de lo tratado | no es cobre metálico | sector, apartado 1: 20,72 % y 18,33 % en Riotinto |
| energía por tonelada tratada | de 15 a 30 kWh por tonelada | menos de 8 o más de 50; que baje mucho en agosto, cuando lo que cae es el total | las toneladas; el gasto de energía | los kWh de la planta no son los de un centro; no se divide entre toneladas de concentrado | criterio propio, de confianza baja: orden de magnitud de la molienda de mineral de baja ley |
| energía por tonelada tratada, en euros | de 1,3 a 4 € por tonelada, como cota | más que el coste total por tonelada | kWh por tonelada por el precio; el peso de la energía en el gasto | la energía comprada no se mezcla con la de la fotovoltaica propia | criterio propio: del 10 al 25 % del coste por tonelada de la planta |
| coste por tonelada de un centro principal, antes del reparto | de 1 a 6 € por tonelada tratada; los tres que tratan mineral, de 6 a 12 € juntos | un centro principal por encima de 10 € | el gasto del centro entre sus toneladas; su presupuesto | expedición se divide entre toneladas de concentrado y no se compara con los otros tres; no se compara con otra planta | criterio propio; sector, apartado 3: cada centro se compara consigo mismo |
| coste por tonelada de la planta, después del reparto | de 12,5 a 16,7 € por tonelada tratada | que el coste de un centro después del reparto sea menor que antes; que la suma de los principales no dé el gasto total de la planta | el método directo; el reparto no pierde ni duplica un euro | lo repartido no se cuenta dos veces; la división solar no entra | criterio propio: de 15 a 20 millones del briefing entre 1,2 millones de toneladas |
| desviación mensual de un centro y una cuenta | entre −10 y +10 % del presupuesto | desviaciones de más de ±30 % repetidas en una cuenta grande; un −100 %; desviaciones positivas en todos los centros | real menos presupuesto en euros; el umbral de D1 | un porcentaje de varios meses se calcula con los totales; una cuenta sin presupuesto no tiene porcentaje | criterio propio |
| desviaciones que pasan del umbral en un mes | hasta el 10 % de las combinaciones de centro y cuenta con presupuesto | ninguna nunca; más del 30 % | las dos condiciones de D1 a la vez | no cuentan los meses sin cerrar | criterio propio |
| ejecución del presupuesto | del 95 al 105 % de los meses cerrados | por debajo del 85 % o por encima del 115 %; una ejecución cerca del 83 %, señal de que se dividió entre el presupuesto del año entero | el disponible | no es la media de las ejecuciones de cada mes | criterio propio |
| margen a la fecha de referencia (hasta la versión 1.24 se llamaba disponible) | de −3 a +10 % del presupuesto acumulado | un disponible grande con comprometido alto; muchos centros en negativo a la vez | presupuesto acumulado − comprometido − real | el margen va sobre el presupuesto acumulado; el disponible y su aviso, sobre el anual | criterio propio; el aviso es de las políticas, apartado 4 |
| comprometido sobre el presupuesto | del 1 al 8 % del presupuesto acumulado de cada centro | más del 15 %; cero en un centro que compra por pedido; comprometido en electricidad, seguros o gasóleo | lo pedido menos lo recibido | un pedido recibido sin factura ya es real | criterio propio: pocas semanas de compras |
| comprometido en pedidos de más de seis meses | del 0 al 15 % del comprometido | más del 25 %; un cero exacto cada mes con pedidos abiertos | la antigüedad contada desde la fecha de referencia | se mide contra el comprometido, no contra el presupuesto | criterio propio |
| previsión a terminación frente a lo aprobado | del 90 al 105 % de lo aprobado; el proyecto ya señalado puede pasar del 100 % | por debajo del 80 % o por encima del 130 %; una previsión menor que real más comprometido | D9 | lo aprobado es el techo de toda la vida del proyecto | criterio propio |
| valor actual neto de una inversión | de −20 a +60 % de lo invertido; en euros no se puede saber | un valor positivo con una tasa interna por debajo del 8,20 %, o al revés; un valor de más del doble de lo invertido | la tasa de D6 y su tabla de sensibilidad | no es la suma de los flujos sin descontar | criterio propio |
| tasa interna de rentabilidad | del 5 al 25 % al año | más del 40 % en una inversión industrial; flujos de un solo signo | el valor actual neto; el plazo | se compara con el 8,20 % | criterio propio |
| plazo de recuperación | de 2 a 8 años | menos de un año; más que la vida útil del bien | los flujos; la vida útil de su clase | el plazo sin descontar y el descontado se dicen por separado | criterio propio |
| potencia de una obra solar | de 3 a 10 kW en una vivienda; más en una empresa | más de 50 kW; potencia vacía en una obra terminada | el importe; las horas | kilovatios, no kilovatios hora ni paneles | sector, apartado 2: 5,5 kW (APPA) y 5 kW (AutoSolar) |
| precio por kilovatio de una obra | de 1.000 a 1.400 € por kW, sin IVA | menos de 800 o más de 1.600 € | el importe entre los kW; el margen | no se compara con el precio con IVA de la CNMC | sector, apartado 2: unos 1.215 € (APPA) y unos 1.240 € sin IVA (CNMC) |
| horas de montaje de una obra | de 20 a 80 horas en una vivienda de unos 5 kW; de 4 a 12 horas por kW | más de 25 horas por kW; cero horas en una obra terminada | de uno a tres días de montaje; la mano de obra a 22,58 € la hora | las horas de una obra sin terminar no constan | criterio propio: de uno a tres días (sector, apartado 2) con una cuadrilla de dos o tres personas, que es supuesto |
| horas de más sobre las presupuestadas | del 0 al 30 % por obra, con la media positiva | una media negativa; más del 50 % en la mayoría de las obras; todas en cero | solo obras terminadas; el umbral del 10 %; el margen | se calcula con los totales, no como media de cada obra | criterio propio, con el problema que describe la petición |
| margen directo de una obra sobre su importe | del 20 al 40 % | por debajo del 10 % o negativo; por encima del 50 % | importe − mano de obra − materiales; queda por encima del 9,87 % de toda la división | no es el resultado de la división | criterio propio con el sector, apartado 2: las compras son el 60,3 % de la facturación |
| amortización sobre el gasto total | del 8 al 20 % | por debajo del 3 % o por encima del 30 %; saltos entre meses sin altas ni bajas | el registro de activos vivos | se dice si es de la planta o del grupo | criterio propio |
| diferencia entre la amortización contable y la fiscal | entre −15 y +15 % de la contable del año, con signo distinto según la clase | más del 30 %; la misma en todas las clases; cero exacto | las vidas útiles de las políticas; la tabla fiscal y sus dos límites | contable y fiscal son dos importes distintos | criterio propio; el signo de cada clase no se fija aquí, sale del marco normativo |
| horas de parada de un equipo al mes | de 0 a 36 horas en un mes normal; agosto aparte | más de 100 horas de avería en un equipo de proceso en un mes normal; cero en todos los equipos todos los meses | las toneladas del mes; el mantenimiento correctivo; una hora de planta parada son unas 139 t | la parada de agosto y las averías no se suman en un indicador | criterio propio, con el sector, apartado 1 |

## 8. Criterios específicos del análisis

Cuando una petición fije una comparación, un umbral o un indicador para un requerimiento concreto, se respeta esa
definición en esa petición.

Esas definiciones no se aplican a otros análisis.

## 9. Datos personales

No hay datos personales. Clientes, proveedores y comerciales van con código. Los responsables de cada centro
aparecen por su cargo. No se presentan resultados por comercial, aunque su código esté en los datos. Si en los datos
aparece un nombre o un dato de una persona, el trabajo para y se avisa. El detalle está en
`../empresa/08_proteccion_de_datos.md`.

## 10. Criterios de interpretación

Los términos de negocio se interpretan según las definiciones de este documento y no solo por su significado
habitual.

Debe distinguirse especialmente entre:

- real y facturado;
- comprometido y pedido;
- presupuesto de un centro, que es anual y por meses, frente al de un proyecto, que es para toda su vida;
- margen directo de una obra y resultado de la división;
- amortización contable y amortización fiscal;
- desviación por actividad y desviación global;
- desviación en precio y desviación en cantidad;
- contabilidad financiera y contabilidad analítica.

No deben inferirse estructuras de datos, relaciones, fórmulas o criterios de exclusión que no estén confirmados por el
contexto disponible.

Cuando una petición requiera una interpretación no recogida en estas reglas, se identifica como una cuestión
pendiente antes de adoptar un criterio.

## 11. Información adicional del proyecto

Estas reglas se complementan con la documentación de los sistemas de origen, que se guarda en
`docs/fuentes/`, también con los nueve documentos de `docs/empresa/`.

La documentación técnica que se genere durante el proyecto se mantiene separada de estas reglas.

## 12. Vocabulario

| Palabra | Qué significa en este caso | Con qué se confunde |
|---|---|---|
| real | lo recibido o apuntado | lo facturado |
| comprometido | lo pedido que no se ha recibido | lo pedido |
| disponible | presupuesto del año − comprometido − real | presupuesto del año sin gastar, que no descuenta los pedidos abiertos |
| margen | presupuesto hasta el cierre − comprometido − real | disponible, que cuenta el presupuesto del año entero |
| previsión a terminación | lo que costará un proyecto al acabar | lo gastado hasta hoy |
| centro principal | trituración, molienda, flotación o expedición | centro de beneficio |
| centro auxiliar | mantenimiento, energía y servicios, laboratorio o administración | centro sin coste propio |
| elemento de proyecto | parte de un proyecto con su presupuesto; cada obra es uno | proyecto |
| cierre previsto | real de los meses cerrados + presupuesto de los que quedan; la amortización que queda, del registro de activos | presupuesto del año |
| mes cerrado | octubre de 2026 o anterior | mes con datos |
| desviación en precio | lo que se pagó de más o de menos por cada kilo, sobre los kilos reales | desviación en cantidad |
| desviación en cantidad | los kilos de más o de menos sobre los que tocaban para las toneladas tratadas, al precio estándar | desviación por actividad |
| desviación global | real − presupuesto flexible: precio y cantidad juntas | la desviación total, que suma además la actividad |
| F y D | favorable y desfavorable, por el efecto en el resultado (apartado 6) | el signo: en un gasto, positiva es D |
| contabilidad financiera | lo que apunta la empresa por cuenta, para sus cuentas anuales | contabilidad analítica, que reparte el gasto por centros y proyectos para gestionarlo |
| mantenimiento correctivo | los repuestos que se compran porque un equipo se ha averiado | mantenimiento preventivo, que se programa antes de que falle |
| avisado | un pedido que estuvo en el comprometido de un cierre antes de recibirse (D17) | el aviso del disponible o de un proyecto, que salta por un umbral |

## 13. Límites y puntos abiertos

- Cinco de las diecisiete decisiones (D1, D6, D9, D10 y D12) eran supuestos; quedaron confirmados al aprobar el problema, el 27/11/2026.
- Las filas «criterio propio» de «Lo esperable» las confirma control de gestión.
- Los flujos de caja del proyecto propuesto los entrega la empresa con el proyecto; su horizonte y su valor residual,
  también. El valor residual es cero. Los datos no dicen si los flujos son antes o después de impuestos ni si son
  nominales o reales: no se puede saber, y el valor actual neto se lee con ese límite (versión 1.24).

- **El cierre previsto no recoge las desviaciones que se repiten.** D15 pide llevarlas a la reprevisión, que toma el
  presupuesto de los meses que quedan. Con el ritmo de enero a octubre en lugar del presupuesto, la planta cerraría
  90.122 € por debajo y mantenimiento, 71.629 € por encima de lo publicado. No se cambia la regla: rehecha con el
  cierre de octubre de 2023 a 2025, se desvió en la planta menos del 0,9 % (versión 1.26).
- **El presupuesto de mantenimiento se queda corto todos los años:** 349.086 € en 2023, 434.783 € en 2024, 401.344 € en
  2025 y 394.487 € de enero a octubre de 2026 (versión 1.26).
- **El presupuesto de energía de 2027 no lleva todo el ahorro de la fotovoltaica.** Parte de 2026, que tiene tres meses
  sin ella y dos con el presupuesto anterior. El efecto es menor de 200.000 €. Para afinarlo faltan datos: hay siete meses de
  fotovoltaica y ninguno de invierno (versión 1.26).
- **La capacidad normal de la subactividad es el presupuesto de 1,2 millones de toneladas,** que la planta no alcanzó
  ningún año. La NIC 2 la define con la producción media que se espera; con una capacidad más cercana a la real, la
  subactividad sería menor (versión 1.26).
- **Dos equipos dados de baja tenían 10.937,50 € sin deducir** (AF0040, en 2023, y AF0039, en 2025). El ajuste de
  380.272 € compara amortizaciones y no recoge lo que se pueda deducir al darlos de baja (versión 1.26).
- **La cifra que mide valor es una estimación.** D17 aplica al sobrecoste la parte avisada de las compras del centro:
  los datos no dicen qué pedido concreto causó el sobrecoste (versión 1.26).
- **Una bomba de 85.000 € está cargada a reparaciones en la financiera,** en septiembre de 2026 y sin pedido. Es la
  imputación errónea de D14. La analítica no la lleva, así que no cambia el sobrecoste de mantenimiento ni el
  disponible. Falta en el registro de activos y en el balance hasta que administración la corrija (versión 1.26).

## Fuentes

- `00_briefing.md` y `01_ficha_del_caso.md`.
- `../empresa/02_estudio_previo.md`, `04_marco_normativo.md`, `05_politicas_y_puntos_de_corte.md` y
  `08_proteccion_de_datos.md`.
- El procedimiento de control presupuestario y de gestión del proyecto: las trece decisiones.
- Los datos del caso, medidos el 27/11/2026: las claves de reparto, el precio de la energía y el perfil mensual del
  presupuesto de energía; los consumos y el mayor de la financiera, que llegaron ese mismo día.
- D14 a D17: dirección financiera, 27/11/2026.

## Historial de cambios

| Versión | Fecha | Cambio | Quién lo decidió | Qué se revisó por el cambio |
|---|---|---|---|---|
| 0.1 | 27/11/2026 | primera versión | equipo de análisis de datos, para revisión | — |
| 0.2 | 27/11/2026 | D4, presupuesto flexible, aprobada tal como estaba propuesta | dirección financiera | apartado 7 |
| 0.3 | 27/11/2026 | D7, presupuesto del año siguiente, aprobada tal como estaba propuesta | dirección financiera | apartado 7 |
| 0.4 | 27/11/2026 | «Lo esperable», escrita por un revisor que no había visto los datos; corregidas dos filas: la cuenta del coste por tonelada después del reparto y el signo de la diferencia fiscal, que el revisor daba de memoria | equipo de análisis de datos, para revisión | apartado 7 |
| 0.5 | 27/11/2026 | lo que la prueba de comprensión dejó para suponer: gastos de contrato sin comprometido, pedido abierto y antiguo, meses sin real, energía, ejecución, disponible, previsión a terminación, coste por tonelada, mano de obra, ajuste del impuesto, D1 sin signo, D5 mensual, D10, D11, fórmula del flexible, D7 sin subida de precios, fotovoltaica y cuadre del inmovilizado | equipo de análisis de datos, para revisión | apartados 5, 6, 7 y 13 |
| 0.6 | 27/11/2026 | D1 sin signo y D7 sin subida de precios, confirmadas | dirección financiera | apartado 7 |
| 1.0 | 27/11/2026 | aprobado apartado a apartado (§1 y §2; §3 y §4; §5 y §6; §7; §8 a §13) | dirección financiera | todos |
| 1.1 | 27/11/2026 | llegan dos tablas: los consumos de reactivos y bolas; el mayor de la financiera. D4 separa en precio y cantidad los reactivos y las bolas, que antes solo se separaban en actividad y eficiencia; nuevas D14 (conciliación) y D15 (desviación controlable); vocabulario y criterios de interpretación | dirección financiera | apartados 5, 7, 10, 12, 13 y fuentes |
| 1.2 | 27/11/2026 | llega el presupuesto de mantenimiento en tres partes; nueva D16 (correctivo de mantenimiento), con el reparto aprobado; vocabulario | dirección financiera | apartados 5, 7, 12, 13 y fuentes |
| 1.3 | 27/11/2026 | nueva D17 (pedido avisado), solo en los centros de la planta: cierra el punto abierto de cómo se mide la cifra que mide valor; vocabulario | dirección financiera | apartados 7, 12, 13 y fuentes |
| 1.4 | 27/11/2026 | D11 completa: la amortización empieza el mes siguiente al de alta, por meses enteros, sin valor residual y con el redondeo en el último mes, como hace el registro de activos; la fiscal igual | dirección financiera | apartados 3 y 7 |
| 1.5 | 27/11/2026 | D1, D6, D9, D10 y D12, confirmadas al aprobar el problema | dirección financiera | apartados 7 y 13 |
| 1.6 | 27/11/2026 | la desviación sigue siendo real − presupuesto; desde ahora cada desviación que se enseña lleva al lado si es favorable o desfavorable, como en la práctica profesional | dirección financiera | apartado 6, «Las métricas» |
| 1.7 | 27/11/2026 | se resuelven las dos cuestiones del diseño del modelo: en expedición, la actividad presupuestada son 17.560 t de concentrado al año (1,2 millones × 1,4634 %, rendimiento de 2023 a 2025), en D4 y en D7 (CP-002); la energía por tonelada de la fotovoltaica se mide con las toneladas de trituración, las que entran en la planta (CP-001) | dirección financiera | apartado 7, D4, D7 y «La fotovoltaica de la planta» |
| 1.8 | 28/11/2026 | D4 y D7: molienda y flotación se presupuestan con su propio rendimiento sobre trituración de 2023 a 2025 (1.117.315 y 1.044.153 t al año); antes, 1,2 millones como trituración. Lo encontró la auditoría del cierre del ETL: molienda trata de media el 93,1 % de trituración y flotación el 87,0 %; con 1,2 millones su parte de eficiencia cambiaba de signo | dirección financiera | apartado 7, D4 y D7 |
| 1.9 | 28/11/2026 | D7: el peso de cada mes sale del real de 2023 a 2025; antes no decía si del real o del presupuesto (CP-003). Sigue la guía de control de gestión, que reparte el presupuesto «según cuándo se gasta de verdad». Con D2, el gasto se apunta cuando entra | dirección financiera | apartado 7, D7 |
| 1.10 | 28/11/2026 | D17: la cifra se calcula solo con el sobrecoste de los centros con pedidos; el de los centros sin pedidos (contratos, nóminas, seguros, amortización) se da aparte (CP-004). Antes contaba como no visto a tiempo. 2026: del 33,0 % al 38,9 %, con 71.145 € aparte | dirección financiera | apartado 7, D17 |
| 1.11 | 28/11/2026 | F o D en toda comparación entre presupuesto y real, con su cuadro por indicador; antes, solo en la desviación. La diferencia real − presupuesto flexible se llama «desviación global», como en la bibliografía (Azparren, Estudios Financieros, 1996); antes, «desviación por eficiencia», que se confundía con la parte de cantidad. D4 trae el cuadro de las desviaciones | dirección financiera | apartados 6, 7 (D4 y D15), 10 y 12 |
| 1.12 | 28/11/2026 | regla de redondeo y decimales (apartado 6): se calcula con todos los decimales y solo se redondea al enseñar. D4: el perfil de agosto sale de la energía de la planta, sin la división solar, 73,00 %; antes, 73,09 %, con los 1.000 € fijos al mes de la división dentro. Los rendimientos y las toneladas de cada mes se calculan con los datos; antes se usaban redondeados (93,1096 %, 1.117.315 t). Medido: el redondeo movía la desviación por actividad hasta 5,42 € por fila; la división solar, 182 € en total y 2.522 € en los agostos | dirección financiera | apartado 6, D4 y D7 |
| 1.13 | 28/11/2026 | corrección de la 1.11: una previsión a terminación igual a lo aprobado es «sin desviación», como cualquier diferencia de cero; la tabla decía «por debajo o igual» para la F. Lo encontró la auditoría sin memoria del análisis: P1 y P3 salían F con su previsión igual a lo aprobado | dirección financiera | apartado 6 |
| 1.14 | 28/11/2026 | la previsión a terminación de un proyecto completo es su real (CP-009); antes la fórmula le sumaba lo pendiente de contratar. P1: de 1.600.000 € a 1.520.644 € | dirección financiera | apartado 6 |
| 1.15 | 28/11/2026 | D7: el gasto de 2026 sin presupuesto (D10) no pasa a 2027 hasta revisarlo; se enseña aparte (CP-010). Antes se copiaba tal cual: 37.414,64 € de flotación y molienda en reparaciones | dirección financiera | apartado 7, D7 |
| 1.16 | 28/11/2026 | D17: la cifra que mide valor va con su cifra de falsas alarmas, que la ficha pedía y nadie definía (CP-011); sigue por centro | dirección financiera | apartado 7, D17 |
| 1.17 | 28/11/2026 | «Lo esperable»: la 607 (trabajos realizados por otras empresas) entra en aprovisionamientos, como en el Plan General Contable (CP-005) | dirección financiera | apartado 7, «Lo esperable» |
| 1.18 | 28/11/2026 | D6: las tasas de la tabla de sensibilidad, del 6 al 14 % con el 8,20 % (CP-007); antes decía «varias tasas» | dirección financiera | apartado 7, D6 |
| 1.19 | 28/11/2026 | D11: el mes de baja cuenta como mes de uso (CP-006); antes no se había fijado. Con él, la fiscal del registro sigue la tabla en todos los activos | dirección financiera | apartado 7, D11 |
| 1.20 | 28/11/2026 | D7: la amortización se presupuesta con el calendario del registro de activos, no con el incremental (CP-012). Antes se copiaba el cierre de 2026: unos 428.000 € de más en la planta | dirección financiera | apartado 7, D7 |
| 1.21 | 28/11/2026 | D15: una desviación es estructural con 8 meses cerrados seguidos del mismo signo, por la regla de rachas del control estadístico (NIST, apartado 6.3.2); se busca su causa y, si es el estándar, se corrige (CP-013). Antes decía «que se repite mes a mes», sin número. La cantidad de reactivos lleva 46 meses favorable y la de bolas, 11: las dos son estructurales | dirección financiera | apartado 7, D15 |
| 1.22 | 30/11/2026 | la reprevisión: la amortización (681) de los meses que quedan sale del calendario del registro de activos, como en D7, con los activos que existen en el último mes cerrado; antes, de su presupuesto, que no llevaba las altas del año. La reprevisión rehecha a junio de 2023 a 2025 aplica la misma regla. D4: el motivo de flexibilizar entera la energía, semivariable en la tabla de cuentas. Lo encontró una auditoría externa del repositorio publicado | dirección financiera | apartado 7, D4 y «La reprevisión»; apartado 12 |
| 1.24 | 05/12/2026 | Tres omisiones que señalaron dos auditorías externas del repositorio publicado. El ajuste del impuesto se nombra como diferencia temporaria deducible con su activo por impuesto diferido, sin importe. D6 añade tres escenarios de negocio al 8,20 % y condiciona la recomendación. Los flujos de la inversión, con su límite: no se sabe si son antes o después de impuestos ni si son nominales. Nueva métrica, el coste de subactividad, con las toneladas presupuestadas de cada mes como capacidad normal: la parada de agosto, planificada, no es subactividad | dirección financiera | apartado 6 (métricas, ajuste del impuesto y «Lo que no se puede calcular»), D6, apartado 13 |
| 1.25 | 11/12/2026 | El disponible de un centro se mide con el presupuesto del año y no con el de los meses cerrados. Antes se restaban todos los pedidos abiertos del presupuesto hasta octubre: con esos dos plazos mezclados, los diez centros salían en −74.622 € y cinco en negativo. Ahora son 3.083.308 € y solo mantenimiento queda en negativo, −101.015 €. La cifra de antes se conserva con el nombre de margen. El cierre previsto dice por qué no suma los pedidos abiertos | dirección financiera | apartado 6 (métricas), apartado 7 («La reprevisión» y «Lo esperable») y apartado 12 |
| 1.23 | 30/11/2026 | F y D: en el texto que lee quien llega sin conocer el proyecto (README, informe ejecutivo y texto del informe final) se escribe la palabra entera; la letra se queda en tablas, gráficos y documentación técnica. Lo pidió una revisión externa del repositorio por los códigos que el lector tiene que descifrar | dirección financiera | apartado 6; scripts 09 y 10 y sus pruebas; textos de los dos informes |
| 1.26 | 11/12/2026 | Límites que faltaban, tras revisar el concepto de cada cifra: el cierre previsto y lo que se repite, el presupuesto de mantenimiento, la fotovoltaica en 2027, la capacidad normal, la baja de activos en el impuesto, la estimación de la cifra que mide valor y la bomba cargada a gasto. Ninguna regla cambia | equipo de análisis | apartado 13; informe final, páginas 3, 4 y 12 |
