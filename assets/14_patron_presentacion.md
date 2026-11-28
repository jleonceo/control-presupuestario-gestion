---
titulo: La presentación cuenta el caso en sus títulos, con una conclusión por diapositiva, su prueba y la acción que sale de ella
fecha_documento: 2026-11-07
dueno: equipo de análisis de datos
---

# Patrón de la presentación

La presentación lleva el resultado de un caso a una reunión donde están todos los implicados, para que cada uno sepa qué le
toca hacer. Sale del informe del caso y no calcula nada nuevo. Solo se hace cuando hay esa reunión.

Vale igual en PowerPoint que en HTML. Un HTML añade navegación e interacción, pero sigue estas mismas reglas. Lo que se consulta
día a día es un cuadro de mando y va por `06_patron_cuadro_de_mando.md`.

## 1 · Qué reglas la gobiernan

Valen las reglas de salida del contenido, los gráficos, las tablas, las cifras y el estilo (`reglas_de_salida.md`, §0 y §2 a §7).
Las de estructura del informe (S1 a S4) y el tope de D7 no se aplican: las sustituye este patrón. Los elementos del §5 son la
excepción expresa a S4.

## 2 · Dos versiones según cómo se reciba

| Versión | Quién la recibe | Cómo se escribe |
|---|---|---|
| Para leer | una persona que la recibe y la lee con tiempo | puede llevar más detalle en cada diapositiva |
| Para contar en directo | un comité con poco tiempo, información nueva y distracciones | todo más sencillo: mensajes directos, menos datos y casi sin texto seguido |

Si la misma presentación va a servir para las dos cosas, se escribe para el directo. El detalle se queda en el informe.

## 3 · Antes de escribir

1. **Quién está en la reunión y qué tiene que salir decidido.** La petición empieza por aquí.
2. **La lista de conclusiones.** Sale del informe, en el orden de lo que hay en juego. Cada cifra es la del informe.
3. **Los títulos, antes que las diapositivas.** Se escriben todos seguidos, y solo se diseñan cuando se leen como una historia
   con sentido. Si el flujo falla, ningún dato de detalle lo arregla.

## 4 · Cada diapositiva

- **El título es la conclusión**, en una frase completa con su cifra si la tiene. La categoría del análisis no vale como título.
  «Solo el 10 % de la corriente continua llega a alterna en la planta 1», no «Análisis de los inversores».
- **Un mensaje por diapositiva.** Tres mensajes son tres diapositivas. Un mismo mensaje sí puede tener varios apoyos, como dos
  gráficos o una tabla.
- **Tercera persona.** «El análisis ha detectado…», no «he detectado…».
- **Cada conclusión lleva su prueba,** en un gráfico o una tabla. El lector no tiene por qué creernos.
- **Lo interpretado se señala.** Una opinión o una inferencia no se presenta como un hallazgo.
- **Una causa sin probar no se afirma,** y no se señala a un área o a una persona sin estar seguros.

## 5 · Los elementos

| Elemento | Qué es | Cómo se pone |
|---|---|---|
| Nombre y unidades | todo gráfico o tabla dice qué es y en qué unidad | encima, como subtítulo (G2) |
| Número en círculo | la cifra con la que debe quedarse el lector | sobre el gráfico, en un círculo de línea fina |
| Llamada | la conclusión escrita junto a lo que señala | texto corto unido al dato con una línea |
| Sello | avisa de la situación de lo que se enseña: «Ilustrativo», «Preliminar», «En proceso», «Borrador», «Pendiente de revisión» | texto junto al gráfico, sin fondo |
| Caja de conclusiones | segundo mensaje, casi siempre la acción que sale del hallazgo | abajo, a todo el ancho, con línea fina y sin color |

Cada diapositiva responde a tres preguntas: qué se ha encontrado, en el título; por qué se cree, en el cuerpo; y qué se hace con
ello, en la caja.

El sello protege a quien presenta, porque el documento circula sin él y una cifra puede repetirse sin su contexto. «Ilustrativo»
se pone a un dato inventado para explicar una idea. No se usa para señalar que un conjunto de datos es sintético.

## 6 · La cuadrícula

Cada diapositiva se piensa como filas y columnas. Bastan tres diseños:

| Diseño | Fila de arriba | Fila del medio | Fila de abajo |
|---|---|---|---|
| Un gráfico y su lectura | título | dos columnas: 2/3 y 1/3 | caja de conclusiones |
| Dos gráficos | título | dos columnas al 50 % | caja de conclusiones |
| Matriz | título | filas por grupo, columnas por dimensión | acciones, unidas a la celda de la que salen |

## 7 · El orden

1. Portada e introducción, que no cuentan para la historia.
2. Lo que condiciona todo, como un problema de calidad de los datos: si lo hay, va en la primera diapositiva de contenido, y las
   conclusiones se presentan como provisionales.
3. Lo que funciona, para descartar causas.
4. Cada problema, con su conclusión y su prueba.
5. El plan de acción.

La matriz es el mejor cierre para una reunión: grupos en filas, dimensiones en columnas, una marca de bien o mal en cada celda y,
debajo de cada fallo, su acción. Las marcas van con forma y color, para que no dependan solo del color (G16).

## 8 · El color

Paleta y significado de `reglas_de_salida.md` (G3, E2). Con los colores corporativos, si la empresa los tiene y los ha dado; si
no, grises y un color de alerta. En la matriz, verde para lo correcto y naranja para el fallo.

## 9 · Si la hace una herramienta externa

- Se pega el contenido ya escrito, y se elige la opción que conserva el texto tal cual. Las opciones que dejan a su IA reescribir
  no se usan.
- Sin imágenes generadas y sin emojis, porque pueden sugerir lo que los datos no dicen.
- Se descarga editable, con sus fuentes instaladas, y se revisa como si la hubiera hecho otra persona.
- Enviar el contenido a esa herramienta es sacarlo de la empresa: antes se comprueba qué se puede enviar (`proteccion_de_datos/`).

## 10 · Cómo se comprueba

Antes de enseñarla, en este orden.

1. **Solo los títulos.** Se sacan todos, se leen en fila desde la primera diapositiva de contenido y cuentan la historia entera.
   En PowerPoint se ven en Vista, Esquema.
2. **Un mensaje en cada una,** con su prueba debajo y su acción en la caja cuando la hay.
3. **Cada gráfico** con nombre y unidades, y cada cifra igual que en el informe.
4. **Cada sello** donde hace falta: resultado preliminar, dato ilustrativo o pendiente de revisar.
5. **El texto,** con la guía de redacción del caso y un corrector de estilo.
6. **Un lector ajeno** sin contexto, que solo ve la presentación y dice qué se decide y quién hace qué.

## 11 · Lo que cambia en cada caso

Cambian los mensajes, las cifras, el número de diapositivas y los grupos de la matriz. No cambian el título con conclusión, un
mensaje por diapositiva, las tres preguntas, la cuadrícula ni las comprobaciones.

## Límites

Sin probar en un caso. No hay ejemplo aprobado, ni plantilla propia en PowerPoint o HTML. Las diapositivas 4, 5 y 10 de la fuente
sirven de referencia por su estructura. El número de diapositivas lo fija cada caso: la referencia tiene diez.
