---
codigo: CV-CG-14
titulo: "Reglas de transformación de Coureval: las tablas del modelo con sus columnas nuevas y la tabla de real y presupuesto por centro, cuenta y mes"
version: "1.3"
fecha: 2026-11-30
estado: aprobado por la dirección financiera el 27/11/2026; versión 1.1 el 28/11/2026, con las toneladas de molienda y flotación; versión 1.2 el mismo día, con las toneladas calculadas con todos sus decimales; versión 1.3 el 30/11/2026, con la amortización de noviembre y diciembre fuera del presupuesto que entra en el cierre previsto
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
fuentes: "`../modelo/modelo-datos.md` (aprobado el 27/11/2026); `reglas-negocio.md` (versión 1.8), apartados 3 a 7; `01_ficha_del_caso.md`; `../modelo/registro-transformaciones.md`; `../../informes/modelado-datos.json` y `../../informes/correccion-datos.json`"
---

# Reglas de transformación del proyecto

> Este fichero lo aplica `scripts/05_transformacion_datos.py`. Dice qué tablas nuevas necesita el análisis y de dónde sale cada
> columna. Los criterios no se definen aquí: vienen de `reglas-negocio.md`, que se cita por apartado. Los dos criterios
> que faltaban, la actividad presupuestada de expedición y las toneladas de la fotovoltaica, los decidió la dirección
> financiera el 27/11/2026 y ya están en las reglas (versión 1.7, D4, D7 y apartado 7).

## Proyecto de control presupuestario y de gestión de Coureval

### De qué se parte

De las 22 tablas corregidas (`data/processed/<tabla>_corregido.parquet`) y del Calendario (`calendario.parquet`, una
fila por día del 01/01/2023 al 31/12/2026, con `mes_cerrado`), siguiendo el diseño aprobado en
`docs/modelo/modelo-datos.md`. No hay integración previa (diseño §7).

Las tablas de entrada no se modifican. Cada tabla nueva se guarda aparte en `data/processed/`, con el nombre que lleva
en el modelo. La fecha de referencia es el 31/10/2026 (reglas de negocio §5, «Fechas»).

**Qué cruces hace esta fase.** Los que dejan una tabla o una columna que el análisis lee: el 1 (la dimensión de
proyecto), el 2 y el 3 (la clase D16 y la fecha de pedido de cada partida) y del 4 al 7 (la tabla de real y
presupuesto). Los cruces 8 a 23 calculan respuestas (consumos y energía frente a su partida, el reparto, el coste por
tonelada, los cuadres del inmovilizado y de la amortización, la conciliación, la previsión a terminación, el
disponible, la fotovoltaica): los hace el análisis de cada pregunta, en el tramo 4, con los mismos controles. El
diseño §7 decía que todos los hacía la transformación; esta separación es la única decisión nueva de este fichero. La
aprobó la dirección financiera el 27/11/2026, con el fichero.

### 1. Las siete dimensiones (una fila por entidad)

Nuevas tablas, una por dimensión del diseño §3. Cada una con las filas y las columnas de su tabla corregida, más las
columnas nuevas que se dicen.

- **`dim_centro_coste.parquet`**, de `centros_coste`, 10 filas.
  - `clase_centro`: `principal`, `auxiliar` o `division_solar` (reglas de negocio §3). Sale de `nodo_jerarquia`: los de
    `Coureval/planta/produccion` son principales; los de `Coureval/planta/servicios`, auxiliares; los de
    `Coureval/solar/…`, de la división solar (diseño §3).
  - `medida_actividad`: la medida de D4 de cada centro. `toneladas_tratadas` del propio centro en trituración, molienda
    y flotación; `toneladas_concentrado` en expedición; `toneladas_tratadas` de trituración en los cuatro auxiliares.
    Vacía en los dos de la división solar, que no se flexibilizan (reglas D4).
- **`dim_cuenta.parquet`**, de `cuentas`, 20 filas.
  - `flexibiliza`: verdadero en las cuentas de gasto de comportamiento variable y en la 628, energía de los suministros
    (reglas D4, punto 1). Falso en las demás.
- **`dim_proyecto.parquet`**: los 583 elementos de `elementos_pep` con los atributos de su proyecto de `proyectos`
  (cruce 1). La clave es `elemento_pep`. `importe_aprobado` es del proyecto: se repite en cada elemento y nunca se suma
  por elementos (diseño §3).
- **`dim_activo.parquet`**, **`dim_proveedor.parquet`**, **`dim_cliente.parquet`** y **`dim_comercial.parquet`**: su
  tabla corregida, sin columnas nuevas.

Comprobación: las filas de cada dimensión son las de su tabla y su clave no se repite. Medido por el equipo de análisis con el
intérprete del caso el 27/11/2026: clases de centro, 4 principales (TRIT, MOLI, FLOT y EXPE), 4 auxiliares (MANT, ENER,
LABO y ADMI) y 2 de la división solar (MONT y GGSO); `flexibiliza` verdadero en 4 cuentas, la 602, la 607, la 624 y la
628; `dim_proyecto`, 583 filas, ningún elemento sin proyecto.

### 2. Las tablas de hechos y su mes (una fila por hecho tal como entra)

Granularidad: se mantiene. Cada tabla de hechos del diseño §3 se guarda con su nombre del modelo y una columna `mes`,
el primer día del mes con que se une al Calendario (diseño §6):

- `hechos_partidas`, de `extracto_sap`: `mes` de `fecha_contabilizacion`.
- `hechos_presupuesto`, `hechos_presupuesto_mantenimiento` y `hechos_mayor`: `mes` formado con `ejercicio` y `periodo`,
  que se conservan como texto.
- `hechos_pedidos`: `mes` de `fecha_recepcion`, porque el real nace con la entrada (reglas de negocio §5, D2). Queda vacío en los
  73 pedidos sin recibir.
- `hechos_actividad`, `hechos_consumos`, `hechos_energia`, `claves_reparto` y `hechos_balance_inmovilizado`: `mes` es su
  `periodo`.
- `hechos_sucesos_mantenimiento`: `mes` de `fecha_inicio`, sin la hora.
- `hechos_obras`: `mes` de `fecha_fin`; vacío en las 13 obras sin terminar (reglas de negocio §5).
- `hechos_flujos_proyecto`: sin `mes`. Sus años 0 a 10 no se unen al Calendario (diseño §6).
- La amortización se parte en dos (diseño, decisión 1): `hechos_amortizacion_contable`, las filas del área 1, con `mes`;
  `hechos_amortizacion_fiscal`, las del área 15, con `anio`, el año cerrado. `acumulada` es un saldo: no se suma entre
  meses ni entre años (diseño §3).

Comprobación: cada tabla tiene las filas de su origen y sus importes suman lo mismo. Medido por el equipo de análisis el 27/11/2026:
el área 1 tiene 1.844 filas y 9.776.298,67 € de dotación; el área 15, 134 filas y 7.061.037,52 €; juntas, las 1.978
filas y los 16.837.336,19 € de la corrección.

### 3. La clase D16 y el pedido avisado (columnas de pedidos y partidas)

Los cruces 2 y 3 dejan tres columnas. No cambian ninguna fila.

- En `hechos_pedidos`:
  - `clase_d16`: `correctivo` si el pedido va ligado a una parada de tipo avería; `preventivo` si va ligado a una de
    tipo mantenimiento; `resto` en todo lo demás, sin suceso o con una parada de otro tipo (reglas D16).
  - `avisado`: verdadero si `fecha_pedido` es anterior al primer día del mes de `fecha_recepcion` (reglas D17). Queda
    vacío en los 73 pedidos sin recibir, que todavía no tienen mes de entrada.
- En `hechos_partidas`, para las partidas con pedido: `fecha_pedido`, `clase_d16` y `avisado`, los de su pedido (cruce
  3). Quedan vacíos en las 6.358 partidas sin pedido: gastos de contrato y apuntes de otro origen, que no entran en la
  parte avisada (reglas D17).

Comprobación: ninguna partida ni ningún pedido gana o pierde filas; las partidas suman 66.245.899,53 €. Medido por
el equipo de análisis el 27/11/2026:

- pedidos por clase: correctivo 312, preventivo 223 y resto 4.247;
- pedidos avisados: 2.826; sin avisar, 1.883; sin recibir, 73;
- partidas de la 602 de mantenimiento por clase: correctivo 312 partidas y 2.742.462,51 €; preventivo 223 y
  2.007.973,16 €; resto 2.712 y 1.478.303,21 €. Ninguna partida de esa cuenta y ese centro va sin pedido.

### 4. Real y presupuesto (una fila por centro, cuenta y mes)

Nueva tabla, `real_presupuesto_mes.parquet`, del cruce 4 con los cruces 5, 6 y 7. Es la base de las preguntas 1 a 5.
Entran todas las combinaciones de centro, cuenta y mes que tienen presupuesto o real, de enero de 2023 a diciembre de
2026, por los dos lados (diseño §8, cruce 4).

- `centro_coste`, `cuenta` y `mes`: identifican la fila.
- `presupuesto`: la suma del presupuesto de ese centro, cuenta y mes. Queda vacío cuando no hay fila de presupuesto: es
  el gasto sin presupuesto de D10, que no es un presupuesto de cero. Una fila de presupuesto a cero se queda con su cero.
- `real`: la suma de las partidas de gasto con centro de ese centro, cuenta y mes (reglas de negocio §5 y §6). En un mes cerrado
  sin partidas vale cero; en noviembre y diciembre de 2026 queda vacío, porque no tienen real (reglas de negocio §5).
- `mes_cerrado`: del Calendario (D8).
- `clase_centro` y `medida_actividad`, de `dim_centro_coste`; `naturaleza`, `comportamiento` y `flexibiliza`, de
  `dim_cuenta` (cruces 5 y 6).
- `toneladas_reales`: la cantidad de la medida de actividad del centro ese mes, de `hechos_actividad` (cruce 7). Vacía
  en los centros de la división solar y en los meses sin cerrar.
- `toneladas_presupuestadas`: la actividad presupuestada de D4, punto 3, calculada con los datos y todos sus
  decimales, sin ninguna cifra escrita a mano (reglas de negocio 1.12):
  - el peso de agosto = presupuesto de la cuenta 628 de los ocho centros de la planta en agosto ÷ el de un mes normal;
  - el rendimiento de molienda, flotación y expedición = sus toneladas reales de 2023 a 2025 ÷ las de trituración;
  - un mes normal = toneladas del año ÷ (11 + peso de agosto); agosto = un mes normal × peso de agosto.

  Redondeado para leerlo: en trituración y en los auxiliares, unas 102.302 t en un mes normal y 74.680 en agosto
  (1,2 millones al año, agosto al 73,00 %); en molienda, 95.253 y 69.535; en flotación, 89.016 y 64.981; en
  expedición, 1.497 t de concentrado y 1.093. Vacía en la división solar. Es un nivel: no se suma entre centros.

Las toneladas y los importes de una fila no se suman entre filas de centros distintos: la misma tonelada de trituración
está en la fila de trituración y en la de cada auxiliar.

Comprobación: el presupuesto y el real de esta tabla son los de sus tablas de origen. Medido por el equipo de análisis el 27/11/2026:

- 2.336 filas: 2.189 con presupuesto y real, 103 solo con presupuesto (96 de noviembre y diciembre de 2026, 7 de meses
  cerrados) y 44 solo con real;
- 2.240 filas de meses cerrados y 96 de meses sin cerrar;
- presupuesto, 71.965.509,65 €, el de `hechos_presupuesto`;
- real, 67.993.228,88 €, la suma de las 7.380 partidas de gasto con centro.

### 5. Registro de exclusiones

No crea ningún dataset de análisis. Deja en el informe de la transformación una tabla con una fila por cada clase que
sale de algún cálculo (reglas de negocio §7, «Población del análisis»), con registros e importe sacados del código. Son las del
registro del diseño (EX-01 a EX-10):

- partidas fuera de enero de 2023 a octubre de 2026;
- el presupuesto de noviembre y diciembre de 2026, que sale de la desviación y entra en el cierre previsto, salvo el de
  la amortización (681): esos dos meses de amortización salen del registro de activos (reglas de negocio 1.22);
- las partidas sin centro o de una cuenta que no es de gasto, que van a su propio cálculo;
- las partidas de gasto sin presupuesto ese año (D10);
- los centros que no son principales, en el coste por tonelada;
- los meses de un centro principal sin toneladas;
- las obras sin terminar;
- las partidas de liquidación con elemento, en el real de un elemento;
- los elementos de las obras solares, en la previsión a terminación;
- los pares de activo y mes sin el activo vivo a fin de mes.

Al lado de cada clase, si se puede recuperar, como lo dice el diseño.

### Lo que los pasos siguientes necesitan

- **Análisis (tramo 4):** las tablas de este fichero, con los cruces 8 a 23 hechos en cada pregunta.
- **Power BI:** las dimensiones, las tablas de hechos, `claves_reparto` y el Calendario, con las relaciones del diseño
  §4, de muchos a uno y en una dirección. `real_presupuesto_mes` es una tabla de análisis: si se carga, va sin relación
  con las de hechos para no abrir dos caminos.

### Lo que no se hace en esta fase

- No se calcula el presupuesto flexible ni ninguna desviación: es la pregunta 5.
- No se reparte el coste de los auxiliares ni se calcula el coste por tonelada: es la pregunta 6.
- No se calcula el cierre previsto de 2026 ni el presupuesto de 2027: son las preguntas 2 y 1.
- No se calcula el disponible, la previsión a terminación, el VAN ni el ahorro de la fotovoltaica: son las preguntas
  4, 7 y 8.
- No se cuadran el inmovilizado, la amortización ni la financiera con la analítica: son las preguntas 9 y 10 y D14.
- No se calcula el margen de las obras ni la cifra que mide valor.
- No se imputa ningún vacío. Los vacíos nuevos son los de esta página: el `mes` de los pedidos sin recibir y de las
  obras sin terminar; `avisado` sin recibir; las columnas de pedido de las partidas sin pedido; el presupuesto sin fila;
  el real y las toneladas de los meses sin cerrar; la medida y las toneladas de la división solar.

## Historial de cambios

| Versión | Fecha | Cambio | Quién |
|---|---|---|---|
| 0.1 | 27/11/2026 | primera versión, desde el diseño del modelo aprobado y las reglas 1.7 | equipo de análisis de datos, para aprobar |
| 1.0 | 27/11/2026 | aprobado entero, con los cruces 1 a 7 en la transformación y los 8 a 23 en el análisis | dirección financiera |
| 1.1 | 28/11/2026 | las toneladas presupuestadas de molienda y flotación, con su propio rendimiento (reglas de negocio 1.8, D4) | dirección financiera |
| 1.2 | 28/11/2026 | las toneladas presupuestadas se calculan con los datos y todos sus decimales; agosto al 73,00 %, sin la división solar (reglas de negocio 1.12); antes, cifras redondeadas escritas a mano y agosto al 73,09 % | dirección financiera |
| 1.3 | 30/11/2026 | el registro de exclusiones dice que el presupuesto de la amortización (681) de noviembre y diciembre no entra en el cierre previsto: va la del registro de activos (reglas de negocio 1.22). No cambia ninguna tabla | dirección financiera |
