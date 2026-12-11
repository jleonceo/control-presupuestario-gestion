---
codigo: CV-CG-05
titulo: "Políticas internas de Coureval para el control de gestión: calendario de cierre, autorizaciones, umbrales y puntos de corte de cada pregunta"
version: "1.4"
fecha: 2026-12-11
estado: aprobado por la dirección financiera el 27/11/2026; los supuestos, confirmados tal como están al aprobar el problema el mismo día
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Políticas internas y puntos de corte

**En resumen.** Este documento recoge las reglas internas que el caso necesita para contestar sus preguntas: cuándo se
cierra, quién aprueba qué y a partir de qué cifra algo se explica, se avisa o se para. Son criterio de gestión: la
empresa las fija y las puede cambiar. Por eso cada una lleva su marca, **[C]** si la ha confirmado la dirección y
**[S]** si es un supuesto del equipo. Se fijan antes de calcular, para que el análisis no las elija a la vista del
resultado.

Un supuesto se podía cambiar hasta el paso 1. El problema se aprobó el 27/11/2026 y los supuestos quedaron confirmados
tal como están: la marca [S] dice de dónde salió cada uno. Desde entonces, cambiar un punto de corte es cambiar una
regla: sigue el procedimiento de cambios del proyecto.

## 1. El calendario del departamento

| Cuándo | Qué se hace | Marca |
|---|---|---|
| cada semana | revisión del comprometido y del gasto mal imputado | [S] |
| primeros días hábiles del mes, tras el cierre contable | carga y comprobación de los datos; conciliación de la financiera con la analítica [C, 27/11/2026]; gasto y disponible por centro; reparto de auxiliares; seguimiento de proyectos; registro de activos y amortizaciones; después, las desviaciones; al final, el paquete mensual | [S] |
| cada trimestre | reprevisión del cierre del año | [S] |
| una vez al año | presupuesto del año siguiente; inventario físico de activos; comparación de la amortización contable y fiscal; revisión de las claves de reparto; revisión de las inversiones a un año de su puesta en marcha | [S] |
| a demanda | evaluación de una inversión antes de aprobarla; consultas de los responsables | [S] |

El orden importa: las desviaciones se explican sobre cifras ya cuadradas.

## 2. Compras y comprometido

- **Todo gasto pasa por un pedido**, salvo la electricidad, los seguros y el gasóleo, que van por contrato y se apuntan
  cada mes [C, dirección financiera].
- Cada pedido va a un solo objeto: un centro de coste o un elemento PEP, nunca los dos [C].
- **Aprueba el pedido el responsable del centro** [C]. Si el pedido deja el disponible del centro en negativo, necesita
  además la aprobación de la dirección financiera [S].
- **El coste real nace con la entrada de mercancías;** la factura no mueve el coste. Comprometido = pedido − recibido
  [C, decisión del 26/11/2026].
- **Un pedido abierto de más de seis meses** se revisa con su responsable: o se recibe, o se cierra y libera el
  comprometido [C, briefing, pregunta 3].

## 3. Presupuesto y desviaciones

- **El presupuesto se aprueba por centro, cuenta y mes,** repartido según cuándo se gasta [C].
- El presupuesto del año siguiente es incremental: parte del cierre previsto del año en curso, como fijan las
  reglas de negocio (D7) [C, dirección financiera, 27/11/2026].
- **Solo se comparan meses cerrados.** Un mes sin datos no es un −100 % [S].
- Umbral de explicación: se explica toda desviación de un centro y una cuenta en un mes que pase a la vez del 5 %
  de su presupuesto y de 5.000 € [S]. Las demás se vigilan en el acumulado. Exigir las dos condiciones a la vez evita
  explicar desviaciones grandes en porcentaje y pequeñas en euros. El valor de la desviación se toma sin signo: también
  se explica el gasto de menos, porque puede ser gasto apuntado en otro centro.
- Separación de la desviación: en la planta, la desviación se separa en actividad, precio y cantidad con el
  presupuesto flexible de las reglas de negocio (D4) [C, dirección financiera, 27/11/2026].
- Quién responde de cada parte: del precio, compras; de la cantidad, el responsable del centro. La actividad se
  explica, pero no se imputa a nadie. Una desviación que se repite mes a mes es estructural y lleva a la reprevisión
  del año. Control de gestión comprueba cada explicación con los datos [C, dirección financiera, 27/11/2026].
- Gasto sin presupuesto: una partida en un centro y una cuenta sin presupuesto ese año, o con presupuesto cero, es
  un punto de revisión: o el presupuesto estaba en otro centro, o es un gasto no previsto. Se revisa con su responsable
  antes de corregir la imputación; hasta entonces no se da por error ni por ahorro [S].

## 4. Disponible

- Disponible de un centro = presupuesto del año − comprometido − real [C, briefing; el plazo, dirección financiera,
  11/12/2026].
- Se calcula a la fecha de cierre, el 31/10/2026, con el presupuesto de los doce meses [C, dirección financiera,
  11/12/2026].
- Aviso: un centro con el disponible en negativo, o por debajo del 5 % de su presupuesto anual, aparece en el
  paquete mensual [S].

## 5. Proyectos de inversión

- **Ninguna inversión se aprueba sin su valor actual neto, su tasa interna de rentabilidad y su plazo de
  recuperación** [C, dirección financiera].
- **Tasa de descuento: 8,20 %** [S]. Es el coste de capital medio del sector de metales y minería que publica
  Damodaran (NYU Stern, «Cost of Equity and Capital», datos de enero de 2026; 73 empresas). Sigue la buena práctica de
  descontar una inversión al coste de capital de la empresa, que Coureval no ha dado. La evaluación lleva además una
  tabla de sensibilidad a varias tasas, para que se vea hasta qué tasa sigue siendo rentable.
- Aviso de sobrecoste: cuando la previsión a terminación de un proyecto pasa de su importe aprobado, se avisa a la
  dirección financiera ese mismo mes [S]; cuando lo real más lo comprometido supera el 90 % de lo aprobado, se vigila
  [S].
- Revisión posterior: a un año de la puesta en marcha, se compara lo prometido con lo conseguido [S]. La
  fotovoltaica de la planta se revisa con la energía comprada antes y después de su puesta en marcha [C, briefing,
  pregunta 8].

## 6. Activos y amortización

- Ficha mínima de un activo: sociedad, clase de activo y centro de coste [C, documentación de SAP].
- Amortización contable: lineal y mensual, según la vida útil de cada clase [C, dirección financiera]. Empieza el
  mes siguiente a la entrada en funcionamiento del activo y va por meses enteros [C, registro de activos]. El activo se
  da de alta el último día del mes en que entra en funcionamiento. Las vidas útiles son estimación de la empresa:

| Clase | Vida útil contable | Marca |
|---|---:|---|
| edificios industriales | 50 años | [C, decisión del 26/11/2026] |
| maquinaria general | 12 años | [C, ídem] |
| molinos (maquinaria de desgaste) | 7 años | [C, ídem] |
| resto de instalaciones | 15 años | [C, ídem] |
| transporte externo | 6 años | [C, ídem] |
| equipos informáticos | 3 años | [C, ídem] |

- Amortización fiscal: la tabla del art. 12.1.a de la LIS, con los dos límites de `04_marco_normativo.md`. Coureval
  no se acoge a la libertad de amortización [C, decisión del 26/11/2026].
- Inmovilizado en curso: no se amortiza. Un proyecto propio se liquida cada mes al activo en curso y pasa al activo
  definitivo al terminar [C, decisión del 26/11/2026].
- **Cómo se cuentan los meses y los céntimos** [C, registro de activos]:
  - la dotación de cada mes es el coste ÷ los meses de vida útil, redondeada al céntimo. El último mes recoge los
    céntimos que deja el redondeo: un activo puede llevar una dotación de pocos céntimos el mes siguiente a cumplir su
    vida útil;
  - sin valor residual: la amortización acumulada llega al coste;
  - la fiscal cuenta los meses igual que la contable.
- Cuadre: el registro de activos y la contabilidad tienen que coincidir al céntimo cada mes [C, briefing].
- **Un criterio, siempre el mismo.** Donde la norma deja elegir, Coureval aplica el criterio de este apartado y lo
  mantiene, como pide el principio de uniformidad del PGC. Lo explica en la memoria de sus cuentas anuales, en la
  nota de normas de registro y valoración y en la del inmovilizado material. Ahí se explica también lo que a primera
  vista parezca no cumplir la norma: que un activo no amortice su mes de alta o una dotación de céntimos después de
  su vida útil.

## 7. Reparto de los centros auxiliares

Cada auxiliar se reparte entre los cuatro principales con una clave fija [C, dirección financiera]:

| Centro auxiliar | Clave de reparto |
|---|---|
| mantenimiento | horas de mantenimiento |
| energía y servicios | kWh consumidos |
| laboratorio | metros cuadrados |
| administración | personas |

Las claves se revisan una vez al año [S]. Cambiar una clave a mitad de año obliga a rehacer el reparto de los meses
anteriores para que se puedan comparar [S].

## 8. Obras solares

- Margen directo de una obra: importe − mano de obra − materiales; los gastos generales de la división van a su
  propio centro [C].
- Horas de más: una obra con más del 10 % de horas reales sobre las presupuestadas se revisa con el jefe de montaje
  [S].
- Coste de la hora de montaje: 22,58 €, el coste por hora del sector en España en 2024 [C, decisión del
  26/11/2026; Eurostat].

## 9. Cifras que se enseñan

- **Ninguna cifra sale sin cuadrar** con la contabilidad por dos vías [C, briefing].
- **Cada cierre se concilia la financiera con la analítica,** al céntimo. Cada diferencia lleva su clase y su importe.
  Una diferencia sin explicar se investiga antes de dar el cierre por bueno [C, dirección financiera, 27/11/2026].
- Los porcentajes no se promedian: se recalculan sobre los totales [S].
- Cada informe dice la fecha de los datos que usa [S].

## 10. Resumen de los puntos de corte

| Punto de corte | Valor | Pregunta | Marca |
|---|---|---:|---|
| pedido antiguo | abierto más de 6 meses | 3 | [C] |
| desviación que se explica | más del 5 % y más de 5.000 €, por centro, cuenta y mes | 5 | [S] |
| disponible en aviso | negativo, o menos del 5 % del presupuesto anual | 4 | [S] |
| proyecto en vigilancia | real más comprometido por encima del 90 % de lo aprobado | 7 | [S] |
| proyecto en aviso | previsión a terminación por encima de lo aprobado | 7 | [S] |
| obra con horas de más | más del 10 % sobre las presupuestadas | 11 | [S] |
| tasa de descuento de inversiones | 8,20 %, coste de capital del sector (Damodaran, enero de 2026) | 8 | [S] |
| cuadre | al céntimo | todas | [C] |

## 11. Límites y puntos abiertos

- Seis de los ocho puntos de corte eran supuestos del equipo. Quedaron confirmados al aprobar el problema, el 27/11/2026.
- Ninguna baja de 2023 a 2026 tenía amortización pendiente. Cómo se cuenta el mes de baja de un activo sin amortizar
  del todo no se ha dado: se fija antes de calcular la primera.
- La tabla de Damodaran es de empresas de Estados Unidos y en dólares. Publica otra de Europa, en una hoja de cálculo
  que no se ha descargado. Cuando la dirección financiera dé el coste de capital de Coureval, ese manda.

## Fuentes

- `../negocio/00_briefing.md`: la petición de la dirección financiera.
- La descripción de la empresa validada por la dirección financiera el 26/11/2026.
- `04_marco_normativo.md`: la norma de cada pregunta.
- El registro de activos de Coureval, de 2023 a 2026: cómo amortiza cada activo.
- `../negocio/reglas-negocio.md`: las decisiones aprobadas por la dirección financiera (D4, D7, D14 y D15).
- `../../data/raw/diccionario.md`: el diccionario de los datos.
- Eurostat, estadística estructural de empresas, actividad 43.21, España, 2024: el coste por hora del sector.
- Damodaran, «Cost of Equity and Capital (US)», NYU Stern, datos de enero de 2026
  (https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/wacc.html), leída el 27/11/2026.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | revisado y aprobado por la dirección financiera: el presupuesto incremental, la separación de la desviación y quién responde de cada parte; el umbral sin signo; el presupuesto cero; la conciliación de cada cierre |
| 1.2 | 27/11/2026 | la amortización empieza el mes siguiente a la entrada en funcionamiento, por meses enteros, como hace el registro de activos; redondeo, valor residual y fiscal; un criterio siempre el mismo, explicado en la memoria |
| 1.3 | 27/11/2026 | los supuestos, confirmados tal como están al aprobar el problema |
| 1.4 | 11/12/2026 | el disponible se calcula con el presupuesto del año y no con el de los meses cerrados (reglas 1.25) |
