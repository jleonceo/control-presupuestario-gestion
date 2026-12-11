English version: [README.en.md](README.en.md)

# Control presupuestario y de gestión de un grupo industrial (Coureval, 2023-2026)

Control presupuestario y de gestión de Coureval, un grupo industrial ficticio con una planta concentradora de cobre y
una división solar. Los datos simulan la información que sale de SAP: 22 tablas de enero de 2023 a octubre de 2026.

Con el cierre de octubre de 2026, el proyecto contesta las once preguntas de la dirección financiera. La planta cerrará
2026 en 17.428.787 € y hay que presupuestar 17.230.580 € para 2027. La ampliación de la flotación acabará 350.000 € por
encima de lo aprobado si se confirma un pedido de 700.000 € que sigue sin recibir.

Cada cifra la calcula Python por dos caminos. Power BI la rehace con sus propias medidas y Access repite la pregunta 3.

La amortización de 2027 de la ampliación sigue sin decidir.

[![CI](https://github.com/jleonceo/control-presupuestario-gestion/actions/workflows/ci.yml/badge.svg)](https://github.com/jleonceo/control-presupuestario-gestion/actions/workflows/ci.yml)

![Página «Resumen del mes» del Power BI: cierre previsto de 2026, desviación acumulada, disponible de los diez centros y real menos presupuesto de cada mes de 2026](powerbi/capturas/01_resumen_del_mes.png)

Informes: [informe final](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html) ·
[informe ejecutivo](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.html)
([PDF](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.pdf))

## Las once preguntas y su respuesta

La dirección financiera de Coureval pidió contestar once preguntas con el cierre de octubre de 2026. Cada respuesta
enlaza con la página del informe final que la explica. La respuesta completa, con su recomendación, está en el anexo A
del [informe final](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p16).

| Pregunta | Respuesta |
|---|---|
| 1. ¿Cuánto hay que presupuestar en 2027? | [17.230.580 € para la planta](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p9) |
| 2. ¿En cuánto cerrará 2026 cada centro? | [17.428.787 € en la planta](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p6) |
| 3. ¿Qué pedidos llevan más de seis meses abiertos? ¿Qué gasto no tiene presupuesto? | [26 pedidos con 962.471 €](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p5); 120.245 € de gasto sin presupuesto |
| 4. ¿Cuánto disponible le queda a cada centro? | [3.083.308 € del presupuesto del año](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p16) en los diez centros; mantenimiento, en −101.015 €. Noviembre y diciembre tienen 3.157.931 € presupuestados: si se gastan enteros y llegan todos los pedidos abiertos, faltarán 74.622 € |
| 5. ¿Qué desviaciones pasan del umbral y por qué? | [297 de 2.189 combinaciones de centro, cuenta y mes](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p8); 96 son desfavorables |
| 6. ¿Cuánto cuesta la tonelada en cada centro principal? | [2,6182 € en trituración y 6,3401 € en molienda](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p10), de enero a octubre de 2026 |
| 7. ¿Qué proyecto acabará por encima de lo aprobado? | [La ampliación del área de flotación, con 350.000 € de más](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p2) |
| 8. ¿Merece la pena la inversión propuesta? | [Valor actual neto de 324.173 € al 8,20 %; tasa interna de rentabilidad del 12,0 %](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p11). Baja a −151.044 € si la inversión cuesta un 14,6 % más y ahorra un 10 % menos a la vez |
| 9. ¿Cuadra el registro de activos con el balance? | [Cuadra al céntimo los 46 meses](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p12). Falta en los dos una bomba de 85.000 € que la contabilidad cargó a reparaciones |
| 10. ¿Cuánto separa la amortización contable de la fiscal? | [380.272 € de 2023 a 2025](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p12): la fiscal es menor y la base del impuesto sube. Da un activo por impuesto diferido, sin importe porque los datos no traen el tipo |
| 11. ¿Qué margen deja cada obra solar y cuántas horas de más lleva? | [Margen directo del 48,4 %; 320 de 558 obras con más de un 10 % de horas de más](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p13) |

La planta son los ocho centros de la concentradora: cuatro principales (trituración, molienda, flotación y
expedición) y cuatro auxiliares (mantenimiento, energía y servicios, laboratorio y administración). Los diez centros
suman además los dos de la división solar.

## Los informes

- **Informe final** ([abrir](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html),
  [`informes/informe_final.html`](informes/informe_final.html)): quince páginas y un anexo para la dirección financiera,
  ordenadas por resultados, con siete límites y siete decisiones. Las cifras de sus gráficos están en
  [`informes/informe_final_graficos.csv`](informes/informe_final_graficos.csv).
- **Informe ejecutivo** ([abrir](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.html),
  [`informes/informe_ejecutivo.html`](informes/informe_ejecutivo.html), [PDF](informes/informe_ejecutivo.pdf)): dos
  páginas y un anexo para el equipo directivo, con lo que se pide aprobar y el dinero en juego.
- **Los informes de cada paso**, en [`informes/`](informes/): calidad de los datos, corrección, comprobación del modelo,
  transformación, análisis exploratorio e indicadores. Cada uno deja un JSON con todas sus cifras y un Markdown o un
  HTML generado de ese mismo JSON.

## Cómo se ejecuta

Hace falta conda y el entorno de [`environment.yml`](environment.yml). Con una consola bash (en Windows, Git Bash):

```bash
git clone https://github.com/jleonceo/control-presupuestario-gestion.git && cd control-presupuestario-gestion
conda env create -f environment.yml && conda activate control_presupuestario
for s in scripts/0[1-7]_*.py scripts/10_*.py; do PYTHONUTF8=1 python -W error "$s" || break; done
```

El último comando rehace, desde los datos de entrada de [`data/raw/`](data/raw/), las tablas de
[`data/processed/`](data/processed/), los informes de cada paso, los indicadores y el informe final. En el equipo donde
se preparó tardó 39 segundos. Los dos pasos que faltan en la cadena dependen de Windows: el `08` necesita el motor de Access de 32 bits
y el `09` imprime el PDF del informe ejecutivo con Microsoft Edge (ver [Las herramientas](#las-herramientas)).

Los datos son pequeños: la tabla más grande, el extracto de SAP, tiene 11.067 líneas. El script `03` revisa una a una
las 370.226 celdas de las 22 tablas. En dos ejecuciones tardó entre 2,1 y 3,3 segundos, es decir, de 6 a 9
microsegundos por celda. Ese tiempo crece en proporción a las celdas: un extracto de un millón de líneas tardaría unos
2 o 3 minutos en corregirse. Es una estimación, no se ha probado. Con datos de ese tamaño, las tres funciones que
recorren las celdas una a una (`censar_formato`, `celdas_distintas` y `buscar_datos_personales`) tendrían que pasar a
trabajar por columnas.

## Los datos

Los datos son sintéticos: describen una empresa ficticia, Coureval, un grupo industrial con una planta concentradora
de cobre y una división que monta instalaciones solares de autoconsumo. No hay datos de personas: clientes,
proveedores y comerciales van con un código. Simulan la información que sale de SAP: cada tabla imita la estructura de
sus campos según su documentación pública. El diccionario da, columna a columna, el campo de SAP equivalente.

- [`data/raw/`](data/raw/): los datos de entrada tal como los entrega el ERP, 22 tablas en CSV de enero de 2023 a
  octubre de 2026, con su diccionario ([`diccionario.md`](data/raw/diccionario.md)), las filas y la huella SHA-256 de
  cada tabla ([`manifest.json`](data/raw/manifest.json)), el `schema.ini` que las declara para Access y una copia de
  cada tabla en `.xlsx` para consultarla. Cómo se cargan está en su [`README.md`](data/raw/README.md). No se modifican.
- [`data/processed/`](data/processed/): las 46 tablas en Parquet que dejan los scripts: las corregidas, las
  dimensiones, las tablas de hechos y la tabla de trabajo del análisis (`real_presupuesto_mes`, una fila por centro,
  cuenta y mes).

## Las herramientas

**Python** hace la cadena entera, en scripts numerados en el orden del proceso. La cabecera de cada uno dice qué lee,
qué deja, de qué paso anterior depende y cuándo para.

| Script | Qué hace |
|---|---|
| [`01_diccionario_datos.py`](scripts/01_diccionario_datos.py) | perfila cada columna de las 22 tablas y la compara con el diccionario de la empresa |
| [`02_calidad_datos.py`](scripts/02_calidad_datos.py) | diagnostica la calidad de los datos sin corregir nada |
| [`03_correccion_datos.py`](scripts/03_correccion_datos.py) | aplica las dos correcciones aprobadas y valida cada tabla antes de guardarla |
| [`04_modelado_datos.py`](scripts/04_modelado_datos.py) | comprueba lo que afirma el diseño del modelo de datos y construye el calendario |
| [`05_transformacion_datos.py`](scripts/05_transformacion_datos.py) | construye las dimensiones, las tablas de hechos y la tabla de real y presupuesto por centro, cuenta y mes |
| [`06_analisis_exploratorio.py`](scripts/06_analisis_exploratorio.py) | describe el real frente al presupuesto: reparto, ritmo de los meses y desviaciones |
| [`07_indicadores.py`](scripts/07_indicadores.py) | contesta las once preguntas y la cifra que mide valor, cada cifra por dos caminos |
| [`08_access_pregunta3.ps1`](scripts/08_access_pregunta3.ps1) | crea la base de Access de la pregunta 3 y exporta sus consultas (PowerShell) |
| [`09_informe_ejecutivo.py`](scripts/09_informe_ejecutivo.py) | monta el informe ejecutivo en HTML y lo imprime a PDF |
| [`10_informe_final.py`](scripts/10_informe_final.py) | monta el informe final en HTML y el CSV de sus gráficos |

Las piezas comunes de los informes (gráficos en SVG, montaje de páginas, hoja de estilos y el banco que comprueba un
HTML contra las reglas de forma) están en [`assets/`](assets/), con las [reglas de salida](assets/reglas_de_salida.md)
y los patrones de cada informe.

**Power Query y Power BI.** El modelo semántico de [`powerbi/control_presupuestario.pbip`](powerbi/control_presupuestario.pbip) carga
con Power Query las tablas de `data/processed/` y los JSON de control de `informes/`: 30 tablas, 47 relaciones y 126
medidas DAX. Las 79 de las once preguntas rehacen las cifras de Python
([`informes/medidas_power_bi.md`](informes/medidas_power_bi.md)) y cuadran con `informes/indicadores.json` en las
tablas `comprobaciones` y `control_python`. Las 28 del cuadro de mando se cuadraron con pandas sobre `data/processed/`. Otras 18 escriben
los títulos y las notas de las páginas.
El informe tiene cinco páginas, con el cierre de octubre de 2026 y segmentadores de año y de centro de coste:

| Página | Qué responde | Qué enseña |
|---|---|---|
| [1. Resumen del mes](powerbi/capturas/01_resumen_del_mes.png) | La desviación de cada mes y el cierre previsto (pregunta 2) | La planta cerrará 2026 en 17.428.787 €. De enero a octubre gasta 261.343 € menos de lo presupuestado y queda por debajo en seis de los diez meses cerrados. |
| [2. Disponible por centro](powerbi/capturas/02_disponible_por_centro.png) | Lo que le queda a cada centro (pregunta 4) | Quedan 3.083.308 € del presupuesto del año en los diez centros, para pagar noviembre y diciembre. Mantenimiento es el único en negativo, −101.015 €. |
| [3. Desviaciones](powerbi/capturas/03_desviaciones.png) | Las que pasan el umbral por centro, cuenta y mes (pregunta 5) | En 2026 pasan a la vez del 5 % y de 5.000 € 84 desviaciones: 27 desfavorables y 57 favorables. |
| [4. Pedidos y proyectos](powerbi/capturas/04_pedidos_y_proyectos.png) | Los pedidos de más de seis meses (pregunta 3) y los proyectos de inversión (pregunta 7) | 26 pedidos con 962.471 € comprometidos, el 82,58 % del comprometido de todos los pedidos abiertos. La ampliación de la flotación acabará 350.000 € por encima de lo aprobado, un 14,6 % más. Depende de un pedido de 700.000 € sin recibir. |
| [5. Coste y cuadres](powerbi/capturas/05_coste_y_cuadres.png) | El coste por tonelada de cada mes (pregunta 6) y el cuadre del inmovilizado (pregunta 9) | El registro de activos cuadra con el balance los 46 meses. Agosto es el mes más caro por tonelada en trituración, molienda y expedición, cuando se trató entre un 32 % y un 42 % menos. |

Colores: naranja para lo desfavorable, el sobrecoste y el disponible negativo; azul para lo favorable y la previsión
de los proyectos; ámbar para el disponible por debajo del 5 % del anual; gris para lo aprobado y los centros sin aviso.

Para abrirlo:

1. Abrir `powerbi/control_presupuestario.pbip` con Power BI Desktop.
2. En **Transformar datos**, **Editar parámetros**, poner en `CarpetaDatos` la ruta completa de la carpeta del
   repositorio en el equipo, terminada en barra invertida. El valor que trae, `<carpeta del repositorio>\`, es solo un
   ejemplo.
3. **Aplicar cambios** y **Actualizar**. El modelo se publica sin la caché de datos, así que la primera carga lee todas
   las tablas.

Las medidas, una a una, están en el [diccionario de medidas](docs/modelo/diccionario-medidas.md).

El modelo sirve para cualquier cierre: ninguna medida lleva la fecha escrita. La medida «Mes de cierre» toma del
calendario el último mes cerrado, que marca Python. De ella salen las fechas de las demás. Con el cierre puesto en
septiembre de 2026, siete medidas dan lo mismo que Python para ese mes
([`tests/probar_powerbi_otro_cierre.py`](tests/probar_powerbi_otro_cierre.py)). En Python, el cierre se fija en la
cabecera de los scripts 04, 05 y 07. Los títulos y las notas de las cinco páginas también salen del cierre: con
septiembre, el de la primera página dice «La planta gasta 187.615 € menos de lo presupuestado de enero a septiembre de
2026». Ningún texto de las páginas lleva escrito un mes, un año ni una cifra del cierre
([`tests/probar_powerbi_textos.py`](tests/probar_powerbi_textos.py)).

**Access.** La base de la pregunta 3 vincula los CSV de `data/raw/` y repite en SQL de Access el cálculo de los pedidos
antiguos y del gasto sin presupuesto. Sus dos salidas están en [`access/salidas/`](access/salidas/). La base no se
publica porque guarda la ruta de la carpeta de datos del equipo donde se crea; se regenera con el script `08`, como
explica [`access/README.md`](access/README.md).

## Estructura del repositorio

```
control-presupuestario-gestion/
├── data/
│   ├── raw/             los 22 CSV de entrada, su diccionario, su manifiesto y su copia en .xlsx
│   └── processed/       las 46 tablas en Parquet que dejan los scripts
├── scripts/             la cadena del 01 al 10
├── tests/               una prueba por script, con sus cifras de referencia
├── informes/            el informe final, el ejecutivo y los informes de cada paso
│   └── reconocimiento/  el cuaderno del primer reconocimiento de los datos
├── powerbi/             el modelo de Power BI en formato de proyecto (.pbip)
├── access/              las salidas de la base de Access de la pregunta 3
├── assets/              las piezas comunes de los informes y sus reglas de forma
├── docs/                la documentación del proyecto: negocio, empresa, fuentes, modelo y método
└── environment.yml      el entorno de conda
```

La documentación se lee en el orden de su índice, [`docs/00_indice.md`](docs/00_indice.md): primero cómo se ha
preparado el caso y qué pide la dirección, después la empresa y sus normas, luego las reglas y los datos. Lo
principal:

- [Briefing](docs/negocio/00_briefing.md) y [ficha del caso](docs/negocio/01_ficha_del_caso.md): el problema, las once
  preguntas y los indicadores.
- [Reglas de negocio](docs/negocio/reglas-negocio.md): qué significa cada término y las diecisiete decisiones de
  control de gestión, D1 a D17.
- [Cuestiones pendientes](docs/negocio/cuestiones-pendientes.md): cada criterio que faltaba (CP-001 a CP-014), qué se
  decidió y dónde quedó. La CP-014, la amortización de 2027 de la ampliación de la flotación, sigue abierta.
- [Modelo de datos](docs/modelo/modelo-datos.md) y [registro de transformaciones](docs/modelo/registro-transformaciones.md):
  qué es una fila en cada tabla, cómo se cruzan y qué se cambió en los datos.
- [Planteamientos](docs/metodo/04_planteamientos.md): qué se calcula en cada pregunta y qué caso tiene que fallar.

## Para revisar el código

Cada respuesta sale de un indicador de [`informes/indicadores.json`](informes/indicadores.json), que lleva el número de
su pregunta (P1 a P11), y de una función de [`scripts/07_indicadores.py`](scripts/07_indicadores.py). Los códigos D1 a
D17 son las decisiones de control de gestión numeradas en las [reglas de negocio](docs/negocio/reglas-negocio.md).
Las cifras de la tabla de las once preguntas se recalcularon además con pandas para este README, desde las tablas de
hechos de `data/processed/` y no desde la tabla de trabajo del análisis. Coinciden todas. La única excepción parcial
son las toneladas presupuestadas de noviembre y diciembre de 2026 que usa la pregunta 1, que salen de esa tabla de
trabajo.

| Pregunta | Indicador (`preguntas`, `cifras`) | Función |
|---|---|---|
| 1. Presupuesto de 2027 | P1 · presupuesto de 2027 de la planta | [`presupuesto_siguiente`](scripts/07_indicadores.py#L637) |
| 2. Cierre de 2026 | P2 · cierre previsto de 2026 de la planta | [`cierre_previsto`](scripts/07_indicadores.py#L539) |
| 3. Pedidos antiguos y gasto sin presupuesto | P3 · comprometido de los pedidos antiguos; gasto sin presupuesto en su centro y cuenta (D10) | [`pedidos_abiertos`](scripts/07_indicadores.py#L839), [`gasto_sin_presupuesto`](scripts/07_indicadores.py#L869) |
| 4. Disponible de cada centro | P4 · disponible de los diez centros | [`disponible_centros`](scripts/07_indicadores.py#L883) |
| 5. Desviaciones que pasan del umbral | P5 · filas que pasan el umbral de D1 | [`umbral_d1`](scripts/07_indicadores.py#L904) |
| 6. Coste por tonelada | P6 · tabla `anual` | [`coste_por_tonelada`](scripts/07_indicadores.py#L996) |
| 7. Proyecto por encima de lo aprobado | P7 · previsión a terminación de P2; tabla `proyectos` | [`prevision_proyectos`](scripts/07_indicadores.py#L1076) |
| 8. Inversión propuesta | P8 · valor actual neto al 8,20 %; tasa interna de rentabilidad | [`evaluar_inversion`](scripts/07_indicadores.py#L1115) |
| 9. Cuadre del inmovilizado | P9 · meses que cuadran al céntimo | [`cuadre_inmovilizado`](scripts/07_indicadores.py#L1201) |
| 10. Amortización contable y fiscal | P10 · ajuste del impuesto de 2023 a 2025 (fiscal − contable) | [`contable_fiscal_por_clase`](scripts/07_indicadores.py#L1306) |
| 11. Obras solares | P11 · margen directo sobre el importe; obras en revisión | [`obras_terminadas`](scripts/07_indicadores.py#L1322) |

## Las pruebas

Cada script tiene su prueba en [`tests/`](tests/), con casos pequeños escritos a mano que tienen que salir en rojo y,
con `--datos`, la comprobación de las salidas reales por otro camino. Se lanzan con `-W error`, que convierte cualquier
aviso en un fallo:

```bash
PYTHONUTF8=1 python -W error tests/probar_07_indicadores.py --datos
```

La integración continua ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) pasa en cada cambio las pruebas de los
scripts 01 a 07, 09 y 10. La prueba del `08` necesita Windows y el motor de Access, y se pasa en local.

## Repositorios relacionados

- [averias-discos-duros-ml](https://github.com/jleonceo/averias-discos-duros-ml): el coste por terabyte de cada modelo
  de disco y la lista mensual de discos que conviene revisar, con la misma cadena de scripts, pruebas e informes.
- [prevision-ventas-walmart-ml](https://github.com/jleonceo/prevision-ventas-walmart-ml): la previsión de la venta
  diaria por departamento y tienda, medida en un año reservado para la prueba final.

## Licencia

[MIT](LICENSE).
