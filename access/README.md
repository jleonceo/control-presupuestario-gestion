# Access: la pregunta 3 por otro camino

Esta carpeta contesta la pregunta 3 del caso con una base de Access 2007 que lee los CSV en bruto.

Es la segunda vía del cálculo de Python.

La pregunta 3 es: ¿qué pedidos llevan más de seis meses abiertos y por cuántos euros? ¿Cuánto gasto hay en un centro
y una cuenta sin presupuesto?

## Qué hay

| Fichero | Qué es |
|---|---|
| `salidas/q_pedidos_antiguos.csv` | Cada pedido abierto, con su fecha, su centro, lo que falta por recibir y si es antiguo (1 o 0). |
| `salidas/q_gasto_sin_presupuesto.csv` | Cada partida de gasto cuyo año, centro y cuenta no tienen presupuesto. |

La base, `control_presupuestario_pregunta3.accdb`, no está en el repositorio: la crea el script `scripts/08_access_pregunta3.ps1` cada
vez que se lanza. No guarda datos propios, porque **vincula** los CSV, y para vincularlos escribe dentro la ruta
completa de la carpeta de datos del equipo donde se ejecuta. Por eso no se publica: se regenera en cada equipo. La
base lleva tres consultas guardadas: `q_pedidos_antiguos`, `q_gasto_sin_presupuesto` y una auxiliar,
`q_aux_presupuesto_anual`, con el presupuesto de cada año, centro y cuenta.

## Reglas que aplica

- **D3.** Un pedido es antiguo si está abierto y se pidió el 30/04/2026 o antes. La antigüedad se cuenta desde la fecha
  de pedido, aunque se haya recibido una parte.
- **D10.** Una partida de gasto con centro, en un año, centro y cuenta sin presupuesto o con presupuesto cero, es un
  punto de revisión. No se da por error ni por ahorro.
- Un pedido está abierto mientras lo recibido sea menor que lo pedido. Lo que falta por recibir es el comprometido
  (pedido menos recibido).

Las dos reglas están en [`docs/negocio/reglas-negocio.md`](../docs/negocio/reglas-negocio.md).

## Cómo se regenera

Hace falta Windows y la PowerShell de 32 bits, porque el motor de Access que se usa (ACE 12) es de 32 bits. Desde la
raíz del repositorio:

```
%SystemRoot%\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\08_access_pregunta3.ps1
```

Sin parámetros lee `data/raw/` y escribe en esta carpeta la base y las dos salidas. Se pueden cambiar `-Datos`,
`-Base`, `-Salidas` y `-FechaAntiguo`. La base solo funciona mientras la carpeta de datos siga en la misma ruta; si el
repositorio cambia de sitio, se vuelve a lanzar el script. No hace falta tener Access instalado: basta el motor ACE 12
de 32 bits (Microsoft Access Database Engine).

## Quién la usa

Control de gestión, en cada cierre, para comprobar la pregunta 3. Python la usa de segunda vía:
`tests/probar_08_access_pregunta3.py --datos` lanza el script y compara sus cifras con las de
`informes/indicadores.json`. Esa prueba necesita Windows y el motor ACE, así que no entra en la integración continua.

## Qué no hace

- No cambia `data/raw/` ni `data/processed/`.
- No usa campos calculados, macros de datos ni fechas con hora extendida: solo lo que Access 2007 tiene.
