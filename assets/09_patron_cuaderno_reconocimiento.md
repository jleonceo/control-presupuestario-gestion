---
titulo: El reconocimiento de los datos de un caso se entrega en un cuaderno ejecutado, que tira del hilo con consultas interactivas sobre los datos sin limpiar y acaba en lo encontrado y en lo que habrá que preparar
fecha_documento: 2026-10-08
dueno: equipo de análisis de datos
---

# Patrón del cuaderno de reconocimiento

Es la salida del paso 2c del recorrido. La lee quien prepara el paso 1 (aprobar el problema) y el paso 3 (el modelo de
datos). No es un informe para la dirección: ese es el ejecutivo del paso 4a, con los datos ya limpios.

El cuaderno enseña cómo se tiró del hilo. Cada consulta tiene su pregunta, su respuesta y la pregunta siguiente, para
que otra persona pueda seguir el razonamiento y repetirlo.

## 1 · Qué datos y qué no

- **Los datos protegidos de `data/raw/`, tal como llegan, sin limpiar.** La suciedad se ve y se apunta, no se corrige:
  corregir es del paso 3.
- **Nunca la reserva del paso 2**, que será la validación y que el caso guarda fuera de `data/raw/`. Ni para
  mirar una fila.
- **Nada se escribe en `data/`.** Lo que se calcule vive en memoria dentro del cuaderno.
- **Las cifras son provisionales** y el cuaderno lo dice al principio y al final.

## 2 · Dónde va y con qué se ejecuta

- Ruta: `informes/reconocimiento/reconocimiento_de_los_datos.ipynb`, y sus figuras dentro del propio cuaderno.
- Intérprete: el del entorno del caso. Un kernel con el nombre genérico `python3` puede apuntar a otro Python de la
  máquina. Se registra un kernel propio del entorno dentro del entorno
  (`python -m ipykernel install --sys-prefix --name <entorno>`) y la primera celda de código comprueba
  el nombre del entorno y para si no es el del caso.
- Ejecución entera, sin la IA delante: con `nbclient` (en el entorno y en `environment.yml`), los avisos tratados
  como errores, y el cuaderno guardado con sus salidas.
- **En Windows, con `PYTHONUTF8=1`** en la sesión antes de ejecutarlo: sin él, `jupyter-execute` rompe las tildes.

## 3 · El orden de las secciones

| # | Sección | Qué contesta | Herramienta (`18_consultas_interactivas.md`) |
|---|---|---|---|
| 0 | Cabecera | qué es, con qué datos, de qué periodo, qué queda fuera y que las cifras son provisionales | — |
| 1 | Preparar la sesión | intérprete comprobado, opciones de pandas, lectura de cada tabla con sus tipos y las funciones propias | apartados 3 y 9 |
| 2 | Qué es una fila | la clave de cada tabla, si es única y cuántas entidades distintas hay | apartado 18, el grano |
| 3 | El perfil de cada tabla | filas, vacíos, rango de cada fecha, valores de cada categoría con su conteo y lo que no tiene dispersión | apartados 5, 9 y 18 |
| 4 | El proceso, desde las decisiones | qué hace la empresa y con qué reglas: tipo de operación y motivo frente a la decisión, y quién decide | apartado 13 |
| 5 | Los tiempos del proceso | días entre dos fechas del mismo hecho; una desviación de 0 es una regla fija | apartado 20, paso 3 |
| 6 | Dónde se pierde el dinero | importes por tipo de cliente, momento de la relación y resultado, con mínimo de casos | apartados 9 y 11 |
| 7 | Lo que llega tarde | cada control de la empresa frente al momento del daño | apartado 20, paso 5 |
| 8 | Las preguntas semilla | una subsección por palanca de la ficha, con sus preguntas contestadas una a una | todas |
| 9 | Más allá de la petición | anomalías y patrones que la empresa no ha planteado, con el minicubo para buscar perfiles | apartados 16 y 17 |
| 10 | Contraste con la petición | lo que hacen los datos frente a lo que cuentan el briefing y las reglas | apartado 20, paso 6 |
| 11 | Lo que falta | por cada pregunta, la columna que haría falta y no está, buscada antes de decirlo | apartado 20, paso 7 |
| 12 | La suciedad que se ve | lo que el paso 3 tendrá que corregir, sin corregirlo | — |
| 13 | Los gráficos | lo más importante de las secciones anteriores, en figuras | — |
| 14 | Lo que habrá que preparar | qué es una fila en cada tabla, qué claves cruzan, qué fechas hacen falta para ver cada entidad tal como estaba en un momento y qué tabla única pide cada pregunta. Y, para cada pregunta, lo que su método probable exige a los datos, por periodo: casos y malos para construir y para validar, y qué parte de cada variable clave falta en cada periodo; una variable que falta al construir y está en el uso, o al revés, se dice | apartado 20, paso 8 |
| 15 | Lo que encontré | la lista numerada para el paso 1 | — |

Un caso puede añadir secciones propias entre la 8 y la 12, con su motivo en la cabecera.

## 4 · Cómo se escribe cada bloque

- **Una pregunta por celda de código**, escrita en el comentario de la primera línea, con la clave de la combinación
  del framework (G, A, E, B y D del apartado 9 de `18_`).
- Detrás, una celda de texto «Lo que sale»: la respuesta con su cifra, su base (cuántos, de qué periodo) y la
  pregunta que abre. Si la respuesta no se sostiene con pocos casos, se dice.
- **Hallazgo, alerta e hipótesis, separados.** Un hallazgo está medido; una alerta pide comprobación; una hipótesis es
  una explicación posible que nadie ha medido.
- **Ninguna causa.** Una diferencia entre grupos se describe; no se dice por qué ocurre.
- **El texto, con la guía de redacción del caso**, títulos de los gráficos incluidos.

## 5 · Los gráficos

- **Al menos seis**, cada uno con su pregunta en el comentario de la celda.
- **El título dice la conclusión**, en positivo, sin coma y con una sola idea.
- **Cada grupo, con su número de casos** a la vista. Una proporción, con su intervalo si se compara.
- Tipos variados según lo que se compara: tiempo, reparto, perfiles del minicubo, distribución y cruces.
- Con `matplotlib` o `seaborn` directamente. Las piezas de `assets/` son para los informes y el cuadro de mando.

## 6 · «Lo que encontré»

- **Numerado**, una cosa por punto, con su cifra en negrita y la sección de donde sale.
- Primero lo que cambia las preguntas del caso: qué pregunta de partida se mantiene, cuál cambia y qué pregunta
  nueva sale.
- Después, lo demás: anomalías, reglas de la empresa que los datos enseñan y lo que falta.
- **Al final, los criterios que tiene que fijar la persona responsable**, uno por línea, y cada uno con la pregunta
  del caso a la que sirve. «Pregunta» solo nombra las preguntas del caso. Lo demás es un **criterio**, que es lo que hay
  que fijar para poder contestarlas, como una definición, un horizonte o cómo se lee un registro.
- **Antes de escribir un criterio, se busca en las reglas de negocio y en el briefing**, y cada uno dice dónde se
  buscó (por ejemplo, «reglas de negocio §3 y §6, no lo fijan»). Lo que ya está fijado no se pregunta: se aplica. Van en tres
  listas:
  - **para el paso 1**, los que cambian el planteamiento de una pregunta y las reglas no fijan;
  - **lo que ya dicen las reglas**, con su apartado, si el cuaderno lo tuvo que aplicar;
  - **para el paso 3**, los de limpieza, que se deciden midiendo si cambian alguna respuesta.
  En el primer cuaderno, cuatro de los cinco criterios ya estaban en las reglas.

## 7 · Cómo se comprueba desde fuera

- El cuaderno se ejecuta otra vez de principio a fin, sin errores ni avisos, y da las mismas cifras.
- La primera celda enseña el nombre del entorno del caso.
- La huella de `data/` es la misma antes y después.
- Ninguna celda lee la reserva del paso 2: se busca su ruta en el cuaderno.
- Tres cifras del perfil se rehacen por otro camino (filas de cada tabla, por ejemplo) y coinciden.
- Cada sección de la tabla del apartado 3 existe y tiene su «Lo que sale».
- Cada criterio de la última lista se busca en las reglas y en el briefing antes de llevarlo a la persona responsable.
  Si ya está fijado, se pasa a «lo que ya dicen las reglas».
