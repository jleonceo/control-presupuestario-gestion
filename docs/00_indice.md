---
codigo: CV-CG-00
titulo: "Índice de la documentación del proyecto: qué documento contesta cada cosa y en qué orden se lee"
version: "1.14"
fecha: 2026-12-11
estado: vigente; se añade una fila con cada documento nuevo
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Índice de la documentación del proyecto

**En resumen.** La documentación del proyecto de control presupuestario y de gestión de Coureval se lee de lo general
a lo concreto: primero cómo se ha preparado y qué pide la dirección, después la empresa y sus normas, luego las reglas
y los datos. Cada documento lleva su código, su versión y su historial de cambios, como pide la ISO 9001 en su
apartado 7.5.

## 1. El orden de lectura de los documentos

| Orden | Código | Documento | Versión | Qué contesta |
|---:|---|---|---|---|
| 1 | CV-CG-01 | [Cómo se ha preparado el caso](empresa/01_como_se_ha_preparado_el_caso.md) | 1.17 | qué se ha hecho, dónde está cada parte y qué queda abierto |
| 2 | — | [Briefing](negocio/00_briefing.md) | aprobado | lo que pide la dirección financiera: problema, objetivos, once preguntas, alcance y entregables |
| 3 | CV-CG-10 | [Ficha del caso](negocio/01_ficha_del_caso.md) | 1.16 | el problema aprobado, dónde está la empresa, las palancas, los indicadores y la cifra que mide valor |
| 4 | CV-CG-02 | [Estudio previo](empresa/02_estudio_previo.md) | 1.3 | quién encarga, qué decide con el resultado, cómo gana dinero cada negocio y qué hipótesis se contrastan |
| 5 | CV-CG-03 | [El sector](empresa/03_el_sector.md) | 1.1 | cómo funcionan una concentradora de cobre y una instaladora de autoconsumo, con sus cifras de referencia |
| 6 | CV-CG-04 | [Marco normativo y encaje](empresa/04_marco_normativo.md) | 1.5 | qué parte de cada pregunta rige una norma, qué parte decide la empresa y qué parte es trabajo de datos |
| 7 | CV-CG-05 | [Políticas y puntos de corte](empresa/05_politicas_y_puntos_de_corte.md) | 1.4 | el calendario de cierre, quién aprueba qué y a partir de qué cifra algo se explica, se avisa o se para |
| 8 | CV-CG-11 | [Reglas de negocio](negocio/reglas-negocio.md) | 1.25 | qué significa cada término y las diecisiete decisiones del control de gestión |
| 9 | CV-CG-13 | [Registro de decisiones](negocio/registro-de-decisiones.md) | 1.21 | qué decidió la dirección, cuándo y dónde quedó escrito |
| 10 | CV-CG-12 | [Datos necesarios](fuentes/02_datos_necesarios.md) | 1.4 | qué tablas entrega el ERP, para qué pregunta sirve cada una y qué no dejan saber |
| 11 | — | [Diccionario de datos del origen](fuentes/diccionario-datos-origen.md) | 27/11/2026 | qué contiene cada columna de las 22 tablas y dónde contradice al diccionario de la empresa |
| 12 | — | [Modelo de datos](modelo/modelo-datos.md) | aprobado | qué es una fila en cada tabla, cómo se relacionan, el calendario y el orden de los cruces |
| 13 | — | [Registro de transformaciones](modelo/registro-transformaciones.md) | vivo | qué se cambió en los datos, por qué y cómo deshacerlo |
| 14 | — | [Cuestiones pendientes](negocio/cuestiones-pendientes.md) | vivo | qué criterio de negocio faltaba, qué se decidió y dónde quedó |
| 15 | CV-CG-14 | [Reglas de transformación](negocio/reglas-transformacion.md) | 1.3 | qué se calcula en cada tabla antes del análisis, qué cruces se hacen y qué queda fuera |
| 16 | — | [Planteamientos](metodo/04_planteamientos.md) | aprobado | qué se calcula en cada pregunta, sobre qué filas, contra qué se compara y qué caso tiene que fallar |
| 17 | — | [Diccionario de medidas](modelo/diccionario-medidas.md) | 11/12/2026 | las medidas de Power BI, una por una, con su regla y la cifra de Python con la que cuadran |

## 2. La documentación de gobierno

Estos cuatro documentos dicen quién responde de los datos, qué papel tiene la IA, qué se haría con los datos de
personas y qué registros pide la ISO. No hacen falta para seguir el análisis: se consultan cuando surge una de esas
preguntas.

| Orden | Código | Documento | Versión | Qué contesta |
|---:|---|---|---|---|
| 1 | CV-CG-06 | [Gobernanza del dato](empresa/06_gobernanza_del_dato.md) | 1.4 | quién responde de cada dato y qué contrato hay entre quien lo entrega y quien lo usa |
| 2 | CV-CG-07 | [Gobernanza de la IA](empresa/07_gobernanza_de_la_ia.md) | 1.1 | qué IA se usa, su clasificación según el Reglamento europeo y qué decide siempre una persona |
| 3 | CV-CG-08 | [Protección de datos](empresa/08_proteccion_de_datos.md) | 1.1 | qué columnas tocarían a una persona si los datos fueran reales y qué se haría con ellas |
| 4 | CV-CG-09 | [Sistema de gestión ISO](empresa/09_sistema_de_gestion_iso.md) | 1.1 | qué piden la ISO 9001 y la ISO 14001 al proceso y qué registros deja cada mes |

## 3. Los informes del proyecto

| Paso | Informe | Qué contesta |
|---|---|---|
| reconocimiento de los datos | [cuaderno del reconocimiento](../informes/reconocimiento/reconocimiento_de_los_datos.ipynb) | si cada pregunta tiene datos suficientes y qué hay que preparar antes de analizar |
| plan de calidad | [plan de calidad](../informes/plan_calidad_datos.md) | qué se comprueba en los datos, con qué valores y sobre qué columnas |
| calidad | [diagnóstico de calidad](../informes/calidad-datos.md) | qué problemas tienen los datos y qué se puede hacer con cada uno |
| corrección | [informe de la corrección](../informes/correccion-datos.md) | qué se corrigió y qué se dejó sin cambios, con su motivo |
| diseño del modelo | [comprobación del modelo](../informes/modelado-datos.md) | si los datos cumplen lo que afirma el diseño del modelo |
| transformación | [informe de la transformación](../informes/transformacion-datos.md) | qué tablas de análisis se construyeron, con qué cruces y qué controles pasan |
| análisis exploratorio | [exploratorio del real y el presupuesto](../informes/analisis-exploratorio__real_presupuesto_mes.html) | cómo se reparte el gasto, qué ritmo tienen los meses y qué desviaciones pasan el umbral |
| indicadores | [indicadores y análisis](../informes/indicadores.md) | la respuesta a las once preguntas y la cifra que mide valor, con su segunda vía |
| Power BI | [medidas de Power BI](../informes/medidas_power_bi.md) | cómo se rehacen en Power BI las cifras de Python y con qué diferencia |
| informe ejecutivo | [informe ejecutivo](../informes/informe_ejecutivo.html) ([PDF](../informes/informe_ejecutivo.pdf)) | qué se pide aprobar al equipo directivo, en dos páginas y un anexo |
| informe final | [informe final](../informes/informe_final.html) | la respuesta a cada pregunta para la dirección financiera, sus límites y siete decisiones |

## 4. Lo que se añade al avanzar

Cada documento nuevo entra en este índice al crearse, con su fila en el orden de lectura.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión: catorce documentos y el reconocimiento de los datos |
| 1.1 | 27/11/2026 | los documentos y los informes del paso 3 (diccionario, calidad, corrección y modelo); versiones al día |
| 1.2 | 27/11/2026 | las reglas de transformación (CV-CG-14); versiones al día |
| 1.3 | 28/11/2026 | versiones al día tras las toneladas de molienda y flotación |
| 1.4 | 28/11/2026 | versiones al día tras el perfil mensual de D7 |
| 1.5 | 28/11/2026 | la ficha, con la situación corregida |
| 1.6 | 28/11/2026 | versiones al día tras la cifra que mide valor (D17) |
| 1.7 | 28/11/2026 | versiones al día tras F o D en toda comparación y la desviación global |
| 1.8 | 28/11/2026 | versiones al día tras el redondeo y los decimales |
| 1.9 | 28/11/2026 | versiones al día tras la desviación estructural (CP-013) |
| 1.10 | 28/11/2026 | los planteamientos, el diccionario de medidas y los informes del análisis, de la transformación a los dos informes |
| 1.11 | 30/11/2026 | la documentación de gobierno, en un apartado propio después del orden de lectura; versiones al día tras las reglas 1.22 |
| 1.12 | 30/11/2026 | versiones al día tras las reglas 1.23 y las decisiones 47 y 48 |
| 1.13 | 05/12/2026 | versiones al día tras las reglas 1.24 y las decisiones 49 a 52 |
| 1.14 | 11/12/2026 | versiones al día tras las reglas 1.25 y la decisión 53 |
