# Indicadores del control presupuestario de Coureval

Datos a 2026-10-31. Estado: **OK**. Once preguntas y la cifra que mide valor calculadas; la cifra de 2026 es el 38,9 %. Las falsas alarmas de 2026 son el 4,5 %. El sobrecoste de ADMI y ENER en 2026 lo explica la amortización de las altas del 31/03/2026 que el presupuesto no llevaba: AF0116 (servidores nuevos, ADMI), 38.888,92 €; AF0200 (instalación fotovoltaica de autoconsumo (P1), ENER), 59.136,14 €. Suman 98.025,06 € de enero a octubre, sin presupuestar en esos centros. Las altas del año en centros con pedidos, que no entran en esa suma: AF0117 (furgoneta de mantenimiento nueva, MANT), 4.861,08 €. Pasan el umbral de D1 297 de 2189 filas (96 D y 201 F). No queda ninguna cuestión pendiente.

Las cifras van redondeadas para leerlas: euros con 2 decimales, porcentajes con 1, ratios por tonelada con 4 y toneladas sin decimales. El JSON guarda cada cifra con todos sus decimales. Cada comparación con el presupuesto lleva su F (favorable) o su D (desfavorable).

## Las preguntas y su planteamiento

Cada pregunta se calcula con el planteamiento aprobado el 28/11/2026. La última columna es el error que la prueba del script provoca a propósito y que tiene que salir en rojo.

| Pregunta | Qué decide | Medida | Contra qué se compara | Caso en rojo |
|---|---|---|---|---|
| P1 | el presupuesto de 2027 | D7: incremental; las cuentas que se flexibilizan, por las toneladas de 2027 ÷ las del cierre previsto; reparto por meses con el peso de cada mes en el real de 2023 a 2025 | el cierre previsto de 2026 de cada centro y cuenta | un reparto por meses con el peso del presupuesto en lugar del real |
| P2 | el cierre del año | cierre previsto = real de los meses cerrados + presupuesto de los que quedan, salvo la amortización (681), que sale del registro de activos (reglas 1.22) | el presupuesto de 2026; la reprevisión rehecha a junio de 2023 a 2025, con la misma regla, frente a su real | un mes sin cerrar que entra con real cero; la amortización que queda tomada del presupuesto |
| P3 | qué pedidos se revisan y qué gasto se reasigna | D3: pedido el 30/04/2026 o antes; D10 | el comprometido total | un pedido del 01/05/2026 contado como antiguo; una partida sin presupuesto dada por ahorro o por error |
| P4 | qué pedido se para | disponible = presupuesto del año − comprometido de todos sus pedidos abiertos − real | el aviso: negativo o menor del 5 % del presupuesto anual | un disponible sin los pedidos antiguos en el comprometido; un disponible con el presupuesto de los meses cerrados en lugar del del año |
| P5 | qué desviación se explica y a quién | D1; el cuadro de las desviaciones de D4; D15; D16 | el umbral de D1; la suma de las partes contra la total | la cantidad comparada con los kilos del presupuesto en lugar de los de las toneladas reales |
| P6 | el coste por tonelada | D5: reparto directo de los auxiliares con la clave de cada mes; coste ÷ toneladas. Coste de subactividad: coste fijo tras el reparto × (1 − toneladas reales ÷ presupuestadas), solo si las reales son menores (reglas 1.24) | la suma de los principales después del reparto da el gasto de la planta; el coste fijo de cada principal no pasa de su coste | un auxiliar que reparte a otro auxiliar; una cuenta que se flexibiliza contada como coste fijo |
| P7 | si se amplía o se para un proyecto | previsión a terminación (reglas, apartado 6); D9 | lo aprobado | una previsión menor que real más comprometido |
| P8 | si se aprueba la inversión; el ahorro de la fotovoltaica | D6: valor actual neto al 8,20 % con su tabla de sensibilidad, tasa interna y plazo, más tres escenarios al 8,20 %: inversión +14,6 %, ahorros −10 % y los dos (reglas 1.24); kWh comprados por tonelada de trituración | la tasa del 8,20 %; los mismos meses de 2025 | flujos sumados sin descontar |
| P9 | si el inmovilizado cuadra | cuadre del inmovilizado (reglas, apartado 7) | el balance de administración | un activo dado de baja que sigue en el bruto |
| P10 | el ajuste del impuesto | D11: contable y fiscal por separado; la diferencia, temporaria y deducible, da un activo por impuesto diferido sin importe (reglas 1.24) | el mayor de la financiera; la tabla fiscal | una amortización que empieza el mes de alta |
| P11 | el precio y las horas de cada obra | margen directo (reglas, apartado 6); horas a 22,58 € | el importe de la obra; las horas presupuestadas, con la revisión si pasa del 10 % | una obra sin terminar que entra en el margen |
| valor | decidir sobre un sobrecoste cuando todavía se puede parar o corregir | D17 | el sobrecoste de los centros con pedidos; el de los centros sin pedidos, aparte | un centro sin pedidos que entra en la cifra |

## Pregunta 1

¿Cuántos euros hay que presupuestar en 2027 para cada centro y cuenta, por mes?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| presupuesto de 2027 de los diez centros | 17.760.407,68 € |  | sí | partidas de gasto + hechos_presupuesto; toneladas de hechos_actividad |
| presupuesto de 2027 de la planta | 17.230.579,71 € |  | sí | suma de los totales anuales de cada combinación, sin el reparto por meses |
| gasto de 2026 pendiente de revisar, fuera del presupuesto de 2027 (D10) | 37.414,64 € |  | sí | partidas de gasto y hechos_presupuesto de las combinaciones sin presupuesto del año |
| amortización (681) de 2027 de los diez centros, con el registro de activos | 2.210.591,56 € |  | sí | dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada |
| amortización (681) de 2027 de la planta, con el registro de activos | 2.181.313,80 € |  | sí | dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada |
| amortización (681) de 2027 de la planta menos el cierre previsto de 2026 | −541.302,27 € | F | sí | forma cerrada menos el real y el presupuesto de la 681 de las tablas de hechos |
| coste del inmovilizado en curso sin fecha de entrada en servicio (ampliación de la flotación en curso (P2)), que no se presupuesta en 2027 | 1.930.000,00 € |  | sí | balance del inmovilizado de octubre, inmovilizado en curso |

Referencia: cierre previsto de 2026 de los diez centros (17.960.059,10 €).

| Centro | Cierre previsto 2026 | Presupuesto 2027 | Gasto pendiente de revisar (D10) |
|---|---|---|---|
| TRIT | 1.372.921,24 € | 1.395.504,77 € | 0,00 € |
| MOLI | 4.306.876,58 € | 4.100.123,63 € | 13.790,97 € |
| FLOT | 3.697.721,87 € | 3.557.967,39 € | 23.623,67 € |
| EXPE | 1.337.028,72 € | 1.343.872,39 € | 0,00 € |
| MANT | 3.974.042,62 € | 4.046.333,21 € | 0,00 € |
| ENER | 609.819,10 € | 626.317,04 € | 0,00 € |
| LABO | 769.543,34 € | 779.985,22 € | 0,00 € |
| ADMI | 1.360.833,06 € | 1.380.476,06 € | 0,00 € |
| MONT | 207.294,98 € | 207.294,98 € | 0,00 € |
| GGSO | 323.977,59 € | 322.532,99 € | 0,00 € |

El gasto de 2026 en un centro y una cuenta sin presupuesto (D10) no pasa a 2027 hasta que se revise con su responsable: va aparte, como pendiente de revisar. Si se confirma, se añade.

| Centro | Cuenta | Real de enero a octubre de 2026 | Cierre previsto 2026 |
|---|---|---|---|
| FLOT | 622 | 23.623,67 € | 23.623,67 € |
| MOLI | 622 | 13.790,97 € | 13.790,97 € |

La amortización (681) de 2027 sale del registro de activos: la cuota de cada activo vivo, mes a mes, hasta que termina de amortizarse. La columna de la izquierda es lo que daría copiar el cierre previsto de 2026.

| Centro | Cierre previsto 2026 de la 681 | Calendario de 2027 | Diferencia | F o D |
|---|---|---|---|---|
| TRIT | 441.666,60 € | 441.666,60 € | 0,00 € | sin desviación |
| MOLI | 994.166,60 € | 679.880,68 € | −314.285,92 € | F |
| FLOT | 563.333,99 € | 360.556,20 € | −202.777,79 € | F |
| EXPE | 210.833,36 € | 160.833,36 € | −50.000,00 € | F |
| MANT | 76.416,60 € | 78.499,92 € | 2.083,32 € | D |
| ENER | 243.532,14 € | 255.543,68 € | 12.011,54 € | D |
| LABO | 78.666,78 € | 73.666,68 € | −5.000,10 € | F |
| ADMI | 114.000,00 € | 130.666,68 € | 16.666,68 € | D |
| MONT | 7.500,00 € | 7.500,00 € | 0,00 € | sin desviación |
| GGSO | 23.222,36 € | 21.777,76 € | −1.444,60 € | F |

Sin fecha de entrada en servicio, no se presupuesta: AEC-P2 (ampliación de la flotación en curso (P2), FLOT), coste 1.930.000,00 €. No tiene vida útil ni cuota que calcular.

| Centro | Rendimiento (%) | Toneladas 2027 | Toneladas del cierre 2026 | Factor |
|---|---|---|---|---|
| TRIT | 100,0 % | 1.200.000 t | 1.146.123 t | 1,0470 |
| MOLI | 93,1 % | 1.117.315 t | 1.068.678 t | 1,0455 |
| FLOT | 87,0 % | 1.044.154 t | 1.007.622 t | 1,0363 |
| EXPE | 1,5 % | 17.560 t | 16.345 t | 1,0744 |
| MANT | 100,0 % | 1.200.000 t | 1.146.123 t | 1,0470 |
| ENER | 100,0 % | 1.200.000 t | 1.146.123 t | 1,0470 |
| LABO | 100,0 % | 1.200.000 t | 1.146.123 t | 1,0470 |
| ADMI | 100,0 % | 1.200.000 t | 1.146.123 t | 1,0470 |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 2

¿En cuántos euros cerrará 2026 cada centro?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| presupuesto de noviembre y diciembre de 2026 | 3.157.930,60 € |  | sí | hechos_presupuesto de noviembre y diciembre |
| amortización (681) de noviembre y diciembre de 2026 de la planta, con el registro de activos | 412.765,67 € |  | sí | dotaciones de la 681 del extracto y cuota de cada activo, en forma cerrada |
| presupuesto de la amortización (681) de noviembre y diciembre de 2026 de la planta, que no se usa | 383.369,63 € |  | sí | real_presupuesto_mes de noviembre y diciembre |
| cierre previsto de 2026 de la planta | 17.428.786,53 € | F | sí | partidas de gasto + hechos_presupuesto |
| cierre previsto de 2026 de los diez centros | 17.960.059,10 € |  | sí | partidas de gasto + hechos_presupuesto |
| error máximo de la reprevisión de la planta, sin signo | 2,0 % |  | sí | partidas de gasto + hechos_presupuesto |
| error máximo de la reprevisión de un centro, sin signo | 7,1 % |  | sí | partidas de gasto + hechos_presupuesto |
| error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el presupuesto | −8,7 % |  | sí | partidas de gasto + hechos_presupuesto |
| error de la amortización (681) de julio a diciembre de 2023 a 2025 de la planta, con el registro de activos | −1,0 % |  | sí | partidas de gasto + amortización en forma cerrada |

Referencia: presupuesto de los doce meses de 2026 de la planta (17.660.733,97 €).

| Centro | Real de enero a octubre | Presupuesto de noviembre y diciembre | Cierre previsto | Presupuesto 2026 | Cierre − presupuesto | F o D |
|---|---|---|---|---|---|---|
| TRIT | 1.115.880,83 € | 257.040,41 € | 1.372.921,24 € | 1.431.666,67 € | −58.745,43 € | F |
| MOLI | 3.527.076,08 € | 779.800,50 € | 4.306.876,58 € | 4.603.766,55 € | −296.889,97 € | F |
| FLOT | 3.029.599,23 € | 668.122,64 € | 3.697.721,87 € | 3.895.733,85 € | −198.011,98 € | F |
| EXPE | 1.083.957,12 € | 253.071,60 € | 1.337.028,72 € | 1.469.233,44 € | −132.204,72 € | F |
| MANT | 3.375.214,23 € | 597.439,51 € | 3.974.042,62 € | 3.578.166,55 € | 395.876,07 € | D |
| ENER | 491.777,46 € | 101.145,60 € | 609.819,10 € | 545.499,99 € | 64.319,11 € | D |
| LABO | 621.903,18 € | 147.640,16 € | 769.543,34 € | 810.666,89 € | −41.123,55 € | F |
| ADMI | 1.099.001,88 € | 250.720,06 € | 1.360.833,06 € | 1.326.000,03 € | 34.833,03 € | D |
| MONT | 165.704,68 € | 41.590,30 € | 207.294,98 € | 206.203,96 € | 1.091,02 € | D |
| GGSO | 261.506,65 € | 61.359,82 € | 323.977,59 € | 319.085,88 € | 4.891,71 € | D |

| Año | Previsto a junio | Real | Error (%) |
|---|---|---|---|
| 2023 | 17.119.303,06 € | 16.871.203,94 € | 1,5 % |
| 2024 | 17.502.120,08 € | 17.154.367,55 € | 2,0 % |
| 2025 | 17.689.085,32 € | 17.618.731,10 € | 0,4 % |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos; hacia adelante. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 3

¿Qué pedidos llevan más de seis meses abiertos y por cuántos euros? ¿Cuánto gasto hay en un centro y una cuenta sin presupuesto?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| pedidos abiertos | 98 pedidos |  | sí | pedidos menos sus partidas del extracto |
| pedidos antiguos (más de seis meses) | 26 pedidos |  | sí | pedidos menos sus partidas del extracto |
| comprometido de los pedidos antiguos | 962.470,92 € |  | sí | pedido menos lo recibido según las partidas del extracto |
| comprometido total | 1.165.514,67 € |  | sí | pedido menos lo recibido según las partidas del extracto |
| parte del comprometido en pedidos antiguos | 82,6 % |  | sí | pedido menos lo recibido según las partidas del extracto |
| partidas sin presupuesto en su centro y cuenta (D10) | 49 partidas |  | sí | partidas de las combinaciones sin presupuesto de real_presupuesto_mes |
| gasto sin presupuesto en su centro y cuenta (D10) | 120.244,61 € |  | sí | real_presupuesto_mes por año, centro y cuenta |
| combinaciones de año, centro y cuenta sin presupuesto (D10) | 9 combinaciones |  | sí | real_presupuesto_mes por año, centro y cuenta |
| comprometido de los pedidos de centros de coste | 331.094,10 € |  | sí | pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto |
| comprometido de los pedidos de proyectos | 834.420,57 € |  | sí | pedido menos lo recibido según las partidas del extracto, pedidos con elemento de proyecto |
| comprometido antiguo de los pedidos de centros de coste | 262.470,92 € |  | sí | pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto |
| comprometido antiguo de los pedidos de proyectos | 700.000,00 € |  | sí | pedido menos lo recibido según las partidas del extracto, pedidos con elemento de proyecto |
| parte del comprometido de los centros de coste en pedidos antiguos | 79,3 % |  | sí | pedido menos lo recibido según las partidas del extracto, pedidos sin elemento de proyecto |
| restos de pedidos de centros recibidos una sola vez en parte y nada después | 25 pedidos |  | sí | pedidos y sus partidas del extracto, una sola partida |
| comprometido de esos restos de pedidos, que pueden no llegar | 262.470,92 € |  | sí | pedido menos lo recibido según las partidas del extracto |

Referencia: comprometido total a 31/10/2026 (1.165.514,67 €).

| Quién pide | Pedidos | Comprometido | Pedidos antiguos | Comprometido antiguo | Parte antigua |
|---|---|---|---|---|---|
| centros de coste | 87 | 331.094,10 € | 25 | 262.470,92 € | 79,3 % |
| proyectos | 11 | 834.420,57 € | 1 | 700.000,00 € | 83,9 % |

| Pedido | Fecha de pedido | Centro o elemento | Cuenta | Comprometido |
|---|---|---|---|---|
| PC0004121 | 2025-11-05 | LABO | 607 | 9.204,61 € |
| PC0004104 | 2025-11-25 | MANT | 622 | 17.442,86 € |
| PC0004107 | 2025-12-04 | MANT | 602 | 17.438,80 € |
| PC0004122 | 2025-12-08 | MANT | 622 | 5.505,53 € |
| PC0004109 | 2026-01-05 | MANT | 622 | 5.689,09 € |
| PC0004126 | 2026-01-27 | MANT | 622 | 8.315,96 € |
| PC0004113 | 2026-01-28 | FLOT | 602 | 10.730,61 € |
| PC0004106 | 2026-02-04 | MANT | 622 | 12.502,04 € |
| PC0004123 | 2026-02-10 | MANT | 602 | 6.986,56 € |
| PC0004114 | 2026-02-11 | MANT | 622 | 7.543,64 € |
| PC0004117 | 2026-02-17 | MANT | 622 | 8.879,27 € |
| PC0004103 | 2026-02-28 | FLOT | 602 | 7.191,67 € |
| PC0004709 | 2026-03-02 | P2.02 | 232 | 700.000,00 € |
| PC0004118 | 2026-03-09 | MANT | 602 | 11.049,15 € |
| PC0004112 | 2026-03-10 | MANT | 622 | 10.219,33 € |
| PC0004111 | 2026-03-11 | MANT | 622 | 11.490,61 € |
| PC0004120 | 2026-03-12 | MANT | 622 | 10.070,23 € |
| PC0004116 | 2026-03-20 | MANT | 602 | 6.905,77 € |
| PC0004110 | 2026-03-25 | MANT | 602 | 10.834,91 € |
| PC0004124 | 2026-03-30 | MANT | 622 | 9.018,90 € |
| PC0004105 | 2026-04-07 | MANT | 622 | 14.685,90 € |
| PC0004125 | 2026-04-14 | MANT | 602 | 11.780,44 € |
| PC0004119 | 2026-04-18 | MANT | 602 | 8.095,67 € |
| PC0004108 | 2026-04-19 | MANT | 622 | 15.602,35 € |
| PC0004115 | 2026-04-21 | MANT | 622 | 16.248,56 € |
| PC0004102 | 2026-04-23 | MANT | 622 | 9.038,46 € |

| Año | Centro | Cuenta | Partidas | Importe | Calificación |
|---|---|---|---|---|---|
| 2023 | FLOT | 622 | 3 | 7.211,21 € | punto de revisión (D10) |
| 2023 | MOLI | 622 | 4 | 10.558,96 € | punto de revisión (D10) |
| 2024 | FLOT | 622 | 4 | 7.177,86 € | punto de revisión (D10) |
| 2024 | MOLI | 622 | 4 | 11.601,11 € | punto de revisión (D10) |
| 2025 | FLOT | 622 | 8 | 23.238,25 € | punto de revisión (D10) |
| 2025 | MOLI | 622 | 6 | 17.417,58 € | punto de revisión (D10) |
| 2025 | MONT | 681 | 9 | 5.625,00 € | punto de revisión (D10) |
| 2026 | FLOT | 622 | 7 | 23.623,67 € | punto de revisión (D10) |
| 2026 | MOLI | 622 | 4 | 13.790,97 € | punto de revisión (D10) |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 4

¿Cuántos euros le quedan disponibles a cada centro a 31/10/2026?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| disponible de los diez centros | 3.083.308,37 € |  | sí | hechos_presupuesto, partidas de gasto y pedidos menos sus partidas |
| diferencia mayor entre las dos vías en un centro | 0,00 € |  | sí | cero, si las dos vías coinciden centro a centro |
| centros con disponible negativo (D) | 1 centro |  | sí | las tablas de hechos |
| centros con aviso | 1 centro |  | sí | las tablas de hechos |

Referencia: el aviso, un disponible negativo o menor del 5 % del presupuesto anual de cada centro; entre paréntesis, ese 5 % sumado en los diez (909.301,19 €).

| Centro | Presupuesto del año | Comprometido | Real ene-oct | Disponible | F o D | Aviso | Margen |
|---|---|---|---|---|---|---|---|
| TRIT | 1.431.666,67 € | 0,00 € | 1.115.880,83 € | 315.785,84 € | F | no | 58.745,43 € |
| MOLI | 4.603.766,55 € | 0,00 € | 3.527.076,08 € | 1.076.690,47 € | F | no | 296.889,97 € |
| FLOT | 3.895.733,85 € | 17.922,28 € | 3.029.599,23 € | 848.212,34 € | F | no | 180.089,70 € |
| EXPE | 1.469.233,44 € | 0,00 € | 1.083.957,12 € | 385.276,32 € | F | no | 132.204,72 € |
| MANT | 3.578.166,55 € | 303.967,21 € | 3.375.214,23 € | −101.014,89 € | D | sí | −698.454,40 € |
| ENER | 545.499,99 € | 0,00 € | 491.777,46 € | 53.722,53 € | F | no | −47.423,07 € |
| LABO | 810.666,89 € | 9.204,61 € | 621.903,18 € | 179.559,10 € | F | no | 31.918,94 € |
| ADMI | 1.326.000,03 € | 0,00 € | 1.099.001,88 € | 226.998,15 € | F | no | −23.721,91 € |
| MONT | 206.203,96 € | 0,00 € | 165.704,68 € | 40.499,28 € | F | no | −1.091,02 € |
| GGSO | 319.085,88 € | 0,00 € | 261.506,65 € | 57.579,23 € | F | no | −3.780,59 € |

El margen es lo que sobraría al acabar el año si los meses que quedan gastan su presupuesto entero y además llegan todos los pedidos abiertos.

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 5

¿Qué desviaciones pasan del umbral? ¿Cuántos euros de cada una se deben a la actividad, al precio y a la cantidad?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| filas con presupuesto | 2.189 filas |  | sí | tablas de hechos |
| filas que pasan el umbral de D1 | 297 filas |  | sí | tablas de hechos |
| de ellas, desfavorables (D) | 96 filas |  | sí | tablas de hechos |
| de ellas, favorables (F) | 201 filas |  | sí | tablas de hechos |
| diferencia mayor entre las partes y la desviación total, en una fila | 0,00 € |  | sí | cero, si las partes suman la total |
| reactivos y bolas: actividad + precio + cantidad | −1.463.500,61 € |  | sí | real − presupuesto de las tablas de hechos |
| correctivo de mantenimiento en 2026 (D16) | 115.307,10 € | D | sí | clase del pedido de cada partida (cruce 2) |
| horas de más de las obras terminadas, en euros | 47.380,07 € | D | sí | horas de hechos_obras por su coste_hora |
| cantidad de reactivos y bolas de 2023 | −306.895,52 € | F | sí | kilos de hechos_consumos y presupuesto de hechos_presupuesto, con numpy |
| cantidad de reactivos y bolas de 2024 | −293.879,98 € | F | sí | kilos de hechos_consumos y presupuesto de hechos_presupuesto, con numpy |
| cantidad de reactivos y bolas de 2025 | −322.935,88 € | F | sí | kilos de hechos_consumos y presupuesto de hechos_presupuesto, con numpy |
| cantidad de reactivos y bolas de 2026 | −243.794,96 € | F | sí | kilos de hechos_consumos y presupuesto de hechos_presupuesto, con numpy |
| kilos por tonelada de FLOT frente al estándar en 2023 | −12,5 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de FLOT frente al estándar en 2024 | −12,8 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de FLOT frente al estándar en 2025 | −13,4 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de FLOT frente al estándar en 2026 | −12,2 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de MOLI frente al estándar en 2023 | −7,6 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de MOLI frente al estándar en 2024 | −5,8 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de MOLI frente al estándar en 2025 | −6,5 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |
| kilos por tonelada de MOLI frente al estándar en 2026 | −6,4 % | F | sí | kilos de hechos_consumos y kilos estándar rehechos con el presupuesto de hechos_presupuesto |

Referencia: el umbral de D1, una desviación sin signo mayor que el 5 % del presupuesto a la vez que mayor que el importe que va entre paréntesis (5.000,00 €).

Pasan el umbral 297 de 2189 filas: 96 D y 201 F. De ellas, 211 se flexibilizan y se parten; las otras 86 se explican por su causa.

| Parte | Suma en las filas que pasan | F o D | Responde (D15) |
|---|---|---|---|
| actividad | −1.472.965,77 € | F | nadie: se explica |
| global | 170.834,95 € | D | el responsable del centro donde no hay cantidades |
| precio | 207.970,78 € | D | compras |
| cantidad | −1.041.032,54 € | F | el responsable del centro |

| Centro | Cuenta | Meses que pasa | D | F |
|---|---|---|---|---|
| ADMI | 681 | 7 | 7 | 0 |
| ENER | 681 | 7 | 7 | 0 |
| EXPE | 624 | 38 | 0 | 38 |
| FLOT | 602 | 40 | 1 | 39 |
| FLOT | 628 | 13 | 0 | 13 |
| FLOT | 681 | 3 | 3 | 0 |
| LABO | 607 | 5 | 1 | 4 |
| MANT | 602 | 42 | 30 | 12 |
| MANT | 622 | 45 | 23 | 22 |
| MANT | 640 | 4 | 4 | 0 |
| MOLI | 602 | 38 | 0 | 38 |
| MOLI | 628 | 28 | 0 | 28 |
| MOLI | 681 | 6 | 6 | 0 |
| TRIT | 628 | 7 | 0 | 7 |
| TRIT | 681 | 14 | 14 | 0 |

| Año | Clase | Real | Presupuesto | Desviación | F o D |
|---|---|---|---|---|---|
| 2023 | correctivo | 914.231,88 € | 452.550,02 € | 461.681,86 € | D |
| 2023 | preventivo | 526.367,11 € | 543.060,04 € | −16.692,93 € | F |
| 2023 | resto | 321.307,85 € | 297.389,96 € | 23.917,89 € | D |
| 2024 | correctivo | 728.339,07 € | 452.550,02 € | 275.789,05 € | D |
| 2024 | preventivo | 562.717,16 € | 543.060,04 € | 19.657,12 € | D |
| 2024 | resto | 347.877,89 € | 297.389,96 € | 50.487,93 € | D |
| 2025 | correctivo | 601.657,52 € | 452.550,02 € | 149.107,50 € | D |
| 2025 | preventivo | 557.199,68 € | 543.060,04 € | 14.139,64 € | D |
| 2025 | resto | 470.701,27 € | 297.389,96 € | 173.311,31 € | D |
| 2026 | correctivo | 498.234,04 € | 382.926,94 € | 115.307,10 € | D |
| 2026 | preventivo | 361.689,21 € | 459.512,34 € | −97.823,13 € | F |
| 2026 | resto | 338.416,20 € | 251.637,66 € | 86.778,54 € | D |

Reactivos y bolas, kilos por tonelada reales frente al estándar (los kilos que da el presupuesto a las toneladas reales). La parte en cantidad es de quien responde el centro (D15). Es estructural si lleva 8 meses cerrados seguidos con el mismo signo: entonces se busca la causa y, si es el estándar, se corrige.

| Centro | Año | kg/t reales | kg/t estándar | Diferencia | Cantidad | F o D | Meses F | Meses D |
|---|---|---|---|---|---|---|---|---|
| FLOT | 2023 | 0,8384 | 0,9579 | −12,5 % | −234.255,41 € | F | 12 | 0 |
| FLOT | 2024 | 0,8356 | 0,9579 | −12,8 % | −239.756,19 € | F | 12 | 0 |
| FLOT | 2025 | 0,8299 | 0,9579 | −13,4 % | −260.531,60 € | F | 12 | 0 |
| FLOT | 2026 | 0,8414 | 0,9579 | −12,2 % | −193.287,05 € | F | 10 | 0 |
| MOLI | 2023 | 0,7517 | 0,8133 | −7,6 % | −72.640,11 € | F | 11 | 1 |
| MOLI | 2024 | 0,7664 | 0,8133 | −5,8 % | −54.123,78 € | F | 11 | 1 |
| MOLI | 2025 | 0,7602 | 0,8133 | −6,5 % | −62.404,27 € | F | 11 | 1 |
| MOLI | 2026 | 0,7610 | 0,8133 | −6,4 % | −50.507,91 € | F | 10 | 0 |

FLOT: 46 meses seguidos con el mismo signo; estructural: se revisa el estándar de consumo.
MOLI: 11 meses seguidos con el mismo signo; estructural: se revisa el estándar de consumo.

Con el mismo umbral en el acumulado del año pasan 52 de 191 combinaciones de año, centro y cuenta: 18 D y 34 F.

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 6

¿Cuántos euros cuesta la tonelada en cada centro principal después del reparto?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| coste de los principales tras el reparto, 46 meses | 65.988.712,60 € |  | sí | real de los ocho centros de la planta en las partidas de gasto |
| diferencia mayor entre el reparto y el producto de matrices, en un centro y mes | 0,00 € |  | sí | cero, si el reparto con numpy da lo mismo |
| coste por tonelada de TRIT en 2026-10 | 2,4163 €/t |  | sí | numpy con las partidas, las claves y hechos_actividad |
| coste por tonelada de MOLI en 2026-10 | 5,9883 €/t |  | sí | numpy con las partidas, las claves y hechos_actividad |
| coste por tonelada de FLOT en 2026-10 | 4,6251 €/t |  | sí | numpy con las partidas, las claves y hechos_actividad |
| coste por tonelada de EXPE en 2026-10 | 149,0737 €/t |  | sí | numpy con las partidas, las claves y hechos_actividad |
| coste de subactividad de los principales, 46 meses | 2.106.634,82 € |  | sí | coste fijo de las partidas sin las cuentas que se flexibilizan, repartido con numpy; toneladas de hechos_actividad |
| coste de subactividad de los principales en 2023 | 569.770,44 € |  | sí | la misma segunda vía, por año |
| coste de subactividad de los principales en agosto de 2023 | 256.860,69 € |  | sí | la misma segunda vía, en agosto |
| coste de subactividad de los principales en 2024 | 609.659,40 € |  | sí | la misma segunda vía, por año |
| coste de subactividad de los principales en agosto de 2024 | 143.584,38 € |  | sí | la misma segunda vía, en agosto |
| coste de subactividad de los principales en 2025 | 429.217,09 € |  | sí | la misma segunda vía, por año |
| coste de subactividad de los principales en agosto de 2025 | 167.466,04 € |  | sí | la misma segunda vía, en agosto |
| coste de subactividad de los principales en 2026 | 497.987,89 € |  | sí | la misma segunda vía, por año |
| coste de subactividad de los principales en agosto de 2026 | 134.643,69 € |  | sí | la misma segunda vía, en agosto |
| meses de un principal sin toneladas presupuestadas, fuera de la subactividad | 0 meses |  | sí | principales × meses cerrados − filas con subactividad |

Referencia: real de la planta de los mismos meses, que tiene que dar la suma de los principales (65.988.712,60 €).

| Año | Centro | Coste tras el reparto | Toneladas | Coste por tonelada |
|---|---|---|---|---|
| 2023 | EXPE | 1.936.255,03 € | 16.291 t | 118,8533 €/t |
| 2023 | FLOT | 5.576.874,20 € | 979.740 t | 5,6922 €/t |
| 2023 | MOLI | 6.371.022,47 € | 1.071.108 t | 5,9481 €/t |
| 2023 | TRIT | 2.987.052,23 € | 1.145.238 t | 2,6082 €/t |
| 2024 | EXPE | 2.103.971,44 € | 16.345 t | 128,7236 €/t |
| 2024 | FLOT | 5.487.158,45 € | 980.199 t | 5,5980 €/t |
| 2024 | MOLI | 6.483.711,89 € | 1.048.026 t | 6,1866 €/t |
| 2024 | TRIT | 3.079.525,77 € | 1.118.754 t | 2,7526 €/t |
| 2025 | EXPE | 2.224.476,88 € | 17.442 t | 127,5366 €/t |
| 2025 | FLOT | 5.421.823,92 € | 1.017.752 t | 5,3273 €/t |
| 2025 | MOLI | 7.072.262,82 € | 1.067.195 t | 6,6270 €/t |
| 2025 | TRIT | 2.900.167,48 € | 1.158.137 t | 2,5042 €/t |
| 2026 | EXPE | 1.761.359,74 € | 13.350 t | 131,9326 €/t |
| 2026 | FLOT | 4.550.292,51 € | 829.591 t | 5,4850 €/t |
| 2026 | MOLI | 5.567.702,42 € | 878.173 t | 6,3401 €/t |
| 2026 | TRIT | 2.465.055,34 € | 941.520 t | 2,6182 €/t |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 7

¿Qué proyecto acabará por encima de lo aprobado y por cuántos euros?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| previsión a terminación de P1 | 1.520.644,00 € | F | sí | importe pedido de sus pedidos + partidas sin pedido |
| previsión a terminación de P2 | 2.750.000,00 € | D | sí | importe pedido de sus pedidos + partidas sin pedido |
| previsión a terminación de P3 | 1.800.000,00 € | sin desviación | sí | importe pedido de sus pedidos + partidas sin pedido |
| proyectos que acaban por encima de lo aprobado (D) | 1 proyecto |  | sí | importe pedido de sus pedidos + partidas sin pedido |

Referencia: suma de los importes aprobados de los proyectos de inversión (5.800.000,00 €).

| Proyecto | Estado | Aprobado | Real | Comprometido | Pendiente | Previsión | Sobre lo aprobado | F o D | Vigilancia | Aviso |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | completo | 1.600.000,00 € | 1.520.644,00 € | 0,00 € | 0,00 € | 1.520.644,00 € | −79.356,00 € | F | sí | no |
| P2 | liberado | 2.400.000,00 € | 1.930.000,00 € | 810.000,00 € | 10.000,00 € | 2.750.000,00 € | 350.000,00 € | D | sí | sí |
| P3 | creado | 1.800.000,00 € | 0,00 € | 0,00 € | 1.800.000,00 € | 1.800.000,00 € | 0,00 € | sin desviación | no | no |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

Función adaptada: prevision_a_terminacion del 42.12 se aplica por elemento, con su presupuesto como «aprobado» y lo pendiente de contratar = presupuesto − real − comprometido cuando es positivo, que es la regla del caso (reglas de negocio §6); en un elemento de un proyecto completo, que no admite costes nuevos, lo pendiente es cero y la previsión es su real (reglas 1.14); después se suma por proyecto y se compara con su importe aprobado.

## Pregunta 8

¿Qué valor actual neto, tasa interna de rentabilidad y plazo de recuperación tiene el proyecto propuesto? ¿Cuántos kilovatios hora por tonelada ahorra la fotovoltaica?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| valor actual neto al 8,20 % | 324.173,14 € |  | sí | Decimal, flujo a flujo |
| tasa interna de rentabilidad | 12,0 % |  | sí | raíces del polinomio del VAN con numpy |
| plazo de recuperación sin descontar | 5,74 años |  | sí | Decimal, acumulado año a año |
| plazo de recuperación descontado | 7,98 años |  | sí | Decimal, acumulado año a año |
| suma de los flujos sin descontar (no es el VAN) | 1.420.000,00 € |  | sí | suma directa de la tabla |
| kWh comprados por tonelada, abril a octubre de 2025 | 24,9297 kWh/t |  | sí | kWh sumados con numpy; toneladas de real_presupuesto_mes |
| kWh comprados por tonelada, abril a octubre de 2026 | 21,9256 kWh/t |  | sí | kWh sumados con numpy; toneladas de real_presupuesto_mes |
| variación de los kWh por tonelada | −12,1 % | F | sí | kWh sumados con numpy; toneladas de real_presupuesto_mes |
| sensibilidad del valor actual neto al 6 % | 555.875,75 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 7 % | 446.031,00 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 8 % | 343.772,07 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 8,20 % | 324.173,14 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 9 % | 248.459,04 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 10 % | 159.513,77 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 11 % | 76.413,34 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 12 % | −1.315,84 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 13 % | −74.103,21 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| sensibilidad del valor actual neto al 14 % | −142.338,63 € |  | sí | Decimal, flujo a flujo con la tasa de la tabla |
| valor actual neto al 8,20 % con inversión un 14,6 % más alta | 61.373,14 € |  | sí | Decimal, flujo a flujo con los factores del escenario |
| valor actual neto al 8,20 % con ahorros un 10 % más bajos | 111.755,82 € |  | sí | Decimal, flujo a flujo con los factores del escenario |
| valor actual neto al 8,20 % con inversión un 14,6 % más alta y ahorros un 10 % más bajos | −151.044,18 € |  | sí | Decimal, flujo a flujo con los factores del escenario |

Referencia: tasa de descuento de D6 (8,2 %).

La inversión es de 1.800.000,00 €; los flujos cambian de signo 1 vez. Tabla de sensibilidad del valor actual neto (D6): la tasa de 8,20 % es la de la dirección financiera y la tasa interna dice dónde el valor pasa a negativo.

| Tasa | Valor actual neto | Signo |
|---|---|---|
| 6 % | 555.875,75 € | positivo |
| 7 % | 446.031,00 € | positivo |
| 8 % | 343.772,07 € | positivo |
| 8,20 % | 324.173,14 € | positivo |
| 9 % | 248.459,04 € | positivo |
| 10 % | 159.513,77 € | positivo |
| 11 % | 76.413,34 € | positivo |
| 12 % | −1.315,84 € | negativo |
| 13 % | −74.103,21 € | negativo |
| 14 % | −142.338,63 € | negativo |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

Función adaptada: van_tir_plazo del 42.15 tal cual; se añade el plazo con los flujos descontados, con la misma interpolación, porque Lo esperable pide decir los dos plazos por separado.

## Pregunta 9

¿Cuadra al céntimo el registro de activos con el balance cada mes? ¿Qué activos se dieron de alta y de baja?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| meses que cuadran al céntimo | 46 meses |  | sí | bruto rehecho con las altas y bajas de cada mes |
| diferencia mayor en el bruto | 0,00 € |  | sí | bruto rehecho con las altas y bajas de cada mes |
| altas de 2026 | 4 activos |  | sí | dim_activo por año de alta |
| bajas de 2026 | 3 activos |  | sí | dim_activo por año de baja |

Referencia: balance del inmovilizado de administración (43.051.644,00 €).

En 2026-10 el registro da 43.051.644,00 € de bruto, 23.860.651,27 € de amortización acumulada y 1.930.000,00 € en curso.

| Mes | Altas | Coste de las altas | Activos | Bajas | Coste de las bajas | Activos |
|---|---|---|---|---|---|---|
| 2026-03 | 3 | 1.770.644,00 € | AF0116, AF0117, AF0200 | 2 | 135.000,00 € | AF0032, AF0038 |
| 2026-05 | 1 | 20.000,00 € | AF0118 | 1 | 15.000,00 € | AF0042 |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Pregunta 10

¿Cuadra la amortización del registro con la contabilidad? ¿Cuántos euros separan la contable de la fiscal en cada clase?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| diferencia mayor entre registro y extracto en un año | 0,00 € |  | sí | mayor de la financiera (cuenta 681) |
| parejas de activo y mes en que registro y extracto no coinciden | 0 parejas |  | sí | D11 rehecha frente al registro, mes a mes |
| ajuste del impuesto de 2023 a 2025 (fiscal − contable) | −380.271,75 € |  | sí | contable con las partidas de la 681 del extracto |
| activo-años de la fiscal que no siguen la tabla (D11) | 0 activo-años |  | sí | activo-años distintos en la lista de casos |

Referencia: mayor de la financiera, cuenta 681 (9.776.298,67 €).

El ajuste de −380.271,75 € es la amortización fiscal menos la contable de 2023 a 2025. No es una deducción: la fiscal es menor que la contable, así que la base imponible de esos años aumenta en 380.271,75 €. El signo del número no dice si el impuesto sube o baja.

| Año | Registro | Extracto | Mayor |
|---|---|---|---|
| 2023 | 2.248.682,38 € | 2.248.682,38 € | 2.248.682,38 € |
| 2024 | 2.510.450,17 € | 2.510.450,17 € | 2.510.450,17 € |
| 2025 | 2.682.176,72 € | 2.682.176,72 € | 2.682.176,72 € |
| 2026 | 2.334.989,40 € | 2.334.989,40 € | 2.334.989,40 € |

| Clase | Año | Contable | Fiscal | Ajuste (fiscal − contable) | Sobre la contable |
|---|---|---|---|---|---|
| edificios industriales | 2023 | 302.000,04 € | 302.000,04 € | 0,00 € | 0,0 % |
| edificios industriales | 2024 | 302.000,04 € | 302.000,04 € | 0,00 € | 0,0 % |
| edificios industriales | 2025 | 302.000,04 € | 302.000,04 € | 0,00 € | 0,0 % |
| equipos informáticos | 2023 | 82.916,86 € | 82.500,00 € | −416,86 € | −0,5 % |
| equipos informáticos | 2024 | 132.083,19 € | 111.250,00 € | −20.833,19 € | −15,8 % |
| equipos informáticos | 2025 | 102.499,78 € | 99.687,50 € | −2.812,28 € | −2,7 % |
| maquinaria general | 2023 | 915.277,18 € | 915.277,18 € | 0,00 € | 0,0 % |
| maquinaria general | 2024 | 1.016.319,36 € | 1.016.319,36 € | 0,00 € | 0,0 % |
| maquinaria general | 2025 | 1.100.694,70 € | 1.100.694,70 € | 0,00 € | 0,0 % |
| molinos | 2023 | 628.571,52 € | 528.000,00 € | −100.571,52 € | −16,0 % |
| molinos | 2024 | 735.714,36 € | 618.000,00 € | −117.714,36 € | −16,0 % |
| molinos | 2025 | 842.857,20 € | 708.000,00 € | −134.857,20 € | −16,0 % |
| resto de instalaciones | 2023 | 282.221,93 € | 282.221,93 € | 0,00 € | 0,0 % |
| resto de instalaciones | 2024 | 270.833,46 € | 270.833,46 € | 0,00 € | 0,0 % |
| resto de instalaciones | 2025 | 276.666,60 € | 276.666,60 € | 0,00 € | 0,0 % |
| transporte externo | 2023 | 37.694,85 € | 37.466,67 € | −228,18 € | −0,6 % |
| transporte externo | 2024 | 53.499,76 € | 52.960,00 € | −539,76 € | −1,0 % |
| transporte externo | 2025 | 57.458,40 € | 55.160,00 € | −2.298,40 € | −4,0 % |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

Función adaptada: amortizacion_contable_y_fiscal del 42.16 no se usa: empieza el mes de alta, que es el caso en rojo de este planteamiento; tampoco lleva la acumulada inicial del registro. D11 se rehace mes a mes en recalculo_d11 (mes siguiente al alta hasta el mes de baja incluido, cuota al céntimo, el último mes con los céntimos).

## Pregunta 11

¿Qué margen directo deja cada obra, en euros y en porcentaje? ¿Cuántas horas de más lleva? ¿Cuánto margen se va en el descuento?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| obras terminadas | 558 obras |  | sí | obras con mes de fin |
| margen directo de la división | 1.824.293,30 € |  | sí | columna margen_directo de la obra |
| margen directo sobre el importe | 48,4 % |  | sí | columna margen_directo de la obra |
| horas de más con los totales | 10,1 % | D | sí | obras con mes de fin |
| obras en revisión (más del 10 % de horas de más) | 320 obras |  | sí | obras con mes de fin |
| margen que se va en el descuento | 112.538,33 € |  | sí | obras con mes de fin |
| mano de obra | 517.533,60 € |  | sí | columna coste_mano_obra de la obra |
| mano de obra de montaje sin cargar a ninguna obra en 2023 | 85.473,80 € |  | sí | nóminas 640 y 642 de las tablas de hechos menos el coste de mano de obra de la obra |
| mano de obra de montaje sin cargar a ninguna obra en 2024 | 69.331,40 € |  | sí | nóminas 640 y 642 de las tablas de hechos menos el coste de mano de obra de la obra |
| mano de obra de montaje sin cargar a ninguna obra en 2025 | 70.349,26 € |  | sí | nóminas 640 y 642 de las tablas de hechos menos el coste de mano de obra de la obra |
| mano de obra de montaje sin cargar a ninguna obra en 2026 | 16.568,44 € |  | sí | nóminas 640 y 642 de las tablas de hechos menos el coste de mano de obra de la obra |

Referencia: importe de las obras terminadas (3.770.599,70 €).

De 558 obras terminadas, 320 pasan del 10 % de horas de más. Por horas, 412 D, 146 F y 0 sin desviación. Sin el descuento el margen sería del 49,9 %.

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## La cifra que mide valor

De cada 100 € que un centro de la planta con pedidos gasta por encima de su presupuesto, ¿cuántos estaban ya avisados por el comprometido antes de recibir lo pedido?

| Cifra | Valor | F o D | Segunda vía coincide | Segunda vía |
|---|---|---|---|---|
| cifra que mide valor de 2026 | 38,9 % |  | sí | fechas de los pedidos (D17) y tablas de hechos |
| sobrecoste de los centros con pedidos de 2026 | 394.487,19 € | D | sí | tablas de hechos |
| sobrecoste avisado de 2026 | 153.607,49 € |  | sí | fechas de los pedidos (D17) y tablas de hechos |
| sobrecoste sin pedidos de 2026 | 71.144,98 € | D | sí | tablas de hechos |
| desviación neta de la planta de 2026 | −261.343,48 € | F | sí | tablas de hechos |
| amortización de las altas de 2026 en los centros sin pedidos, sin presupuestar | 98.025,06 € | D | sí | desviación de la 681 de esos centros en las tablas de hechos |
| falsas alarmas de 2026 | 4,5 % |  | sí | fechas de los pedidos (D17) y tablas de hechos |

Referencia: sobrecoste de los centros de la planta con pedidos en 2026 (394.487,19 €).

| Centro | Desviación | F o D | Sobrecoste | Con pedidos | Parte avisada | Sobrecoste avisado | Real avisado | Sin sobrecoste |
|---|---|---|---|---|---|---|---|---|
| TRIT | −58.745,43 € | F | 0,00 € | no | no aplica | no aplica | 0,00 € | sí |
| MOLI | −296.889,97 € | F | 0,00 € | sí | 0,7 % | 0,00 € | 5.347,21 € | sí |
| FLOT | −198.011,98 € | F | 0,00 € | sí | 2,7 % | 0,00 € | 40.943,15 € | sí |
| EXPE | −132.204,72 € | F | 0,00 € | sí | 0,0 % | 0,00 € | 0,00 € | sí |
| MANT | 394.487,19 € | D | 394.487,19 € | sí | 38,9 % | 153.607,49 € | 974.157,29 € | no |
| ENER | 47.423,07 € | D | 47.423,07 € | no | no aplica | no aplica | 0,00 € | no |
| LABO | −41.123,55 € | F | 0,00 € | sí | 0,0 % | 0,00 € | 0,00 € | sí |
| ADMI | 23.721,91 € | D | 23.721,91 € | no | no aplica | no aplica | 0,00 € | no |

Las falsas alarmas son el real de los pedidos avisados de los centros sin sobrecoste entre el real de todos los pedidos avisados de la planta. Va al lado de la cifra: si se avisa de casi todo, la cifra sube sola y las falsas alarmas también.

| Cierre | Cifra que mide valor | Falsas alarmas |
|---|---|---|
| 2025-11 | 41,5 % | 1,8 % |
| 2025-12 | 41,7 % | 1,9 % |
| 2026-01 | sin dato | 100,0 % |
| 2026-02 | 35,3 % | 9,5 % |
| 2026-03 | 36,8 % | 11,7 % |
| 2026-04 | 38,6 % | 7,6 % |
| 2026-05 | 41,9 % | 6,0 % |
| 2026-06 | 42,7 % | 5,4 % |
| 2026-07 | 43,8 % | 4,6 % |
| 2026-08 | 40,4 % | 4,4 % |
| 2026-09 | 39,8 % | 4,4 % |
| 2026-10 | 38,9 % | 4,5 % |

El sobrecoste de ADMI y ENER en 2026 lo explica la amortización de las altas del 31/03/2026 que el presupuesto no llevaba: AF0116 (servidores nuevos, ADMI), 38.888,92 €; AF0200 (instalación fotovoltaica de autoconsumo (P1), ENER), 59.136,14 €. Suman 98.025,06 € de enero a octubre, sin presupuestar en esos centros. Las altas del año en centros con pedidos, que no entran en esa suma: AF0117 (furgoneta de mantenimiento nueva, MANT), 4.861,08 €.

| Centro sin pedidos | Cuenta | Desviación | F o D |
|---|---|---|---|
| ADMI | 625 | −9.500,00 € | F |
| ADMI | 628 | −8.684,77 € | F |
| ADMI | 640 | 2.238,69 € | D |
| ADMI | 642 | 779,07 € | D |
| ADMI | 681 | 38.888,92 € | D |
| ENER | 628 | −12.560,87 € | F |
| ENER | 640 | 614,78 € | D |
| ENER | 642 | 233,02 € | D |
| ENER | 681 | 59.136,14 € | D |

Comprobaciones que pasan: la unidad; la referencia; la cobertura; los periodos. Que fallan: ninguna. Las del mínimo de casos, los empates, el azar en grupos y los pesos no tocan a esta pregunta, que no compara grupos con el total.

## Lo que no saca conclusión

- Nada.

## Validaciones

- cada pregunta tiene su planteamiento completo: sí
- cada cifra dice su población, sus filas y su periodo: sí
- cada cifra tiene su segunda vía y coinciden: sí
- ninguna conclusión sale de un grupo por debajo del mínimo: sí
- cada resultado lleva su referencia: sí
- las comprobaciones tienen su resultado o su motivo: sí
- dos ejecuciones seguidas dan las mismas cifras: sí
- el script no lleva ningún resultado escrito a mano: sí
- data/raw/ no cambia: sí
- data/processed/ no cambia: sí

## Parámetros usados

| Parámetro | Valor | Origen |
|---|---|---|
| mínimo de casos por grupo o celda | 30 | parámetros del método; no se usa: ninguna pregunta compara grupos con el total (planteamientos) |
| confianza del intervalo | 0.95 | parámetro del método; no se usa, por el mismo motivo |
| rango para mover los pesos | sin valor | sin valor; ninguna cifra suma componentes con pesos |
| periodo para medir hacia adelante | la reprevisión rehecha a junio de 2023 a 2025 frente a su real | reglas de negocio §7, «La reprevisión» |
| umbral de desviación (D1) | sin signo, mayor que el 5 % y mayor que 5000 € | reglas de negocio §7, D1 |
| pedido antiguo (D3) | 2026-04-30 | reglas de negocio §7, D3 |
| aviso del disponible | negativo o menor del 5 % del presupuesto anual | ficha §5; políticas §4 |
| vigilancia y aviso de un proyecto (D9) | vigilancia por encima del 90 % de lo aprobado; aviso si la previsión pasa de lo aprobado | reglas de negocio §7, D9 |
| tasa de descuento (D6) | 0.082 | reglas de negocio §7, D6 |
| tasas de la tabla de sensibilidad (D6) | [0.06, 0.07, 0.08, 0.082, 0.09, 0.1, 0.11, 0.12, 0.13, 0.14] | reglas de negocio §7, D6 (versión 1.18, CP-007) |
| meses seguidos con el mismo signo para que una desviación sea estructural (D15) | 8 | reglas de negocio §7, D15 (versión 1.21, CP-013) |
| tarifa de la hora de montaje | 22.58 | reglas de negocio §6 |
| revisión de horas de una obra | 0.1 | ficha §5 |
| toneladas al año | 1200000.0 | reglas D4 punto 3 y D7 |
| años del perfil mensual de 2027 | [2023, 2024, 2025] | reglas D7 (CP-003) |
| años del rendimiento | [2023, 2025] | reglas D4 punto 3 |
| fotovoltaica | abril a octubre de 2026 frente a 2025, kWh comprados por tonelada de trituración | reglas de negocio §7 (CP-001) |

## Datos personales

No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección porque no hay datos personales (reglas de negocio §9). Clientes, proveedores y comerciales llegan con código y los responsables de cada centro, por su cargo. Este paso no usa ni deja ninguna columna de datos personales: el código de cliente y de comercial de las obras no sale en ninguna tabla del informe.

## Límites

- P1: sin subida de precios (D7): el presupuesto de 2027 es el cierre previsto movido solo por las toneladas.
- P1: la división solar y las cuentas que no se flexibilizan quedan en su cierre previsto de 2026.
- P1: el gasto de 2026 en un centro y una cuenta sin presupuesto (D10) no pasa a 2027 hasta que se revise con su responsable: va aparte, como pendiente de revisar; si se confirma, se añade.
- P1: la amortización (681) de 2027 sale del registro de activos: la cuota contable de cada activo vivo, mes a mes, hasta que termina de amortizarse, con el mes de baja contado (D11, reglas 1.20, CP-012); no del cierre previsto de 2026 ni del peso del real de 2023 a 2025.
- P1: un activo en curso sin fecha de entrada en servicio ni vida útil, como la ampliación de la flotación, no se presupuesta: no se puede calcular una cuota; se da su coste aparte.
- P1: las toneladas de noviembre y diciembre de 2026 que entran en el cierre previsto son las presupuestadas: la segunda vía las toma también de la tabla de real y presupuesto.
- P2: 2 combinaciones tienen real en 2026 y ningún presupuesto en noviembre y diciembre (FLOT 622, MOLI 622): su cierre previsto es solo su real, porque la fórmula suma el presupuesto que queda y no hay.
- P2: la reprevisión se mide en los ocho centros de la planta, como la rehízo el reconocimiento de los datos; la división solar no entra en ese error.
- P3: ningún pedido trae estado de anulado ni fecha de cierre: un pedido antiguo recibido en parte puede no llegar nunca y no se puede saber.
- P3: el gasto sin presupuesto no se da por ahorro ni por error hasta revisarlo con su responsable (D10); por eso no lleva F ni D.
- P4: 11 pedidos abiertos no van a un centro (son de proyectos u obras): su comprometido no entra en el disponible de ningún centro.
- P4: un centro sin pedidos, porque gasta en contratos, nóminas o amortización, no tiene comprometido.
- P4: el disponible paga también el gasto de los meses que quedan: en los diez centros, 3.157.930,60 € presupuestados. Si se gastan enteros y llegan todos los pedidos abiertos, el año acabaría con un margen de −74.622,23 €.
- P5: una desviación en cantidad es estructural si lleva 8 meses cerrados seguidos con el mismo signo hasta octubre de 2026 (D15, reglas 1.21, CP-013): se busca la causa y, si es el estándar de consumo, se corrige el estándar y el presupuesto; no se presenta como ahorro ni como exceso del centro. Meses seguidos de cada centro: FLOT 46, MOLI 11.
- P5: solo los reactivos (flotación) y las bolas (molienda) se separan en precio y cantidad; las demás cuentas que se flexibilizan, en actividad y desviación global; las que no se flexibilizan (fijas, reparaciones) se explican por su causa y no se parten.
- P5: la energía se separa en actividad y global: con un solo precio, su desviación en precio es cero (D4).
- P5: las reparaciones de mantenimiento no llevan suceso: su desviación no se separa en correctivo (D16).
- P5: las horas reales de las obras salen de una fórmula (días × operarios × 8, reconocimiento de los datos): la diferencia con las presupuestadas mide el error del presupuesto frente a esa fórmula.
- P6: expedición se divide entre toneladas de concentrado: su coste por tonelada no se compara con los otros tres.
- P6: las claves solo llevan coste de un auxiliar a los principales: directo, escalonado y recíproco dan lo mismo (D5).
- P6: el planteamiento compara con el gasto de la planta y no con un coste por tonelada presupuestado: este paso no lo calcula, así que no lleva F ni D.
- P6: en cinco meses la clave de mantenimiento da a expedición −0,0001 en lugar de cero (reconocimiento de los datos); se usa tal como llega y la clave suma 1.
- P6: la subactividad toma como capacidad normal las toneladas presupuestadas de cada mes, que ya llevan la parada de agosto: la parada planificada no es subactividad, solo lo que se trata por debajo del presupuesto (reglas 1.24); es un criterio de gestión y no cambia la valoración de existencias.
- P6: el coste C1 por libra de cobre pagable no se puede calcular: los datos no traen la ley del mineral, la recuperación ni la venta del concentrado.
- P7: el estado del proyecto solo consta a 31/10/2026: no se puede rehacer el aviso de cada fin de mes con el estado que tenía entonces.
- P7: un proyecto completo acaba en su real aunque sea menor que su presupuesto: no admite costes nuevos, así que no queda nada por contratar (reglas 1.14, CP-009); si tuviera un pedido abierto, el script para.
- P7: lo pendiente de contratar sale de la regla, no de cada jefe de proyecto: los datos no lo traen.
- P8: la tabla de sensibilidad va del 6 al 14 %, con el 8,20 % de D6 en medio y hasta más allá de la tasa interna, para que se vea dónde el valor pasa a negativo (reglas 1.18).
- P8: la fotovoltaica lleva siete meses: es una revisión adelantada, con menos del año que piden las políticas.
- P8: los flujos del proyecto los entrega la empresa; su horizonte y su valor residual, también: el valor residual es cero.
- P8: los datos no dicen si los flujos son antes o después de impuestos ni si son nominales o reales: no se puede saber (reglas 1.24).
- P8: la recomendación de aprobar queda condicionada a los escenarios de D6 (reglas 1.24). Con valor actual neto negativo: inversión un 14,6 % más alta y ahorros un 10 % más bajos.
- P9: el inmovilizado en curso se cuadra con el saldo acumulado de la cuenta 232 del extracto: el registro solo trae su coste final.
- P9: un activo amortizado del todo no tiene filas de amortización: su acumulada es la inicial del registro.
- P10: la fiscal de 2026 no existe hasta cerrar el año.
- P10: el ajuste del impuesto va en base: el tipo y la cuota quedan fuera del caso.
- P10: con la fiscal menor que la contable la diferencia es temporaria y deducible: da un activo por impuesto diferido (norma 13.ª del Plan General Contable; cuenta 4740), sin importe porque sin el tipo no lo tiene (reglas 1.24).
- P10: el mes de baja cuenta como mes de uso, en la contable y en la fiscal (D11, reglas 1.19, CP-006): con esa lectura la fiscal del registro sigue la tabla en todos los activos. No es un mandato de la ley, que no lo fija: es el criterio que Coureval mantiene y explica en la memoria.
- P11: el margen directo no es el resultado de la división: los gastos generales de la división van a su centro y no entran.
- P11: las horas reales salen de una fórmula (días × operarios × 8): las horas de más miden el error del presupuesto de horas frente a esa fórmula.
- P11: el margen no se compara con un margen presupuestado, que no está en los datos: no lleva F ni D.
- valor: en el primer cierre del año, si no hay ningún pedido avisado, las falsas alarmas son «sin dato» y no el 100 %.
- valor: la cifra solo ve el sobrecoste que pasa por pedidos; el de energía y administración, que gastan en contratos, nóminas, seguros y amortización, va aparte (D17, CP-004).
- valor: de las tres cifras que vigilan el camino (ficha §6), la parte del comprometido en pedidos antiguos está en la pregunta 3; la de los avisos que no acabaron en sobrecoste son las falsas alarmas de D17 (reglas 1.16, CP-011), que se calculan aquí junto a la cifra que mide valor, en cada cierre y con el acumulado del año; la otra no está en los planteamientos y no se calcula aquí.
- valor: las falsas alarmas se miden por centro, como la cifra: un centro con sobrecoste en el periodo no cuenta como falsa alarma aunque la mayor parte de lo suyo no acabara en sobrecoste.

## Pendientes de la persona responsable

- Ninguno.

## Puntos abiertos que este paso solo mide

- PA-1, para compras, 262.470,92 €: 25 pedidos antiguos de centros se recibieron una sola vez en parte (entre el 41,1 % y el 68,8 % de lo pedido) y no han recibido nada después: tienen pinta de restos que no llegarán. ¿Siguen vivos o se pueden cerrar? Su comprometido entra hoy en el disponible de los centros. (tabla restos_de_pedidos de la pregunta 3)
- PA-2, para persona responsable, 241.722,90 €: Las nóminas de montaje (cuentas 640 y 642 del centro de montaje) pesan más que la mano de obra que se carga a las obras con 22,58 € por hora. Diferencia por año: 2023, 85.473,80 €; 2024, 69.331,40 €; 2025, 70.349,26 €; 2026, 16.568,44 €. ¿A qué se dedica esa parte? (tabla mano_obra_sin_cargar de la pregunta 11; el año en curso es de enero a octubre)
