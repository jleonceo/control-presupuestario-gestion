---
titulo: El informe ejecutivo de un caso es un informe preliminar de dos páginas que dice lo que se ha encontrado, cuánto dinero hay en juego y qué se pide decidir. Este documento es la única referencia para hacerlo
fecha_documento: 2026-10-09
dueno: equipo de análisis de datos
---

# Patrón del informe ejecutivo

Es el informe del paso 4a: un informe **preliminar y directo**. Se hace con los datos ya limpios y explorados, antes del
business case (paso 4b) y del modelo. Dice lo que se ha encontrado, cuánto dinero hay en juego y qué se pide al equipo
directivo que decida.

No es el informe final (`05_patron_informe_final.md`). El final llega al terminar el caso y es el completo, con las
métricas del modelo, los KPIs, los gráficos y una conclusión por página. Son dos informes distintos.

**Este documento es la única referencia para hacer el informe ejecutivo**. Lleva dentro todas las reglas
que le tocan. Las reglas de salida, la lista de control `08_` y el patrón del exhibit `10_` son del informe final y del
cuadro de mando. No se cruzan aquí. El exhibit se puede usar en una conclusión si encaja, pero no se exige.

## 0 · Punto de partida y destino

**Dónde estamos (03/11/2026).** Ningún informe ejecutivo ha salido bien a la primera. El primero tuvo 28 defectos
después de darlo por bueno; el segundo salió con cinco páginas; el tercero necesitó una
petición de corrección, dos rondas de lectores y dos borradores de contenido. Lo técnico funciona: las cifras cuadran al
céntimo y el formato, las páginas y los topes salen bien. Falla el contenido: se decidía al escribir la petición, sin leer
la ficha entera, los lectores llegaban con el PDF hecho y sus objeciones se aceptaban sin medirlas.

**Qué queremos.** Dos páginas y un anexo con los que el equipo directivo sabe en dos minutos qué se le pide aprobar,
cuánto dinero hay en juego y en qué se apoya cada acción; cada recomendación casa con el objetivo de la ficha y lleva
su cifra; y sale bien a la primera.

**Adónde llegamos: el informe está terminado cuando**
1. el lector directivo (§7) dice a la primera qué se aprueba y cuánto dinero hay en juego;
2. el auditor del informe (§7) no encuentra ningún hallazgo de gravedad alta;
3. los lectores hacen una sola ronda, sobre el contenido escrito, antes de construir (§2.8);
4. se construye una vez y no se rehace.

El orden: ficha entera, contenido escrito con cada cifra medida, los dos lectores, cada objeción medida, construir y
leer el PDF como el directivo.

## 1 · Para quién y cuánto

- **Público: el equipo directivo.** Lee la primera página en dos minutos y decide en euros. El anexo es para su
  equipo, que revisa si el trabajo está bien hecho y si las cifras cuadran.
- **Extensión:** el resumen, lo que se ha encontrado, los límites y las recomendaciones caben en **dos páginas A4**. El
  anexo empieza en página nueva y el total no pasa de **tres**. Si no cabe, se quita texto; la letra no se reduce.
- **Las palabras, repartidas antes de escribir.** Una página A4 con la hoja de impresión del §6 lleva unas 550
  palabras. Cada apartado tiene su tope:

  | Apartado | Tope de palabras |
  |---|---|
  | título y resumen, con la petición | 300 |
  | lo que hemos encontrado | 400 |
  | límites | 100 |
  | recomendaciones | 200 |
  | anexo | 500 |

  La petición del informe fija cuántas viñetas, evidencias, límites y partes del anexo pide, y comprueba antes de
  lanzarse que caben en estos topes. El script cuenta las palabras de cada apartado y para si alguno pasa de su tope,
  antes de imprimir el PDF.

## 2 · Antes de escribir una línea

1. **El lector y lo que decide.** Qué tiene que aprobar el equipo directivo al acabar la primera página. La petición del
   informe empieza por aquí, no por el código ni por las comprobaciones.
2. **El dinero.** Qué cifra en euros resume el problema con los datos que ya hay: lo perdido, lo reclamado, lo
   pendiente. Si no hay ninguna, se escribe «no consta» y por qué.
3. **De qué se parte.** Las preguntas aprobadas en la ficha del caso (paso 1) y las palancas con su KPI (paso C). El
   informe contesta lo que ya se puede contestar sin modelo.
4. **Los términos del caso, fijados.** De dos a cuatro, definidos una vez en el informe, cada uno con un solo nombre:
   nunca dos palabras para lo mismo. Las palabras del método (suceso, entidad, cosecha, régimen, desarrollo,
   validación) no salen.
5. **Los periodos, sin doble lectura.** Un año junto a «doce meses» se lee como el año natural. Se dice «en su primer
   año como clientes» o «en los doce meses siguientes a su alta». Un periodo parcial no se compara con uno completo.
6. **Cada indicador, definido en las reglas de negocio** antes de escribir la petición: qué se cuenta, sobre qué
   población y en qué periodo. Si el informe da una cifra cuyo criterio no está en las reglas, se para y el criterio va
   antes a las reglas, por la cascada del caso.
7. **Lo que ya falló** en los informes anteriores: se repasa antes de escribir la petición.
8. **El contenido, antes que el código.** Se lee el análisis entero y se saca la lista de mensajes, agrupados por tema:
   objetivo, hallazgos, dónde actuar y qué se recomienda. Se quita lo que no es una conclusión, como una técnica o un tipo
   de gráfico. Si un mensaje se queda en lo general, se pide su detalle y se repite. De esa lista salen el título, las
   viñetas, las evidencias y las recomendaciones, que se escriben
   primero como texto, con cada cifra medida, después de leer entera la ficha: el objetivo, su guardarraíl y la
   decisión que apoya. Ninguna recomendación va contra el objetivo. Los dos lectores del §7 leen ese texto antes de
   construir, y cada objeción suya se comprueba con los datos antes de aceptarla. Solo con el contenido cerrado se
   escribe el script.

## 3 · La estructura

El orden es el de la pirámide. El título y la primera viñeta dan el impacto de negocio. Las demás viñetas y «Lo que hemos
encontrado» dan las conclusiones que lo sostienen. La base de cada evidencia y el anexo dan la prueba. Cada impacto sale
de una evidencia.

**Dentro de cada parte, de lo general a lo concreto.** Después del impacto, las viñetas, las evidencias, las tablas
del anexo y sus columnas siguen la jerarquía del caso que fijan sus reglas de negocio: primero el todo (la empresa, el
centro, la región) y después lo más concreto (el producto, el cliente, la unidad). El impacto en dinero sigue yendo
primero. La misma granularidad se mantiene de arriba abajo, y lo que salga de ese orden lleva su motivo.

Tres niveles de título.

| Nivel | Qué es | Contenido |
|---|---|---|
| H1 | título del informe | **la conclusión**, no el tema. Debajo, «Informe para el equipo directivo», el periodo de los datos, la fecha de cierre y la de emisión |
| H2 | **Resumen ejecutivo** | de cuatro a seis viñetas, cada una con su cifra en negrita y **la primera en dinero**. Después, «Se pide al equipo directivo que apruebe N acciones:» y una **lista numerada** con el nombre de cada una. Si una acción activa las demás, se cierra con esa frase en negrita y el porqué en letra normal |
| H2 | **Conclusiones y recomendaciones** | con tres H3 |
| H3 | Lo que hemos encontrado | **una evidencia por viñeta del resumen, en el mismo orden**: su conclusión abreviada en negrita, de pocas palabras, y detrás la base, es decir, cuántos, de qué periodo, de qué población y con qué se compara. No repite la frase de su viñeta: añade solo la base. Ninguna dice lo contrario que su viñeta |
| H3 | Límites | lo que el informe no sabe y lo que no se puede leer en sus cifras: periodos incompletos, poblaciones parciales, que una deuda pendiente no es una pérdida, que una diferencia entre grupos no prueba la causa |
| H3 | Recomendaciones | numeradas como en el resumen, con el mismo nombre, en negrita y sin subrayar. Cada una en tres partes: **qué se hace**; **quién (el cargo, nunca el nombre de una persona) y para cuándo**, con «pendiente» si no consta; y **de qué hallazgo sale, con su cifra**. No se escribe la causa, porque sin modelo no está probada, ni lo que supone cada acción en euros, que lo calcula el business case |
| H2 | **Anexo: trabajo realizado** | para el equipo del directivo, en página nueva: las tablas usadas y su periodo, los pasos seguidos, cada consulta con su respuesta en una o dos frases, la protección de datos (§4), el fichero de `informes/` de donde sale cada cifra y, al final, las fuentes externas numeradas |

**El modelo del caso no es una recomendación más.** Entre lo que se pide suele estar construirlo. Se presenta como la
fase siguiente que el equipo directivo aprueba con lo que contestará. El informe no lo presenta como un descubrimiento.

## 4 · Cifras y palabras

- **Cada cifra con su población, su periodo y con qué se compara; dos cifras por frase como mucho.** Nada de explicar
  el método en el resumen ni en las conclusiones: va al anexo.
- **Cada cifra es la de su JSON** y sale igual en todo el informe, con la misma precisión: euros sin decimales en
  importes grandes, un decimal en porcentajes, coma decimal y punto de miles.
- **No se afirma más de lo que enseñan las cifras.** «Sube», «cada año» o «es mayor» solo si las cifras lo enseñan en
  todos los años o grupos que se nombran. Una diferencia entre grupos se describe; no se dice que sea la causa.
- **Grupos pequeños:** menos de 30 entidades no hacen conclusión.
- **Referencias externas:** una cifra de fuera (el coste de un día, la media del sector) lleva su fuente numerada y se
  dice que es de fuera.
- **Datos personales.** Se exploran ya protegidos (paso 2a), y lo que el caso prohíbe no se cruza para sacar
  conclusiones. El anexo lo dice en dos o tres frases, sacadas del documento de protección de datos del caso: qué datos personales se
  protegieron y cómo (código con clave secreta o supresión); que es una seudonimización, así que siguen siendo datos
  personales; y que se protegieron antes de que los datos llegaran al análisis, con el protocolo de protección de datos,
  de modo que quien analizó nunca vio
  los originales. Se nombra el cargo de quien lo aprobó, no a la persona. El apartado entero va en el informe final.

## 5 · Las consultas

El paso 4 ya dejó medidas, sobre las tablas de análisis, las cifras que espera este informe: se toman de su JSON. Este
paso añade consultas generales sobre todas las tablas del caso, para dar el tamaño del negocio y del problema. En
Python cada una son pocas líneas de pandas.

«Suceso» es lo que se cuenta en el caso (una factura, una reclamación, una visita) y «entidad», quien lo hace (un
cliente, un paciente). **Esas dos palabras sirven para escoger la consulta: en el informe cada pregunta se escribe con
las palabras del caso** («¿Cuántas facturas se emiten de media al mes?»).

| # | Pregunta general | Cómo se hace en pandas |
|---|---|---|
| 1 | ¿Cuántos sucesos hay de media al mes? | `df.groupby(df["fecha"].dt.to_period("M")).size().mean()` |
| 2 | ¿Cuántas entidades distintas hay de media al mes? | lo mismo con `["id"].nunique()` |
| 3 | ¿Qué parte de las entidades tiene más de un suceso? | `(df.groupby("id").size() > 1).mean()` |
| 4 | ¿Cuánto tiempo pasa de media entre un suceso y el siguiente? | ordenar por `id` y fecha; `groupby("id")["fecha"].diff().dt.days.mean()` |
| 5 | ¿Cuántas veces le ocurre a cada entidad? | `df.groupby("id").size().value_counts().sort_index()` |
| 6 | ¿Cuál es la media de sucesos por entidad, y entre las que repiten? | `.mean()` del recuento, con y sin las que tienen uno |
| 7 | ¿Cuánto supuso en el último año completo? | suma de la medida (días, importe) en ese año; **suele ser la cifra en euros del resumen** |
| 8 | ¿Cómo cambia una medida entre dos grupos? | `groupby("grupo")["medida"].mean()` y el número de cada grupo |
| 9 | ¿Qué parte de un grupo acaba en un desenlace? | `groupby("grupo")["desenlace"].mean()` |
| 10 | ¿Qué parte ocurre dentro de una ventana tras otro suceso? | unir cada suceso con el siguiente de la misma entidad y contar los que caen a N días o menos |

Solo entran las que tienen sentido en el caso. Si una no se puede contestar con los datos, se quita y el anexo dice por
qué. Las respuestas salen de un script del caso que deja un JSON en `informes/`, con su `fecha_datos`. El informe lo lee
sin calcular nada nuevo.

## 6 · El formato: HTML A4 que se imprime a PDF

Un HTML con forma de documento A4, que se imprime a PDF. Se entregan los dos ficheros. El HTML se monta en su propio
script; no se usa `informe.py`, que pagina pantallas. De `assets/graficos.py` se usa `numero()` para escribir las cifras.

- **Sin gráficos.** Si una conclusión no se entiende sin uno, como mucho uno: su título dice la conclusión, el
  subtítulo da la medida, la unidad y el periodo, las barras empiezan en cero y llevan su cifra, y la fuente va debajo,
  en palabras del lector. Se dibuja con `graficos.py`.
- Hoja de estilo de impresión:
  - `@page { size: A4; margin: 20mm; }`;
  - fondo blanco y texto `#0b0b0b`;
  - letra `"Segoe UI"` a 11 pt e interlineado 1,4;
  - H1 a 18 pt, H2 a 14 pt y H3 a 12 pt, los tres en negrita y sin color;
  - listas con su marca: viñeta o número, nunca `list-style: none`;
  - negrita solo en las cifras del resumen, los rótulos y la entrada de la frase final; nunca un párrafo entero;
  - sin subrayado, sin colores por nivel, sin recuadros, sombras ni iconos;
  - el anexo empieza en página nueva, con `break-before: page`.
- El PDF sale del HTML con Edge sin ventana. Probado el 04/10: sale en A4 (595 × 842 puntos) y respeta los saltos de
  página. Edge puede devolver el control antes de terminar de escribir el PDF: el script espera a que el PDF exista y
  deje de crecer, y solo entonces lo comprueba.

```
msedge --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=<ruta>\informe_ejecutivo.pdf "file:///<ruta>/informe_ejecutivo.html"
```

## 7 · Cómo se comprueba

Lo comprueba quien lo hace, en este orden, antes de entregarlo:

1. **Palabras y páginas.** Antes de imprimir, el script cuenta las palabras de cada apartado contra su tope (§1). Después,
   con `pypdf`: las dos primeras páginas llevan todo menos el anexo. El total no pasa de tres.
2. **Cifras:** cada una es la de su JSON (el script para si no coincide), con un `exigir()` delante de cada frase que
   nombra un grupo o un sentido («sube cada año», «no explica»). Con «cada año», lo comprueba año a año.
3. **Palabras:** una guardia `sin_jerga()` en el script para si encuentra una palabra del método, un sinónimo de un
   término fijado o una palabra que se lee de dos formas. Su lista sale del §2.
4. **Coherencia:** ninguna viñeta del resumen contradice su evidencia; cada recomendación sale de una evidencia y
   lleva su cifra; cada recomendación tiene el mismo nombre en el resumen y en su apartado.
5. **Leído montado, como lo lee el lector.** Se pasa el PDF a imagen y se leen las tres páginas enteras, frase a
   frase, como un directivo: cada viñeta con su cifra, cada periodo sin segunda lectura, qué se pide y a quién. Leer el
   texto sacado del PDF no basta: no enseña una lista sin marcas ni un párrafo entero en negrita.

Después, antes de que lo reciba la persona responsable, lo leen tres lectores que no lo han hecho y no se ven entre
sí: un lector que lo lee como el directivo que lo recibe, solo con el PDF; un revisor que audita sus cifras, sus
conclusiones y este patrón con los datos delante; y quien hizo el informe, que rehace las cifras principales por otro
camino. Si el directivo
no sabe decir qué se le pide aprobar, el informe no se entrega. Después, **la persona responsable lo revisa al recibirlo**.

## 8 · Lo que cambia en cada caso

- Qué es «suceso» y qué es «entidad», cuáles de las diez preguntas generales tienen sentido y con qué palabras del
  caso se escriben.
- Los términos fijados, la cifra en euros, lo encontrado, los límites, las acciones, sus responsables y la acción que
  activa las demás.
- Lo que no cambia: el público, la extensión, los tres niveles de título, las recomendaciones en tres partes, el anexo
  para el equipo, el formato A4 a PDF y las comprobaciones.
