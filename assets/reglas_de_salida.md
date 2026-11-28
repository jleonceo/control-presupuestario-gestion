---
titulo: Las reglas de forma de todo lo que entrega un caso, numeradas y con su fuente, para citarlas en vez de copiarlas
fecha_documento: 2026-10-04
dueno: equipo de análisis de datos
---

# Reglas de salida

Son para quien hace un informe. El texto sigue la guía de redacción del caso; aquí solo va la forma. Cada regla
lleva un número para que la lista de control, el banco y el auditor la citen. Una petición dice «cumple las reglas de
salida» y no las copia. Para los títulos, el orden de las páginas y lo que se recomienda mandan estas reglas sobre
cualquier otra pauta de redacción. La lista de control con la que se comprueban está en `08_lista_de_control_informes.md`.
**La presentación tiene su patrón:** `14_patron_presentacion.md`, que dice qué reglas de aquí le valen.
**El informe ejecutivo no se rige por estas reglas:** lleva todas las suyas en `07_patron_informe_ejecutivo.md`,
que es su única referencia.

## 0 · Contenido para quien decide

Decididas el 07/10/2026, tras un informe final anterior. Van primero
porque un informe con la forma impecable y sin esto no sirve para decidir: fue lo que pasó en aquel. Valen para el
informe final y el cuadro de mando; D8 vale además para todas las demás salidas.

- **D1 · El informe recomienda.** El resumen abre con qué pasa, por qué importa y qué hacer. Cada recomendación tiene
  cuatro partes: lo observado con su cifra, la causa atada a un dato, la acción con su verbo, quién y cuándo, y lo que
  supone en euros o en riesgo. Las tres primeras se ordenan por lo que hay en juego. Toda recomendación sale de una
  página del informe y casa con las acciones del ejecutivo; ninguna se inventa (las cifras del caso son la fuente).
  Fuente: la narrativa por conclusiones y la pirámide de Minto.
- **D2 · Lo material, arriba.** Las cifras en euros que cambian la decisión y los límites que debilitan la conclusión
  van en el resumen o en una cifra clave, nunca solo en una celda de tabla o en la página de límites. Fuente: Microsoft
  y el RAG de diseño de transmisión («cifras potentes al titular, no enterradas»).
- **D3 · Cada cifra, una vez por página.** Una cifra va en un solo sitio de la página: cifra clave, frase, etiqueta del
  gráfico o tabla. El título del gráfico dice la conclusión sin repetir sus números, y la primera frase dice lo que el
  gráfico no dice: la consecuencia para decidir. Fuente: Mayer (redundancia), la guía de redacción («di cada
  idea una sola vez») y las auditorías de informes anteriores.
- **D4 · El término del lector.** Se usa el término estándar que maneja el lector, con su traducción entre paréntesis
  la primera vez; para una dirección financiera, por ejemplo, «intervalo de confianza del 95 %». Los términos de cada
  caso salen de sus reglas vigentes, no de la lista de otro caso. Para quien no maneja estadística, la traducción va delante y el término entre paréntesis. Un solo nombre por
  cosa y una sola definición por término en todo el informe: si hacen falta dos poblaciones, la segunda lleva otro
  nombre. Fuente: la guía de redacción («a una dirección no le expliques qué es una mediana»).
- **D5 · No afirmar más de lo que prueban las cifras.** Si dos intervalos se solapan, no se escribe «mayor», «peor» ni
  «sube». Toda cifra central (pérdida, beneficio, previsión) lleva su rango. No se destaca con color una diferencia
  menor que su error. Lo que la tabla contradice (un tramo que no sigue el orden) se dice. Fuente: auditoría de un informe anterior.
- **D6 · El método, al anexo.** En la página va qué significa la cifra para decidir; cómo se calculó va en el anexo.
  Las definiciones, de una línea («Impago: más de 90 días sin pagar»). Fuente: GOV.UK.
- **D7 · Pocas páginas.** El informe final tiene como mucho 15 páginas sin contar el anexo. Antes de partir una página se quita lo que sobra. La pregunta entera va solo en la primera página de
  cada pregunta; las siguientes dicen «Pregunta N, sigue». Fuente: auditoría de un informe anterior, Microsoft («solo la
  información necesaria para decidir»). En un informe por resultados (S2) no hay línea de pregunta ni «Pregunta N,
  sigue»: cada página lleva su título con el hallazgo y nada debajo.
- **D8 · De lo general a lo concreto.** La información se presenta de lo más general a lo más concreto, y la
  granularidad es la misma de arriba abajo. El orden es la jerarquía del caso, la que fijan sus reglas de negocio:
  por ejemplo, centro, sitio, producto, antigüedad y unidad, o región, tienda, cliente y pedido. Siguen ese orden las
  páginas o las pestañas, los filtros, las columnas de una tabla o de un CSV y los apartados de un texto. Hay tres
  excepciones, y cada una con su motivo:
  - la respuesta va primero (D1, y el orden de páginas de S2);
  - las filas de una tabla se ordenan por la columna que importa (TB3);
  - la columna que es el resultado, la que ordena la tabla, va la última.
  Cualquier otra excepción se escribe con su motivo en la petición. Esta regla vale para todas las salidas, también
  para las que no siguen estas reglas. Motivo: en un cuadro de mando anterior el filtro más general iba el último y su pestaña la cuarta.

## 1 · Estructura del informe HTML

- **S1**. Un solo fichero HTML, con un panel fijo a la izquierda con la lista de páginas; al pulsar
  una, se cambia de página sin recargar.
- **S2**. Páginas en este orden: resumen con las respuestas y las cifras clave; una por pregunta;
  límites, supuestos y preguntas abiertas; las decisiones propuestas; y al final un anexo con el método, las fuentes de cada cifra y los datos personales.
  El informe final va por resultados: en el
  sitio de las páginas de pregunta lleva una página por hallazgo, sin la línea de la pregunta, y el panel lista cada
  página con su número y su rótulo corto, sin «Pregunta N». Un informe va por preguntas o por resultados, no las dos
  cosas; el de preguntas sigue valiendo para los informes ya hechos. Motivo: tres informes finales anteriores
  rechazados con «Pregunta N, sigue» y el menú por preguntas.
- **S3**. Cada página cabe en una pantalla de 1366 × 768 y las páginas están equilibradas entre sí.
  Se mide a 1366 × 650, que es lo que deja ver el navegador en esa pantalla con su barra y la de Windows; dos gráficos
  van lado a lado, a 500 px cada uno, y si una pregunta, los límites o las decisiones no caben, se parten en dos páginas antes que reducir la letra
 .
- **S4**. Una página se compone solo de cuatro bloques: cifras clave, texto, gráfico y tabla. Sin
  recuadros de aviso: los límites van como texto en su página. Excepción: la presentación lleva sus propios
  elementos, en `14_patron_presentacion.md` §5. Desde el 10/11/2026 hay un quinto bloque, el apartado:
  un rótulo de sección («Métricas clave», «Análisis ejecutivo», «Próximo paso») con sus párrafos debajo. Una tabla y
  un gráfico pueden ir lado a lado, la tabla a la izquierda.

## 2 · Cifras clave

- **C1**. Número grande redondeado, etiqueta debajo y una línea de contexto con el periodo o la
  comparación. Una estimación lleva «previsto» o «estimado» en la etiqueta y su error en la línea de contexto.
- **C2**. Como mucho cuatro por página. Sin icono, borde, flecha ni fondo de color.

## 3 · Texto en la página

- **T1**. Título de página con la conclusión, en una frase corta
  sin dos puntos («El impago subió en 2022 y no ha bajado»), no el tema («Impago de los clientes nuevos»). Prueba: leídos
  solo los títulos, se entiende el informe. El panel lleva un rótulo corto con el tema. Motivo del cambio: con títulos de
  tema el lector tenía que leer la página para saber qué dice.
- **T2**. Como mucho tres párrafos cortos, unas 120 palabras por página. Sin rótulo encima del
  título. En un informe por resultados, el texto va en sus apartados («Análisis ejecutivo», en dos o tres frases
  cortas, y «Próximo paso», en imperativo) y las 120 palabras se cuentan igual. El texto se escribe
  y se aprueba antes, sin este tope delante (`05_patron_informe_final.md` §0, punto 9): si una página aprobada pasa de
  150 palabras, que es donde para el banco, se parte la página; no se recorta una frase aprobada.
- **T3**. Toda cifra del texto es igual a la de su fuente (el JSON del
  paso que la calcula) y, si sale también en una cifra clave o una tabla de la página, con la misma precisión. No se
  repite para cumplir esta regla: manda D3.

## 4 · Gráficos

- **G1**. El título dice la conclusión, sin decir más de lo que muestran sus cifras.
  Excepción: en una página de resultado el gráfico puede ir sin título, porque la conclusión ya
  está en el título de la página y repetirla va contra D3; su subtítulo y su fuente no cambian (G2).
- **G2**. El subtítulo da la medida, la unidad y el periodo; el periodo es el del texto. La
  fuente va en su propia línea, debajo del dibujo. Dos gráficos en
  fila con la misma medida llevan el subtítulo y la fuente una sola vez.
- **G3**. Como mucho cuatro colores, de la paleta y en su orden (§7). El
  mismo color significa lo mismo en todo el informe: el azul, la serie; el naranja, solo lo peor o la alerta (lo que está
  por encima del riesgo aceptado, lo que falla), con `destacar=`. Nunca la mejor opción en naranja. Tampoco un color
  distinto solo porque el título compara dos barras: la comparación se señala con una línea o un rótulo. Una serie de
  años, toda del mismo color. Las referencias (umbral, objetivo, «como se decidió», el cero) van como línea rotulada,
  no como barra. Motivo del cambio: con «lo que nombra el título», el naranja cambiaba de sentido en cada gráfico
 .
- **G4**. Cada barra o tramo lleva su cifra. Las barras empiezan en cero y las partes suman su total.
- **G5**. Toda línea, marca o signo se explica en el propio gráfico.
- **G6**. Nunca se ponen juntas dos cifras que el texto dice que no se comparan.
- **G7**. Matplotlib en SVG dentro del HTML, con la letra del informe.
- **G8**. Al comparar grupos, los mismos tramos y la misma escala.
- **G9** (decidida; en uso). Con grupos de distinto tamaño, proporciones o medianas, y el número de cada grupo a la vista.
- **G10** (decidida; en uso). Una densidad no se dibuja fuera del rango de los datos.
- **G11** (decidida; en uso). Escala logarítmica solo con valores positivos, y dicho en el eje.
- **G12** (decidida; en uso). Líneas solo para el tiempo o para una curva acumulada.
- **G13** (decidida; en uso). Una correlación, con escala de color de −1 a 1 centrada en cero.
- **G14**. El tipo de gráfico sale de la pregunta: ranking, barra horizontal ordenada; tiempo,
  línea o columnas; parte del todo, columna apilada; relación, dispersión; distribución, histograma; desviación sobre
  una referencia, barra divergente; concentración, curva acumulada (añadida el 04/10 para «en cuántos clientes se concentra»). Fuente: FT Visual Vocabulary. Motivo: los fallos repetidos de los primeros informes fueron de
  gráfico mal elegido. Lo concreta el catálogo de `graficos.py`.
- **G15**. Un solo eje vertical: nunca dos escalas en un gráfico; dos medidas, dos gráficos.
  Fuente: la guía de visualización de datos, su error número uno. Motivo: dos escalas permiten insinuar cualquier relación.
- **G16**. Cada serie se nombra con una etiqueta junto a sus datos; si no cabe, leyenda pegada al
  gráfico. Nunca se identifica una serie solo por el color. Fuente: Storytelling with Data, Gobierno británico y
  la guía de visualización de datos. Motivo: con daltonismo o en blanco y negro el color solo no basta.
- **G17**. Sin cuadrícula cuando los valores van etiquetados (G4); si no, líneas finas en
  `#e1e0d9`. Sin borde alrededor del gráfico. Fuente: Gobierno británico, Storytelling with Data y la guía de visualización de datos. Motivo:
  con la cifra en cada barra la cuadrícula solo añade ruido.
- **G18**. Sin tartas: la parte del todo va en columna apilada (G14). Cuatro líneas como mucho,
  como los colores (G3). Fuente: el método del análisis exploratorio y Gobierno británico. Motivo: los ángulos se comparan peor
  que las longitudes.
- **G19**. Cuando un gráfico junta lo real y lo previsto, lo previsto va en el mismo color con
  relleno rayado y su etiqueta dice «previsto»; en una línea, que no tiene relleno, con trazo discontinuo (añadido el
  04/10, revisión de las piezas). Fuente: IBCS. Motivo: lo mismo que C1 pide a la cifra clave; en los primeros informes lo
  histórico y lo estimado se confundían.
- **G20**. Cada valor de un gráfico (barra, tramo, punto o
  marca) lleva su etiqueta al pasar el ratón y con el tabulador, en el informe y en el cuadro de mando: el grupo, qué
  se mide y la cifra exacta con su unidad («Sur: 3.402 €»); lo previsto lo dice. Sin sombra, se esconde con Escape.
  `graficos.py` la pone y `informe.py` la enseña. Motivo: quien lee quiere la cifra exacta de lo que no lleva número
  (los puntos de una línea) sin buscarla en el CSV.

## 5 · Tablas

- **TB1**. Encabezados en palabras de negocio con su unidad; nunca nombres de columna del código.
- **TB2**. Números a la derecha, con punto de miles, los mismos decimales por columna y cifras de
  ancho fijo. Un identificador (cliente, código) no es una cifra: va como texto, a la izquierda y sin punto de miles.
- **TB3**. Ordenada por la columna que importa. Unas 15 filas como mucho; el resto en el CSV, y la
  página dice cuántas son y dónde están.
- **TB4**. Fila de total cuando las partes suman, igual a la cifra clave. Una línea bajo la
  cabecera y otra sobre el total, sin rayas entre filas (tablas del Gobierno británico, 04/10). Una tabla sin cifras es
  de texto: a 15 px y a todo el ancho. Su primera columna sale en seminegrita: tiene que ser un rótulo corto, nunca el texto largo
 .

## 6 · Cifras y fuentes

- **F1**. Bajo cada tabla, «Fuente:» con los datos de la empresa de
  donde sale, en palabras del lector, y la fecha de los datos («Fuente: solicitudes de crédito y cobros, datos a
  31/12/2024»); en los gráficos va en su línea debajo del dibujo (G2), sin nombre de fichero. El fichero de
  `informes/` de cada cifra va en una tabla del anexo, junto con el CSV de los gráficos (cambiado el 07/10: antes iba en
  la página de límites comunes y el CSV se nombraba bajo cada gráfico). Fuente: McKinsey y ACAS. Motivo: cada cifra se
  puede seguir hasta su origen. El lector no entiende un nombre de fichero.
- **F2**. La misma precisión para la misma magnitud en todo el informe: euros sin decimales en
  importes grandes, dos decimales en el margen por euro, un decimal en porcentajes. Fuente: Microsoft y Few. Motivo:
  en los primeros informes la misma cifra salía con precisiones distintas.
- **F3**. Las cifras de cada gráfico están también en una tabla de la página o en el CSV que
  acompaña al informe; el CSV se nombra una vez, en el anexo (F1). Fuente: Gobierno británico y Our World in Data. Motivo: quien no ve el color o quiere los datos
  los tiene; y el banco puede comparar gráfico con tabla.

## 7 · Estilo

- **E1**. Fondo siempre blanco. Nunca texto gris sobre negro. Sin modo oscuro.
- **E2**. Paleta de la guía de visualización de datos en claro y en este orden: `#2a78d6`, `#eb6834`, `#1baf7a`, `#eda100`.
  El verde agua y el amarillo no llegan a 3:1 sobre blanco: llevan siempre su cifra.
- **E3**. Texto `#0b0b0b`; texto secundario `#52514e` (7,9:1); `#898781` solo para líneas, nunca
  para texto. Todo texto llega a 4,5:1. `#898781` también vale de relleno para lo que se deja en segundo plano (llega a
  3,6:1; lo que no es texto pide 3:1 en WCAG 1.4.11); `#e1e0d9` (1,3:1) solo para la cuadrícula y las líneas finas
 .
- **E4**. Letra `"Segoe UI", system-ui, sans-serif` en todo.
- **E5**. Tamaños: título de página 28 px, sección 20, título de gráfico 20 (negrita los tres;
  el de gráfico era 16 hasta la plantilla de la ONS del 04/10) y subtítulo de gráfico 16; texto 15 con interlineado 1,5 y
  unos 75 caracteres por línea; cifra clave 28 en negrita; etiquetas y fuentes 13. Entre bloques, 30 px (escala de GOV.UK).
- **E6**. Esquinas de 0 a 4 px y sin sombras. Fuente: Bain y McKinsey, medidos. Motivo: estilo
  minimalista; las esquinas grandes y las sombras están en la lista de rasgos de IA.
- **E7**. Sin animaciones ni efectos al aparecer. Fuente: lista de rasgos de IA. Motivo: un
  informe se lee, no se anima.
- **E8**. Prohibido: degradados, sombras, efecto
  cristal, rayas de color junto a un bloque, rótulos encima del título, emojis, iconos en cuadradito, píldoras,
  puntos de estado y tarjetas dentro de tarjetas.

## 8 · Cuadro de mando

Valen las reglas de arriba salvo donde estas las cambian. Patrón entero y ejemplo: `06_patron_cuadro_de_mando.md`.
Decididas el 04/10 con el primer cuadro de mando y sus retoques.

- **CM1.** Un solo HTML sin internet ni librerías. Pestañas en una fila arriba, en lugar del panel. Debajo, los
  filtros con «Todos», que cambian todas las pestañas, y la línea «Viendo: …» con la selección, sus clientes y el
  botón «Quitar filtros». La pestaña y los filtros quedan en la dirección de la página. Las pestañas y los filtros van
  en el orden de D8, de lo general a lo concreto, y el de los filtros es el mismo en todas las pestañas.
- **CM2.** Una pregunta por pestaña. De 3 a 4 cifras arriba, en una fila y con el mismo ancho en todas las pestañas;
  las cifras de una pestaña no cambian con el filtro. Un gráfico principal y como mucho uno de apoyo; el detalle,
  debajo. Cabe en 1366 × 650 sin barra a lo ancho; si no cabe en alto, la tabla larga lleva su barra.
- **CM3.** Las cifras de arriba son del último año, con su cambio frente al anterior en la línea de contexto. Con
  pocos clientes o un año de alta reciente, la cifra del año anterior tal cual o «no concluyente».
- **CM4.** Mínimo de 30 clientes en todo grupo, barra, punto o celda: con menos, en gris, «no concluyente» en su
  etiqueta y fuera del título; el subtítulo dice qué es el gris. Un título solo concluye sobre 30 clientes o más;
  si no, describe lo que se ve.
- **CM5.** Etiqueta al pasar el ratón y con el tabulador en cada cifra y cada barra, punto, celda o tramo: grupo,
  medida, cifra exacta con su unidad y, en las cifras de arriba, cómo se calcula.
- **CM6.** Unas 60 palabras por pestaña, sin contar el número grande, la etiqueta de las cifras ni las etiquetas al
  pasar el ratón. Subtítulo de una línea; la fuente, una vez por pestaña, al pie, con la fecha de los datos.
- **CM7.** Las cifras que repite del informe final salen de sus JSON y dicen lo mismo; el script para si no
  coinciden, si una entrada es más vieja que su script, si sale un dato personal o si cambia `data/`.
- **CM8.** La lista para actuar se descarga en CSV desde el HTML: punto y coma, coma decimal, la selección en la
  primera línea y los filtros y la fecha en el nombre. Sin datos personales además del identificador interno.

## Reglas descartadas y su motivo

- La escala de 36 a 44 px y la serif en los títulos de las candidatas R20 y R22: se decidió otra el 04/10 (E4, E5).
- La cifra clave «siempre con su comparación» de la candidata R16: C1 la deja opcional, junto al periodo.
- El modo oscuro y el efecto al pasar el ratón de la guía de visualización de datos (cambiar el color de lo que se señala): E1 y la decisión
  de la paleta. La etiqueta con la cifra al pasar el ratón sí entra, por G20.
