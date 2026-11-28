# Diccionario de datos del origen de Coureval

Estado: **AVISO**, riesgo medio. 22 tablas y 180 columnas descritas; 2 contradicciones con el diccionario de la organización y 3 columnas en decisión de negocio, con 3 preguntas. No hubo paso de protección de datos: no existe proteccion-datos.json; las reglas de negocio §9 dicen que no hay datos personales.

## 1. Cabecera

- Fecha de comprobación: 2026-11-28T20:24:50. Fecha de los datos: 2026-10-31.
- Fuente: 22 ficheros CSV de `data/raw/`, 25.254 filas y 2.362.764 bytes en total.
- Python 3.13.15 y pandas 3.0.6.
- Método diccionario-datos, versión 20/11/2026. Script `scripts/01_diccionario_datos.py`.
- Contexto usado: docs/negocio/reglas-negocio.md (versión 1.5); docs/negocio/01_ficha_del_caso.md; data/raw/diccionario.md; data/raw/README.md; data/raw/manifest.json; data/raw/schema.ini; informes/reconocimiento/reconocimiento_de_los_datos.ipynb, secciones 2, 11, 12 y 14.

## 2. Lectura

- Codificación detectada: utf-8. Separador: ','. Separador decimal medido en las columnas decimales: '.'; 5 tablas no tienen columnas decimales (centros_coste, cuentas, clientes, proveedores, comerciales).
- Cada tabla se lee entera como texto (`dtype=str`, `keep_default_na=False`), como dice el README de `data/raw/`, y cada columna se pasa después a su tipo del diccionario de la organización para medirla.
- Un **nulo** es la celda vacía del CSV, que es como el origen escribe que algo no consta. Un **vacío** es una celda solo de espacios. Los **espacios** son los valores con espacios al principio o al final, también los que son solo espacios.
- Avisos de lectura: ninguno.
- Las copias en Excel de `data/raw/excel/` no se leen: la petición dice que no se usan.

## 3. Resumen

| Tabla | Una fila es | Filas | Columnas | Clave del diccionario | Única | Clave de negocio | Única |
|---|---|---:|---:|---|---|---|---|
| `centros_coste` | un centro de coste | 10 | 12 | centro_coste | sí | — | — |
| `cuentas` | una cuenta del plan contable, más la de coste secundario de las horas de montaje | 20 | 5 | cuenta | sí | — | — |
| `clientes` | un cliente de la división solar | 521 | 3 | cliente | sí | — | — |
| `proveedores` | un proveedor | 60 | 3 | proveedor | sí | — | — |
| `comerciales` | un comercial de la división solar | 3 | 3 | comercial | sí | — | — |
| `proyectos` | un proyecto: tres de inversión y uno de obras por año | 7 | 8 | proyecto | sí | — | — |
| `elementos_pep` | un elemento de proyecto; cada obra solar es uno | 583 | 4 | elemento_pep | sí | — | — |
| `proyecto_flujos` | un año de la vida del proyecto propuesto | 11 | 3 | proyecto, anio | sí | — | — |
| `activos_fijos` | un activo del registro | 66 | 14 | activo | sí | — | — |
| `extracto_sap` | una partida: una posición de un documento | 11.067 | 21 | id_apunte | sí | documento, posicion | sí |
| `presupuesto` | un centro, una cuenta y un mes de presupuesto | 2.292 | 7 | id_presupuesto | sí | ejercicio, periodo, centro_coste, cuenta | sí |
| `presupuesto_mantenimiento` | un mes y una clase del presupuesto de repuestos de mantenimiento | 144 | 7 | id_presupuesto_mant | sí | ejercicio, periodo, clase | sí |
| `pedidos` | un pedido de compra, con lo recibido y lo facturado a 31/10/2026 | 4.782 | 14 | pedido | sí | — | — |
| `actividad` | un centro, una medida y un mes | 368 | 5 | id_actividad | sí | periodo, centro_coste, medida | sí |
| `consumos` | un centro, un material y un mes | 92 | 8 | id_consumo | sí | periodo, centro_coste, material | sí |
| `energia` | un centro de la planta y un mes | 368 | 6 | id_energia | sí | periodo, centro_coste | sí |
| `claves_reparto` | un centro auxiliar, un centro principal y un mes | 736 | 7 | id_clave | sí | periodo, centro_emisor, centro_receptor | sí |
| `sucesos_mantenimiento` | una parada de un equipo | 860 | 10 | id_suceso | sí | activo, fecha_inicio | sí |
| `obras_solares` | una obra solar | 571 | 22 | id_obra | sí | elemento_pep | sí |
| `amortizaciones` | un activo y un mes (área 1, contable) o un año (área 15, fiscal) | 1.978 | 6 | id_amortizacion | sí | activo, periodo, area_amortizacion | sí |
| `balance_inmovilizado` | un mes | 46 | 4 | periodo | sí | — | — |
| `mayor_contable` | una cuenta, un mes y un origen de la contabilidad financiera | 669 | 8 | id_mayor | sí | ejercicio, periodo, cuenta, origen | sí |

Total: 25.254 filas y 180 columnas. Por clase: decisión de negocio, 3; resuelto, 177.

## 4. Las tablas

### `centros_coste`

Una fila es un centro de coste. 10 filas y 12 columnas. El diccionario de la organización la describe así: «Maestro de los diez centros de coste, con su validez, su nodo de la jerarquía estándar y su centro de beneficio.»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `centro_coste` | texto / texto | identificador | 0 (0 %) | 10 | TRIT (1); MOLI (1); FLOT (1); EXPE (1); MANT (1); ENER (1); LABO (1); ADMI (1); MONT (1); GGSO (1) | resuelto | código del centro (declarado) |
| `nombre` | texto / texto | texto_libre | 0 (0 %) | 10 | Trituración (1); Molienda (1); Flotación (1); Expedición (1); Mantenimiento (1); Energía y servicios (1); Laboratorio (1); Administración (1); Montaje (1); Gastos generales de la división solar (1) | resuelto | nombre del centro (declarado) |
| `valido_desde` | fecha / fecha | fecha | 0 (0 %) | 1 | de 2008-01-01 a 2008-01-01 | resuelto | inicio de la validez del centro (declarado) |
| `valido_hasta` | fecha / fecha | fecha | 0 (0 %) | 1 | de 9999-12-31 a 9999-12-31 | resuelto | fin de la validez; 9999-12-31 si sigue [supuesto] (declarado) |
| `responsable` | texto / texto | texto_libre | 0 (0 %) | 10 | jefe de trituración (1); jefe de molienda (1); jefe de flotación (1); jefe de expedición (1); jefe de mantenimiento (1); jefe de servicios (1); jefe de laboratorio (1); director de administración (1); jefe de montaje (1); director de la división solar (1) | resuelto | una sola persona responsable, por cargo y sin nombre (declarado) |
| `area_funcional` | texto / texto | categorica | 0 (0 %) | 3 | producción (8); administración (1); ventas y distribución (1) | resuelto | producción, administración o ventas y distribución (declarado) |
| `categoria` | texto / texto | categorica | 0 (0 %) | 3 | producción (8); administración (1); ventas (1) | resuelto | categoría del centro: producción, administración o ventas [supuesto en el código] (declarado) |
| `tipo_funcion` | texto / texto | categorica | 0 (0 %) | 3 | operativo (5); de apoyo (3); auxiliar (2) | resuelto | operativo, de apoyo o auxiliar; columna de análisis [supuesto] (declarado) |
| `nodo_jerarquia` | texto / texto | categorica | 0 (0 %) | 4 | Coureval/planta/produccion (4); Coureval/planta/servicios (4); Coureval/solar/obras (1); Coureval/solar/estructura (1) | resuelto | nodo de la jerarquía estándar [nombres supuestos] (declarado) |
| `centro_beneficio` | texto / texto | categorica | 0 (0 %) | 2 | PLANTA (8); SOLAR (2) | resuelto | centro de beneficio que se deriva del centro de coste (PLANTA o SOLAR) [supuesto] (declarado) |
| `personas` | entero / entero | magnitud | 0 (0 %) | 8 | de 5 a 20 | resuelto | plantilla del centro; base de reparto de administración. base de reparto de administración (declarado; reglas de negocio D5) |
| `metros_cuadrados` | entero / entero | magnitud | 0 (0 %) | 5 | de 0 a 4.000 | resuelto | superficie; base de reparto del laboratorio (0 si no recibe reparto). base de reparto del laboratorio (declarado; reglas de negocio D5) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `personas` | no hay ceros en los datos (medido) | no aplica: una fila es un centro de coste, no un periodo (medido) |
| `metros_cuadrados` | el centro no recibe reparto del laboratorio (declarado) | no aplica: una fila es un centro de coste, no un periodo (medido) |

Observaciones medidas:
- `valido_desde`: columna constante.
- `valido_hasta`: columna constante.
- `area_funcional`: categorías raras: administración, ventas y distribución.
- `categoria`: categorías raras: administración, ventas.
- `tipo_funcion`: categorías raras: de apoyo, auxiliar.
- `nodo_jerarquia`: categorías raras: Coureval/planta/produccion, Coureval/planta/servicios, Coureval/solar/obras, Coureval/solar/estructura (cada nodo agrupa una clase de centro de las reglas de negocio §3 (principales, auxiliares y los dos de la división solar); por encima del centro solo cuenta el centro de beneficio; reglas de negocio §3 y §4).
- `centro_beneficio`: categorías raras: SOLAR.

### `cuentas`

Una fila es una cuenta del plan contable, más la de coste secundario de las horas de montaje. 20 filas y 5 columnas. El diccionario de la organización la describe así: «Cuentas del PGC que usa el grupo, más la cuenta de coste secundario de las horas de montaje.»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `cuenta` | texto / texto | identificador | 0 (0 %) | 20 | 20 distintos | resuelto | número de cuenta del PGC, o sec_horas_montaje (declarado) |
| `nombre` | texto / texto | texto_libre | 0 (0 %) | 20 | 20 distintos | resuelto | nombre de la cuenta (declarado) |
| `grupo_pgc` | entero / entero | codigo | 0 (0 %) | 4 | 6 (9); 2 (7); 7 (3); 9 (1) | resuelto | grupo del PGC (2, 6 o 7; 9 para la de coste secundario) (declarado) |
| `naturaleza` | texto / texto | categorica | 0 (0 %) | 4 | gasto (9); balance (7); ingreso (3); coste secundario (1) | resuelto | gasto, ingreso, balance o coste secundario (declarado) |
| `comportamiento` | texto / texto | categorica | 10 (50 %) | 4 | variable (4); fijo (4); mixto (1); semivariable (1) | resuelto | fijo, variable, semivariable o mixto; vacío en balance, coste secundario y trabajos para el inmovilizado. Criterio de gestión. criterio de gestión de la empresa; viene en los datos (declarado; reglas de negocio §4) |

Observaciones medidas:
- `naturaleza`: categorías raras: ingreso, coste secundario.
- `comportamiento`: categorías raras: variable, fijo, mixto, semivariable.

### `clientes`

Una fila es un cliente de la división solar. 521 filas y 3 columnas. El diccionario de la organización la describe así: «Clientes de la división solar, con código y sin datos de personas.»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `cliente` | texto / texto | identificador | 0 (0 %) | 521 | 521 distintos | resuelto | código del cliente (declarado) |
| `tipo_cliente` | texto / texto | categorica | 0 (0 %) | 2 | particular (373); empresa (148) | resuelto | particular o empresa (declarado) |
| `fecha_alta` | fecha / fecha | fecha | 0 (0 %) | 440 | de 2023-01-10 a 2026-10-31 | resuelto | fecha de su primera venta (declarado) |

### `proveedores`

Una fila es un proveedor. 60 filas y 3 columnas. El diccionario de la organización la describe así: «Proveedores del grupo, con nombre genérico.»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `proveedor` | texto / texto | identificador | 0 (0 %) | 60 | 60 distintos | resuelto | código del proveedor (declarado) |
| `nombre` | texto / texto | texto_libre | 0 (0 %) | 60 | 60 distintos | resuelto | nombre genérico (declarado) |
| `categoria` | texto / texto | categorica | 0 (0 %) | 11 | repuestos (20); reparaciones (12); equipos (6); materiales solares (5); reactivos (4); laboratorio (3); servicios de vehículos (3); bolas de molienda (2); transporte (2); contratista (2); ingenieria (1) | decisión de negocio | qué suministra (declarado) |

Observaciones medidas:
- `categoria`: categorías raras: reactivos, laboratorio, servicios de vehículos, bolas de molienda, transporte, contratista, ingenieria.
- `categoria`: categorías raras sin dominio documentado: reactivos, laboratorio, servicios de vehículos, bolas de molienda, transporte, contratista, ingenieria.

### `comerciales`

Una fila es un comercial de la división solar. 3 filas y 3 columnas. El diccionario de la organización la describe así: «Comerciales de la división solar, con código.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `comercial` | texto / texto | identificador | 0 (0 %) | 3 | COM01 (1); COM02 (1); COM03 (1) | resuelto | código del comercial (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 1 | GGSO (3) | resuelto | centro al que pertenece (declarado) |
| `fecha_alta` | fecha / fecha | fecha | 0 (0 %) | 3 | de 2019-03-01 a 2022-04-01 | resuelto | fecha de alta (declarado) |

Observaciones medidas:
- `centro_coste`: columna constante.

### `proyectos`

Una fila es un proyecto: tres de inversión y uno de obras por año. 7 filas y 8 columnas. El diccionario de la organización la describe así: «Siete proyectos: tres de inversión (P1, P2, P3) y uno de clientes por año (C23 a C26).»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `proyecto` | texto / texto | identificador | 0 (0 %) | 7 | P1 (1); P2 (1); P3 (1); C23 (1); C24 (1); C25 (1); C26 (1) | resuelto | código del proyecto (declarado) |
| `nombre` | texto / texto | texto_libre | 0 (0 %) | 7 | instalación fotovoltaica de autoconsumo en la planta (1); ampliación de la flotación (1); planta de recuperación de agua (propuesto) (1); obras solares de 2023 (1); obras solares de 2024 (1); obras solares de 2025 (1); obras solares de 2026 (1) | resuelto | nombre (declarado) |
| `tipo` | texto / texto | categorica | 0 (0 %) | 2 | clientes (4); inversión (3) | resuelto | inversión o clientes (declarado) |
| `estado` | texto / texto | categorica | 0 (0 %) | 3 | completo (4); liberado (2); creado (1) | resuelto | creado, liberado o completo a 31/10/2026. solo a la fecha de referencia; un proyecto no vuelve a un estado anterior (declarado; reglas de negocio §3) |
| `importe_aprobado` | decimal / decimal2 | magnitud | 0 (0 %) | 7 | de 430.894,85 a 2.400.000 | resuelto | importe aprobado (en los de clientes, suma de los presupuestos de sus obras). el techo de toda la inversión, no lo gastado en el año (declarado; reglas de negocio §6) |
| `fecha_inicio` | fecha / fecha | fecha | 0 (0 %) | 7 | de 2023-01-01 a 2027-01-04 | resuelto | inicio. el proyecto propuesto empieza en 2027: es su vida entera, no un error (declarado; reglas de negocio §5) |
| `fecha_fin_prevista` | fecha / fecha | fecha | 0 (0 %) | 7 | de 2023-12-31 a 2027-12-31 | resuelto | fin previsto (declarado) |
| `fecha_fin_real` | fecha / fecha | fecha | 3 (42,86 %) | 4 | de 2024-02-29 a 2026-03-31 | resuelto | fin real; vacía si no ha terminado (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe_aprobado` | no hay ceros en los datos (medido) | no aplica: una fila es un proyecto: tres de inversión y uno de obras por año, no un periodo (medido) |

Observaciones medidas:
- `tipo`: categorías raras: clientes, inversión.
- `estado`: categorías raras: completo, liberado, creado.

### `elementos_pep`

Una fila es un elemento de proyecto; cada obra solar es uno. 583 filas y 4 columnas. El diccionario de la organización la describe así: «Elementos PEP: cuatro por proyecto de inversión y uno por obra solar.»

Claves hacia otras tablas: `proyecto` → proyectos.proyecto (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `elemento_pep` | texto / texto | identificador | 0 (0 %) | 583 | 583 distintos | resuelto | código del elemento PEP (declarado) |
| `proyecto` | texto / texto | clave | 0 (0 %) | 7 | C26 (150); C25 (149); C24 (145); C23 (127); P1 (4); P2 (4); P3 (4) | resuelto | proyecto al que pertenece (declarado) |
| `nombre` | texto / texto | texto_libre | 0 (0 %) | 581 | 581 distintos | resuelto | nombre (declarado) |
| `presupuesto` | decimal / decimal2 | magnitud | 0 (0 %) | 579 | de 2.029,63 a 1.100.000 | resuelto | presupuesto de coste del elemento; obliga [09]. presupuesto para toda la vida del elemento (declarado; reglas de negocio §6) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `presupuesto` | no hay ceros en los datos (medido) | no aplica: una fila es un elemento de proyecto; cada obra solar es uno, no un periodo (medido) |

### `proyecto_flujos`

Una fila es un año de la vida del proyecto propuesto. 11 filas y 3 columnas. El diccionario de la organización la describe así: «Flujos de caja esperados del proyecto propuesto P3, para VAN, TIR y plazo de recuperación.»

Claves hacia otras tablas: `proyecto` → proyectos.proyecto (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `proyecto` | texto / texto | clave | 0 (0 %) | 1 | P3 (11) | resuelto | proyecto (declarado) |
| `anio` | entero / entero | codigo | 0 (0 %) | 11 | 0 (1); 1 (1); 2 (1); 3 (1); 4 (1); 5 (1); 6 (1); 7 (1); 8 (1); 9 (1); 10 (1) | resuelto | año, de 0 a 10 (declarado) |
| `flujo` | decimal / decimal2 | magnitud | 0 (0 %) | 11 | de -1.800.000 a 340.000 | resuelto | flujo de caja del año; negativo la inversión. años 0 a 10 del proyecto propuesto: su vida entera (declarado; reglas de negocio §5) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `flujo` | no hay ceros en los datos (medido) | no falta ninguna fila: 11 periodos por 1 combinaciones (medido) |

Observaciones medidas:
- `proyecto`: columna constante.
- `flujo`: 1 valores negativos.

### `activos_fijos`

Una fila es un activo del registro. 66 filas y 14 columnas. El diccionario de la organización la describe así: «Ficha de cada activo: clase, cuenta, alta, coste, vida contable, coeficiente fiscal máximo, centro y baja.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada); `cuenta` → cuentas.cuenta (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `activo` | texto / texto | identificador | 0 (0 %) | 66 | 66 distintos | resuelto | número de activo (declarado) |
| `sociedad` | texto / texto | categorica | 0 (0 %) | 1 | CV01 (66) | resuelto | sociedad (CV01) [supuesto en el código] (declarado) |
| `clase_activo` | texto / texto | categorica | 0 (0 %) | 7 | maquinaria general (24); transporte externo (10); equipos informáticos (10); resto de instalaciones (9); edificios industriales (6); molinos (5); inmovilizado en curso (2) | resuelto | edificios industriales, maquinaria general, molinos, resto de instalaciones, transporte externo, equipos informáticos o inmovilizado en curso (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 10 | FLOT (11); ENER (8); MOLI (8); ADMI (7); MANT (7); EXPE (6); TRIT (6); GGSO (6); LABO (5); MONT (2) | resuelto | centro del activo (declarado) |
| `descripcion` | texto / texto | texto_libre | 0 (0 %) | 66 | 66 distintos | resuelto | descripción (declarado) |
| `renglon_fiscal` | texto / texto | categorica | 2 (3,03 %) | 5 | maquinaria (29); elementos de transporte externo (10); equipos para procesos de información (10); resto de instalaciones (9); edificios industriales (6) | resuelto | fila de la tabla del art. 12.1.a de la Ley 27/2014; vacía en el inmovilizado en curso (declarado) |
| `cuenta` | entero / texto | clave | 0 (0 %) | 6 | 213 (29); 218 (10); 217 (10); 215 (9); 211 (6); 232 (2) | resuelto | cuenta del PGC del activo (declarado) |
| `fecha_alta` | fecha / fecha | fecha | 0 (0 %) | 58 | de 2008-01-31 a 2026-05-29 | resuelto | fecha de alta (declarado) |
| `coste` | decimal / decimal2 | magnitud | 0 (0 %) | 38 | de 15.000 a 7.000.000 | resuelto | coste de adquisición o producción (declarado) |
| `vida_util_anios` | entero / entero | magnitud | 0 (0 %) | 7 | de 0 a 50 | resuelto | vida útil contable en años; 0 en el inmovilizado en curso (declarado) |
| `coef_fiscal_max` | decimal / decimal4 | magnitud | 0 (0 %) | 6 | de 0 a 0,25 | resuelto | coeficiente lineal máximo de la tabla; 0 en el inmovilizado en curso (declarado) |
| `acumulada_inicial` | decimal / decimal2 | magnitud | 0 (0 %) | 45 | de 0 a 2.088.333,93 | resuelto | amortización contable acumulada a 31/12/2022 (0 si el alta es posterior) (declarado) |
| `acumulada_fiscal_inicial` | decimal / decimal2 | magnitud | 0 (0 %) | 45 | de 0 a 2.088.333,93 | resuelto | amortización fiscal acumulada a 31/12/2022 (declarado) |
| `fecha_baja` | fecha / fecha | fecha | 48 (72,73 %) | 14 | de 2023-05-31 a 2026-05-29 | resuelto | fecha de baja; vacía si sigue. vacía si el activo sigue vivo: vacío normal (declarado; reglas de negocio §5) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `coste` | no hay ceros en los datos (medido) | no aplica: una fila es un activo del registro, no un periodo (medido) |
| `vida_util_anios` | inmovilizado en curso, que no se amortiza (declarado) | no aplica: una fila es un activo del registro, no un periodo (medido) |
| `coef_fiscal_max` | inmovilizado en curso, que no se amortiza (declarado) | no aplica: una fila es un activo del registro, no un periodo (medido) |
| `acumulada_inicial` | el alta es posterior al 31/12/2022 (declarado) | no aplica: una fila es un activo del registro, no un periodo (medido) |
| `acumulada_fiscal_inicial` | el alta es posterior al 31/12/2022: no había amortización fiscal acumulada a esa fecha (medido: los ceros son exactamente las filas de esa condición) | no aplica: una fila es un activo del registro, no un periodo (medido) |

Observaciones medidas:
- `sociedad`: columna constante.
- `clase_activo`: categorías raras: inmovilizado en curso.

### `extracto_sap`

Una fila es una partida: una posición de un documento. 11.067 filas y 21 columnas. El diccionario de la organización la describe así: «Partidas reales con forma del diario universal (ACDOCA): gasto, ingreso, coste secundario e inmovilizado. No lleva las partidas de proveedores, bancos ni personal (400, 523, 572, 465, 476).»

Claves hacia otras tablas: `cuenta` → cuentas.cuenta (declarada); `centro_coste` → centros_coste.centro_coste (declarada); `elemento_pep` → elementos_pep.elemento_pep (declarada); `proyecto` → proyectos.proyecto (declarada); `activo` → activos_fijos.activo (declarada); `pedido` → pedidos.pedido (declarada); `pedido_venta` → obras_solares.pedido_venta (supuesta: mismo código PV en las dos tablas); `centro_beneficio` → centros_coste.centro_beneficio (supuesta: mismos dos valores); `id_origen` → la tabla que nombra «origen» (supuesta: el diccionario lo dice en texto, sin relación).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_apunte` | entero / entero | identificador | 0 (0 %) | 11.067 | de 1 a 11.067 | resuelto | identificador propio, para Access (declarado) |
| `sociedad` | texto / texto | categorica | 0 (0 %) | 1 | CV01 (11.067) | resuelto | sociedad (CV01) [supuesto en el código] (declarado) |
| `area_costes` | texto / texto | categorica | 0 (0 %) | 1 | CV00 (11.067) | resuelto | área de contabilidad de costes (CV00) [supuesto en el código] (declarado) |
| `ejercicio` | entero / entero | codigo | 0 (0 %) | 4 | 2025 (2.911); 2024 (2.889); 2023 (2.672); 2026 (2.595) | resuelto | ejercicio (declarado) |
| `periodo` | entero / entero | codigo | 0 (0 %) | 12 | 10 (1.028); 7 (1.007); 9 (991); 5 (986); 4 (982); 6 (973); 8 (971); 3 (968); 2 (893); 1 (840); 11 (716); 12 (712) | resuelto | periodo contable, de 1 a 12 (declarado) |
| `documento` | entero / texto | identificador | 0 (0 %) | 5.794 | 5.794 distintos | resuelto | número de documento (declarado) |
| `posicion` | entero / entero | identificador | 0 (0 %) | 90 | de 1 a 90 | resuelto | posición dentro del documento (declarado) |
| `fecha_contabilizacion` | fecha / fecha | fecha | 0 (0 %) | 1.369 | de 2023-01-03 a 2026-10-31 | resuelto | fecha de contabilización. en el gasto, la de la entrada de mercancías (declarado; reglas de negocio §5) |
| `cuenta` | texto / texto | clave | 0 (0 %) | 19 | 19 distintos | resuelto | cuenta (declarado) |
| `centro_coste` | texto / texto | clave | 3.641 (32,9 %) | 10 | MANT (3.903); FLOT (699); MOLI (542); LABO (410); EXPE (395); GGSO (382); ADMI (337); TRIT (295); ENER (289); MONT (174) | resuelto | centro de coste; vacío si el objeto real es un PEP o la partida es de balance (declarado) |
| `centro_beneficio` | texto / texto | categorica | 0 (0 %) | 2 | PLANTA (8.612); SOLAR (2.455) | resuelto | centro de beneficio derivado del centro o del PEP [05] (declarado) |
| `elemento_pep` | texto / texto | clave | 9.328 (84,29 %) | 568 | 568 distintos | resuelto | elemento PEP; vacío si el objeto real es un centro (declarado) |
| `proyecto` | texto / texto | clave | 9.328 (84,29 %) | 6 | C25 (455); C24 (440); C26 (418); C23 (389); P1 (22); P2 (15) | resuelto | proyecto del elemento PEP (declarado) |
| `activo` | texto / texto | clave | 9.150 (82,68 %) | 66 | 66 distintos | resuelto | activo, en amortizaciones, altas, bajas e inmovilizado en curso (declarado) |
| `pedido` | texto / texto | clave | 6.358 (57,45 %) | 4.709 | 4.709 distintos | resuelto | pedido de compra, si viene de uno (declarado) |
| `pedido_venta` | texto / texto | clave | 10.509 (94,96 %) | 558 | 558 distintos | resuelto | pedido de venta, en el ingreso de una obra (declarado) |
| `texto` | texto / texto | texto_libre | 0 (0 %) | 5.358 | 5.358 distintos | resuelto | texto de la partida (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 5.948 | de -1.089.225,4 a 1.500.000 | resuelto | importe en moneda de la sociedad, positivo al debe [supuesto]. positivo al debe y negativo al haber; un ingreso es negativo (declarado; declarado (README)) |
| `moneda` | texto / texto | categorica | 0 (0 %) | 1 | EUR (11.067) | resuelto | EUR. todos los importes en euros, sin IVA (declarado; reglas de negocio §6) |
| `origen` | texto / texto | categorica | 0 (0 %) | 8 | pedido (4.709); amortizacion (3.688); gasto_fijo (1.058); horas (635); obra (558); energia (368); baja (34); liquidacion (17) | resuelto | pedido, energia, gasto_fijo, obra, horas, amortizacion, liquidacion o baja (declarado) |
| `id_origen` | texto / texto | clave | 0 (0 %) | 6.746 | 6.746 distintos | resuelto | identificador en su tabla de origen (o clave propia en gasto_fijo, horas y liquidacion) (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe` | no hay ceros en los datos (medido) | en un mes cerrado, un centro y una cuenta sin partidas tienen un real de cero; noviembre y diciembre de 2026 no tienen real porque están sin cerrar (reglas de negocio §5) |

Observaciones medidas:
- `id_apunte`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `sociedad`: columna constante.
- `area_costes`: columna constante.
- `importe`: 2477 valores negativos.
- `moneda`: columna constante.
- `origen`: categorías raras: baja, liquidacion.

### `presupuesto`

Una fila es un centro, una cuenta y un mes de presupuesto. 2.292 filas y 7 columnas. El diccionario de la organización la describe así: «Presupuesto de 2023 a 2026 por centro, cuenta y mes, sacado de la estructura de costes.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada); `cuenta` → cuentas.cuenta (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_presupuesto` | entero / entero | identificador | 0 (0 %) | 2.292 | de 1 a 2.292 | resuelto | identificador (declarado) |
| `categoria_plan` | texto / texto | categorica | 0 (0 %) | 1 | PLAN1 (2.292) | resuelto | categoría de plan (PLAN1) [supuesto]. solo la versión inicial de cada año (declarado; reglas de negocio §6) |
| `ejercicio` | entero / entero | codigo | 0 (0 %) | 4 | 2023 (576); 2024 (576); 2026 (576); 2025 (564) | resuelto | año (declarado) |
| `periodo` | entero / entero | codigo | 0 (0 %) | 12 | 1 (191); 2 (191); 3 (191); 4 (191); 5 (191); 6 (191); 7 (191); 8 (191); 9 (191); 10 (191); 11 (191); 12 (191) | resuelto | mes, de 1 a 12 (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 10 | MANT (288); GGSO (288); MOLI (240); FLOT (240); EXPE (240); LABO (240); ADMI (240); TRIT (192); ENER (192); MONT (132) | resuelto | centro (declarado) |
| `cuenta` | entero / texto | clave | 0 (0 %) | 9 | 640 (480); 642 (480); 681 (468); 628 (432); 602 (144); 622 (96); 625 (96); 624 (48); 607 (48) | resuelto | cuenta (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 98 | de 0 a 198.923,08 | resuelto | importe presupuestado (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe` | presupuesto cero: se trata igual que sin presupuesto, punto de revisión (reglas de negocio D10) | sin presupuesto en ese centro y cuenta: punto de revisión, no error ni ahorro (reglas de negocio D10) |

Observaciones medidas:
- `id_presupuesto`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `categoria_plan`: columna constante.

### `presupuesto_mantenimiento`

Una fila es un mes y una clase del presupuesto de repuestos de mantenimiento. 144 filas y 7 columnas. El diccionario de la organización la describe así: «Presupuesto de repuestos y materiales de mantenimiento (602 de MANT) partido en tres por tipo de mantenimiento. Las tres partes de un mes suman el 602 de MANT de ese mes en presupuesto.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada); `cuenta` → cuentas.cuenta (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_presupuesto_mant` | entero / entero | identificador | 0 (0 %) | 144 | de 1 a 144 | resuelto | identificador (declarado) |
| `ejercicio` | entero / entero | codigo | 0 (0 %) | 4 | 2023 (36); 2024 (36); 2025 (36); 2026 (36) | resuelto | año (declarado) |
| `periodo` | entero / entero | codigo | 0 (0 %) | 12 | 1 (12); 2 (12); 3 (12); 4 (12); 5 (12); 6 (12); 7 (12); 8 (12); 9 (12); 10 (12); 11 (12); 12 (12) | resuelto | mes, de 1 a 12 (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 1 | MANT (144) | resuelto | MANT (declarado) |
| `cuenta` | entero / texto | clave | 0 (0 %) | 1 | 602 (144) | resuelto | 602 (declarado) |
| `clase` | texto / texto | categorica | 0 (0 %) | 3 | preventivo (48); correctivo (48); resto (48) | resuelto | correctivo (repuestos de los sucesos de tipo avería), preventivo (de los de tipo mantenimiento) o resto (lo demás, sin suceso o de otro tipo) (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 6 | de 22.876,15 a 83.547,69 | resuelto | importe presupuestado de esa clase en el mes. preventivo 42 %, correctivo 35 % y resto lo que queda (declarado; reglas de negocio D16) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe` | no hay ceros en los datos (medido) | no falta ninguna fila: 48 periodos por 3 combinaciones (medido) |

Observaciones medidas:
- `id_presupuesto_mant`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `centro_coste`: columna constante.
- `cuenta`: columna constante.

### `pedidos`

Una fila es un pedido de compra, con lo recibido y lo facturado a 31/10/2026. 4.782 filas y 14 columnas. El diccionario de la organización la describe así: «Pedidos de compra con lo recibido y lo facturado a 31/10/2026. El coste real nace con la entrada de mercancías; comprometido = pedido − recibido.»

Claves hacia otras tablas: `proveedor` → proveedores.proveedor (declarada); `centro_coste` → centros_coste.centro_coste (declarada); `elemento_pep` → elementos_pep.elemento_pep (declarada); `activo` → activos_fijos.activo (declarada); `cuenta` → cuentas.cuenta (declarada); `id_suceso` → sucesos_mantenimiento.id_suceso (supuesta: el diccionario lo dice en texto; 0 no es un suceso).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `pedido` | texto / texto | identificador | 0 (0 %) | 4.782 | 4.782 distintos | resuelto | número de pedido (declarado) |
| `fecha_pedido` | fecha / fecha | fecha | 0 (0 %) | 1.357 | de 2023-01-01 a 2026-10-31 | resuelto | fecha del pedido (declarado) |
| `proveedor` | texto / texto | clave | 0 (0 %) | 56 | 56 distintos | resuelto | proveedor (declarado) |
| `centro_coste` | texto / texto | clave | 610 (12,76 %) | 6 | MANT (3.669); FLOT (208); MOLI (110); LABO (93); EXPE (46); GGSO (46) | resuelto | centro de coste imputado; vacío si va a un PEP o a un activo (declarado) |
| `elemento_pep` | texto / texto | clave | 4.190 (87,62 %) | 576 | 576 distintos | resuelto | elemento PEP imputado; vacío si va a un centro o a un activo (declarado) |
| `activo` | texto / texto | clave | 4.747 (99,27 %) | 19 | 19 distintos | resuelto | activo nuevo en la compra de reposición, o activo en curso de P2 (declarado) |
| `id_suceso` | entero / entero | clave | 0 (0 %) | 541 | de 0 a 860 | resuelto | suceso al que corresponde el repuesto; 0 si no es un repuesto. 0 es el código de un pedido que no es repuesto (declarado; declarado) |
| `cuenta` | entero / texto | clave | 0 (0 %) | 9 | 602 (4.157); 622 (448); 607 (96); 624 (46); 232 (17); 213 (8); 217 (5); 218 (4); 215 (1) | resuelto | cuenta del PGC (declarado) |
| `importe_pedido` | decimal / decimal2 | magnitud | 0 (0 %) | 3.987 | de 51,69 a 1.500.000 | resuelto | importe del pedido (declarado) |
| `importe_recibido` | decimal / decimal2 | magnitud | 0 (0 %) | 3.928 | de 0 a 1.500.000 | resuelto | recibido a 31/10/2026; es el coste real. es el coste real: el coste nace con la entrada de mercancías (declarado; reglas de negocio §5 y D2) |
| `importe_facturado` | decimal / decimal2 | magnitud | 0 (0 %) | 3.856 | de 0 a 1.500.000 | resuelto | facturado a 31/10/2026; no mueve el coste. la factura no mueve el coste (declarado; reglas de negocio §5) |
| `fecha_recepcion` | fecha / fecha | fecha | 73 (1,53 %) | 1.357 | de 2023-01-03 a 2026-10-31 | resuelto | fecha de la entrada de mercancías; vacía si no ha llegado. vacía si el pedido no se ha recibido: vacío normal (declarado; reglas de negocio §5) |
| `fecha_factura` | fecha / fecha | fecha | 170 (3,55 %) | 1.320 | de 2023-01-17 a 2026-10-31 | resuelto | fecha de la factura; vacía si no ha llegado (declarado) |
| `estado` | texto / texto | categorica | 0 (0 %) | 3 | facturado (4.587); abierto (98); recibido (97) | resuelto | abierto (recibido < pedido), recibido (facturado < recibido) o facturado (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe_pedido` | no hay ceros en los datos (medido) | no aplica: una fila es un pedido de compra, con lo recibido y lo facturado a 31/10/2026, no un periodo (medido) |
| `importe_recibido` | el pedido no ha recibido nada a 31/10/2026 (medido: los ceros son exactamente las filas de esa condición) | no aplica: una fila es un pedido de compra, con lo recibido y lo facturado a 31/10/2026, no un periodo (medido) |
| `importe_facturado` | no ha llegado la factura a 31/10/2026 (medido: los ceros son exactamente las filas de esa condición) | no aplica: una fila es un pedido de compra, con lo recibido y lo facturado a 31/10/2026, no un periodo (medido) |

Observaciones medidas:
- `estado`: categorías raras: abierto, recibido.

### `actividad`

Una fila es un centro, una medida y un mes. 368 filas y 5 columnas. El diccionario de la organización la describe así: «Actividad por mes: toneladas tratadas, concentrado expedido, obras terminadas y, en flotación, leyes y recuperación.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_actividad` | entero / entero | identificador | 0 (0 %) | 368 | de 1 a 368 | resuelto | identificador (declarado) |
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 5 | FLOT (184); EXPE (46); MOLI (46); MONT (46); TRIT (46) | resuelto | centro (declarado) |
| `medida` | texto / texto | categorica | 0 (0 %) | 6 | toneladas_tratadas (138); toneladas_concentrado (46); ley_cabeza (46); ley_concentrado (46); recuperacion (46); obras_terminadas (46) | resuelto | toneladas_tratadas, toneladas_concentrado, obras_terminadas, ley_cabeza, recuperacion o ley_concentrado (declarado) |
| `cantidad` | decimal / decimal4 | magnitud | 0 (0 %) | 296 | de 0,0035 a 104.715,1762 | resuelto | valor de la medida; las leyes y la recuperación en tanto por uno. la unidad la da «medida»: toneladas, obras o tanto por uno (declarado; declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `cantidad` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 8 combinaciones (medido) |

Observaciones medidas:
- `id_actividad`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.

### `consumos`

Una fila es un centro, un material y un mes. 92 filas y 8 columnas. El diccionario de la organización la describe así: «Kilos de reactivos (flotación) y de bolas de molienda (molienda) que entran cada mes, con su importe y su precio estándar por kilo. El importe es el 602 de ese centro y ese mes.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_consumo` | entero / entero | identificador | 0 (0 %) | 92 | de 1 a 92 | resuelto | identificador (declarado) |
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 2 | FLOT (46); MOLI (46) | resuelto | FLOT o MOLI (declarado) |
| `material` | texto / texto | categorica | 0 (0 %) | 2 | reactivos (46); bolas de molienda (46) | resuelto | reactivos o bolas de molienda (declarado) |
| `unidad` | texto / texto | categorica | 0 (0 %) | 1 | kg (92) | resuelto | kg (declarado) |
| `cantidad` | decimal / decimal4 | magnitud | 0 (0 %) | 92 | de 20.673,86 a 84.463,0185 | resuelto | kilos recibidos en el mes (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 92 | de 41.347,72 a 182.440,12 | resuelto | importe de esos kilos; es el 602 del centro en el mes (declarado) |
| `precio_estandar` | decimal / decimal4 | magnitud | 0 (0 %) | 2 | de 1,1 a 2 | resuelto | precio estándar del kilo, el del presupuesto (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `cantidad` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 2 combinaciones (medido) |
| `importe` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 2 combinaciones (medido) |
| `precio_estandar` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 2 combinaciones (medido) |

Observaciones medidas:
- `id_consumo`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `unidad`: columna constante.

### `energia`

Una fila es un centro de la planta y un mes. 368 filas y 6 columnas. El diccionario de la organización la describe así: «Energía eléctrica comprada por mes y centro de la planta, con su precio e importe.»

Claves hacia otras tablas: `centro_coste` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_energia` | entero / entero | identificador | 0 (0 %) | 368 | de 1 a 368 | resuelto | identificador (declarado) |
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 8 | TRIT (46); MOLI (46); FLOT (46); EXPE (46); MANT (46); ENER (46); LABO (46); ADMI (46) | resuelto | centro (declarado) |
| `kwh` | decimal / decimal2 | magnitud | 0 (0 %) | 368 | de 24.910,16 a 1.455.787,45 | resuelto | kWh comprados a la red; desde abril de 2026 ya descontada la fotovoltaica (declarado) |
| `precio_kwh` | decimal / decimal4 | magnitud | 0 (0 %) | 1 | de 0,12 a 0,12 | resuelto | euros por kWh (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 368 | de 2.989,22 a 174.694,49 | resuelto | kwh × precio_kwh; es el apunte del mes en la 628. es el real de la energía de ese centro y mes (declarado; reglas de negocio §5) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `kwh` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 8 combinaciones (medido) |
| `precio_kwh` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 8 combinaciones (medido) |
| `importe` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 8 combinaciones (medido) |

Observaciones medidas:
- `id_energia`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `precio_kwh`: columna constante.

### `claves_reparto`

Una fila es un centro auxiliar, un centro principal y un mes. 736 filas y 7 columnas. El diccionario de la organización la describe así: «Claves para repartir los cuatro centros de apoyo y auxiliares de la planta entre los cuatro operativos, por mes.»

Claves hacia otras tablas: `centro_emisor` → centros_coste.centro_coste (declarada); `centro_receptor` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_clave` | entero / entero | identificador | 0 (0 %) | 736 | de 1 a 736 | resuelto | identificador (declarado) |
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes (declarado) |
| `centro_emisor` | texto / texto | clave | 0 (0 %) | 4 | MANT (184); ENER (184); LABO (184); ADMI (184) | resuelto | MANT, ENER, LABO o ADMI (declarado) |
| `centro_receptor` | texto / texto | clave | 0 (0 %) | 4 | TRIT (184); MOLI (184); FLOT (184); EXPE (184) | resuelto | TRIT, MOLI, FLOT o EXPE (declarado) |
| `base` | texto / texto | categorica | 0 (0 %) | 4 | horas (184); kwh (184); m2 (184); personas (184) | resuelto | horas (paradas de los sucesos), kwh, m2 o personas (declarado) |
| `cantidad` | decimal / decimal2 | magnitud | 0 (0 %) | 359 | de 0 a 1.455.787,45 | resuelto | cantidad de la base en el receptor. su unidad la da «base» (declarado; declarado) |
| `porcentaje` | decimal / decimal4 | magnitud | 0 (0 %) | 318 | de -0,0001 a 0,6834 | decisión de negocio | parte del receptor; las cuatro de un emisor y mes suman 1 (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `cantidad` | el receptor no tuvo base de reparto ese mes (declarado) | no falta ninguna fila: 46 periodos por 16 combinaciones (medido) |
| `porcentaje` | el receptor no recibe parte del auxiliar ese mes (declarado) | no falta ninguna fila: 46 periodos por 16 combinaciones (medido) |

Observaciones medidas:
- `id_clave`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `porcentaje`: 5 valores negativos.
- `porcentaje`: contradice el documento en 5 filas.

### `sucesos_mantenimiento`

Una fila es una parada de un equipo. 860 filas y 10 columnas. El diccionario de la organización la describe así: «Paradas de equipos: tipo, horas, pieza cambiada, coste del repuesto y producción perdida.»

Claves hacia otras tablas: `activo` → activos_fijos.activo (declarada); `centro_coste` → centros_coste.centro_coste (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_suceso` | entero / entero | identificador | 0 (0 %) | 860 | de 1 a 860 | resuelto | identificador (declarado) |
| `fecha_inicio` | fecha_hora / fecha_hora | fecha | 0 (0 %) | 860 | de 2023-01-01 19:00:00 a 2026-10-31 06:30:00 | resuelto | fecha y hora de inicio (declarado) |
| `activo` | texto / texto | clave | 0 (0 %) | 23 | 23 distintos | resuelto | equipo parado (declarado) |
| `centro_coste` | texto / texto | clave | 0 (0 %) | 4 | MOLI (305); TRIT (248); FLOT (237); EXPE (70) | resuelto | centro del equipo (declarado) |
| `tipo` | texto / texto | categorica | 0 (0 %) | 4 | avería (395); mantenimiento (311); corte de energía (96); incidencia ambiental (58) | resuelto | avería, mantenimiento, corte de energía o incidencia ambiental (declarado) |
| `horas_paradas` | decimal / decimal2 | magnitud | 0 (0 %) | 611 | de 0,91 a 120,12 | resuelto | horas que duró la parada (declarado) |
| `familia_pieza` | texto / texto | categorica | 320 (37,21 %) | 8 | rodamientos (80); hidráulica (77); sensores (74); revestimientos (69); motores (66); cintas (66); válvulas (57); bombas (51) | resuelto | familia de la pieza cambiada; vacía si no hubo pieza (declarado) |
| `coste_repuesto` | decimal / decimal2 | magnitud | 0 (0 %) | 541 | de 0 a 48.207,01 | resuelto | coste del repuesto; 0 si no hubo pieza. Se compra con el pedido que lo cita (declarado) |
| `t_dia_equipo` | decimal / decimal2 | magnitud | 0 (0 %) | 6 | de 0 a 3.653,64 | resuelto | toneladas al día del centro; 0 en expedición, que tiene stock y no pierde producción (declarado) |
| `perdida_produccion` | decimal / decimal2 | magnitud | 0 (0 %) | 784 | de 0 a 339.605,14 | resuelto | t_dia_equipo × horas ÷ 24 × ley de cabeza × recuperación del mes × 8.800,96 € por tonelada de cobre (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `horas_paradas` | no hay ceros en los datos (medido) | no aplica: una fila es una parada de un equipo, no un periodo (medido) |
| `coste_repuesto` | no hubo pieza (declarado) | no aplica: una fila es una parada de un equipo, no un periodo (medido) |
| `t_dia_equipo` | expedición, que tiene stock y no pierde producción (declarado) | no aplica: una fila es una parada de un equipo, no un periodo (medido) |
| `perdida_produccion` | t_dia_equipo es cero (expedición): la fórmula da cero (medido: los ceros son exactamente las filas de esa condición) | no aplica: una fila es una parada de un equipo, no un periodo (medido) |

Observaciones medidas:
- `id_suceso`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.

### `obras_solares`

Una fila es una obra solar. 571 filas y 22 columnas. El diccionario de la organización la describe así: «Obras de autoconsumo vendidas de enero de 2023 a octubre de 2026; las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen.»

Claves hacia otras tablas: `elemento_pep` → elementos_pep.elemento_pep (declarada); `cliente` → clientes.cliente (declarada); `comercial` → comerciales.comercial (declarada); `pedido_venta` → extracto_sap.pedido_venta (supuesta: mismo código PV en las dos tablas).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_obra` | entero / entero | identificador | 0 (0 %) | 571 | de 1 a 571 | resuelto | identificador (declarado) |
| `elemento_pep` | texto / texto | clave | 0 (0 %) | 571 | 571 distintos | resuelto | elemento PEP de la obra, uno a uno [supuesto] (declarado) |
| `pedido_venta` | texto / texto | clave | 0 (0 %) | 571 | 571 distintos | resuelto | pedido de venta (declarado) |
| `cliente` | texto / texto | clave | 0 (0 %) | 521 | 521 distintos | resuelto | cliente (declarado) |
| `comercial` | texto / texto | clave | 0 (0 %) | 3 | COM01 (259); COM02 (205); COM03 (107) | resuelto | comercial (declarado) |
| `fecha_venta` | fecha / fecha | fecha | 0 (0 %) | 468 | de 2023-01-10 a 2026-10-31 | resuelto | fecha de la venta (declarado) |
| `fecha_inicio` | fecha / fecha | fecha | 0 (0 %) | 403 | de 2023-01-30 a 2026-12-02 | resuelto | inicio del montaje (declarado) |
| `fecha_fin` | fecha / fecha | fecha | 13 (2,28 %) | 406 | de 2023-01-31 a 2026-10-30 | resuelto | fin del montaje; vacía si no ha terminado. vacía si la obra no ha terminado: vacío normal (declarado; reglas de negocio §5) |
| `paneles` | entero / entero | magnitud | 0 (0 %) | 17 | de 6 a 22 | resuelto | número de paneles (declarado) |
| `w_panel` | entero / entero | magnitud | 0 (0 %) | 6 | de 450 a 500 | resuelto | potencia de un panel en W, de 450 a 500 (declarado) |
| `kw` | decimal / decimal4 | magnitud | 0 (0 %) | 82 | de 3 a 10 | resuelto | paneles × w_panel ÷ 1.000 (declarado) |
| `precio_kw` | decimal / decimal2 | magnitud | 0 (0 %) | 562 | de 1.100,34 a 1.349,69 | resuelto | precio por kW, de 1.100 a 1.350 € (declarado) |
| `descuento` | decimal / decimal4 | magnitud | 0 (0 %) | 5 | de 0 a 0,08 | resuelto | descuento en tanto por uno, de 0 a 0,08 (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 571 | de 3.405,63 a 13.046,94 | resuelto | precio_kw × kw × (1 − descuento) (declarado) |
| `dias` | entero / entero | magnitud | 0 (0 %) | 3 | de 1 a 3 | resuelto | días de montaje: kw ÷ 3,5 redondeado hacia arriba (declarado) |
| `operarios` | entero / entero | magnitud | 0 (0 %) | 2 | de 2 a 3 | resuelto | 2 hasta 6 kW; 3 por encima (declarado) |
| `horas_presupuestadas` | decimal / decimal2 | magnitud | 0 (0 %) | 528 | de 10,06 a 102,86 | resuelto | horas de montaje presupuestadas con la venta (declarado) |
| `horas_reales` | decimal / decimal2 | magnitud | 13 (2,28 %) | 4 | de 16 a 72 | resuelto | dias × operarios × 8; vacía si no ha terminado. vacías si la obra no ha terminado: vacío normal (declarado; reglas de negocio §5) |
| `coste_hora` | decimal / decimal2 | magnitud | 0 (0 %) | 1 | de 22,58 a 22,58 | resuelto | 22,58 € por hora. 22,58 € la hora de montaje (declarado; reglas de negocio §6) |
| `coste_mano_obra` | decimal / decimal2 | magnitud | 13 (2,28 %) | 4 | de 361,28 a 1.625,76 | resuelto | horas_reales × coste_hora (declarado) |
| `coste_materiales` | decimal / decimal2 | magnitud | 0 (0 %) | 82 | de 1.727 a 3.890 | decisión de negocio | paneles a 0,12 €/W, inversor 400 € + 80 €/kW, estructura 109 €/kW, trámites 400 € (declarado) |
| `margen_directo` | decimal / decimal2 | magnitud | 13 (2,28 %) | 558 | de 1.227,74 a 7.592,98 | resuelto | importe − coste_mano_obra − coste_materiales. importe − mano de obra − materiales; vacío si no ha terminado (declarado; reglas de negocio §5 y §6) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `paneles` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `w_panel` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `kw` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `precio_kw` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `descuento` | venta sin descuento (declarado) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `importe` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `dias` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `operarios` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `horas_presupuestadas` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `horas_reales` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `coste_hora` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `coste_mano_obra` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `coste_materiales` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |
| `margen_directo` | no hay ceros en los datos (medido) | no aplica: una fila es una obra solar, no un periodo (medido) |

Observaciones medidas:
- `id_obra`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `coste_hora`: columna constante.
- `coste_materiales`: contradice el documento en 13 filas.

### `amortizaciones`

Una fila es un activo y un mes (área 1, contable) o un año (área 15, fiscal). 1.978 filas y 6 columnas. El diccionario de la organización la describe así: «Dotaciones: área 1 contable por mes (enero de 2023 a octubre de 2026); área 15 fiscal por año cerrado (2023 a 2025). La fiscal de un año no pasa del máximo de la tabla (coste × coef_fiscal_max × meses ÷ 12) y la fiscal acumulada no pasa nunca de la contable acumulada (Ley 27/2014, art. 12.1.a y art. 11.3.1.º). Donde la contable va más deprisa que la tabla, lo no deducido se deduce en los años siguientes, aunque la contable ya haya terminado: es la reversión del ajuste positivo.»

Claves hacia otras tablas: `activo` → activos_fijos.activo (declarada).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_amortizacion` | entero / entero | identificador | 0 (0 %) | 1.978 | de 1 a 1.978 | resuelto | identificador (declarado) |
| `activo` | texto / texto | clave | 0 (0 %) | 57 | 57 distintos | resuelto | activo (declarado) |
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes (área 1) o 1 de diciembre del año (área 15) (declarado) |
| `area_amortizacion` | entero / entero | codigo | 0 (0 %) | 2 | 1 (1.844); 15 (134) | resuelto | 1 contable o 15 fiscal [supuesto, ejemplo de SAP] (declarado) |
| `dotacion` | decimal / decimal2 | magnitud | 0 (0 %) | 98 | de 0,12 a 264.000 | resuelto | dotación del periodo (declarado) |
| `acumulada` | decimal / decimal2 | magnitud | 0 (0 %) | 1.603 | de 555,56 a 2.625.000,75 | resuelto | acumulada al final del periodo, inicial incluida (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `dotacion` | no hay ceros en los datos (medido) | el activo no amortiza ese mes: no está vivo, está en curso o ya está amortizado del todo; la fiscal solo tiene fila en diciembre de un año cerrado (reglas de negocio §3 y D11) |
| `acumulada` | no hay ceros en los datos (medido) | igual que la dotación: sin fila, el activo no amortiza ese periodo (reglas de negocio §3 y D11) |

Observaciones medidas:
- `id_amortizacion`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.

### `balance_inmovilizado`

Una fila es un mes. 46 filas y 4 columnas. El diccionario de la organización la describe así: «Saldos a fin de mes del inmovilizado bruto, la amortización acumulada y el inmovilizado en curso.»

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `periodo` | fecha / fecha | fecha | 0 (0 %) | 46 | de 2023-01-01 a 2026-10-01 | resuelto | día 1 del mes; el saldo es a fin de ese mes (declarado) |
| `inmovilizado_bruto` | decimal / decimal2 | magnitud | 0 (0 %) | 16 | de 39.153.000 a 43.051.644 | resuelto | suma del coste de los activos vivos, sin el 232 (declarado) |
| `amortizacion_acumulada` | decimal / decimal2 | magnitud | 0 (0 %) | 46 | de 18.521.194,19 a 23.860.651,27 | resuelto | suma de la acumulada contable de los activos vivos (declarado) |
| `inmovilizado_en_curso` | decimal / decimal2 | magnitud | 0 (0 %) | 12 | de 0 a 1.930.000 | resuelto | saldo del 232 (declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `inmovilizado_bruto` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 1 combinaciones (medido) |
| `amortizacion_acumulada` | no hay ceros en los datos (medido) | no falta ninguna fila: 46 periodos por 1 combinaciones (medido) |
| `inmovilizado_en_curso` | no hay inversión en un proyecto sin terminar ese mes (reglas de negocio §3 y §7) | no falta ninguna fila: 46 periodos por 1 combinaciones (medido) |

### `mayor_contable`

Una fila es una cuenta, un mes y un origen de la contabilidad financiera. 669 filas y 8 columnas. El diccionario de la organización la describe así: «Mayor de la contabilidad financiera por mes, cuenta y origen, con el mismo alcance que el extracto: gasto, ingreso e inmovilizado, sin proveedores, bancos ni personal. No lleva costes secundarios.»

Claves hacia otras tablas: `cuenta` → cuentas.cuenta (supuesta: el diccionario no declara la relación).

| Columna | Tipo leído / declarado | Rol | Nulos | Distintos | Valores o rango | Clase | Significado (procedencia) |
|---|---|---|---:|---:|---|---|---|
| `id_mayor` | entero / entero | identificador | 0 (0 %) | 669 | de 1 a 669 | resuelto | identificador (declarado) |
| `sociedad` | texto / texto | categorica | 0 (0 %) | 1 | CV01 (669) | resuelto | sociedad (CV01) (declarado) |
| `ejercicio` | entero / entero | codigo | 0 (0 %) | 4 | 2025 (175); 2023 (172); 2024 (171); 2026 (151) | resuelto | ejercicio (declarado) |
| `periodo` | entero / entero | codigo | 0 (0 %) | 12 | 5 (67); 3 (64); 6 (64); 9 (60); 1 (56); 4 (56); 7 (56); 2 (55); 10 (55); 8 (53); 11 (42); 12 (41) | resuelto | periodo contable, de 1 a 12 (declarado) |
| `cuenta` | entero / texto | clave | 0 (0 %) | 19 | 19 distintos | resuelto | cuenta del PGC (declarado) |
| `origen` | texto / texto | categorica | 0 (0 %) | 9 | pedido (210); gasto_fijo (184); amortizacion (92); energia (46); banco (46); obra (46); baja (31); liquidacion (9); factura_directa (5) | resuelto | pedido, energia, gasto_fijo, obra, amortizacion, liquidacion, baja, factura_directa o banco (declarado) |
| `texto` | texto / texto | texto_libre | 0 (0 %) | 10 | pedido del mes (210); gasto_fijo del mes (184); amortizacion del mes (92); energia del mes (46); intereses del préstamo (46); obra del mes (46); baja del mes (31); liquidacion del mes (9); prima anual de seguros (4); factura sin pedido: bomba de pulpa nueva para flotación (1) | resuelto | qué recoge la línea (declarado) |
| `importe` | decimal / decimal2 | magnitud | 0 (0 %) | 488 | de -1.089.225,4 a 1.520.644 | resuelto | suma del mes, positivo al debe. positivo al debe (declarado; declarado) |

| Magnitud | Qué significa su cero | Qué significa la fila que falta |
|---|---|---|
| `importe` | no hay ceros en los datos (medido) | una cuenta y un mes sin línea no tienen apunte en la financiera: el importe es la suma del mes (declarado) |

Observaciones medidas:
- `id_mayor`: va de 1 a n sin saltos: el diccionario de la organización lo declara identificador.
- `sociedad`: columna constante.
- `origen`: categorías raras: liquidacion, factura_directa.
- `importe`: 114 valores negativos.

## 5. Contradicciones con el diccionario de la organización

Mandan los datos. Se listan 2; ninguna se ha corregido en ningún lado.

| Tabla | Columna | Documento | Qué dice el documento | Qué dicen los datos |
|---|---|---|---|---|
| `claves_reparto` | porcentaje | data/raw/diccionario.md | parte del receptor: entre 0 y 1 | 5 filas no lo cumplen |
| `obras_solares` | coste_materiales | data/raw/diccionario.md | las no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, costes y margen | 13 filas no lo cumplen |

Se comprobaron 80 afirmaciones del documento dentro de cada tabla, además de los nombres de columna frente al diccionario, el manifiesto y el schema.ini, las filas declaradas y el tipo de cada columna. Las afirmaciones que cruzan dos tablas quedan para calidad-datos (ver Límites).

## 6. Columnas que no llegan al análisis

No hay código de carga anterior en `scripts/`: ninguna columna se descarta ni se deja de leer. Las 22 tablas llegan enteras.

## 7. Filtros de negocio

Las reglas no quitan filas de las tablas; dicen qué filas no entran en un cálculo. Se cuentan aquí y no se aplican.

- las desviaciones, solo en meses cerrados: el presupuesto de noviembre y diciembre de 2026 no entra (reglas de negocio D8 y §7, población): 96 filas de `presupuesto`.
- el margen y las horas, solo de las obras terminadas (reglas de negocio §7, población): 13 filas de `obras_solares`.
- el real de un elemento de proyecto, sin las partidas de liquidación (reglas de negocio §6): 17 filas de `extracto_sap`.
- el gasto real de un centro son las partidas de cuentas del grupo 6 con centro (README de data/raw); las demás partidas no son gasto de un centro: 3.687 filas de `extracto_sap`.
- la previsión a terminación no lleva las obras solares (reglas de negocio §6): 571 filas de `elementos_pep`.

## 8. Decisiones de negocio pendientes

- **P-01** · `proveedores.categoria`. ¿Las categorías reactivos, laboratorio, servicios de vehículos, bolas de molienda, transporte, contratista, ingenieria, con menos de 5 filas o menos del 2,5 %, son categorías propias? Lecturas posibles: (a) son categorías propias y se usan tal como vienen; (b) se agrupan con otra o en una categoría «otras» cuando un análisis las use.
- **P-02** · `claves_reparto.porcentaje`. ¿Qué es un porcentaje de −0,0001 con cantidad cero en la clave de mantenimiento? Lecturas posibles: (a) un residuo del redondeo a cuatro decimales para que las cuatro partes sumen 1: vale cero; (b) un error del dato que se pregunta a administración.
- **P-03** · `obras_solares.coste_materiales`. ¿Qué es el coste de materiales de una obra sin terminar, que el diccionario de la organización dice vacío? Lecturas posibles: (a) el coste de materiales de la venta, calculado con la fórmula del diccionario, que ya consta antes de terminar; (b) un coste que no debería constar hasta que la obra termine; el diccionario manda.

## 9. Lo que no se puede saber

Columnas en esta clase: ninguna.

Lo que estas tablas no dejan saber, aunque cada columna esté resuelta:
- el estado de un proyecto antes del 31/10/2026: solo trae el de esa fecha y no hay fecha de liberación (`proyectos`; reconocimiento de los datos, sección 14).
- el estado y lo facturado de un pedido en un cierre anterior: solo constan a 31/10/2026; lo recibido sí se ve a cualquier fecha por la fecha de recepción (`pedidos`; reconocimiento de los datos, sección 14).
- las cantidades de los aprovisionamientos que no son reactivos ni bolas, de los trabajos y de los transportes: solo hay importes (`extracto_sap`; reconocimiento de los datos, sección 11).
- el documento que causa una diferencia del mayor: va por cuenta, mes y origen (`mayor_contable`; medido: el mayor no trae documento).
- las horas de cada operario de una obra: solo consta el total (`obras_solares`; reconocimiento de los datos, sección 11).

## 10. Datos personales

No existe `docs/fuentes/proteccion-datos.json`: los datos no pasaron por el paso de protección. Las reglas de negocio (§9) dicen que no hay datos personales: clientes, proveedores y comerciales van con código y los responsables por su cargo.
El script buscó correos, DNI, NIE, IBAN y teléfonos en las 84 columnas de texto. Columnas con un patrón de dato personal: ninguna. Este paso no usa ni deja ninguna columna de datos personales.

## 11. Límites

- El diccionario describe una tabla cada vez. Las claves huérfanas o repetidas entre tablas se ven primero en el apartado «Cruces entre tablas» de calidad-datos y se controlan al cruzarlas con integracion-datos.
- Las afirmaciones del diccionario de la organización que unen dos tablas (la cuenta del maestro, el 602 de los consumos, el 628 de la energía, el 602 de MANT del presupuesto de mantenimiento, la pérdida de producción con la ley del mes) y las fórmulas de las obras y de la energía no se comprueban aquí: las mira calidad-datos.
- La detección de datos personales mira columnas enteras con patrones de correo, DNI, NIE, IBAN y teléfono; un nombre dentro de texto libre no lo caza.
- Las descripciones «sin confirmar» son deducciones y no se usan como regla.
- El rol «texto_libre» se usa también para las etiquetas descriptivas (nombres, cargos, descripciones), que no son categorías de análisis.
