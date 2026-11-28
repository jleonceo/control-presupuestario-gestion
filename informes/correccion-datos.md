# Informe de corrección de datos

## Fuente

- Entrada: las 22 tablas CSV de data/raw/, leídas como texto (25.254 filas).
- Diagnóstico usado: informes/calidad-datos.json (2026-11-28T20:24:53), con estado AVISO.
- Salida: una tabla por fichero en data/processed/, con el nombre <tabla>_corregido.parquet.
- Ejecución: 2026-11-28T20:24:57, con Python 3.13.15, pandas 3.0.6 y pyarrow 24.0.0.
- Fecha de los datos: 2026-10-31.

Huellas SHA-256 de entrada y de salida:

- centros_coste: entrada f627833e41dc82e10b685a9fec5ef5e2140c93f864b5a5950719b62804342c5e; salida a09509f02c7b0f776badc779a608c377028042c8a6a999cd61b4e162975ebb35.
- cuentas: entrada 598e275320bac808587275e63ef4a85f0081d3a856eecd383dea2b7e95cf5517; salida f462db51ca58af54b90c9f0e699aedfcbfd369c0d4de07200cef6e8e4d17cba0.
- clientes: entrada 9cf76b65afd077a14e6b7fee90e4114982ef7e886edc9adf877d4aeff4d5ae01; salida 4444b7adcdb43b89f5119c007c639add82a243ecad96e52e203795e3ea325194.
- proveedores: entrada d8205b98def96512e58beb514d5f4c451ae30d8cd0fb81a1f0be1f4cc65bb1ac; salida 8c97a097ed6197e371bbb268596812811e6de9c97661b2119e0fd50d2f0f0a29.
- comerciales: entrada 315bb764132a1d5e7901752814759d107220155143d1d16c00f58c64ce2801be; salida 642afbe0e537125ac14d67015b9ad78a9cf0eb3237c39f774ce823ff188368fb.
- proyectos: entrada 93d357c2ca03ad167bca4196069bea8e0d9cda636d044dfb30f4d346b47ea183; salida b6d73e982671e83d99dd22c594988a94d16b63f644669b684d1ca75600949559.
- elementos_pep: entrada c5f4d8f9ec7a3e53cb00aed66bc44da2ecc2b571b096f602a4dd4e92afb2ee31; salida 4729c412353e327ee9e6a9d3c3927c1e25464a117726f50bc40d728b81a74852.
- proyecto_flujos: entrada e26a0ecda50b124326e3a6fac1f0cf45682ce7adbe29e6d17c28e736e7558822; salida cad5605cd12d8c901a7b51295f2af5e302a07e0cce030e3e5abe89b3fbea4ec5.
- activos_fijos: entrada 095308611da76334beeb265957517b0ad6dc8337bbad3dce766ea0448ddeb88c; salida 45c6d98f774b011e23b7539d780f78af21594add63f5a943c0aad004e9974ccc.
- extracto_sap: entrada 489dfb36fa5f33731956ed19d05c39636080ad39401ec7b1351f5ee23b1b06e4; salida 0a6498045236f2d91d8b04cab5e85b219feb09b3bb7c7f5fceb79d713f8a5ecd.
- presupuesto: entrada c495ca2919fc4fcb0d6e31a7a4927ebce31b44b41ea649a888ad04edc3c8e391; salida 5cc750891e8806958f60d0fd3bfd1a95db8733923cf572eb63b2a1b7d0fef277.
- presupuesto_mantenimiento: entrada 013e6570a4e530470982367a96dbb18d5e368510c574e1967fb6aedf6d88769b; salida 5f796e11ba0ca0183c40cfba57c06d8548a7973b6895857635db789eb0c000cc.
- pedidos: entrada b9768d371b3dacd1396c46f6a7f3986e918c7eb28e6ff64909199be5b21fbd45; salida ef00d25d3b22b22ae5936def185ddcbaa9f810c2a6ff27a5135b2429b3f26fe7.
- actividad: entrada 97dc81f181a05ce75908f839e45a585b5246535cf9b16373bd0c44fc2b17c84a; salida 4d7aee5f66eda63874bed0579ae44c92ab94ed91abd6e7d3460994ebdf090cf6.
- consumos: entrada add9594b01b23373dd9615e283f105d25641fa9512f28aa90dcec5907e95c061; salida d93ee3184896e5d522af1c24cc947328e610ec65a3818025f2d9ffb778a6d35a.
- energia: entrada 7d5a2bd535d9bfdcbf47c584df47b8d0a404829fd0bf5c641abd7134b5c30733; salida 5abd088f30c9f4ffc514cd8bf04a1293c08b8d116d72894108eef61b73150b9a.
- claves_reparto: entrada 9fe117fd772945179f22c6bc4355cb66eebbd77a10a18a1db5dcbe8c5250e787; salida 982bd80b4cf7850dc07f4cbac04d0766996db8b1ed31321b155f13ca5997bdc6.
- sucesos_mantenimiento: entrada 37f7551b67b658ecca68c20b6fe22728f1a36457c35fb79a02c2e6f7e4ca1e38; salida 262949a03a17c15c1d5b9d6215b096cb3be79f537afbbe20f360150576dbf9a1.
- obras_solares: entrada eb477446997a1bd64bbaf6f5af47c030fd802d9d0d475718ad292fff27e484e9; salida 85f3804a51e282a9fcca391fc44ee66a7456379d4a7e1379bb4a8c77da9c611c.
- amortizaciones: entrada 632fd17890ba9bbd23fdf26cafda25551246fec9217f627eaca6dc919345acf6; salida 46a19a3d3a403200d2ecc7c3c098150a392419e29fac7de099a318b4861e21d3.
- balance_inmovilizado: entrada 4a53912f44720c9f6b9fdf7bcf93a39b13c5bce8567ee3772a375c25bc23b6ce; salida 5741045d4371e129ad25aea41316cff49849c63b93d34951362abe57008d25fa.
- mayor_contable: entrada f32c144cfa6da58d163868c884d33d68113d890e3be2b5c31c2d50219c6eb3bd; salida 2ba7f6274b4e88db2246c23d1796409710e447c862b72185eac48555f69234ad.

## Correcciones aplicadas

Cambian de tipo 72 columnas (ficha R-001). Es una corrección técnicamente inequívoca: los CSV llegan como texto con un formato demostrado. Ningún valor se convierte a la fuerza.

- texto → fecha: 22 columnas, centros_coste.valido_desde (10 → 10 valores); centros_coste.valido_hasta (10 → 10 valores); clientes.fecha_alta (521 → 521 valores); comerciales.fecha_alta (3 → 3 valores); proyectos.fecha_inicio (7 → 7 valores); proyectos.fecha_fin_prevista (7 → 7 valores); proyectos.fecha_fin_real (4 → 4 valores); activos_fijos.fecha_alta (66 → 66 valores); activos_fijos.fecha_baja (18 → 18 valores); extracto_sap.fecha_contabilizacion (11.067 → 11.067 valores); pedidos.fecha_pedido (4.782 → 4.782 valores); pedidos.fecha_recepcion (4.709 → 4.709 valores); pedidos.fecha_factura (4.612 → 4.612 valores); actividad.periodo (368 → 368 valores); consumos.periodo (92 → 92 valores); energia.periodo (368 → 368 valores); claves_reparto.periodo (736 → 736 valores); obras_solares.fecha_venta (571 → 571 valores); obras_solares.fecha_inicio (571 → 571 valores); obras_solares.fecha_fin (558 → 558 valores); amortizaciones.periodo (1.978 → 1.978 valores); balance_inmovilizado.periodo (46 → 46 valores).
- texto → entero: 7 columnas, centros_coste.personas (10 → 10 valores); centros_coste.metros_cuadrados (10 → 10 valores); activos_fijos.vida_util_anios (66 → 66 valores); obras_solares.paneles (571 → 571 valores); obras_solares.w_panel (571 → 571 valores); obras_solares.dias (571 → 571 valores); obras_solares.operarios (571 → 571 valores).
- texto → decimal: 42 columnas, proyectos.importe_aprobado (7 → 7 valores); elementos_pep.presupuesto (583 → 583 valores); proyecto_flujos.flujo (11 → 11 valores); activos_fijos.coste (66 → 66 valores); activos_fijos.coef_fiscal_max (66 → 66 valores); activos_fijos.acumulada_inicial (66 → 66 valores); activos_fijos.acumulada_fiscal_inicial (66 → 66 valores); extracto_sap.importe (11.067 → 11.067 valores); presupuesto.importe (2.292 → 2.292 valores); presupuesto_mantenimiento.importe (144 → 144 valores); pedidos.importe_pedido (4.782 → 4.782 valores); pedidos.importe_recibido (4.782 → 4.782 valores); pedidos.importe_facturado (4.782 → 4.782 valores); actividad.cantidad (368 → 368 valores); consumos.cantidad (92 → 92 valores); consumos.importe (92 → 92 valores); consumos.precio_estandar (92 → 92 valores); energia.kwh (368 → 368 valores); energia.precio_kwh (368 → 368 valores); energia.importe (368 → 368 valores); claves_reparto.cantidad (736 → 736 valores); claves_reparto.porcentaje (736 → 736 valores); sucesos_mantenimiento.horas_paradas (860 → 860 valores); sucesos_mantenimiento.coste_repuesto (860 → 860 valores); sucesos_mantenimiento.t_dia_equipo (860 → 860 valores); sucesos_mantenimiento.perdida_produccion (860 → 860 valores); obras_solares.kw (571 → 571 valores); obras_solares.precio_kw (571 → 571 valores); obras_solares.descuento (571 → 571 valores); obras_solares.importe (571 → 571 valores); obras_solares.horas_presupuestadas (571 → 571 valores); obras_solares.horas_reales (558 → 558 valores); obras_solares.coste_hora (571 → 571 valores); obras_solares.coste_mano_obra (558 → 558 valores); obras_solares.coste_materiales (571 → 571 valores); obras_solares.margen_directo (558 → 558 valores); amortizaciones.dotacion (1.978 → 1.978 valores); amortizaciones.acumulada (1.978 → 1.978 valores); balance_inmovilizado.inmovilizado_bruto (46 → 46 valores); balance_inmovilizado.amortizacion_acumulada (46 → 46 valores); balance_inmovilizado.inmovilizado_en_curso (46 → 46 valores); mayor_contable.importe (669 → 669 valores).
- texto → fecha_hora: 1 columna, sucesos_mantenimiento.fecha_inicio (860 → 860 valores).

Los identificadores, los códigos y las claves se quedan como texto, con sus ceros a la izquierda. Las demás columnas de texto tampoco cambian. Una celda vacía del CSV queda como nulo de su tipo: el CSV no distingue entre vacío y nulo, así que no es un relleno ni un valor nuevo.

- pedidos.id_suceso: el código 0 («no es un repuesto») pasa a vacío en 4.242 pedidos (ficha R-002). Es una regla documentada en data/raw/diccionario.md, tabla pedidos; corrección técnicamente inequívoca. Los vacíos de la columna pasan de 0 a 4.242.

## Decisiones del usuario

La petición cierra las 15 cuestiones que dejó la calidad, cada una con una de las opciones que ofreció:

- RC-01: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-02: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-03: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-04: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-05: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-06: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-07: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-08: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-09: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-10: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-11: «no aprobarla». Hoy no las incumple ninguna fila y no cambian ninguna respuesta.
- RC-12: «no aprobarla». Chocaría con D5: los 7 restos de redondeo son los que hacen sumar 1 a su reparto.
- PQ-C-12: «dos apuntes reales: se quedan los dos». Las dos partidas de −9.032 € son la liquidación de las horas de enero y de febrero de 2026 de P1.03, que costaron 9.032 € cada mes.
- PQ-C-13: «pedidos distintos: se quedan todos». Son plazos de un mismo contrato, con meses de recepción distintos, o pedidos de obras distintas.
- PQ-C-26: «el del fichero, que es el que se cobró». El importe del fichero es el cobrado; 0,01 € no cambia ninguna respuesta.

## Elementos mantenidos sin cambios

Los 35 problemas de la calidad se quedan como están:

- C-01: Describen la estructura; la transformación los tiene en cuenta.
- C-02: Describen la estructura; la transformación los tiene en cuenta.
- C-03: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-04: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-05: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-06: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-07: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-08: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-09: Vacíos normales (reglas de negocio §5); no se rellenan.
- C-10: Los 50 años son la vida útil de los edificios industriales en las políticas, apartado 6.
- C-11: Se parecen sin ser el mismo hecho.
- C-12: Las dos partidas de −9.032 € son la liquidación de las horas de enero y de febrero de 2026 de P1.03, que costaron 9.032 € cada mes.
- C-13: Son plazos de un mismo contrato, con meses de recepción distintos, o pedidos de obras distintas.
- C-14: Se parecen sin ser el mismo hecho.
- C-15: Se parecen sin ser el mismo hecho.
- C-16: Describen la estructura; la transformación los tiene en cuenta.
- C-17: La categoría del proveedor no la usa ninguna pregunta (P-01, cerrada el 27/11/2026).
- C-18: Se revisan con su responsable (D10 y D3); no se corrigen.
- C-19: Se revisan con su responsable (D10 y D3); no se corrigen.
- C-20: Es una imputación errónea de D14, una máquina nueva cargada a reparaciones; la corrige su responsable, no el análisis. La clasifica la conciliación.
- C-21: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-22: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-23: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-24: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-25: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-26: El importe del fichero es el cobrado; 0,01 € no cambia ninguna respuesta.
- C-27: Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato fuera de rango no es un error.
- C-28: Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato fuera de rango no es un error.
- C-29: Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato fuera de rango no es un error.
- C-30: Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato fuera de rango no es un error.
- C-31: Ponerlos a cero dejaría los 7 repartos sumando 0,9999 o 1,0001, en contra de D5; pesan como mucho 47,81 € en un mes. La decisión del 27/11/2026 (son el redondeo del reparto) sigue valiendo; la posible acción del diagnóstico, «ponerlos a cero», no se aplica.
- C-32: Se revisan con su responsable (D10 y D3); no se corrigen.
- C-33: Diferencias de la financiera con la analítica; las clasifica la conciliación (D14).
- C-34: Las obras sin terminar no entran en el margen ni en las horas (reglas de negocio §7).
- C-35: Fuera de «Lo esperable»; se explican en el análisis con control de gestión (reglas de negocio §13). Un dato fuera de rango no es un error.

La fecha 9999-12-31 de centros_coste.valido_hasta es el fin abierto de un centro que sigue: se queda. Ningún otro cero pasa a vacío.

## Decisiones pendientes

No hay decisiones pendientes.

## Validación

- Filas: 25.254 antes y 25.254 después.
- Columnas: 180 antes y 180 después, con los mismos nombres.
- Celdas distintas del CSV en la tabla guardada: 4.242, todas en pedidos.id_suceso.
- Sumas de control: 49 de 49 magnitudes suman lo mismo al céntimo, con Decimal sobre el CSV y sobre el Parquet leído.

- activos_fijos.coste: 50.647.869,40 antes; 50.647.869,40 después.
- extracto_sap.importe: 66.245.899,53 antes; 66.245.899,53 después.
- presupuesto.importe: 71.965.509,65 antes; 71.965.509,65 después.
- presupuesto_mantenimiento.importe: 5.172.000,08 antes; 5.172.000,08 después.
- pedidos.importe_pedido: 38.002.855,83 antes; 38.002.855,83 después.
- pedidos.importe_recibido: 36.837.341,16 antes; 36.837.341,16 después.
- consumos.importe: 10.024.990,21 antes; 10.024.990,21 después.
- energia.importe: 12.857.225,47 antes; 12.857.225,47 después.
- obras_solares.importe: 3.866.482,88 antes; 3.866.482,88 después.
- amortizaciones.dotacion: 16.837.336,19 antes; 16.837.336,19 después.
- mayor_contable.importe: 66.852.332,87 antes; 66.852.332,87 después.

- Completitud: pasa. Consistencia: pasa. Utilidad: pasa. Datos personales: pasa.
- Huella de data/raw/ igual al empezar y al terminar: sí.
- Estado final: OK, riesgo bajo.
- Dataset procesado: 22 ficheros Parquet en data/processed/.

## Datos personales

No existe docs/fuentes/proteccion-datos.json: los datos no pasaron por la protección. Las reglas del caso (apartado 9) dicen que no hay datos personales. Clientes, proveedores y comerciales llegan con código; los responsables de cada centro, por su cargo.

La búsqueda con patrones de correo, documento de identidad, teléfono y cuenta bancaria revisó 108 columnas de texto y encontró 0 con un dato personal en claro. Esta corrección no usa ni deja ninguna columna de datos personales.

## Límites

- La corrección mira cada tabla por separado. Una clave huérfana o repetida al otro lado de un cruce no se ve ni se corrige aquí.
- Las decisiones de esta petición viven en el bloque de decisiones del script, separadas de la lógica, porque la petición no prevé un fichero de decisiones entre sus salidas.
