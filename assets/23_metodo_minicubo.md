---
titulo: El método del minicubo, cuándo se usa y cómo se pasa de una pregunta a una lista de oportunidades
fecha_documento: 2026-11-07
dueno: equipo de análisis de datos
---

# El método del minicubo

**Qué es.** Una tabla que calcula varias métricas para cada valor de cada dimensión, sin cruzar dimensiones entre sí.
Cruzarlas todas daría más combinaciones de las que se pueden mirar. Barrerlas de una en una cabe en una tabla.

**Para qué sirve.** Para saber dónde mirar. Enseña qué valores destacan en cada dimensión, y solo esos se cruzan después.

**Cuándo se usa.** La pregunta es qué perfil, qué factores o dónde. Hace falta una tabla con una fila por unidad de
análisis, al menos una métrica de negocio y varias dimensiones. Vale para cualquier decisión de ubicación: dónde comprar,
abrir o cerrar un local, o cómo se reparte la competencia.

**Cuándo no se usa.** Los embudos, las cohortes, la evolución en el tiempo, la relación entre dos cifras continuas y la
predicción tienen su propia técnica.

## Los pasos

### 1 · Dar el contexto

En un chat nuevo se pasa este documento a la IA con dos peticiones separadas: primero, que lo entienda y lo explique;
después, que construya. Así los errores de planteamiento salen antes de escribir código.

### 2 · Elegir métricas y dimensiones

Las métricas son los indicadores de las palancas del negocio. Las dimensiones salen de la lista de todas las columnas,
borrando las que no aportan, para no dejarse ninguna sin pensar.

### 3 · Preparar la tabla

Cada dimensión va en tramos, con un prefijo que los ordene (`01_`, `02_`), porque una dimensión con cientos de valores
no se puede leer. Cada métrica tiene que ser comparable entre valores: si hay que ajustarla, se ajusta aquí.

### 4 · Construir

Se construye paso a paso, revisando el código que escribe la IA. Se usa la mediana, porque un caso extremo no la mueve,
y cada valor lleva su número de casos. El recuento puede ocultarse al enseñar el resultado, pero siempre se calcula.

### 5 · Recorrer una métrica cada vez

Se empieza por la métrica más general, con un gráfico ordenado por dimensión. Lo que sale se anota antes de pasar a la
siguiente métrica.

### 6 · Validar lo que sale

Cada resultado es esperable, raro sin importancia o sospechoso. Lo sospechoso se baja a un registro concreto hasta
encontrar la causa. Se arregla en el origen y se repite toda la cadena hasta el minicubo.

### 7 · Crear la métrica que falta si lo que sale es obvio

Una conclusión obvia confirma los datos, pero no ayuda a decidir: lo grande factura más. Se crea la métrica que relaciona
ingreso y coste, se añade a la tabla y se repite desde el paso 4.

### 8 · Tirar del hilo

Con los valores que destacan se define un perfil y se filtra la tabla. Su distribución dice qué puede esperar quien actúe
sobre ese perfil. Cruzarlo con una segunda métrica, con los cortes fijados antes, separa los casos que interesan.

### 9 · Bajar de nivel

Se cruzan solo las dimensiones elegidas, con un mínimo de casos. El análisis se cierra con una lista concreta de
oportunidades.

## El código

El ejemplo es una cadena de tiendas, con una fila por tienda.

```python
dimensiones = ["zona", "formato", "tramo_superficie"]
metricas = ["ventas", "rentabilidad"]
minimo = 30                                   # se fija antes de mirar, según el caso
assert len(set(dimensiones)) == len(dimensiones)

# los vacíos se nombran: groupby los perdería sin avisar
df[dimensiones] = df[dimensiones].fillna("sin_dato")

# una fila por tienda y dimensión
largo = df[dimensiones + metricas].melt(id_vars=metricas, var_name="dimension", value_name="valor")
assert len(largo) == len(df) * len(dimensiones)

# una fila por valor de cada dimensión
minicubo = (largo.groupby(["dimension", "valor"])
            .agg(casos=("ventas", "size"),
                 ventas=("ventas", "median"),
                 rentabilidad=("rentabilidad", "median"))
            .reset_index())
assert minicubo.groupby("dimension")["casos"].sum().eq(len(df)).all()

# paso 5: una métrica, un gráfico por dimensión
for dimension, tabla in minicubo.groupby("dimension"):
    tabla = tabla[tabla["casos"] >= minimo].sort_values("rentabilidad")
    tabla.plot.barh(x="valor", y="rentabilidad", title=dimension)

# paso 8: el perfil y lo que se puede esperar de él
perfil = df[df["zona"].isin(["norte", "este"]) & (df["formato"] == "calle")]
print(len(perfil), perfil["rentabilidad"].describe())
perfil["rentabilidad"].plot.hist(bins=20)
perfil.plot.scatter(x="ventas", y="rentabilidad")

# paso 9: cruzar solo lo elegido
nivel_2 = (perfil.groupby(["zona", "tramo_superficie"])
           .agg(casos=("rentabilidad", "size"), rentabilidad=("rentabilidad", "median"))
           .query("casos >= @minimo")
           .sort_values("rentabilidad", ascending=False))
```

Las variantes de la construcción y la comprobación de una cifra contra la tabla original están en
`18_consultas_interactivas.md` §16. La tabla de puntos que sale de un minicubo está en `scorecard_de_riesgos/`.

## Lo que hay que vigilar

- Un valor con pocos casos no se interpreta, por alto que salga.
- Si se filtra por una parte de la métrica, el resultado sube por construcción y hay que decirlo.
- Una variable con tope acumula casos en el máximo: se cuentan y se repite el análisis sin ellos.
- Si una métrica se estimó con las dimensiones, parte de sus diferencias viene de esa estimación.
- Los cortes de un perfil o de un cuadrante se fijan antes de mirar el resultado.
- Un supuesto solo cambia con una fuente o con la persona de negocio.
- El minicubo describe diferencias y no demuestra sus causas.

## Lo que deja

- El minicubo, con el recuento de cada valor.
- Lo que sale en cada métrica y lo que se validó o se arregló.
- El perfil, cuántos casos tiene y qué se puede esperar de él.
- La lista de oportunidades.
