---
titulo: Planteamientos · qué se calcula en cada pregunta, sobre qué filas, contra qué se compara y qué caso tiene que fallar
estado: aprobado por la dirección financiera el 28/11/2026; filas 6, 8 y 10 ampliadas el 05/12/2026 (reglas 1.24); fila 4 cambiada el 11/12/2026 (reglas 1.25)
fecha_documento: 2026-11-28
dueno: dirección financiera (decide) · equipo de análisis (redacta)
fuentes: `../negocio/01_ficha_del_caso.md` §1.3 y §6; `../negocio/reglas-negocio.md` 1.12; `../negocio/reglas-transformacion.md` 1.2; `../../informes/analisis-exploratorio__real_presupuesto_mes.json`
---

# Planteamientos del control presupuestario y de gestión

**En resumen.** Cada pregunta se calcula con una regla ya aprobada. Aquí queda escrito, antes de calcular, sobre qué
filas, contra qué se compara, qué cifra se espera y qué caso de prueba tiene que salir en rojo. Ninguna pregunta compara
grupos con el total, así que no hay mínimo de casos por grupo: todas son cálculos que se cuadran al céntimo por dos vías
(D13). Toda comparación con el presupuesto lleva su F o su D y toda cifra se calcula con todos sus decimales (reglas,
apartado 6).

## Lo común a las once

- **Periodo:** de enero de 2023 a octubre de 2026; solo meses cerrados (D8), salvo donde la pregunta pide noviembre y
  diciembre de 2026.
- **Fecha de referencia:** 31/10/2026.
- **Segunda vía:** cada cifra que se entrega sale también en Power BI, cuadrada al céntimo (paso 4 del tramo).
- **Lo que no se calcula aquí:** la causa de los pendientes del análisis exploratorio (agosto de 2023, la pareja de
  agosto y septiembre de mantenimiento). No cambian ninguna cifra.

## Las once preguntas

| # | Qué decide | Filas | Medida (regla) | Contra qué se compara | Cifra que se espera | Caso que tiene que salir en rojo |
|---:|---|---|---|---|---|---|
| 1 | el presupuesto de 2027 | cierre previsto de 2026 por centro, cuenta y mes | D7: incremental; las cuentas que se flexibilizan, por las toneladas de 2027 ÷ las del cierre previsto; reparto por meses con el peso de cada mes en el real de 2023 a 2025 | el cierre previsto de 2026 de cada centro y cuenta | la suma de los doce meses de cada combinación da su total anual; sin subida de precios | un reparto por meses con el peso del presupuesto en lugar del real |
| 2 | el cierre del año | real de enero a octubre y presupuesto de noviembre y diciembre de 2026; la amortización de esos dos meses, del registro de activos | cierre previsto = real de los meses cerrados + presupuesto de los que quedan, salvo la amortización (681), que sale del calendario del registro de activos con los activos que había en el último mes cerrado (reglas 1.22) | el presupuesto de 2026; la reprevisión rehecha a junio de 2023 a 2025, con la misma regla, frente a su real | noviembre y diciembre suman 3.157.930,60 € de presupuesto; la amortización de esos dos meses en la planta, 412.765,67 € con el registro frente a 383.369,63 € presupuestados; error de la reprevisión de la planta hasta el 2,0 %, por centro hasta el 7,1 % | un mes sin cerrar que entra con real cero; la amortización que queda tomada del presupuesto en lugar del registro |
| 3 | qué pedidos se revisan y qué gasto se reasigna | pedidos abiertos a 31/10/2026; partidas sin presupuesto en su centro y cuenta | D3: pedido el 30/04/2026 o antes; D10 | el comprometido total | 26 pedidos antiguos con 962.471 € de 1.165.515 € (82,6 %); 49 partidas sin presupuesto con 120.244,61 € | un pedido del 01/05/2026 contado como antiguo; una partida sin presupuesto dada por ahorro o por error |
| 4 | qué pedido se para | cada centro a 31/10/2026 | disponible = presupuesto del año − comprometido de todos sus pedidos abiertos − real | el aviso: negativo o menor del 5 % del presupuesto anual | un disponible por centro, con su F o su D | un disponible sin los pedidos antiguos en el comprometido |
| 5 | qué desviación se explica y a quién | centro, cuenta y mes cerrados con presupuesto; obras terminadas | D1; el cuadro de las desviaciones de D4; D15; D16 | el umbral de D1; la suma de las partes contra la total | 297 de 2.189 pasan el umbral: 96 D y 201 F; actividad + precio + cantidad = total, al céntimo | la cantidad comparada con los kilos del presupuesto en lugar de los de las toneladas reales |
| 6 | el coste por tonelada | centros principales en meses con toneladas | D5: reparto directo de los auxiliares con la clave de cada mes; coste ÷ toneladas. Coste de subactividad: coste fijo tras el reparto × (1 − toneladas reales ÷ presupuestadas), solo si las reales son menores (reglas 1.24) | la suma de los principales después del reparto da el gasto de la planta; el coste fijo de cada principal no pasa de su coste | ningún euro se pierde ni se duplica en el reparto; subactividad cero en los meses que tratan su presupuesto o más | un auxiliar que reparte a otro auxiliar; una cuenta que se flexibiliza contada como coste fijo |
| 7 | si se amplía o se para un proyecto | elementos de proyecto a 31/10/2026 | previsión a terminación (reglas, apartado 6); D9 | lo aprobado | ampliación de la flotación: 2.750.000 € previstos frente a 2.400.000 € aprobados (D) | una previsión menor que real más comprometido |
| 8 | si se aprueba la inversión; el ahorro de la fotovoltaica | flujos de los años 0 a 10; abril a octubre de 2025 y de 2026 | D6: valor actual neto al 8,20 % con su tabla de sensibilidad, tasa interna y plazo, más tres escenarios al 8,20 %: inversión +14,6 %, ahorros −10 % y los dos (reglas 1.24); kWh comprados por tonelada de trituración | la tasa del 8,20 %; los mismos meses de 2025 | la fotovoltaica, de 24,93 a 21,93 kWh por tonelada (−12,05 %, F), como revisión adelantada; con los dos escenarios a la vez, valor actual neto negativo | flujos sumados sin descontar |
| 9 | si el inmovilizado cuadra | activos vivos de cada mes; balance del inmovilizado | cuadre del inmovilizado (reglas, apartado 7) | el balance de administración | cuadra al céntimo los 46 meses | un activo dado de baja que sigue en el bruto |
| 10 | el ajuste del impuesto | activos por año, de 2023 a 2025 | D11: contable y fiscal por separado; la diferencia, temporaria y deducible, da un activo por impuesto diferido sin importe (reglas 1.24) | el mayor de la financiera; la tabla fiscal | registro, extracto y mayor coinciden al céntimo | una amortización que empieza el mes de alta |
| 11 | el precio y las horas de cada obra | obras terminadas | margen directo (reglas, apartado 6); horas a 22,58 € | el importe de la obra; las horas presupuestadas, con la revisión si pasa del 10 % | 558 obras; margen directo de toda la división del 48,4 % | una obra sin terminar que entra en el margen |

**La cifra que mide valor (ficha, apartado 6; D17).** De cada 100 € de sobrecoste de un centro de la planta con
pedidos, cuántos estaban avisados en el comprometido. Se espera el 38,9 % en 2026, con 71.144,98 € de sobrecoste sin
pedidos dados aparte. Caso en rojo: un centro sin pedidos que entra en la cifra.

## Límites

- La pregunta 8 trata la fotovoltaica como revisión adelantada: lleva siete meses, menos del año que piden las
  políticas.
- La pregunta 10 no tiene fiscal de 2026 hasta cerrar el año.
- La pregunta 5 separa en precio y cantidad solo reactivos, bolas y horas de las obras; las demás cuentas variables,
  en actividad y desviación global.
- La CP-005 (en qué clase entra la cuenta 607) no afecta a ninguna de las once.
- Cambios del 28/11/2026, decididos tras la auditoría sin memoria (reglas 1.13 a 1.19): la pregunta 1 deja fuera del
  presupuesto de 2027 el gasto sin presupuesto pendiente de revisar y lo enseña aparte (CP-010); en la pregunta 7 un
  proyecto completo acaba en su real (CP-009); la pregunta 8 lleva la tabla de sensibilidad del 6 al 14 % (CP-007); la
  pregunta 10 cuenta el mes de baja (CP-006); la cifra que mide valor va con sus falsas alarmas (CP-011).
- Cambio del 30/11/2026 (reglas 1.22): en la pregunta 2 la amortización de los meses que quedan sale del registro de
  activos, también en la reprevisión de 2023 a 2025. Con el presupuesto, el cierre de la planta quedaba en
  17.399.390,49 € y el error de la reprevisión en el 1,2 %; ahora 17.428.786,53 € y el 2,0 %. La amortización
  presupuestada se aprobó antes de las altas del año y no las lleva. El error de la reprevisión crece porque, de julio
  a diciembre de 2023 a 2025, la amortización presupuestada se quedaba un 8,7 % corta y compensaba el menor gasto de
  las demás cuentas; la del registro se queda un 1,0 % corta. Las dos cifras salen del script 07, con su segunda vía.
- Cambio del 05/12/2026 (reglas 1.24), tras dos auditorías externas del repositorio publicado: la pregunta 6 añade
  el coste de subactividad, con las toneladas presupuestadas de cada mes como capacidad normal; la pregunta 8, tres
  escenarios de negocio al 8,20 %; la pregunta 10 nombra el activo por impuesto diferido, sin importe.
- Cambio del 11/12/2026 (reglas 1.25): la pregunta 4 mide el disponible con el presupuesto del año. Antes restaba todos los
  pedidos abiertos del presupuesto hasta octubre y daba −74.622 €; esa cifra se da ahora como margen.
