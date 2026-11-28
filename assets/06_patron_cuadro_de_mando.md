---
titulo: Cómo se hace el cuadro de mando de un caso: estructura, formato y patrones para copiar
fecha_documento: 2026-10-04
dueno: equipo de análisis de datos
---

# Patrón del cuadro de mando

Es la segunda salida de todo caso: el informe final contesta las preguntas; el cuadro de mando sirve para
mirar el estado del negocio y filtrar. No cambia las respuestas del informe y repite sus cifras sin recalcularlas, salvo lo que pida un filtro.
Las reglas de forma generales están en `reglas_de_salida.md`; las propias del cuadro, en su §8. Aquí va **cómo se
organiza** y **qué patrones** se repiten.

## 0 · Antes de escribir

Lo mismo que el informe ejecutivo (`07_patron_informe_ejecutivo.md`, §2), aplicado al cuadro. La petición empieza por
aquí, no por el código:
1. **Quién lo abre, qué decide con él y qué filtra.**
2. **El dinero**: qué cifra en euros sigue la Dirección en la visión general.
3. **Los términos fijados del informe ejecutivo y los del informe final**, los mismos y sin sinónimos, con el término
   estándar del lector y su traducción la primera vez (D4 de `reglas_de_salida.md`; nada de «margen probable»).
4. **Las reglas de contenido** (`reglas_de_salida.md` §0, D1 a D8) y la lista de control (`08_lista_de_control_informes.md`),
   en lo que toca al cuadro: cada cifra una vez por pestaña, lo material arriba, ningún «mayor» que los intervalos no
   sostengan, y la pestaña de visión general que dice qué se recomienda vigilar.
5. **Los periodos, sin doble lectura**: «en su primer año como clientes», no «un año» junto a «doce meses».
6. **Lo que ya falló** en los cuadros anteriores: se repasa antes de empezar.
7. **La jerarquía del caso**, de lo más general a lo más concreto, sacada de sus reglas de negocio (D8). Por ejemplo,
   en un parque de discos: centro de datos, tomo, modelo, edad y disco. Se escriben en ese orden las pestañas, los
   filtros y las columnas de la lista y de su CSV; lo que no lo siga lleva su motivo.

## 1 · Qué es por fuera

- **Un solo HTML** que se abre sin internet: estilos, datos y JavaScript dentro. Sin librerías.
- Arriba, de izquierda a derecha: nombre del cuadro en negrita y las pestañas en una fila; la elegida, en negrita
  y subrayada. Sin píldoras ni fondos.
- **Debajo, los filtros** que valen para todas las pestañas, cada uno con «Todos», en el orden de la jerarquía del
  caso: primero el más general (D8). Es el mismo orden en todas las pestañas. Por ejemplo, en una tienda: tipo de
  cliente, canal de captación y año de alta del cliente.
- **Debajo, la línea «Viendo»** con la selección y sus clientes («Viendo: particulares de Email dados de alta en
  2023 · 17 de 1.467 clientes») y el botón «Quitar filtros», desactivado sin filtros.
- Cada pestaña: fila de cifras, un gráfico principal y como mucho uno de apoyo, el detalle debajo y la fuente al
  pie con la fecha de los datos. Cabe en 1366 × 650 sin barra a lo ancho; si no cabe en alto, la tabla larga lleva
  su propia barra, no la página.
- **La pestaña y los filtros quedan en la dirección de la página** (`#pestana=acciones&tipo=Particular…`): al
  recargar o al compartir el enlace se ve lo mismo.

## 2 · Las pestañas

**Una pregunta por pestaña.** La primera es siempre la visión general. Las demás, una por pregunta o decisión del
briefing que se siga en el tiempo, van en el orden de la jerarquía del caso, de la más general a la más concreta
(D8): la lista para actuar, que baja a la unidad, va la última. Un ejemplo, el de una tienda:

| Pestaña | Pregunta | Cifras de arriba | Gráfico principal | Apoyo | Debajo |
|---|---|---|---|---|---|
| Visión general | ¿cómo va el negocio este año? | clientes activos a 31/12, margen del año, altas nuevas, clientes perdidos; cada una frente al año anterior | margen por mes | altas por mes | — |
| Grupos de clientes | ¿quién deja el margen? | clientes, margen, parte del margen del primer grupo | clientes y margen por grupo, en dos paneles | — | tabla por grupo con su acción |
| Acciones | ¿qué hacer con cada uno? | clientes de cada acción y margen de la principal | clientes y margen por acción, en dos paneles | — | lista de clientes por prioridad con descarga CSV |
| Retención | ¿cuántos se quedan? | retención a 6 y a 12 meses, clientes dados de alta | curva media y una por año de alta | retención a 12 meses por canal y tipo, ordenada | tabla de retención por año de alta (meses 6, 12, 24, 36) |
| Margen y coste de captar | lo mismo que el informe final | las cifras del informe, iguales | margen por euro de cada combinación, con la raya de 1 € | parte que ya recuperó lo que costó captar, por mes | — |

**La pestaña que repite una pregunta del informe dice lo mismo que el informe**: lee las cifras de su JSON y, si
con un filtro hace falta recalcular, copia el método del script de análisis sin importarlo, y comprueba que con
«Todos» da el JSON.

## 3 · Las cifras de arriba

- **De 3 a 4 por pestaña**, en una fila de cuatro columnas iguales en todas las pestañas (`grid` de 4 columnas).
- **Número · etiqueta · contexto.** Número a 28 px en negrita; etiqueta de una idea, como frase suelta con
  mayúscula; contexto en gris oscuro (#52514e). Las tres líneas sin partir (`nowrap` con puntos suspensivos).
- Del último año frente al anterior: «+20,3 % frente a 2023»; en porcentajes, «−3,6 puntos frente a 2023». El
  acumulado de varios años, como mucho, al pasar el ratón.
- **Con pocos clientes o un año de alta reciente**, la comparación no tiene sentido: el contexto da la cifra del año
  anterior tal cual («13 a 31/12/2023») o «no concluyente: 17 clientes».
- **Las cifras de una pestaña son fijas**, aunque el filtro deje alguna a cero: así la prueba de 3 a 4 cifras pasa
  con cualquier filtro.
- Cada cifra lleva `data-valor` con el valor exacto, que es lo que comprueban las pruebas.

## 4 · Los gráficos

- **Dibujados en el navegador** como SVG con JavaScript propio, porque los filtros los redibujan.
- Título que concluye solo si se sostiene: con al menos 30 clientes en lo que nombra. Si no, el título
  describe («El margen de cada mes no es concluyente en esta selección»; «Ninguna acción de esta selección llega a
  30 clientes»). El contenedor lleva `data-base` con los clientes de los que habla el título, para la prueba.
- **Mínimo de 30 clientes** en todo grupo, barra, punto o celda: lo que tiene menos va en gris (#898781), su
  etiqueta dice «menos de 30 clientes, no concluyente» y no cuenta para el título. En una curva, el tramo con menos
  de 30 va en gris y a trazos. Si en un gráfico hay gris, el subtítulo lo dice («gris: menos de 30 clientes»).
- **Colores** (G3, cambiada el 07/10): azul la serie; naranja solo lo peor o la alerta, con el mismo sentido en todas
  las pestañas; verde y amarillo, más series; gris, lo no concluyente o lo que no se destaca. Las referencias (umbral,
  objetivo) van como línea rotulada (curvas de cada año de alta en gris con su nombre al final; la media en azul).
- Subtítulo de una línea: medida, unidad y periodo. La fuente, una sola vez por pestaña, al pie, en palabras del
  lector y con la fecha de los datos (F1): «Fuente: ventas y CRM», no el nombre de un fichero.
- **Dos paneles** para dos medidas de los mismos grupos (clientes y margen): mismas etiquetas a la izquierda, cada
  panel con su escala. Nunca dos ejes en un gráfico (G15).
- **Con un filtro de año de alta**, los gráficos por mes empiezan en ese año.

## 5 · Etiquetas al pasar el ratón

Decidido el 04/10. Cada cifra de arriba y cada barra, punto, celda o tramo la llevan (`data-tip`). Dice el
grupo o la selección, qué se mide, la cifra exacta con su unidad y, en las de arriba, cómo se calcula en una frase.
Se ven con el ratón y con el tabulador (`focusin`), se esconden con Escape, al salir y al perder el foco, y se
colocan al otro lado si no caben. Sin sombra.

## 6 · Las tablas y la lista

- Sin rayas entre filas: línea bajo la cabecera y otra sobre el total (TB4). Cabecera fija al bajar.
- Euros sin decimales en pantalla; cifras a la derecha.
- Tabla de cohortes: celdas coloreadas en un solo tono de azul (más oscuro, más valor), la cifra en cada celda, en
  gris la de menos de 30 y «—» donde aún no se puede medir.
- Lista de clientes para actuar: identificador interno, grupo, acción, código, canal, tipo, valor alto, aviso,
  fecha de la última venta, días sin comprar, ventas, margen desde el alta y margen previsto. Ordenada por prioridad
  (primero valor alto con aviso, después por margen). Ningún dato personal además del identificador interno.
- Descarga CSV desde el propio HTML: punto y coma, coma decimal, dos decimales, la selección en la primera línea,
  y el nombre del fichero con los filtros y la fecha de los datos
  (por ejemplo, clientes_particulares_email_alta-2023_datos-2024-12-31.csv). El script deja además el CSV sin filtros.

## 7 · Texto

- **Unas 60 palabras por pestaña** como mucho. Se cuentan las palabras con letras; no cuentan el número grande, la
  etiqueta de las cifras ni las etiquetas al pasar el ratón.
- Mismos nombres que el informe ejecutivo y el informe final: los términos fijados de los dos (§0), y el cuadro lee
  la tabla de términos del final, con su guardia de sinónimos. Los títulos de pestaña y de gráfico dicen la
  conclusión cuando se sostiene (T1, G1); la etiqueta de cada cifra se entiende sola y no repite el título (D3). Ningún nombre de grupo repite un término
  del informe para otro conjunto de clientes («en riesgo», «valor alto» y «aviso de abandono» eran del informe).
- Todo texto que lee la Dirección, también pestañas, filtros, etiquetas y lo que sale al pasar el ratón, con
  la guía de redacción del caso.
- Las acciones que las reglas del caso no dan las decide la Dirección: hasta entonces la columna dice «Decisión pendiente de
  la Dirección» y va a cuestiones pendientes.

## 8 · Lo que comprueba el script antes de escribir nada

Para sin escribir si:

- **una entrada es más vieja que el script que la crea** (`comprobar_orden`): un JSON viejo daría cifras viejas;
- **una cifra que repite del informe no coincide con su JSON** (`comprobar_cifras`);
- **una curva copiada no reproduce la del JSON** mes a mes;
- **la lista lleva un dato personal** (`buscar_datos_personales`, con patrones de correo, DNI, teléfono, IBAN);
- **cambia la huella de `data/`** entre el principio y el final;
- **la fecha de los datos no es un cierre**.

Deja también un JSON propio con los grupos, sus reglas, sus clientes, su margen y su acción,
las cifras comparadas con el informe, las cifras de arriba sin filtros y la huella de `data/`.

## 9 · El script por dentro

Partes del script del cuadro de mando, en este orden:

| Parte | Qué hace |
|---|---|
| Cabecera | qué lee, qué deja, de qué depende el orden, cuándo para, sus pruebas y cómo se lanza |
| Configuración | rutas, intérprete, cortes y reglas de los grupos, acciones y sus nombres, `MINIMO_CLIENTES = 30`, pestañas y sus cifras de arriba (`CIFRAS_ARRIBA`), campos de cada cliente en el HTML (`CAMPOS`) |
| Ayudas | `exigir`, `leer_json`, `huella`, formato de números, `comprobar_orden` |
| Lógica del caso | puntuar y agrupar clientes, curvas, situación a fin de año, retención; cada función con su prueba con datos pequeños |
| Datos del HTML | `preparar_datos`: una fila por cliente como lista (con `col` que dice la posición de cada campo), series por mes, cohortes; todo lo que el navegador necesita para filtrar sin volver a Python |
| Resumen en Python | `resumen(datos, filtros)`: las cifras de arriba calculadas en Python para cualquier filtro; es lo que compara la prueba del navegador |
| Comprobaciones | cifras contra los JSON y datos personales |
| CSV | `decimal_csv` (redondeo como Excel), `filas_lista`, `texto_csv` |
| HTML | `CSS`, `CUERPO` (esqueleto de las pestañas con sus contenedores), `JS` y `montar_html`, que mete los datos en `<script type="application/json">` |
| JSON del script | `resumen_grupos` y lo demás que se guarda |
| Principal | comprueba intérprete y orden, huella antes, lee, calcula, comprueba, escribe HTML, CSV y JSON, huella después |

**El JavaScript por dentro**, en este orden: constantes de la paleta y del estado; números y textos a la española
(`num`, `eur`, `pct`, `fecha`, redondeo como Excel); selección (`clientesSel`, `textoViendo`); dirección de la página
(`leerDireccion`, `escribirDireccion`); piezas (`cifras`, `grafico`, `marca`); gráficos (`columnasMes`, `paneles`,
`lineas`, `barrasRatio`, `colorDe`); una función `dibujarX()` por pestaña; y al final pestañas con flechas, filtros,
«Quitar filtros», etiquetas y descarga.

## 10 · Las pruebas

Tres, en `tests/`, primero en rojo y con `-W error`:

| Prueba | Qué comprueba | Cómo |
|---|---|---|
| prueba de las piezas | las piezas de Python con datos pequeños hechos a mano: grupos, acciones, retención, CSV, nombre del fichero, parada por entradas viejas | resultados conocidos de antemano |
| prueba de las pestañas | en cada pestaña de 3 a 4 cifras del mismo ancho, como mucho 2 gráficos, unas 60 palabras; ningún título concluye sobre menos de 30 clientes; la pestaña que repite el informe da su JSON; el orden de las pestañas, de los filtros y de las columnas de la lista y del CSV es el de la jerarquía (D8) | Edge sin ventana recorre **todas las combinaciones de filtros** (por ejemplo, 3 × 8 × 6), con los datos pequeños y con los del caso; cifras de referencia guardadas en `tests/cifras_de_referencia.json`, que falla si una cambia |
| prueba del navegador | las cifras de arriba del navegador son las que calcula Python | lee `data-valor` del DOM y lo compara con `resumen()` |

**Capturas** de cada pestaña a 1366 × 650 con Edge sin ventana, sin filtros y con un filtro estrecho (por ejemplo,
Particular · Email · 2023), en una carpeta de capturas dentro de `informes/`. Comando, con la pestaña en la dirección:

```bash
msedge --headless=new --disable-gpu --hide-scrollbars --window-size=1366,650 --virtual-time-budget=4000 --screenshot=<fichero>.png "file:///<ruta>/cuadro_mando.html#pestana=acciones&tipo=Particular&canal=Email&anio=2023"
```

**Coherencia y doble lectura**, como en el informe final (`05` §7, puntos 6 y 7): ninguna cifra ni título del cuadro
contradice al informe final, y alguien que no ha hecho el cuadro abre la visión general y dice qué se sigue y cuánto
dinero hay en juego. Si no puede decirlo, no se entrega.

## 11 · Lo que cambia en cada caso

- Los filtros (los ejes por los que la Dirección corta el negocio) y las pestañas (las preguntas que se siguen).
- La lógica del caso y sus cifras. En un caso de riesgo de crédito, por ejemplo: tramos de nota, impago por cosecha,
  deuda vencida, estabilidad.
- Lo que no cambia: la barra, los filtros con «Todos», el orden de lo general a lo concreto (D8), la línea «Viendo», el estado en la dirección, las 3 a 4
  cifras con su comparación, el mínimo de 30, el naranja para lo peor o la alerta (G3, 07/10), las etiquetas al pasar el
  ratón, el pie con la fuente, las comprobaciones antes de escribir, las tres pruebas y las capturas.
