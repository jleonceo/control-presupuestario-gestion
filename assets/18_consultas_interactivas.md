---
titulo: Consultas interactivas, la caja de herramientas para interrogar un conjunto de datos con pandas, y el orden del reconocimiento de los datos al principio de un caso
fecha_documento: 2026-10-08
dueno: equipo de análisis de datos
---

# Consultas interactivas

## 1 · Qué son y para qué sirven

Una consulta interactiva es una pregunta corta que se le hace a los datos, y cuya respuesta da la pista para la
siguiente. Se trabaja tirando del hilo, interrogando a los datos: ¿qué productos se venden más?, ¿en qué tiendas?, ¿qué
clientes devuelven más?, ¿pasa igual en todos los tipos de producto? Son preguntas dirigidas, distintas de las
consultas de un informe, que se lanzan una vez y tardan.

Python sirve bien para esto porque trabaja en memoria: con conjuntos de tamaño razonable, la respuesta es casi
instantánea. En un análisis de este tipo se hacen cientos de consultas, y dominar las técnicas permite obtener justo lo
que se busca, solo eso, cuando se busca y con el menor código posible.

Sirve en tres situaciones:

- **al principio de cualquier caso**, para saber qué hace la empresa, qué información recopila y qué le falta antes de
  elegir un método (apartado 20);
- cuando la petición es «analiza estos datos», sin preguntas cerradas, y hay que encontrar patrones y perfiles;
- dentro de cualquier caso, para contestar las preguntas de la petición y comprobar cada hallazgo desde otro ángulo.

## 2 · Las diez técnicas

| # | Técnica | Qué contesta | Apartado |
|---|---|---|---|
| 1 | Selección avanzada de columnas | qué variables miro | 4 |
| 2 | Filtro avanzado de registros | sobre qué registros pregunto | 5 |
| 3 | Método `query()` | la pregunta escrita casi como se diría | 6 |
| 4 | Ordenar registros y columnas | qué va primero | 7 |
| 5 | Consultas top N | cuáles son los mayores, los menores, los primeros y los últimos | 8 |
| 6 | Framework de las consultas agrupadas | cualquier pregunta por grupos: agrupar, elegir, resumir | 9 a 12 |
| 7 | Tablas cruzadas | cómo se reparten dos variables entre sí | 13 |
| 8 | Tablas dinámicas | lo mismo, con varias variables a cada lado y varias medidas | 14 |
| 9 | Minicubo | todas las medidas precalculadas para cada valor de cada dimensión | 16 |
| 10 | Scorecard sobre el minicubo | qué cabe esperar de una combinación de rasgos, aunque nunca haya ocurrido | 17 |

Además, resaltar la información de una tabla para verla de un vistazo (apartado 15). Antes de contar o promediar nada,
las comprobaciones del apartado 18.

## 3 · Preparar la sesión de consultas

Tres cosas antes de la primera pregunta:

```python
import pandas as pd
pd.options.display.min_rows = 6      # una tabla larga se ve con 3 filas arriba y 3 abajo, sin llenar la pantalla
```

- **Leer con los tipos buenos.** Las fechas, con `parse_dates=["fecha"]`; el separador, con `sep=";"` si es el caso; y
  el identificador como índice con `index_col="id"` cuando se va a consultar por él. Una fecha leída como texto no se
  ordena ni se filtra bien.
- **Nombres de columna limpios.** Sin espacios ni mayúsculas, se escriben sin comillas raras en `query()` (apartado 6).
  Se renombran con `df.rename(columns={...})` o con `df.columns.str.lower().str.replace(" ", "_")`.
- **Saber qué es una fila** antes de contar nada (apartado 18).

## 4 · Selección avanzada de columnas

Las columnas se eligen con corchetes, con dobles corchetes para varias, con la notación de punto o con `loc` e `iloc`:

```python
df["pais"]                 # una columna, como serie
df[["pais", "sector"]]     # varias, como tabla
df.loc[:, "pais"]          # con loc
```

La función `filter()` añade una forma de elegirlas por parte del nombre. Aunque se llame «filter», selecciona; no
filtra registros (sirve también para filas, por la etiqueta del índice, pero aquí se usa para columnas).

```python
df.filter(["pais"])                 # por nombre exacto (parámetro items)
df.filter(like="tipo")              # todas las que contienen «tipo» en el nombre
df.filter(regex="^importe_")        # por expresión regular
```

`df.filter(like="tipo")` sustituye a `df.loc[:, df.columns.str.contains("tipo")]`, más largo. Es la forma rápida de
contestar «¿qué variables son el tipo de algo?» o «¿qué columnas hablan de importes?».

Para elegir por tipo de dato, `select_dtypes`:

```python
df.select_dtypes(include="number")    # solo las numéricas
```

## 5 · Filtro avanzado de registros

**Por una lista de valores**, con `isin()`, que devuelve un booleano por registro:

```python
paises = ["España", "Portugal"]
df.loc[df["pais"].isin(paises)]     # los que están en la lista
df.loc[~df["pais"].isin(paises)]    # todos menos esos (la tilde niega)
```

Con indexación booleana sin `loc` (`df[df["pais"].isin(paises)]`) también funciona, pero `loc` funciona en todos los
casos y es la que se usa.

**Entre dos valores**, con `between()`. Sustituye al criterio compuesto con `&`:

```python
df.loc[df["importe"].between(1000, 2000)]
# equivale a df.loc[(df["importe"] >= 1000) & (df["importe"] <= 2000)]
df.loc[df["importe"].between(1000, 2000, inclusive="neither")]   # sin los límites
```

Incluye los dos límites por defecto (`inclusive="both"`); también `"left"`, `"right"` y `"neither"`.

**Por un trozo de texto**, con `str.contains()`. Sirve para encontrar todas las formas en que aparece algo: una calle
sola, en un cruce, como avenida o como paseo.

```python
df.loc[df["calle"].str.contains("CASTELLANA", na=False), "calle"].unique()   # todas las formas distintas
df.loc[df["tipo_vehiculo"].str.contains("moto", na=False, case=False)]       # sin distinguir mayúsculas
```

`na=False` evita el error cuando la columna tiene vacíos; `case=False`, que «Moto» y «moto» se pierdan.

**Valores únicos de varias columnas a la vez**, como un `SELECT DISTINCT`. `unique()` solo sirve para una columna:

```python
df["pais"].unique()                          # una columna
df[["pais", "sector"]].drop_duplicates()     # combinaciones que existen
```

## 6 · El método query()

`query()` escribe la consulta como texto. Es la forma más natural de interrogar a los datos, con dos límites: da menos
opciones que `loc` e `iloc`, y solo filtra registros, no columnas. Más que un método es otra forma de preguntar.

| Regla | Ejemplo |
|---|---|
| La consulta va entre comillas simples y los valores de texto entre dobles | `df.query('sector == "Alimentación"')` |
| Se usan `and`, `or` y `not` en lugar de `&`, `|` y `~` | `df.query('sector == "Alimentación" or sector == "Bebidas"')` |
| Un nombre con espacios va entre acentos graves | ``df.query('`Importe pedido` > 1000')`` |
| Entre dos valores, en forma corta | `df.query('1000 < importe < 2000')` |
| Comparar columnas entre sí | `df.query('cobrado == facturado')` |
| Operar dentro de la consulta | `df.query('facturado - cobrado == 0')` |
| Valores de una lista | `df.query('pais in ["España", "Portugal"]')` y `not in` |
| Una variable calculada fuera, con arroba | `media = df["importe"].mean()` y `df.query('importe > @media')` |
| Una lista calculada fuera, con arroba | `df.query('pais in @paises')` |
| El índice, con la palabra `index` | `df.query('50 < index < 100')` |
| Elegir columnas después | `df.query('50 < index < 100')[["fecha", "sector"]]` |

Sobre lo que devuelve se sigue operando: conteos, medias y cualquier resumen. «¿Cuál es el importe medio de las
operaciones de Alimentación en España o Portugal?» es

```python
df.query('(pais == "España" or pais == "Portugal") and sector == "Alimentación"')["importe"].mean()
```

y «los accidentes por debajo de la gravedad media, solo con dos columnas»:

```python
media = df["gravedad"].mean()
df.query('gravedad < @media')[["tipo_accidente", "gravedad"]]
```

## 7 · Ordenar

**Registros por el índice**, con `sort_index()` (`ascending=False` para descendente). Sirve para ordenar por una fecha
después de ponerla como índice:

```python
df.set_index("fecha_pago").sort_index(ascending=False)
```

**Registros por una o varias columnas**, con `sort_values()`; varias, en lista, y el sentido de cada una también en
lista:

```python
df.sort_values("importe")
df.sort_values(["importe", "pais"], ascending=[False, True])
```

**Columnas por orden alfabético**: `df.sort_index(axis=1)`.

**Columnas en un orden propio**, con `reindex()`. No cambia `df` si no se vuelve a asignar:

```python
# pocas columnas: la lista entera en el orden deseado (list(df.columns) da la de partida para copiar)
df.reindex(columns=["estado", "fecha", "importe", "pais"])

# muchas columnas: las que se mueven, delante, y el resto detrás
delante = ["estado", "cliente"]
resto = df.drop(columns=delante).columns.to_list()
df = df.reindex(columns=delante + resto)
```

## 8 · Consultas top N y de primero y último

```python
df["importe"].nlargest()                       # los 5 mayores (n=5 por defecto), como serie
df.nlargest(n=10, columns="importe")           # con todas las columnas del registro
df["importe"].nsmallest(3)                     # los menores
df.nsmallest(n=3, columns="importe")
df.groupby("pais")["importe"].nlargest(3)      # los 3 mayores de cada país
df.groupby("pais")["importe"].nsmallest(3)     # los 3 menores de cada país
df.value_counts("pais").nlargest(5)            # los 5 valores más frecuentes
```

Para los N valores más frecuentes no hay variable de análisis que pasar a `nlargest`: se combina con `value_counts()`.

**Ver el registro entero de los N mayores.** Con `df.nlargest(n, columns=...)`, o con el índice de la serie:

```python
df.loc[df["gravedad"].nlargest(3).index]
```

Se usa `loc`, no `iloc`: `iloc` toma posiciones y solo acierta mientras el índice sea 0, 1, 2… sin huecos.

**El primer y el último valor de cada grupo**, según el orden en que esté la tabla:

```python
df.groupby("pais")["importe"].first()
df.groupby("pais")["importe"].last()
```

Primero no es mínimo, ni último es máximo: depende de cómo esté ordenada la tabla, así que se ordena antes (por fecha,
para «la última compra de cada cliente»). Además, `first()` y `last()` saltan los vacíos y dan el primer y el último
valor no vacío.

## 9 · El framework de las consultas agrupadas

Al explorar es frecuente mirar los estadísticos de una variable por grupos de otra. Las combinaciones posibles son
muchas (un estadístico de una variable por un grupo, varios de varias por varios grupos…) y se resuelven todas con una
frase:

> una o varias variables de agrupación (con `groupby`), de una o varias variables de análisis (indexadas), por uno o
> varios estadísticos (con `agg`).

En pseudocódigo, `groupby()` + indexación + `agg()`:

```python
df.groupby(["pais", "sector"])[["importe", "cobrado"]].agg(["count", "mean"])
```

Los tres componentes:

- **agrupación**: `groupby()`, con lista si son varias;
- **análisis**: las columnas entre corchetes; dobles corchetes si son varias o si se quiere una tabla y no una serie;
- **estadísticos**: `agg()`, con lista si son varios (`count`, `size`, `mean`, `median`, `sum`, `max`, `min`,
  `nunique`, `std`…).

Casi cualquier pregunta de negocio se reformula a esta frase, y por eso es lo primero que se escribe al tirar del hilo.

### Variantes

Cada componente admite un solo elemento, y entonces sin lista:

```python
df.groupby("pais")["importe"].agg("count")
df.groupby("pais")["importe"].count()           # un solo estadístico, como método
df.groupby("pais")[["importe"]].count()         # devuelve tabla en lugar de serie
df.groupby("pais", as_index=False)["importe"].count()   # la agrupación como columna, no como índice
df.groupby("pais")["importe"].describe()        # un vistazo general por grupo
df.groupby("pais").size()                       # cuántas filas tiene cada grupo
```

`as_index=False` funciona también con varias variables de agrupación (comprobado con pandas 3.0.6; en versiones
antiguas solo funcionaba con una).

**`count` frente a `size`.** `count()` cuenta los valores no vacíos de la variable de análisis; `size()` cuenta filas.
Si la variable tiene vacíos, dan cifras distintas, y la buena depende de la pregunta (apartado 18).

Sin el componente de análisis se resumen todas las columnas; conviene elegir antes las numéricas:

```python
numericas = df.select_dtypes(include="number").columns
df.groupby("pais")[numericas].agg(["count", "mean", "max", "min"])
```

Sin el de agrupación se resume la tabla entera, traspuesta para leerla mejor:

```python
df.select_dtypes("number").agg(["count", "mean", "max", "min"]).T
```

Admite funciones propias, sin comillas:

```python
def nulos(x):
    return x.isna().sum()

df.select_dtypes("number").agg(["count", "mean", nulos]).T
```

Con nombre propio para cada resultado y una medida distinta por columna (la tupla es `nombre=(variable, estadístico)`),
también con columnas que no son números:

```python
df.groupby("sector").agg(importe_medio=("importe", "mean"),
                         ultima_fecha=("fecha", "max"))
```

y ordenado por varias medidas:

```python
(df.groupby("tipo_vehiculo").agg(conteo=("gravedad", "count"), media=("gravedad", "mean"))
   .sort_values(["conteo", "media"], ascending=False))
```

### Quitar el índice de varios niveles

`.reset_index()` pasa los grupos a columnas. Para tenerlo en formato largo (una fila por grupo, variable y
estadístico), con `stack()`:

```python
(df.groupby(["pais", "sector"])[["importe", "cobrado"]]
   .agg(["count", "mean"])
   .stack([0, 1])
   .rename_axis(["pais", "sector", "variable", "estadistico"])
   .reset_index(name="valor"))
```

`melt()` no sirve aquí: las columnas tienen dos niveles (variable y estadístico) y falla aunque se haga antes
`reset_index()` (comprobado con pandas 3.0.6: error de columnas que no existen). `stack([0, 1])` pasa los dos niveles a
filas; en pandas 2 hacía falta `future_stack=True`, que en la 3 ya es el comportamiento por defecto y se puede omitir.

### Cadenas largas

Las cadenas de métodos se parten en varias líneas metiendo la expresión entera entre paréntesis, como en los ejemplos
de arriba. Se puede también terminar cada línea con `\`, pero los paréntesis son más seguros: un espacio detrás de la
barra rompe el código.

### El mapa de las combinaciones

Lo que da potencia al framework es la combinación. Cada consulta elige una opción de cada componente de esta tabla, y
cualquier elección vale con cualquier otra. Con siete formas de agrupar, cinco de elegir el análisis y nueve de
resumir, más lo que se hace antes y después, el número de consultas posibles no tiene fin, y todas se escriben con la
misma frase.

| Componente | Opción | Cómo se escribe |
|---|---|---|
| **Agrupación** | G0 · ninguna: la tabla entera | `df[cols].agg([...]).T` |
| | G1 · una columna | `df.groupby("a")` |
| | G2 · varias columnas | `df.groupby(["a", "b"])` |
| | G3 · una serie calculada: el año de una fecha, unos tramos o una condición | `df.groupby(df["fecha"].dt.year)`, `df.groupby(pd.cut(df["x"], cortes))`, `df.groupby(df["x"] > 6000)` |
| | G4 · columna y serie calculada a la vez | `df.groupby(["a", df["fecha"].dt.year])` |
| | G5 · el vacío como un grupo más | `df.groupby("a", dropna=False)` |
| | G6 · los grupos como columnas | `df.groupby(["a", "b"], as_index=False)` |
| **Análisis** | A0 · todas las numéricas | `[df.select_dtypes("number").columns]` |
| | A1 · una, y sale una serie | `["x"]` |
| | A2 · una, y sale una tabla | `[["x"]]` |
| | A3 · varias | `[["x", "y"]]` |
| | A4 · columnas que no son números: fechas y texto | `("fecha", "min")`, `("texto", "nunique")` |
| **Estadísticos** | E1 · uno, como método | `.mean()`, `.size()`, `.describe()` |
| | E2 · uno, dentro de `agg` | `.agg("sum")` |
| | E3 · una lista | `.agg(["count", "sum", "mean", "median"])` |
| | E4 · funciones propias, sin comillas | `.agg(["count", nulos, p90])` |
| | E5 · una función de una línea | `.agg(lambda x: x.eq("rechazada").mean())` |
| | E6 · un nombre para cada resultado, con su columna y su estadístico | `.agg(solicitudes=("id", "count"), rechazo=("decision", lambda x: ...))` |
| | E7 · estadísticos distintos para cada columna | `.agg({"reclamado": ["count", "sum"], "recuperado": ["sum", "max"]})` |
| | E8 · el reparto de una categoría dentro de cada grupo | `["c"].value_counts(normalize=True)` |
| | E9 · los mayores, los primeros y los últimos de cada grupo | `["x"].nlargest(2)`, `.agg(["first", "last"])` |
| **Antes** | B1 · filtrar filas | `df.loc[cond]` o `df.query("...")` |
| | B2 · quedarse con los grupos que cumplen algo | `.groupby("a").filter(lambda g: len(g) > 300)` |
| | B3 · traer la variable de otra tabla | `df.merge(otra, on="id", validate="many_to_one")` |
| | B4 · calcular la variable que se analiza | `df.assign(dias=(df["cobro"] - df["vencimiento"]).dt.days)` |
| **Después** | D1 · ordenar por una o varias medidas | `.sort_values(["n", "media"], ascending=False)` |
| | D2 · quedarse con los primeros | `.nlargest(10)` |
| | D3 · pasar un nivel a columnas | `.unstack(fill_value=0)` |
| | D4 · formato largo | `.stack([0, 1]).reset_index(name="valor")` |
| | D5 · una medida que sale de otras | `.assign(parte=lambda t: t["recuperado"] / t["reclamado"])` |
| | D6 · la parte de cada grupo en el total | `.pipe(lambda s: s / s.sum())` |
| | D7 · preguntar al resultado | `.query("count >= 12 and mean > 30")` |
| | D8 · devolver la medida del grupo a cada fila | `df.groupby("a")["x"].transform("mean")` |

Tres cosas que no se ven a simple vista:

- Con tramos de `pd.cut`, pandas 3 solo enseña los tramos que tienen filas, porque `observed` vale `True` por defecto.
  Para ver también los vacíos se pone `observed=False`. En pandas 2 era al revés, y avisaba.
- Sin `dropna=False`, las filas con la agrupación vacía desaparecen sin aviso. Suelen ser las que tienen algo que
  contar, como las operaciones pendientes que todavía no tienen quién decide.
- Una función propia con un parámetro se escribe como una función que devuelve otra. Hay que darle nombre con
  `__name__`, porque ese nombre es el de la columna del resultado.

### Funciones propias dentro de `agg`

Una función propia recibe los valores de un grupo y devuelve una cifra. Se pasa sin comillas, en la lista o en una
tupla con nombre, y se mezcla con los estadísticos de pandas. Estas son las que más sirven al reconocer unos datos:

```python
def nulos(x):            # cuántos vacíos hay en el grupo
    return x.isna().sum()

def parte_nulos(x):      # qué parte del grupo está vacía
    return x.isna().mean()

def rango(x):            # distancia entre el mayor y el menor
    return x.max() - x.min()

def p90(x):              # el valor que deja por debajo al 90 % del grupo
    return x.quantile(0.9)

def moda(x):             # el valor más frecuente, también en texto
    m = x.mode()
    return m.iloc[0] if len(m) else float("nan")

def parte_si(x):         # qué parte del grupo vale «sí»
    return x.eq("sí").mean()

def coef_variacion(x):   # dispersión relativa: un 0 es una regla fija
    return x.std() / x.mean()

def mayores_que(umbral): # cuántos pasan de un umbral que se elige al llamarla
    def f(x):
        return (x > umbral).sum()
    f.__name__ = f"mayores_que_{umbral}"
    return f
```

Una función de una línea con `lambda` sirve para lo que se usa una sola vez: la parte de un valor
(`lambda x: x.eq("rechazada").mean()`), un percentil (`lambda x: x.quantile(0.95)`) o una cuenta con condición
(`lambda x: (x > 90).sum()`). Si se usa en varias consultas, conviene escribirla con `def` y con nombre.

### Cómo se combinan

Cada consulta nombra la opción que toma de cada componente. Por ejemplo, «los días de retraso del cobro por familia de
producto y medio de cobro» es B3 + B4 + G2 + A1 + E1 + D3:

```python
pag = cob.merge(fac[["id_factura", "fecha_vencimiento", "familia"]], on="id_factura",
                how="left", validate="many_to_one")                       # B3: traer el vencimiento
pag["dias_retraso"] = (pag["fecha_cobro"] - pag["fecha_vencimiento"]).dt.days   # B4: calcular la variable
pag.groupby(["familia", "medio_cobro"])["dias_retraso"].mean().unstack().round(1)  # G2 + A1 + E1 + D3
```

La forma de trabajar es cambiar una sola pieza cada vez. Esa misma consulta contesta otra pregunta si la agrupación
pasa a ser el año, si el estadístico pasa a ser `p90` o si el filtro de antes se queda con los clientes que acabaron en
reclamación. Cada respuesta dice qué pieza cambiar en la siguiente.

## 10 · Conteos de una variable dentro de otra

Es un caso del framework que se usa mucho: cuántas veces sale cada valor de una variable dentro de cada grupo de otra.

```python
df.groupby("pais")["sector"].value_counts()                    # con dos niveles de índice
df.groupby("pais")["sector"].value_counts().reset_index()      # como tabla, con la columna count
```

En versiones antiguas de pandas, `reset_index()` fallaba porque la serie del conteo se llamaba como la variable; se
arreglaba renombrándola antes (`.rename("conteo").reset_index()`). En pandas 3 ya se llama `count` y no hace falta.

Para combinaciones de varias columnas sin agrupar, de más a menos:

```python
df[["tipo_vehiculo", "tipo_accidente"]].value_counts().reset_index()
```

Lo mismo en forma de tabla es una tabla cruzada (apartado 13).

## 11 · Filtrar los grupos antes de calcular

Sirve para preguntas como estas, más frecuentes de lo que parece:

- el importe medio, solo de las compras con más de 3 productos;
- la facturación por oficina, solo de las oficinas con entre 2 y 5 empleados;
- el gasto máximo de cada cliente, solo de los clientes cuyo gasto medio pasa de 1.000 €;
- el importe medio por país, solo de los países con más de 100 operaciones.

Se hace en tres pasos: se agrupa, se quedan los grupos que cumplen la condición con `filter` y una función `lambda`, y
se vuelve a agrupar para la medida final.

```python
# los grupos que pasan (para ver cuáles son)
df.groupby("pais").filter(lambda g: len(g) > 100)["pais"].unique()

# la consulta entera
(df.groupby("pais").filter(lambda g: len(g) > 100)
   .groupby("pais")["importe"].mean())

# la condición puede ser cualquier medida del grupo: el máximo, solo donde la media pasa de 700
(df.groupby("pais").filter(lambda g: g["importe"].mean() > 700)
   .groupby("pais")["importe"].max())
```

Es la forma de poner un mínimo de casos por grupo antes de comparar. Un ejemplo completo, encadenando filtro de texto,
filtro de grupos y framework: «¿qué tipo de moto tiene accidentes más graves, sobre al menos 300 casos?»

```python
(df.loc[df["tipo_vehiculo"].str.contains("moto", na=False, case=False)]
   .groupby("tipo_vehiculo").filter(lambda g: len(g) > 300)
   .groupby("tipo_vehiculo")["gravedad"].mean()
   .sort_values(ascending=False))
```

## 12 · Primer y último valor por grupo

Va en el apartado 8 con el top N. Se repite aquí porque, dentro del framework, `first()` y `last()` son dos
estadísticos más: `df.groupby("cliente").agg(primera=("fecha", "min"), ultima=("fecha", "max"))` da las fechas extremas
sin depender del orden, y `first()` y `last()` dan el valor del primer y el último registro en el orden de la tabla.

## 13 · Tablas cruzadas

Para ver cómo se reparten dos variables entre sí. Es la forma más frecuente de revisar la relación entre dos variables
de tipo categoría:

```python
pd.crosstab(df["pais"], df["sector"])                          # conteos
pd.crosstab(df["pais"], df["sector"], normalize="all",          # proporciones sobre el total
            margins=True, margins_name="Total")                 # con totales
pd.crosstab(df["pais"], df["sector"], normalize="index")        # cada fila suma 1
pd.crosstab(df["pais"], df["sector"],
            values=df["importe"], aggfunc="mean").fillna(0)     # una medida de una tercera variable
pd.crosstab([df["tipo"], df["motivo"]], df["decision"], margins=True)   # varias variables en filas
```

Parámetros:

- `normalize`: `"all"` (sobre el total), `"index"` (sobre cada fila) y `"columns"` (sobre cada columna); da tanto por
  uno, no tanto por ciento;
- `margins` y `margins_name`: los totales y su nombre;
- `values` y `aggfunc`: la variable de análisis y la medida, en lugar del conteo.

`crosstab` no rellena los vacíos: se encadena `.fillna()`.

## 14 · Tablas dinámicas

Generalizan la tabla cruzada: varias variables en filas y en columnas, y varias medidas en cada celda. Es un método de
la tabla (`df.pivot_table`), no de pandas:

```python
df.pivot_table(index=["pais", "moroso"],
               columns=["sector", "estado"],
               values="importe",
               aggfunc=["count", "mean"],
               fill_value=0,
               margins=True, margins_name="Total")
```

Parámetros: `index` y `columns` (una variable o una lista), `values`, `aggfunc` (uno o una lista), `fill_value` y
`margins` con `margins_name`.

Con muchas variables a cada lado se vuelve difícil de leer de un vistazo. Un truco: rellenar los cruces sin datos con
un valor imposible (`fill_value=-999`) para distinguirlos de una media que de verdad es 0.

## 15 · Resaltar la información

Cuando la salida es grande, `style` resalta lo importante. Necesita la librería `jinja2` instalada en el entorno del
caso; si no está, se añade al entorno y a su `environment.yml`, o se prescinde de él.

```python
tabla = df.groupby("sector")[["importe"]].mean()
tabla.style.highlight_max().highlight_min(color="red")      # máximo y mínimo, encadenados; amarillo por defecto
tabla.style.highlight_null()                                 # los vacíos
tabla.sort_values("importe", ascending=False).style.bar(color="green")   # barras proporcionales, estilo hoja de cálculo

def mayor_que(valor, criterio=400):
    return "background-color: lightgreen" if valor > criterio else "color: red"

tabla.style.map(mayor_que)        # una regla propia, celda a celda
```

`style.map()` evalúa celda a celda y `style.apply()` columna a columna (el antiguo `applymap` es hoy `map`). Es una
ayuda para quien analiza en un cuaderno; los informes y el cuadro de mando siguen sus propias reglas de salida.

## 16 · El minicubo

Un cubo es una técnica de inteligencia de negocio: organiza la información en medidas (lo que se analiza) y dimensiones
(desde dónde se mira), y precalcula las medidas en los cruces de dimensiones, para que un dato se recupere sin
calcularlo en el momento. El minicubo lo simplifica para el análisis: precalcula las medidas para cada valor de cada
dimensión, sin cruzarlas. Así, mirar el conjunto desde otro ángulo es cambiar una etiqueta.

Se construye en tres pasos:

```python
# 1. elegir dimensiones y medida
dimensiones = ["pais", "sector", "actividad", "estado"]
medida = "importe"
minicubo = df[dimensiones + [medida]]

# 2. pasar las dimensiones a formato largo: una fila por registro y dimensión
minicubo = minicubo.melt(id_vars=medida)          # columnas: importe, variable, value

# 3. resumir la medida por dimensión y valor
minicubo = minicubo.groupby(["variable", "value"])[medida].agg(conteo="count", media="mean")
```

Si la medida es una suma, se guardan el conteo y la suma, y la media se calcula después como suma entre conteo:

```python
cubo = (df[dimensiones + [medida]].melt(id_vars=medida)
          .groupby(["variable", "value"])[medida].agg(["count", "sum"])
          .assign(media=lambda x: x["sum"] / x["count"]))
```

Cómo se usa:

```python
minicubo.loc["sector"].plot.bar()       # una dimensión entera, con su conteo y su media
minicubo.loc["estado"]                  # otra, cambiando la etiqueta
minicubo["media"].nlargest(10)          # los diez valores, de cualquier dimensión, con la media más alta
```

Lo último da los perfiles: qué rasgos tienen las operaciones con más importe, o los accidentes más graves. Un valor con
pocos casos sube a lo alto de esa lista por azar (un valor con 2 registros puede encabezarla), así que la lista se mira
con su conteo al lado y por encima de un mínimo de casos.

**Cada cifra del minicubo se comprueba contra la tabla original** con una consulta: la media de un valor en el cubo es
la de los registros con ese valor.

```python
df.loc[df["estado_meteorologico"] == "Lluvia intensa"].agg(conteo=("gravedad", "count"),
                                                            media=("gravedad", "mean"))
```

La comprobación hay que hacerla también sobre los conteos, y de más de una dimensión. Si una dimensión entra dos veces
en la lista, el cubo cuenta el doble de registros en sus valores y la media sigue saliendo bien, así que una
comprobación que solo mire la media u otra dimensión no lo caza.

El minicubo es también la base de la tabla de puntos de un scorecard (`scorecard_de_riesgos/`).

Este apartado da la construcción. Cuándo se usa y cómo se trabaja, de la pregunta a la lista de oportunidades, está en
`23_metodo_minicubo.md`, que se abre entero antes de calcular.

## 17 · El scorecard sobre el minicubo

Con el minicubo se puede estimar el resultado de una combinación de rasgos aunque nunca haya ocurrido: se toman las
filas de sus valores y se combinan sus medias. Es la idea de los scorecards de riesgo, que los bancos siguen usando y
que sirven cuando, por el motivo que sea, no se puede hacer un modelo predictivo. Sobre un evento de sí o no, como el
impago, se calcula el riesgo de cada atributo (su proporción de impagos), se le dan unos puntos y el riesgo de una
operación es la suma de los puntos de sus atributos. La misma idea vale para una media (el importe esperado, la
gravedad esperada) y para casi cualquier caso de negocio.

Se hace en tres pasos:

```python
# 1. comprobar que la combinación no está en los datos; si está, su media real manda
df.query('estado == "Nevando" and edad == "DE 10 A 14 AÑOS" and vehiculo == "Ciclomotor"')

# 2. las filas del minicubo de esos valores (con el índice quitado)
escenario = ["Nevando", "DE 10 A 14 AÑOS", "Ciclomotor"]
filas = minicubo.reset_index().query("value in @escenario")

# 3. combinar sus medias
estimacion = filas["media"].mean()
```

Es una estimación rápida y sin validar, con tres límites que hay que decir siempre:

- cada media pesa lo mismo aunque una venga de dos casos y otra de novecientos;
- suma los rasgos como si fueran independientes, y los rasgos suelen ir juntos;
- si un valor del escenario se escribe distinto que en el minicubo, la fila no sale y la media se hace con menos rasgos
  sin avisar: se cuenta que salen tantas filas como rasgos tiene el escenario.

Sirve para orientar. Para predecir con una cifra que se pueda defender están la tabla de puntos del scorecard, que se
construye y se valida con un periodo posterior, y los modelos del paso de modelado.

## 18 · Antes de contar o promediar

Cinco comprobaciones que deciden si una consulta dice lo que parece:

- **El grano.** Antes de contar, saber qué es una fila. En una tabla de accidentes con una fila por persona implicada,
  contar filas da personas, no accidentes. Los accidentes se cuentan con `df["expediente"].nunique()`.
- **Los códigos.** Una columna numérica que es un código (una gravedad codificada por tipo de asistencia, con un número
  aparte para «se desconoce») no se promedia ni se ordena como cantidad: se cuenta por valor, y los códigos de «se
  desconoce» se apartan antes. Qué significa cada código lo dice la documentación de la fuente.
- **Los vacíos.** Rellenar un vacío con 0 lo mezcla con el 0 de verdad. Un vacío se rellena solo si la documentación
  dice qué significa; si no, se cuenta aparte. Y `count` y `size` dan cifras distintas cuando hay vacíos (apartado 9).
- **El mínimo de casos.** Un grupo con pocos registros no se compara ni se pone en un ranking sin decirlo: se filtra
  antes (apartado 11) o se enseña con su conteo.
- **Lo que no tiene dispersión.** Un tiempo, un importe o un porcentaje igual en todos los registros no es un
  comportamiento: es una regla de la empresa o del sistema que genera los datos. Se ve con `describe()` (desviación 0,
  mínimo igual al máximo) y se pregunta de dónde sale antes de usarlo como hallazgo (apartado 20).

## 19 · Ejemplos de preguntas y su consulta

Sobre una tabla de accidentes de tráfico de una ciudad, con una fila por persona implicada, una pregunta por técnica:

| Pregunta | Técnica | Consulta |
|---|---|---|
| ¿Cuántos accidentes hay? | grano | `df["expediente"].nunique()` |
| ¿Cuántos por distrito? | framework | `df.groupby("distrito")["expediente"].nunique()` |
| ¿Los tres distritos con más? | top N | `...nunique().nlargest(3)` |
| ¿Los tres registros más graves, enteros? | top N | `df.nlargest(3, "gravedad")` o `df.loc[df["gravedad"].nlargest(3).index]` |
| ¿Dos columnas concretas? | columnas | `df.filter(["distrito", "tipo_accidente"])` |
| ¿Qué variables son «tipo» de algo? | columnas | `df.filter(like="tipo")` |
| ¿Accidentes en dos distritos, o en todos menos esos? | filtro | `df.loc[df["distrito"].isin(lista)]` y con `~` |
| ¿Cuántos en cada uno de esos dos? | filtro y framework | `df.loc[df["distrito"].isin(lista)].groupby("distrito")["expediente"].nunique()` |
| ¿En qué formas aparece una calle (sola, en cruces)? | filtro de texto | `df.loc[df["calle"].str.contains("CASTELLANA", na=False), "calle"].unique()` |
| ¿Gravedad entre 5 y 10? | filtro | `df.loc[df["gravedad"].between(5, 10)]` |
| ¿Qué combinaciones de vehículo y tipo de accidente hay? | únicos | `df[["tipo_vehiculo", "tipo_accidente"]].drop_duplicates()` |
| ¿Cuántos de cada combinación, de más a menos? | conteo | `df[["tipo_vehiculo", "tipo_accidente"]].value_counts().reset_index()` |
| Lo mismo en tabla | tabla cruzada | `pd.crosstab(df["tipo_vehiculo"], df["tipo_accidente"])` |
| La gravedad media en cada cruce, marcando los vacíos | tabla dinámica | `df.pivot_table(index="tipo_vehiculo", columns="tipo_accidente", values="gravedad", aggfunc="mean", fill_value=-999)` |
| Mínimo, media y máximo de cada combinación | framework | `df.groupby(["tipo_vehiculo", "tipo_accidente"])["gravedad"].agg(["min", "mean", "max"])` |
| Conteo y media por vehículo, con nombre y ordenados | framework | `agg(conteo=(...), media=(...)).sort_values(["conteo", "media"], ascending=False)` |
| ¿Qué tipo de moto tiene accidentes más graves, con al menos 300 casos? | filtro de texto, filtro de grupos y framework | apartado 11 |
| ¿Qué rasgos van con los accidentes más graves? | minicubo | `minicubo["media"].nlargest(10)`, con el conteo al lado |
| ¿Cuadra el minicubo con la tabla? | minicubo | la consulta del apartado 16, sobre conteo y media |
| ¿Qué gravedad cabe esperar en una combinación que nunca pasó? | scorecard | apartado 17 |
| Ciclomotores en un distrito, con gravedad baja | query | `df.query('tipo_vehiculo == "Ciclomotor" and distrito == "USERA" and gravedad < 5')` |
| ¿Gravedad entre 5 y 8? | query | `df.query('5 < gravedad < 8')` |
| ¿En dos distritos, o en todos menos esos? | query | `df.query('distrito in [...]')` y `not in` |
| ¿Los que están por debajo de la media, con dos columnas? | query con variable | `media = df["gravedad"].mean()` y `df.query('gravedad < @media')[["tipo_accidente", "gravedad"]]` |

La gravedad, si es un código, se trata como dice el apartado 18 antes de calcular su media.

## 20 · Al principio de un caso: el reconocimiento de los datos

Antes de elegir un método, las consultas interactivas contestan cuatro preguntas sobre la empresa, con sus propias
tablas: qué hace, qué hace mal, qué información recopila y qué le falta. Es lo que hace un analista al recibir las
tablas, y es el paso 2c del recorrido del caso. Se hace sobre los datos protegidos tal como
llegan, sin limpiar, y sin la reserva del paso 2, que será la validación. Va más allá de las preguntas de la petición: busca
también lo que la empresa no ha planteado. La salida es un cuaderno ejecutado, con su forma en
`assets/09_patron_cuaderno_reconocimiento.md`.

### El orden

1. **Perfil de cada tabla.** Filas, columnas, vacíos, rango de cada fecha y los valores de cada categoría con su conteo
   (apartados 5 y 9). Dice qué recopila la empresa y desde cuándo.
2. **El proceso, desde las decisiones.** Una tabla cruzada del tipo de operación y su motivo contra la decisión, y
   quién decide (apartado 13). Dice qué hace la empresa y con qué reglas.
3. **Los tiempos del proceso.** La diferencia entre dos fechas del mismo hecho (solicitud y decisión, vencimiento y
   reclamación), con `describe()`. Una desviación de 0 es una regla fija (apartado 18).
4. **Dónde se pierde el dinero.** El framework sobre importes por tipo de cliente, por momento de la relación y por
   resultado, con el mínimo de casos (apartados 9 y 11).
5. **Lo que llega tarde.** Cada aviso o control de la empresa frente al momento del daño: ¿llega antes o después?
6. **Contraste con la petición.** Lo que hacen los datos se compara con lo que cuenta el briefing. Una regla que está en
   los datos y no en el briefing se pregunta antes de seguir.
7. **Lo que falta.** Para cada pregunta de la petición, qué columna haría falta y no está; se comprueba con una búsqueda en
   las tablas y en su documentación antes de decir que no existe.
8. **Lo que habrá que preparar.** Qué es una fila en cada tabla, qué claves cruzan y cuáles no, qué fechas hacen falta
   para ver cada entidad tal como estaba en un momento dado, y qué tabla única necesitará cada pregunta. Es la entrada
   del diseño del modelo de datos del paso 3. Además, para cada pregunta, lo que su método probable exige a los datos,
   por periodo: casos y malos para construir y para validar, y qué parte de cada variable clave falta en cada periodo.
   Una variable que falta al construir y está en el uso, o al revés, se dice: rompe el entrenamiento igual que el uso.

Las cifras del reconocimiento son provisionales si los datos todavía no están limpios, y se dice.

## 21 · Con qué se probó

El código se probó con pandas 3.0.6 y los avisos como errores. Todo funciona salvo `style`, que pide `jinja2`, y
`melt()` sobre columnas de dos niveles, que falla como dice el apartado 9.
