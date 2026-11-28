---
titulo: Cómo se hace el informe final de un caso: estructura, formato y patrones para copiar
fecha_documento: 2026-10-04
dueno: equipo de análisis de datos
---

# Patrón del informe final

Es el informe del paso 6: contesta las preguntas del briefing para la Dirección. Lo que sigue es lo que funcionó
después de tres rondas de auditoría. Las reglas de forma están en `reglas_de_salida.md` y aquí no se
repiten: este documento dice **cómo se organiza** el informe y **qué patrones** se repiten página a página. En este
repositorio, el script que lo sigue es `scripts/10_informe_final.py`.

## 0 · Antes de escribir

Lo mismo que el informe ejecutivo (`07_patron_informe_ejecutivo.md`, §2), que se aprendió con su primer intento, y
lo que enseñaron los informes finales anteriores. La petición del informe empieza por aquí, no por el código ni
por las comprobaciones:
1. **El lector y lo que decide**: qué tiene que aprobar o elegir la Dirección al acabar el resumen.
2. **Lo que se recomienda** (D1 de `reglas_de_salida.md`): la lista de recomendaciones, cada una con lo observado y su
   cifra, la causa, la acción con quién y cuándo, y lo que supone, ordenadas por lo que hay en juego. Sale de las cifras
   del caso, nunca de fuera. Se escribe antes que las páginas, porque las páginas existen para sostenerla.
3. **El dinero y los límites que pesan** (D2): las cifras en euros que cambian la decisión y los límites que debilitan
   la conclusión; todas van al resumen. Si no hay cifra en euros, «no consta» y por qué.
4. **Los términos del lector** (D4): los fijados en el ejecutivo, los mismos y sin sinónimos, y para el método el
   término estándar que maneja el lector con su traducción la primera vez. Una sola definición por término. Los de
   cada caso salen de sus reglas vigentes, de su vocabulario y de su informe ejecutivo, nunca de la lista de otro caso.
5. **Los periodos, sin doble lectura** (ver §4).
6. **La lista de control** (`08_lista_de_control_informes.md`): se aplica entera antes de entregar.
7. **Lo que ya falló** en los informes anteriores: se repasa antes de empezar.
8. **El borrador de hallazgos** del caso: el informe parte de él. Cada hallazgo
   se contrasta otra vez, y los de una sola vía se cruzan antes de entrar.
9. **El texto, antes que el código.** Antes de escribir se abre el informe final modelo y el
   texto nuevo se compara con él página a página: se copia la forma, nunca las cifras ni las frases. El texto entero de cada página (título, cifras, análisis y siguiente paso) se
   escribe primero en un documento aparte, en `metodo/` del caso, sin script y sin topes de palabras ni de píxeles, con
   cada cifra medida. Lo lee la persona responsable. Solo con ese texto aprobado se escribe el script. Ninguna frase
   aprobada se recorta para que quepa: se parte la página o se cambia la maqueta.

## 1 · De dónde salen las cifras

- **El informe no calcula.** Lee los JSON que dejan los pasos de trabajo (en este caso, `informes/indicadores.json`)
  y la lista de la pregunta que la tenga. Ninguna cifra nueva.
- **Cada paso de trabajo deja su JSON**, con todas sus cifras, nombres claros, su unidad y su fecha de datos. El HTML,
  solo si el producto de ese paso es un informe, como el exploratorio; el modelo deja solo el JSON. Si hay HTML, sale de
  los mismos valores que el JSON.
- No se importa ningún script del caso: importarlo lo ejecuta entero. Solo las piezas (`informe.py`,
  `graficos.py`), que no ejecutan nada al importarse.
- **Todos los JSON que lee tienen que ser de la misma fecha de datos**, en la clave `fecha_datos` que deja cada paso
 ; si no coincide o falta, el script para.
- **Las frases que nombran un canal, un grupo o un sentido** («Comercial directo es el último») llevan delante un
  `exigir()` que comprueba que las cifras siguen diciendo eso. Si los datos cambian, el script para en vez de
  escribir una frase falsa. Con «cada año», lo comprueba año a año.
- **Al terminar**, Quien hace el informe compara cada cifra del informe con su JSON y pasa el banco (`banco/comprobar_informe.py`).

## 2 · El orden de las páginas

Regla S2, con el tope de D7: como mucho 15 páginas sin el anexo. Un informe final anterior tuvo 23 y
la auditoría propuso unas 14.

| Página | Ejemplo | Qué lleva |
|---|---|---|
| Resumen | «Ninguna nota mínima compensa: usar la nota para revisar primero» | abre con la recomendación y el dinero (D1, D2) en dos o tres líneas: qué pasa, por qué importa y qué hacer; de dos a cuatro cifras clave en euros o con lo que más pesa, sin repetir las del texto (D3); tabla `Pregunta · Respuesta · Qué se recomienda`, con el nombre corto de cada pregunta numerado. «Qué se recomienda» es una acción con verbo, no un tema («Fijar el objetivo de impago en el 12 %», no «Desde qué impago se parte») |
| Una por pregunta | «Margen por euro de cada canal»… (título con la conclusión: T1) | la pregunta entera bajo el título, solo en la primera página de la pregunta; de dos a cuatro cifras clave; dos o tres párrafos; uno o dos gráficos; a veces una tabla corta |
| Pregunta partida | una pregunta que no cabe en una página | antes de partir, quitar lo que sobra (D7); si aun así no cabe en 650 px, segunda página que dice «Pregunta N, sigue», nunca letra más pequeña (S3). Páginas que dicen casi lo mismo se juntan (en el 04: estabilidad y estado de cada índice; beneficio y otros márgenes; concentración y pérdida por tramo) |
| Límites | una sola página si cabe: «Lo que puede cambiar estas conclusiones» | solo los límites que cambian una decisión, con la tabla `Decisión a la que afecta · Límite`. Lo que no cambia ninguna decisión no va. Los límites que pesan ya están también en el resumen (D2) |
| Decisión | Decisiones propuestas | frase de entrada que dice qué tiene que aprobar la Dirección; tabla `Decisión · Quién · Plazo · Por qué`, en el orden de lo que hay en juego (D1): cada decisión, una propuesta entera con su verbo que se entienda leída sola; quién aprueba y quién lo hace; el plazo, cuándo toca si el caso lo dice, y «pendiente de X» si no consta; «Por qué», la cifra y la página que la sostienen. Cada decisión casa con una acción del ejecutivo. Si no cabe, se parte en dos páginas |
| Anexo | «Método, fuentes y datos personales» | lo que explica cómo se hizo (D6): las definiciones largas, el método de cada pregunta en una línea, la tabla `Cifra · Fichero de informes/ · Fecha de los datos` con el CSV de los gráficos (F1) y el apartado de datos personales (§4). No cuenta para el tope de páginas |

**El orden es el de la pirámide.** El resumen da el impacto de negocio, cada página de pregunta da una conclusión, y su
gráfico o su tabla, la prueba. Cada impacto del resumen sale de una página de pregunta.

**El panel de la izquierda** agrupa por pregunta: rótulo «Pregunta N» con la pregunta entera al pasar el ratón, y
debajo sus páginas con un rótulo corto de tema. Después, los rótulos de límites, decisión y anexo (`informe.py` lo hace
solo).

**El informe final va por resultados**.
En el sitio de las páginas de pregunta lleva una página por hallazgo, de tipo `resultado`: sin línea de pregunta bajo
el título y sin «Pregunta N, sigue». El panel lista cada página con su número y su rótulo corto («2. Qué ha
cambiado»), y solo el anexo va bajo su rótulo. Las filas «Una por pregunta» y «Pregunta partida» de la tabla de
arriba y el panel por preguntas quedan para los informes hechos de esa forma; un informe no mezcla las dos.

## 3 · Anatomía de una página de pregunta

En este orden, con los cuatro bloques de S4 y nada más:

1. **Título con la conclusión** (T1), frase corta sin dos puntos («El impago subió en 2022 y no ha bajado»). Leídos
   en fila, los títulos cuentan el informe. El panel lleva un rótulo corto con el tema.
2. **La pregunta entera** debajo, en negro, con sus palabras de la ficha, solo en la primera página de la pregunta;
   las siguientes, «Pregunta N, sigue» (D7; `informe.py` lo hace solo).
3. **Cifras clave**, de dos a cuatro. Etiqueta que dice qué se mide y se entiende sola, sin el resto de la página
   («Beneficio con punto de corte 2,3»); una idea por cifra, sin otra cifra escondida en el contexto. Contexto: solo el
   periodo o la comparación. Si varias cifras miden lo mismo para grupos distintos, la etiqueta común va una vez y el
   grupo en el contexto, no repetido en cada etiqueta. Un rango o una instrucción no es una cifra clave.
4. **Texto**: la primera frase dice lo que supone para decidir, no repite el título del gráfico ni las cifras clave
   (D3). Análisis en dos o tres frases cortas y próximo paso en imperativo. Sin método (D6): lo que explica cómo se calculó va al anexo.
   Las definiciones, en una línea. Ningún «mayor» o «peor» que los intervalos no sostengan (D5).
5. **Gráfico**: título que dice la conclusión sin repetir sus números (G1, D3), subtítulo con la medida estándar, la
   unidad y el periodo, y la fuente en su línea debajo, sin nombre de fichero (G2, F1). Color con significado fijo y
   referencias como línea rotulada (G3). Dos gráficos de la misma medida van en fila, a 500 px, con el subtítulo y la
   fuente una sola vez (`pg.fila()`), y con la misma escala (G8).
6. **Tabla**, si hace falta, de seis columnas como mucho, con su fuente debajo, en palabras del lector y con la fecha
   de los datos (F1). Una cifra que ya está en la tabla no se repite en el texto (D3).

### La página de resultado con `informe.py`

Es la del modelo aprobado y se monta así, en este orden:

1. **Título con el hallazgo** (T1), sin nada debajo.
2. **`apartado("Métricas clave")`** y, debajo, las cifras con su comparación: `tabla_con_grafico()` pone la tabla a la
   izquierda y el gráfico a la derecha, de 640 px como mucho. El resumen las lleva como cifras clave.
3. **Un gráfico por página de resultado.** Puede ir sin título, porque la conclusión ya está en el título de la página
   (G1, excepción del 10/11); su subtítulo con la medida y su fuente no cambian (G2).
4. **`apartado("Análisis ejecutivo", …)`**, en dos o tres frases cortas.
5. **`apartado("Próximo paso", …)`**, una orden en imperativo.

Lo que la pieza no resuelve sola: un título de página de dos líneas mide 35 px más de lo que estima la cuenta de alto,
así que la medida en el navegador sigue mandando (§7, punto 3); y `barra_divergente` a 480 px no deja sitio a la cifra
de una barra negativa larga, que pide 640.

## 4 · Patrones de redacción

Sacados de las auditorías 31a, 31b y de la tercera ronda:

- **El estilo del informe final, que manda sobre cualquier otra pauta de redacción**. Cada
  página lleva cuatro partes: titular con el hallazgo, métricas con su comparación, análisis en dos o tres frases
  cortas y próximo paso en imperativo. Voz activa y frases cortas. La conclusión se dice una vez, en el titular. El
  análisis no la repite. Ningún nombre puesto durante el análisis llega al lector: se dice quién es cada grupo con sus
  palabras. Sin calificar el método y sin cautelas repetidas: cada límite, una vez, en su página. Las pruebas de otras
  maneras de redactar, como la de frases largas enlazadas, no se aplican a este informe.
- **Tabla de términos en el script** (`TERMINOS`), según el lector (D4). Para cada término, cómo se dice la primera
  vez y cómo después. Para una dirección financiera, el término estándar con su traducción entre paréntesis la primera
  vez, por ejemplo «intervalo de confianza del 95 %» o «Gini (cuánto distingue la nota a los que pagan de los que no,
  de 0 a 1)». Para
  quien no maneja estadística, al revés: la traducción delante y el término entre paréntesis. Una tabla escrita
  para el dueño de una pyme («intervalo del 95 %» → «margen probable») **no vale** para una dirección
  financiera: produce rodeos que la dirección tacha.
- **Guardia de jerga** (`sin_jerga()`): al final, el script para si en el texto visible queda algún término de la
  lista `JERGA`: los nombres internos y de código que el lector nunca usa (`n =`, nombres de columna, de fichero,
  «cosecha», «indeterminado», «log-odds»), y los términos estándar que aparecen **sin su traducción la primera vez**.
  Nunca prohíbe el término estándar del lector. Las preguntas citadas con sus palabras quedan fuera de la búsqueda.
- **Guardia de títulos** (`titulos_claros()`): el script para si el título del informe o el de una página lleva
  una letra o un código suelto en vez del nombre («En B…» en vez de «En el producto B…») o un término de la lista de
  términos internos del caso (por ejemplo, «fijado» o «regla corregida»). Un término de las reglas del caso se
  define en la página y nunca va en un título. En este repositorio está en `scripts/10_informe_final.py`.
- Guardia de sinónimos: la lista de términos fijados lleva sus sinónimos prohibidos («altas», «avisados», «vivos»
  por «clientes nuevos», «alertados», «pendiente de cobro»), y el script para si alguno aparece (D4).
- **Un solo nombre para cada cosa**, dicho entero la primera vez en cada página. Nada de sinónimos («el 20 %», nunca
  «la quinta parte»).
- **Definir la primera vez** lo que no es evidente: «clientes de valor alto: el 20 % que más margen ha dejado desde su
  alta»; «con seguridad: incluso en el peor caso probable…».
- Los periodos, sin doble lectura: un año junto a «doce meses» se lee como el año natural. Se dice «en su primer
  año como clientes» o «en los doce meses siguientes a su alta» (`07` §2, punto 4).
- Sin coletillas que añaden su contraria: «¿Qué canales…?», nunca «¿Qué canales…, y cuáles no?».
- **Coma tras el complemento de delante** también en los títulos de gráfico.
- Estimaciones: «previsto» o «estimado» en la etiqueta y el error de la prueba al lado de su escala («Por cliente
  se desvió 488 € sobre 683 € reales»).
- Lo que no se puede decir se dice: «No se puede saber: …» con el motivo, o «Solo si…» con la condición.
- **Datos personales, con su apartado propio** en el anexo. Sale del documento de protección de datos del caso y
  dice cinco cosas: qué datos personales traía el caso y qué se hizo con cada uno, con su técnica; que es una
  seudonimización y por qué sigue siendo dato personal; quién los protegió, cuándo y dónde (fuera de la IA, antes de
  entrar en el caso, con el original y la clave guardados aparte); el riesgo que queda, con los grupos pequeños; y que
  se siguió el protocolo de protección de datos.
  «Seudonimización» se dice una vez, con su definición para la Dirección («cada identificador se cambia por un código;
  con la clave, que se guarda aparte, se puede volver a la persona»). `sin_jerga()` deja fuera ese apartado, igual que
  deja fuera las preguntas citadas.
- Responsable genérico: «quien lleve la protección de datos», no un cargo inventado.
- **La Dirección compra «ventas»**, aunque el análisis hable de compras o líneas.

## 5 · Patrones de tablas

- **Tabla de texto** (sin cifras): a 15 px y a todo el ancho (TB4). **Su primera columna sale en seminegrita**
  (`estilo.css`, `table.texto td:first-child`): tiene que ser un rótulo corto, nunca el texto largo. Por eso la de
  límites va `Decisión a la que afecta · Límite`, y no al revés.
- Las tres tablas fijas del informe:
  - resumen: `Pregunta · Respuesta · Qué se recomienda`;
  - límites: `Decisión a la que afecta · Límite`, una fila por límite que cambia una decisión;
  - decisión: `Decisión · Quién · Plazo · Por qué`, en el orden de lo que hay en juego; quien decide sale de las reglas
    del caso; lo que no se puede decidir lleva «Todavía no» o «Pendiente» en «Quién»; el plazo, «pendiente de X» si
    no consta; «Por qué», la cifra y la página que la sostienen.
- Lo que queda fuera, contado: `Qué queda fuera · Clientes · Margen o importe (€) · Pregunta afectada`.
- **Una tabla de cálculo** cuando una cifra sale de varios pasos (la previsión de 2025: cada paso con lo que suma).

## 6 · Los gráficos

- **Del catálogo de `graficos.py`**, elegido por la pregunta (G14): ranking, barra horizontal ordenada
  (`barras_ordenadas`, con `ordenar=False` si tiene que ir en el orden de otra página); desviación sobre una
  referencia, `barra_divergente`; concentración, `curva_acumulada`; intervalo, `barras_con_intervalo`.
- **Naranja solo para lo peor o la alerta** (G3), con `destacar=`; el resto, azul. Una serie de años, toda azul; la
  mejor opción nunca en naranja. La comparación que dice el título se señala con una línea o un rótulo, no con otro color.
- **Raya de referencia con su rótulo dentro del gráfico** («1 €: el margen iguala lo que costó captar»; «100: la
  previsión acierta»). El cero, el umbral o «como se decidió» son siempre raya, nunca una barra más (G3).
- **El número de cada grupo en su nombre** («Google Ads, 98 clientes», G9).
- **Un mapa va en SVG dentro del HTML** (G7), dibujado con los polígonos del caso y sin fondo de teselas, que se cargaría de
  fuera. Lleva cada zona con su color y su nombre, la leyenda y una etiqueta al pasar el ratón. `graficos.py` no trae
  mapas.
- **CSV de las cifras de los gráficos** (`informe_final_graficos.csv`): cada cifra de cada gráfico, apuntada con
  `apuntar()` al dibujarlo, con `pagina;grafico;grupo;medida;cifra;unidad`, punto y coma, coma decimal y UTF-8 con
  marca. Se nombra una vez, en la tabla de fuentes del anexo, nunca bajo cada gráfico (F1, F3).

## 7 · Cómo se comprueba

Con la lista de control (`08_lista_de_control_informes.md`), en sus tres capas y en este orden:

1. `informe.py` para al montar si una página no cabe (S3, cuenta estimada), si pasan de 15 páginas sin el anexo (D7) o
   si incumple C1, C2, TB1 a TB4.
2. El banco (`banco/comprobar_informe.py`) sobre el HTML: sale con 0, 1 o 2.
3. **Medida en el navegador**, que manda sobre la estimada: cada página abierta a 1366 × 650 y
   `document.documentElement.scrollHeight` ≤ 650, más ninguna cifra clave que se salga de su caja. Se mide el
   documento y no el contenido: el margen del último bloque cuenta.
4. **Quien hace el informe** lanza `banco/comprobar_informe.py` sobre el HTML y corrige hasta que salga con 0. Después
   recorre la lista de control punto a punto, en el navegador: los títulos leídos en fila,
   cada cifra contada en la página, cada «mayor» contra sus intervalos, cada decisión con su página detrás y su acción
   del ejecutivo.
5. **Corrector de estilo**, y después la puerta de salida otra vez.
6. **Tres lectores ajenos, antes de entregar** (§4 de la lista): primero el lector de solo títulos, que recibe los
   títulos en fila sin abrir el informe y dice qué palabra no sabría explicar; después un auditor sin memoria
   (con lo que no revisa) y un lector sin contexto que
   contesta qué se recomienda y cuánto dinero hay en juego. Nunca los hace quien escribió el informe: cuando esa
   lectura la hizo quien lo había construido, no vio los defectos que se tacharon en la primera página. Como mucho dos rondas. Si el lector sin contexto no sabe decir qué se decide, no se entrega.

## 8 · Cómo funciona el script del informe

Partes del script del informe final (`scripts/10_informe_final.py`), en este orden, para copiar la forma:

| Parte | Qué hace |
|---|---|
| Cabecera | qué lee, qué deja, qué no hace (no calcula, no importa scripts del caso) y cómo se lanza |
| Configuración | rutas, con `assets/` del caso añadida a `sys.path` para las piezas, intérprete del caso, `PREGUNTAS` con sus palabras, `TERMINOS`, `JERGA`, filas que caben en la lista |
| Ayudas | `leer_json`, `exigir`, formato de números a la española (`eur`, `pct`, `ratio`, `num`, `miles`, `fecha`), `escribir()` que cuenta las palabras de cada página |
| Cifras de los gráficos | `apuntar()` y `escribir_csv()` |
| Guardia | `sin_jerga()` |
| Ayudas de cifras | funciones que sacan de los JSON una cifra que usan varias páginas (`gasto_captacion`, `falsas`) |
| Páginas | una función por página o grupo de páginas, `pagina_resumen`, `pagina_1`…, `paginas_limites`, `pagina_decision` |
| Principal | comprueba el intérprete, lee, monta en el orden de S2, pasa la guardia, escribe el HTML y el CSV e imprime cada página con su alto y sus palabras |

## 9 · Lo que cambia en cada caso

- Las preguntas, los JSON de origen y las páginas de cada pregunta.
- La tabla de términos, según el lector del caso (D4), con los del método sacados de sus reglas vigentes y no de una
  lista fija ni de otro caso. A la lista de jerga van los nombres internos (log-odds, cosecha, indeterminado,
  construcción, comprobación, nombres de columna) y los modelos se nombran por su tipo («regresión logística»,
  «boosting»), no como «modelo A».
- Las páginas de límites: se agrupan por las decisiones del caso.
- Lo que no cambia: lo de antes de escribir (§0), el orden de S2 con el anexo, el tope de páginas, la anatomía de
  página, las tres tablas fijas, el CSV de los gráficos, las guardias de jerga y de sinónimos, los `exigir()` delante
  de cada frase que nombra algo, el apartado de datos personales, la medida en el navegador, la lista de control y los
  tres lectores ajenos.
