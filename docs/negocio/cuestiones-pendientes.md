---
titulo: Cuestiones pendientes de Coureval
estado: vivo; las resuelve la persona responsable del proyecto
fecha_documento: 2026-11-28
dueno: persona responsable del proyecto (decide) · equipo de análisis (mantiene)
---

# Cuestiones pendientes

Catorce criterios de negocio que las reglas no recogían. CP-001 y CP-002 los necesitaba el diseño del modelo de datos y
están resueltos desde el 27/11/2026. CP-003 y CP-004 los abrió la auditoría del cierre de la preparación de los datos:
las dos están resueltas desde el 28/11/2026. Cada uno conserva sus opciones y lo que cambiaba la respuesta con cada una, medido por
`scripts/04_modelado_datos.py`. CP-005 la abrió el análisis exploratorio el 28/11/2026. CP-006 y CP-007
las abrió el cálculo de los indicadores el mismo día, medidas por `scripts/07_indicadores.py`. CP-008 a CP-011
las abrió la auditoría sin memoria del análisis el mismo día. Las once están resueltas desde el 28/11/2026. CP-012 la abrió la segunda auditoría sin memoria el mismo día y está
resuelta. CP-013 la abrió la persona responsable el mismo día y está resuelta. CP-014 la abrió el auditor del informe
ejecutivo el mismo día y está abierta.

## CP-001 · Con qué toneladas se mide la energía de la fotovoltaica

- Fecha: 27/11/2026.
- Petición: diseño del modelo de datos (petición 08), pregunta 8: «¿Cuántos kilovatios hora por tonelada ahorra la
  fotovoltaica?».
- Motivo: las reglas (§7, «La fotovoltaica de la planta») comparan «la energía comprada por tonelada tratada»,
  pero no dicen de qué centro son las toneladas. Trituración, molienda y flotación tratan cantidades distintas cada
  mes. D4 fija las de trituración solo para los auxiliares, como «las que entran en la planta».
- Lo que cambia, medido: el ahorro de abril a octubre de 2026 frente a los mismos meses de 2025.
  - con trituración: de 24,93 a 21,93 kWh por tonelada, 3,00 menos (−12,05 %);
  - con molienda: de 27,21 a 23,59, 3,62 menos (−13,29 %);
  - con flotación: de 28,50 a 24,79, 3,72 menos (−13,04 %).
- Opciones: las toneladas de trituración, como D4 en los auxiliares; las de molienda; las de flotación.
- Lo que haría falta: que la persona responsable elija una y que pase a las reglas, apartado 7.
- Estado: resuelta el 27/11/2026 por la dirección financiera: las toneladas de trituración, las que entran en la planta, como D4 en los auxiliares. Queda en las reglas, versión 1.7, apartado 7, «La fotovoltaica de la planta».

## CP-002 · Qué actividad presupuestada se usa en expedición

- Fecha: 27/11/2026.
- Petición: diseño del modelo de datos (petición 08), preguntas 5 (desviación por actividad y por eficiencia) y 1
  (presupuesto de 2027).
- Motivo: D4 mide la actividad de expedición en toneladas de concentrado, pero da la actividad presupuestada en
  toneladas tratadas: 1,2 millones al año con el perfil del presupuesto de energía. El concentrado es el 1,454 % de lo
  que trata trituración en los 46 meses. Dividir unas entre otras dejaría el presupuesto flexible de expedición unas
  setenta veces por debajo de su presupuesto. D7 tiene el mismo problema al multiplicar por las toneladas de 2027.
- Lo que cambia, medido: el reparto entre actividad y eficiencia de 3.440.420,12 € de presupuesto de expedición en
  meses cerrados, en sus dos cuentas que se flexibilizan (624, transportes; 628, energía); en 2026 entero son
  898.400,00 €. También su presupuesto de 2027.
- Opciones: unas toneladas de concentrado presupuestadas que dé la dirección financiera; las toneladas tratadas de
  trituración, como los auxiliares; no flexibilizar expedición y explicar su desviación por su causa.
- Lo que haría falta: que la persona responsable elija una y que pase a D4 y D7.
- Estado: resuelta el 27/11/2026 por la dirección financiera: 17.560 toneladas de concentrado presupuestadas al año, 1,2 millones × 1,4634 %, el rendimiento de 2023 a 2025, con el perfil mensual de D4. Queda en las reglas, versión 1.7, D4 y D7.

## CP-003 · Con qué perfil se reparte por meses el presupuesto de 2027

- Fecha: 28/11/2026.
- Petición: pregunta 1 (presupuesto de 2027 por centro, cuenta y mes), D7.
- Motivo: D7 reparte el año «con el peso de cada mes en el total de 2023 a 2025» y no dice de qué: del real o del
  presupuesto. La guía de control de gestión de la empresa pide repartir el presupuesto por meses «según cuándo se gasta de verdad», con las
  paradas programadas en su mes, y confirmar el calendario con cada responsable. El real nace con la entrada de
  mercancías (D2). El devengo del Plan General de Contabilidad rige el ejercicio, no el mes.
- Lo que cambia, medido: con una lectura u otra, 526.932,85 € del cierre previsto de 2026 (17.892.137,30 €) caen
  en otro mes. El total del año de cada centro y cuenta no cambia. Casi todo está en mantenimiento: la cuenta 622
  mueve 172.926,55 € y la 602, 140.111,26 €.
- Por qué pasa: la parada de la planta es en agosto, con 1.138 horas paradas de 2023 a 2025 frente a 376 de media en cada uno de los otros once meses. El presupuesto de la cuenta 622 de mantenimiento pone en agosto el doble de un mes normal. El real la
  apunta sobre todo en septiembre, cuando entra el servicio: de los 511 mil € de septiembre de 2023 a 2025, 313 mil se
  pidieron en agosto. Cada año sale agosto favorable y septiembre desfavorable, de 28.419 € a 105.279 € en valor
  absoluto. Es calendario, no actividad ni eficiencia.
- Lo que no se puede saber: en qué mes se prestó cada servicio. Los datos traen la fecha de pedido, la de entrada y
  la de factura. Ningún pedido de la cuenta 622 lleva parada asociada.
- Opciones:
  - el perfil del real de 2023 a 2025: el presupuesto cae en el mes en que se apunta el gasto;
  - el perfil del presupuesto de 2023 a 2025: agosto lleva la parada, la pareja agosto-septiembre sigue y el análisis
    lee los dos meses juntos. Flotación y molienda no tienen presupuesto en la cuenta 622 en esos años y necesitarían
    otro perfil;
  - un calendario por causa, con las paradas y el plan de mantenimiento de 2027 que confirme cada responsable. Los datos
    no traen ese calendario.
- Documentación consultada (28/11/2026): ninguna de las tres bases de documentación dice cómo se reparte por meses un presupuesto ni cómo se
  corrige el desfase de un mes entre el hecho y su apunte. Lo que propone es inferencia suya, marcada como tal.
- Lo que haría falta: que la persona responsable elija una y que pase a D7.
- Estado: resuelta el 28/11/2026 por la dirección financiera: el perfil del real de 2023 a 2025, en todas las
  combinaciones de centro y cuenta. Queda en las reglas, versión 1.9, D7.

## CP-004 · Cómo cuenta en la cifra que mide valor un centro cuyo sobrecoste no pasa por pedidos

- Fecha: 28/11/2026.
- Petición: la cifra que mide valor (ficha, apartado 6; D17).
- Motivo: D17 multiplica el sobrecoste de cada centro por la parte avisada de su real con pedido. No dice qué pasa
  cuando el centro no tiene ningún pedido: la parte avisada queda sin definir. De enero a octubre de 2026 son tres los
  centros de la planta con desviación desfavorable. Mantenimiento acumula 394.487 € y el 38,9 % de su real con pedido
  estaba avisado. Energía (47.423 €) y administración (23.722 €) no tienen ningún pedido: su gasto es de contratos,
  nóminas, seguros y amortización. Solo seis centros tienen pedidos: mantenimiento, flotación, molienda, laboratorio,
  expedición y gastos generales de la división solar.
- Lo que cambia, medido: contados como no avisados, la cifra de 2026 es el 33,0 % (153.607 € de 465.632 €). Fuera
  del cálculo, es el 38,9 % (153.607 € de 394.487 €). Energía y administración son el 15,3 % del sobrecoste. Afecta
  también a 2023, 2024 y 2025.
- Opciones:
  - contarlos como no avisados: la cifra dice qué parte de todo el sobrecoste se vio en lo comprometido;
  - dejarlos fuera y enseñarlos aparte: la cifra dice qué parte del sobrecoste que pasa por pedidos se vio, y el
    sobrecoste sin pedidos se da al lado con su importe.
- Documentación consultada (28/11/2026): la documentación no trata el gasto de contrato en el control de lo comprometido.
  Por conocimiento general, marcado como tal, propone enseñar aparte el gasto que no pasa por pedidos.
- Lo que haría falta: que la persona responsable elija una y que pase a D17.
- Estado: resuelta el 28/11/2026 por la dirección financiera: se dejan fuera y se enseñan aparte. Queda en las
  reglas, versión 1.10, D17.

## CP-005 · En qué clase de cuenta entra la 607 al medir el peso de cada clase en el gasto de la planta

- Fecha: 28/11/2026.
- Petición: análisis exploratorio de la tabla de real y presupuesto (paso 4), comprobación de «Lo esperable», fila
  «peso de cada clase de cuenta en el gasto de la planta».
- Motivo: la fila da un rango para siete clases: personal, energía, aprovisionamientos, reparaciones, transportes,
  seguros y amortización. Las reglas nombran la cuenta de cada una, salvo la 607, trabajos realizados por otras
  empresas. D4 la cita aparte de los otros aprovisionamientos. El plan contable la pone en el subgrupo 60, el de las
  compras, junto a la 602.
- Lo que cambia, medido: la 607 es el 1,5 % del real de la planta en los meses cerrados. Sin ella, los
  aprovisionamientos (602) pesan el 24,6 % y caen dentro del rango, del 10 al 25 %. Con ella pesan el 26,2 % y caen
  fuera. Las demás clases no cambian. Ninguna de las once preguntas del caso usa esta clasificación: solo cambia la
  lectura de «Lo esperable».
- Opciones:
  - la 607 entra en aprovisionamientos, por su subgrupo del plan contable;
  - la 607 queda aparte, sin clase, y las siete clases suman el 98,5 % del real de la planta.
- Lo que haría falta: que la persona responsable elija una y que pase a la fila de «Lo esperable» (reglas de negocio §7).
- Estado: resuelta el 28/11/2026. La 607 entra en aprovisionamientos, como en el Plan General Contable (subgrupo
  60, compras). Los aprovisionamientos pesan el 26,2 % y quedan como zona gris de «Lo esperable». Pasa a la fila de
  «Lo esperable». Registro de decisiones, n.º 42.

## CP-006 · Si el mes de baja cuenta en el tope de la amortización fiscal de un activo sin deducir del todo

- Fecha: 28/11/2026.
- Petición: pregunta 10 (amortización contable y fiscal), planteamiento «D11: contable y fiscal por separado»,
  comparado con la tabla fiscal.
- Motivo: D11 dice que la fiscal cuenta los meses igual que la contable y que el mes de baja de un activo sin
  amortizar del todo «no se ha dado: se fija antes de calcular el primero». Dos activos se dieron de baja con toda la
  contable hecha, pero sin haber deducido toda la fiscal. El tope del coeficiente de ese año depende de si el mes de baja
  cuenta como mes de servicio.
- Lo que cambia, medido: si el mes de baja cuenta, la fiscal del registro sigue la tabla en los 134 activo-años.
  Si no cuenta, dos activo-años no la siguen:
  - AF0039, equipo informático dado de baja en septiembre de 2025: el registro deduce 11.250,00 € en 2025 y la tabla
    daría 10.000,00 €;
  - AF0040, equipo informático dado de baja en junio de 2023: el registro deduce 3.125,00 € en 2023 y la tabla daría
    2.604,17 €.

  No cambia la respuesta de la pregunta 10: el ajuste por clase sale del registro (−380.271,75 € de 2023 a 2025). Cambia
  si se puede decir que la fiscal del registro sigue la tabla en todos los activos.
- Opciones:
  - el mes de baja cuenta en el tope fiscal, como hace el registro;
  - el mes de baja no cuenta, como en la contable; las dos diferencias se revisan entonces con administración.
- Lo que haría falta: que la persona responsable elija una y que pase a D11.
- Estado: resuelta el 28/11/2026. El mes de baja cuenta como mes de uso, en la contable y en la fiscal: como se
  empieza el mes siguiente al de alta, contar el de baja hace que los meses amortizados sean el tiempo de uso. Es lo que
  hace el registro, que así sigue la tabla en todos los activos. La ley no lo fija (consultor contable y fiscal); es un
  criterio fijo que se explica en la memoria (decisión 25). Pasa a D11. Registro de decisiones, n.º 44.

## CP-007 · Con qué tasas se hace la tabla de sensibilidad del valor actual neto

- Fecha: 28/11/2026.
- Petición: pregunta 8, planteamiento «D6: valor actual neto al 8,20 % con su tabla de sensibilidad».
- Motivo: D6 y las políticas (apartado 5) piden una tabla de sensibilidad «a varias tasas» para que se vea hasta
  qué tasa la inversión sigue siendo rentable. No dicen qué tasas: ni el rango ni el paso.
- Lo que cambia, medido: el valor actual neto del proyecto propuesto al 8,20 % es de 324.173,14 € y su tasa interna,
  del 12,0 %. La tasa interna ya dice que el valor es positivo con cualquier tasa por debajo de ella. La tabla cambia
  según las tasas que se elijan; el resto de la pregunta 8 no cambia.
- Opciones: las tasas que fije la dirección financiera, con su rango y su paso.
- Lo que haría falta: que la persona responsable las fije y que pasen a D6.
- Estado: resuelta el 28/11/2026. La tabla da el valor actual neto al 6, 7, 8, 8,20, 9, 10, 11, 12, 13 y 14 %:
  centrada en el coste de capital, con pasos de un punto y hasta más allá de la tasa interna (12,0 %), para que se vea
  dónde pasa a negativo. La base del consultor no traía las tasas; es la práctica habitual. Pasa a D6. Registro de
  decisiones, n.º 43.

## CP-008 · Si el agosto de 2023 de flotación y expedición entra en su rendimiento

- Fecha: 28/11/2026.
- Petición: D4, punto 3: el rendimiento de molienda, flotación y expedición sobre trituración de 2023 a 2025.
- Motivo: en agosto de 2023 flotación trató 23.944 t y expedición 414 t, la mitad que en los otros agostos
  (46.230 a 50.553 t y 764 a 939 t), con trituración normal (68.740 t). Lo señaló el análisis exploratorio como
  pendiente. Si es un dato mal recogido, entra en el rendimiento y en todas las toneladas presupuestadas de esos dos
  centros.
- Lo que cambia, medido: con ese mes, flotación rinde el 87,0128 % y expedición el 1,4634 %; sin él, el 88,0825 %
  y el 1,4810 %. Molienda pasa del 93,1096 % al 93,2818 %. Cambian las toneladas presupuestadas de esos centros, el
  presupuesto de 2027 (pregunta 1) y el reparto entre actividad y desviación global (pregunta 5). Los euros de cada
  pregunta están sin medir: el auditor calcula unos 40.000 € más en 2027, a mano.
- Opciones: el mes es bueno y entra; el mes es un dato mal recogido y sale del rendimiento.
- Lo que haría falta: que la persona responsable diga si el dato es bueno.
- Estado: resuelta el 28/11/2026. El dato es bueno y entra en el rendimiento, como ya estaba: flotación y expedición
  cuadran entre sí (el concentrado es el 1,73 % de lo tratado, como en los otros agostos); flotación trató el 41 % de
  lo molido, frente al 73 % al 96 % de los otros agostos. Ninguna cifra cambia. Registro de decisiones, n.º 38.

## CP-009 · La previsión a terminación de un proyecto completo

- Fecha: 28/11/2026.
- Petición: pregunta 7, previsión a terminación.
- Motivo: la regla (apartado 6) toma en cada elemento lo mayor entre su presupuesto y su real más su comprometido.
  Las reglas (apartado 3) dicen que un proyecto completo ya no admite costes nuevos. P1 está completo: su real es de
  1.520.644 € y la regla le suma 79.356 € pendientes de contratar.
- Lo que cambia, medido: con la regla tal como está, P1 acaba en 1.600.000 €, lo aprobado; sin lo pendiente, en
  1.520.644 €, 79.356 € por debajo (F). No cambia qué proyecto acaba por encima: sigue siendo solo P2.
- Opciones: un proyecto completo acaba en su real; la regla se aplica igual a todos los proyectos.
- Lo que haría falta: que la persona responsable elija una y que pase al apartado 6.
- Estado: resuelta el 28/11/2026. Un proyecto completo acaba en su real: P1, 1.520.644 €, 79.356 € por debajo
  de lo aprobado (F). Pasa al apartado 6 de las reglas. Registro de decisiones, n.º 39.

## CP-010 · Si el presupuesto de 2027 copia un gasto que está en revisión

- Fecha: 28/11/2026.
- Petición: pregunta 1, presupuesto de 2027 (D7).
- Motivo: D7 parte del cierre previsto de 2026 de cada centro y cuenta. D10 dice que el gasto en un centro y una
  cuenta sin presupuesto se revisa antes de darlo por error o por ahorro. Flotación y molienda en reparaciones (622)
  tienen gasto en 2026 sin presupuesto: 23.623,67 € y 13.790,97 €. D7 los copia en 2027 tal cual.
- Lo que cambia, medido: 37.414,64 € del presupuesto de 2027.
- Opciones: entran en 2027 como cualquier gasto; se quedan fuera hasta que se revisen con su responsable.
- Lo que haría falta: que la persona responsable elija una y que pase a D7.
- Estado: resuelta el 28/11/2026. El gasto de 2026 en un centro y una cuenta sin presupuesto (D10) se queda fuera
  del presupuesto de 2027 y se enseña aparte, como pendiente de revisar con su responsable; si se confirma, se añade.
  Pasa a D7. Registro de decisiones, n.º 40.

## CP-011 · La cifra que vigila la cifra que mide valor y su nivel de cálculo

- Fecha: 28/11/2026.
- Petición: ficha, apartado 6; D17.
- Motivo: la ficha dice que la cifra que mide valor va con «la parte de avisos que no acabaron en sobrecoste», para
  que no suba sin aportar más valor. D17 no la define y no se calcula. Además, en 2026 solo mantenimiento tiene
  sobrecoste con pedidos: el 38,9 % es la parte avisada de ese centro entero, que mezcla cuentas con aviso muy
  distinto (el auditor mide un 52,9 % en reparaciones y un 23,7 % en repuestos).
- Lo que cambia, medido: el 38,9 % no cambia con D17 tal como está. Calculada por centro y cuenta, el auditor la
  sitúa en torno al 45 %, sin medir por el equipo de análisis.
- Opciones: definir la cifra que vigila y dejar D17 por centro; definirla y pasar D17 a centro y cuenta.
- Lo que haría falta: que la persona responsable elija una y que pase a D17.
- Estado: resuelta el 28/11/2026. D17 sigue por centro, como se aprobó (decisiones 24 y 35); el detalle por cuenta
  se enseña como explicación. Al lado de la cifra va la de falsas alarmas: de cada 100 € avisados, cuántos son de
  centros sin sobrecoste. Es la pareja de la sensibilidad y las falsas alarmas de una matriz de confusión; no hay
  corte que optimizar porque el aviso es una fecha, no una puntuación. Pasa a D17. Registro de decisiones, n.º 41.

## CP-012 · Con qué se presupuesta la amortización de 2027

- Fecha: 28/11/2026.
- Petición: pregunta 1, presupuesto de 2027 (D7).
- Motivo: D7 copia a 2027 el cierre previsto de 2026 de cada cuenta, también la amortización (681). La amortización
  no se estima: el registro de activos dice la cuota de cada activo y cuándo termina. Lo encontró la segunda auditoría
  sin memoria del análisis.
- Lo que cambia, medido: con la dotación de octubre de 2026 por doce meses, con el tope de lo que le queda a cada
  activo, el presupuesto de 2027 de la planta lleva unos 428.000 € de más: molienda +262.000 €, flotación +181.000 € y
  expedición +50.000 €, porque varios activos terminan de amortizarse; energía −38.000 € y administración −28.000 €,
  por las altas de 2026. La auditoría da unos 512.000 €, con otro método. La ampliación de la flotación no se puede
  presupuestar: no consta cuándo entra en servicio.
- Opciones: la amortización de 2027 sale del registro de activos; se copia de 2026 como las demás cuentas.
- Lo que haría falta: que la persona responsable elija una y que pase a D7.
- Estado: resuelta el 28/11/2026. La amortización se presupuesta siempre con el calendario del registro de activos,
  nunca con el incremental. La ampliación de la flotación se dice aparte. Pasa a D7. Registro de decisiones, n.º 45. Calculada
  mes a mes por `scripts/07_indicadores.py` y rehecha por el equipo de análisis: la amortización de 2027 de la planta
  baja de 2.693.220,03 € a 2.181.313,80 € (−511.906,23 €); el presupuesto de 2027 de la planta queda en 17.230.579,71 €.
  La ampliación de la flotación (1.930.000 €) va aparte.

## CP-013 · Cuándo una desviación es estructural

- Fecha: 28/11/2026.
- Petición: pregunta 5, D15; la parte en cantidad de reactivos y bolas.
- Motivo: D15 y las políticas dicen que una desviación «que se repite mes a mes es estructural» y lleva a la
  reprevisión, sin decir cuántos meses ni con qué signo. El cálculo usaba una regla puesta por el equipo de análisis
  («el mismo signo todos los años, con dos años o más»), sin fuente.
- Documentación consultada (28/11/2026): la documentación no trae ningún criterio: ni número de meses, ni signo, ni tamaño.
- Fuentes de fuera: el control estadístico de procesos da una señal con 8 puntos seguidos al mismo lado de la
  línea central (reglas de Western Electric, NIST, apartado 6.3.2; comprobado en la fuente). Nelson pide 9. La
  diferencia entre desviación de planificación (un estándar mal puesto) y de operación sale de ACCA. Ninguna fuente de
  control de gestión consultada (CIMA, IMA, AECA) fija un número de meses.
- Lo que cambia, medido: con 8 meses, la cantidad de reactivos de flotación lleva 46 meses seguidos favorable y la
  de bolas de molienda, 11: las dos son estructurales, como con la regla anterior.
- Opciones: 8 meses seguidos (Western Electric); 9 (Nelson); otro número que fije la dirección financiera.
- Estado: resuelta el 28/11/2026. Una desviación es estructural con 8 meses cerrados seguidos del mismo signo,
  contados desde el último mes cerrado. Se busca su causa y, si es el estándar, se corrige el estándar y el
  presupuesto. Pasa a D15. Registro de decisiones, n.º 46. Calculada por `scripts/07_indicadores.py`.

## CP-014 · Si la amortización de 2027 lleva la ampliación de la flotación

- Fecha: 28/11/2026.
- Petición: pregunta 1, presupuesto de 2027 (D7, amortización con el registro de activos).
- Motivo: CP-012 dejó fuera de la amortización de 2027 la ampliación de la flotación (1.930.000 € en curso) porque
  no constaba cuándo entra en servicio. La tabla de proyectos trae para ella una fecha de fin prevista, el 31/03/2027.
  Lo vio el auditor del informe ejecutivo.
- Lo que cambia: sin medir. Para calcular su cuota hace falta la clase de activo y su vida útil, que el registro
  no trae para un activo en curso; también si el coste final es el aprobado o la previsión de la pregunta 7.
- Opciones: se sigue dejando aparte hasta que entre en servicio; se presupuesta desde abril de 2027 con la vida útil
  que fije la dirección financiera.
- Lo que haría falta: que la persona responsable elija una y, si entra, la vida útil.
- Estado: abierta. El informe ejecutivo lo dice en sus límites.
