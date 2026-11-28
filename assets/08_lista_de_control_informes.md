---
titulo: La lista de control de todo informe de un caso, con cómo se comprueba cada punto y quién lo comprueba
fecha_documento: 2026-10-07
dueno: equipo de análisis de datos
---

# Lista de control de los informes

**Para qué.** Un informe final anterior pasó el banco, las pruebas y la medida en el navegador. Aun así, la Dirección
no lo podía usar: no recomendaba, repetía cada cifra tres veces y usaba rodeos. Todo lo que lo habría evitado estaba ya
en disco, repartido en ocho sitios que no leía nadie. Esta lista lo junta. La usan los patrones del informe final
(`05_patron_informe_final.md`) y del cuadro de mando (`06_patron_cuadro_de_mando.md`), y el auditor del caso. El informe ejecutivo
no la usa: se comprueba con su propio patrón.

**Quién comprueba.** Tres capas, en este orden:
- **Máquina**: el script del informe y el banco (`banco/comprobar_informe.py`). Barato y siempre.
- **Quien hace el informe**: antes de darlo por terminado, punto a punto, leyendo el informe en el navegador.
- **Lector ajeno**: un revisor sin memoria que no ha hecho el informe (auditor y lector sin contexto, §4). Nunca lo
  hace quien lo escribió: cuando la lectura «como la Dirección» la hizo el mismo que lo construyó, no vio nada.

## 1 · El informe entero

| # | Qué se comprueba | Cómo | Capa |
|---|---|---|---|
| 1 | Recomienda (D1) | La primera frase del resumen dice qué hacer. Cada recomendación tiene lo observado con su cifra, la causa, la acción con quién y cuándo, y lo que supone. Las tres primeras, por euros en juego | quien lo hace · lector ajeno |
| 2 | Cada recomendación tiene una página detrás y casa con el ejecutivo (D1) | Para cada fila de la página de decisiones, nombrar la página que la sostiene y la acción del ejecutivo que le corresponde. Una sin página se quita | quien lo hace · auditor |
| 3 | Lo material, arriba (D2) | Listar las cinco cifras en euros más grandes de los JSON y los límites que debilitan la conclusión: cada una está en el resumen o en una cifra clave | quien lo hace |
| 4 | Se entiende leyendo solo los títulos (T1) | Leer en fila los títulos de página: cuentan la historia. Ninguno es un tema («Resultados», «Cuatro notas mínimas»). Ninguno lleva una letra o un código suelto en vez del nombre («En B…»), un término del caso sin traducir ni una cifra sin decir contra qué se compara. El script del informe para si un título lleva una letra suelta o un término de su lista de términos internos. Lo comprueba el lector de solo títulos (§4), que no ha visto el informe: quien lo hizo y el auditor conocen el vocabulario y no lo ven | máquina · lector ajeno |
| 5 | Pocas páginas (D7) | Como mucho 15 sin el anexo (el script para). Antes de partir una página, se quitó lo que sobra | máquina |
| 6 | Un nombre por cosa y una definición por término (D4) | Lista de términos del informe: ningún sinónimo («altas», «avisados», «vivos» por «clientes nuevos», «alertados», «pendiente de cobro»). Si hay dos poblaciones con la misma palabra, la segunda tiene otro nombre | quien lo hace · auditor |
| 7 | El término del lector (D4) | El estándar del lector con su traducción la primera vez (para una dirección financiera, «intervalo de confianza del 95 %»), con los términos del caso sacados de sus reglas vigentes. Ningún rodeo («margen probable», «cuánto ordena», «índice de cambio», «parte que no se recupera»). Un término de las reglas del caso no es del lector por estar en las reglas: en un título nunca va, y en el texto va traducido la primera vez | quien lo hace · auditor |
| 8 | Coherente con el ejecutivo | Ninguna cifra ni conclusión contradice al ejecutivo; si el final matiza algo del ejecutivo, se dice y se avisa a la persona responsable | auditor |
| 9 | Prueba de doble lectura | Un lector sin contexto lee solo el resumen y dice qué se decide y cuánto dinero hay en juego. Si no puede, no se entrega | lector ajeno |
| 10 | Genericidad | Tapados nombres y cifras, ¿sirve igual para otra empresa? Si sí, no dice nada (RAG de diseño, punto 0) | auditor |
| 28 | De lo general a lo concreto (D8) | Escribir la jerarquía del caso, sacada de sus reglas de negocio, y leer en fila las páginas o pestañas, los filtros, las columnas de cada tabla y de cada CSV y los apartados. Todo va de lo más general a lo más concreto, con la misma granularidad. Lo único fuera de ese orden son las tres excepciones de D8 o una escrita con su motivo en la petición. En un cuadro de mando, la prueba de pestañas lo comprueba | máquina · quien lo hace · auditor |

## 2 · Cada página

| # | Qué se comprueba | Cómo | Capa |
|---|---|---|---|
| 11 | Cada cifra, una vez (D3) | Para cada número de la página, contar en cuántos sitios sale (cifra clave, frase, título y etiqueta del gráfico, tabla). Más de uno, se quita de donde sobra | quien lo hace · auditor |
| 12 | La primera frase da la consecuencia, no repite el título del gráfico (D3) | Leer juntas la primera frase y el título del gráfico: si dicen lo mismo, la frase se cambia por lo que supone para decidir | quien lo hace |
| 13 | El método no está en la página (D6) | Ninguna frase explica cómo se calculó («cada tasa cuenta a…», «el índice mide…»). Va al anexo | quien lo hace · auditor |
| 14 | Definiciones de una línea (D6) | «Impago: más de 90 días sin pagar», no un párrafo | quien lo hace |
| 15 | No afirma más de lo que prueba (D5) | Cada «mayor», «peor», «sube», «baja»: ¿los intervalos se solapan? ¿la tabla lo contradice en algún tramo? Toda cifra central con su rango | quien lo hace · auditor |
| 16 | La pregunta entera, solo en su primera página (D7) | Las siguientes dicen «Pregunta N, sigue» (el script lo hace). En un informe por resultados no aplica: ninguna página lleva línea de pregunta | máquina |
| 17 | Las etiquetas de cifra se entienden solas (C1) | Tapar la página y leer solo la cifra y su etiqueta: dice qué se mide («Beneficio con punto de corte 2,3»). Un rango o una instrucción no es una cifra clave | quien lo hace · auditor |
| 18 | Una idea por cifra clave | Ninguna cifra clave esconde otra en su contexto («36,4 % … 6,9 % con la mejor») | quien lo hace |
| 19 | Unas 120 palabras y tres párrafos como mucho (T2) | El banco para a partir de 150 palabras por página. En un informe por resultados, el texto va en los apartados «Análisis ejecutivo» y «Próximo paso». Si una página con el texto ya aprobado se pasa, se parte la página y no se recorta la frase | máquina |
| 20 | Lo importante primero, comprensible y en activa | Las tres preguntas de GOV.UK: ¿va primero lo importante? ¿un lector no experto entiende cada frase? ¿todo en activa y con una idea por frase? | quien lo hace |

## 3 · Gráficos y tablas

| # | Qué se comprueba | Cómo | Capa |
|---|---|---|---|
| 21 | El título del gráfico dice la conclusión sin repetir sus números (G1, D3) | Prueba de Umbrex: tapar el dibujo y leer solo el título; se entiende la conclusión. En una página de resultado el gráfico puede ir sin título: la prueba se hace con el título de la página | quien lo hace |
| 22 | Un color, un significado (G3) | Recorrer los gráficos: el naranja es siempre lo peor o la alerta; una serie de años va toda del mismo color; la mejor opción nunca en naranja | quien lo hace · auditor |
| 23 | Referencias como línea rotulada (G3, G5) | El cero, el umbral, el objetivo y «como se decidió» son líneas con su rótulo, no barras | quien lo hace |
| 24 | El eje y la medida tienen nombre (G2) | El subtítulo dice la medida estándar, la unidad y el periodo; nunca «cuánto separa» sin decir qué medida es | quien lo hace |
| 25 | Ningún nombre de fichero fuera del anexo (F1) | El pie de gráficos y tablas dice los datos de la empresa y la fecha; el CSV y los JSON, solo en el anexo (el banco avisa) | máquina |
| 26 | Tablas cortas (TB3) | Seis columnas como mucho; ninguna columna que sea la contraria de otra («sin impago» y «con impago»); la fila de total, llena | quien lo hace |
| 27 | «Suficiente» o «no concluyente» con su criterio | Si una celda dice «no concluyente», la página dice una vez por qué (menos de 20 casos) | quien lo hace |

## 4 · Los tres lectores ajenos

**Lector de solo títulos.** Se lanza el primero. No abre ningún fichero: recibe en la petición el título del informe, su
línea de debajo y los títulos de página en fila, copiados del HTML. Dice qué historia cuentan, qué palabra no sabría
explicar, qué cifra no sabe contra qué se compara y qué dos títulos se contradicen. No lee el informe porque al leerlo
aprende el vocabulario: en un informe anterior el lector completo no señaló ni «B» ni «el fijado», y el de solo
títulos cazó en su primera lectura que la portada y la página de un producto daban dos ahorros medidos contra cosas
distintas.

**Auditor sin memoria.** Un revisor nuevo, de solo lectura, en el momento «antes de
entregar». Recibe el informe, el ejecutivo, las reglas del caso y esta lista. En la petición va **lo que no revisa**
(las cifras de los JSON, que ya están comprobadas; el modelo; la forma que mide el banco), para que no gaste la ronda
en eso. Como mucho dos rondas: lo que encuentra se mide, se arregla y se apunta con quién lo cazó.

**Lector sin contexto.** Otro revisor que solo ve el HTML y contesta de cinco a diez preguntas: qué se recomienda, cuánto
dinero hay en juego, qué riesgo queda, qué se decide primero, qué significa la cifra principal de cada página.
Donde se equivoca o duda, el informe no se entiende.

## Cómo crece

Cada defecto que encuentre un lector ajeno y que esta lista no cubra entra como punto nuevo, con el caso del que sale.
Un punto que en tres informes seguidos no caza nada se revisa con la persona responsable.
