---
codigo: CV-CG-12
titulo: "Datos necesarios del caso: qué tablas entrega el ERP de Coureval, para qué pregunta sirve cada una, en qué orden se usan y qué no dejan saber"
version: "1.4"
fecha: 2026-11-30
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: confidencial
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Datos necesarios

**En resumen.** Las veintidós tablas que entrega administración cubren las once preguntas de la petición. Cada pregunta
tiene la tabla de la que sale y cada factor que la mueve tiene su columna, salvo dos. Falta una previsión de precios
para 2027, que se puede pedir a compras. Faltan también las cantidades de los aprovisionamientos que no son reactivos
ni bolas, que no se pueden recuperar. Ninguna de las dos impide contestar. Ninguna pregunta acaba en un modelo que
aprenda de los datos, así que no se aparta ninguna reserva para validar.

## 1. Entidades y datos de cada una

- **Centro de coste:** diez, con su responsable por cargo, su validez, su nodo de la jerarquía, su centro de beneficio,
  sus personas y sus metros cuadrados. Ocho son de la planta y dos de la división solar.
- **Cuenta:** veinte, con su grupo del plan contable, su naturaleza y su comportamiento (fijo, variable, semivariable o
  mixto). Una es la cuenta interna de las horas de montaje, que solo existe en la analítica.
- **Partida:** cada apunte de gasto, ingreso, coste interno o inmovilizado, con su fecha, su cuenta y un solo objeto real
  (un centro o un elemento de proyecto). No trae proveedores, bancos ni personal.
- **Pedido:** lo pedido, lo recibido y lo facturado a 31/10/2026, con sus fechas, su proveedor y su objeto de coste.
- **Proyecto y elemento de proyecto:** tres proyectos de inversión (uno terminado, uno en curso y uno propuesto) y uno de
  obras por año; cada obra es un elemento con su presupuesto.
- **Obra solar:** su venta, sus fechas, su potencia, su precio, sus horas presupuestadas y reales, sus costes y su margen.
- **Activo:** su clase, su centro, su cuenta, su alta, su baja, su coste, su vida útil y su coeficiente fiscal máximo.
- **Mes:** la actividad de cada centro (toneladas tratadas, de concentrado, obras terminadas, leyes y recuperación), la
  energía comprada, los consumos de reactivos y de bolas, las claves de reparto y el balance del inmovilizado.

## 2. Las tablas

| Tabla | Grano | Filas | Para qué sirve |
|---|---|---:|---|
| `extracto_sap` | una partida | 11.067 | el real de cada centro, cuenta y mes; el coste de cada proyecto; las amortizaciones contabilizadas |
| `presupuesto` | centro, cuenta y mes, de 2023 a 2026 | 2.292 | la comparación de cada mes; la base del presupuesto de 2027 |
| `pedidos` | un pedido | 4.782 | el comprometido; la antigüedad de lo abierto; cuándo nace el coste |
| `actividad` | centro, medida y mes | 368 | las toneladas del presupuesto flexible y del coste por tonelada; las obras terminadas |
| `consumos` | centro y mes | 92 | los kilos de reactivos y de bolas, para separar el precio de la cantidad |
| `energia` | centro y mes | 368 | los kilovatios hora y su precio; la medida de la fotovoltaica |
| `claves_reparto` | auxiliar, principal y mes | 736 | el reparto de los auxiliares |
| `sucesos_mantenimiento` | una parada | 860 | las horas de parada, el repuesto y la producción perdida |
| `obras_solares` | una obra | 571 | el margen y las horas de cada obra |
| `proyectos`, `elementos_pep` | proyecto; elemento | 7; 583 | lo aprobado, el estado y el presupuesto de cada elemento |
| `proyecto_flujos` | proyecto y año | 11 | los flujos del proyecto propuesto |
| `activos_fijos` | un activo | 66 | el registro de activos |
| `amortizaciones` | activo y mes; activo y año en la fiscal | 1.978 | la amortización contable y la fiscal |
| `balance_inmovilizado` | mes | 46 | el saldo que da administración para el cuadre |
| `mayor_contable` | cuenta, mes y origen | 669 | lo que apunta la contabilidad financiera, para la conciliación |
| `presupuesto_mantenimiento` | mes y clase | 144 | el presupuesto de repuestos de mantenimiento en correctivo, preventivo y resto (D16) |
| `centros_coste`, `cuentas`, `clientes`, `proveedores`, `comerciales` | un código | 10; 20; 521; 60; 3 | los maestros |

**El orden de uso.** Primero los maestros, que fijan los códigos válidos. Después el extracto, que se cuadra con su
manifiesto y con el mayor de la financiera antes de usarlo. Sobre él se cruzan el presupuesto (por centro, cuenta y
mes), los pedidos (por número de pedido), la actividad y los consumos (por centro y mes) y los proyectos (por elemento).
Los activos, las amortizaciones y el balance van aparte y se cuadran entre sí. Las obras se leen solas, con su elemento
de proyecto como enlace al extracto.

## 3. Historial

De enero de 2023 a octubre de 2026, 46 meses cerrados. El presupuesto trae los cuatro años enteros, con noviembre y
diciembre de 2026 sin real. Los proyectos y los activos traen fechas anteriores (altas desde 2008) y posteriores (el
proyecto propuesto empieza en 2027), porque son su vida entera.

**Sin reserva para validar.** El presupuesto de 2027, el cierre previsto, la previsión a terminación y la evaluación de
la inversión se calculan con las reglas del apartado 7 de las reglas de negocio. Si al aprobar el problema alguna
pregunta pasara a un modelo, la reserva se apartaría entonces, antes de tocar el modelo.

## 4. Fuentes internas

Las veintidós tablas, bajadas del ERP por administración en CSV, con su diccionario, su manifiesto (filas y huella de
cada tabla) y una copia en Excel de cada una para consultarla. Diecinueve llegaron en la primera carga del 27/11/2026;
los consumos y el mayor de la financiera, ese mismo día después; el presupuesto de mantenimiento en tres partes, por la
tarde. Están en `data/raw/`, de solo lectura, con las veintidós huellas comprobadas contra el manifiesto.

## 5. Fuentes externas

No se trae ningún dato de fuera para calcular. Las referencias del sector (ley de cabeza, recuperación, precio de
mercado de una instalación, coste de capital del sector) están en `../empresa/03_el_sector.md` y en
`../empresa/05_politicas_y_puntos_de_corte.md`. Sirven para juzgar si una cifra es razonable, no para calcularla.

## 6. Datos personales

No hay. Clientes, proveedores y comerciales van con código; los responsables, por su cargo
(`../empresa/08_proteccion_de_datos.md`).

## 7. Cobertura de cada pregunta

Una fila por cada factor que mueve la pregunta según el negocio.

| Pregunta | Lo que la mueve, según el negocio | Lo cubre | Si falta |
|---|---|---|---|
| 1 · Presupuesto de 2027 por centro | el cierre previsto de 2026 | real del extracto a octubre y presupuesto de noviembre y diciembre | — |
| 1 | la actividad prevista | 1,2 millones de toneladas del briefing; toneladas tratadas de 2026 | — |
| 1 | el perfil de cada mes | real de 2023 a 2025 por mes | — |
| 1 | la subida de precios | falta: no hay previsión de precios | se puede pedir a compras; mientras, sin subida (D7) |
| 2 · Cierre de 2026 por centro | el real de enero a octubre | `extracto_sap` | — |
| 2 | lo que queda del año | `presupuesto` de noviembre y diciembre; la amortización de esos dos meses, de `activos_fijos` y `amortizaciones` (reglas 1.22) | — |
| 2 | lo ya pedido | comprometido de `pedidos` | — |
| 3 · Pedidos antiguos y gasto mal imputado | la antigüedad de cada pedido abierto | fecha de pedido, importe pedido y recibido | — |
| 3 | el centro y la cuenta con presupuesto | `presupuesto` frente al centro y la cuenta de cada partida | — |
| 4 · Disponible de cada centro | presupuesto del año, comprometido y real a octubre | `presupuesto`, `pedidos` y `extracto_sap` | — |
| 5 · Desviaciones, precio y cantidad | real y presupuesto de cada centro, cuenta y mes | `extracto_sap` y `presupuesto` | — |
| 5 | la actividad del mes | toneladas tratadas y de concentrado en `actividad` | — |
| 5 | el precio y la cantidad de reactivos y bolas | kilos, importe y precio estándar en `consumos` | — |
| 5 | el precio y la cantidad de la energía | kilovatios hora y precio en `energia` | — |
| 5 | el precio y la cantidad de los demás aprovisionamientos, los trabajos de otras empresas y los transportes | falta: solo hay importes | no se puede recuperar; se separan en actividad y desviación global (D4) |
| 5 | las horas y la tarifa de las obras | horas presupuestadas, reales y coste por hora en `obras_solares` | — |
| 5 | el gasto de mantenimiento y su causa | paradas, repuestos y pedidos de mantenimiento; su presupuesto por clase en `presupuesto_mantenimiento` (D16) | las reparaciones no llevan parada: no se separan |
| 6 · Coste por tonelada tras el reparto | el coste de cada centro | `extracto_sap` | — |
| 6 | las claves de reparto | `claves_reparto` de cada mes | — |
| 6 | las toneladas | `actividad` | — |
| 7 · Proyecto por encima de lo aprobado | lo aprobado y el presupuesto de cada elemento | `proyectos` y `elementos_pep` | — |
| 7 | lo real y lo comprometido de cada elemento | `extracto_sap` sin liquidaciones; `pedidos` | — |
| 8 · Proyecto propuesto y fotovoltaica | los flujos del proyecto | `proyecto_flujos` | — |
| 8 | la tasa de descuento | coste de capital del sector, 8,20 % (políticas) | se puede pedir a la empresa su coste de capital |
| 8 | la energía comprada antes y después de la fotovoltaica | kilovatios hora de `energia`, toneladas de `actividad` | — |
| 9 · Registro de activos frente al balance | el coste y la acumulada de cada activo vivo | `activos_fijos` y `amortizaciones` | — |
| 9 | el saldo del balance | `balance_inmovilizado` | — |
| 9 | altas, bajas e inmovilizado en curso | fechas de `activos_fijos`; partidas de inmovilizado del extracto | — |
| 10 · Amortización del registro y de la contabilidad; contable y fiscal | la dotación de cada activo | `amortizaciones`, áreas contable y fiscal | — |
| 10 | lo contabilizado | partidas de amortización del extracto; `mayor_contable` | — |
| 11 · Margen y horas de cada obra | importe, mano de obra y materiales | `obras_solares` | — |
| 11 | horas presupuestadas y reales | `obras_solares`, obras terminadas | — |

La conciliación de la financiera con la analítica (D14) no es una pregunta suelta: es la comprobación previa de todas.
La cubren el `mayor_contable` y el `extracto_sap`.

**Lo que la granularidad no deja saber:**
- el mayor de la financiera va por cuenta, mes y origen, no por documento: una diferencia se localiza en su cuenta y su
  mes, pero el documento que la causa se busca en el extracto o se pide a administración;
- los consumos van por centro y mes, no por pedido: el precio real del kilo es la media del mes;
- la energía va por centro y mes: no se sabe a qué hora se consumió ni qué equipo la gastó;
- de las horas de montaje se sabe el total de cada obra, no las de cada operario.

## 8. Lo que entra en el caso

Las veintidós tablas de `data/raw/`, tal como llegaron, con su diccionario, su `schema.ini` para Access, su README y su
manifiesto. No se modifican: todo cambio se hace en una copia con un script y queda en el registro de transformaciones.

## 9. Límites y puntos abiertos

- Faltan la venta del concentrado, una previsión de precios y las reprevisiones guardadas. Ninguna cambia una respuesta:
  la planta se mide como centro de coste y la reprevisión se rehace con las reglas.
- Los demás aprovisionamientos, los trabajos de otras empresas y los transportes no traen cantidades. Su desviación no
  se puede separar en precio y cantidad.
- La tasa de descuento es la del sector hasta que la empresa dé su coste de capital.
- Que cada pregunta tenga los datos suficientes lo mide el reconocimiento de los datos con esta tabla. El veredicto se
  da al aprobar el problema.

## Fuentes

- `../negocio/00_briefing.md`: las once preguntas y el alcance.
- `../negocio/01_ficha_del_caso.md` y `../negocio/reglas-negocio.md`: palancas, preguntas semilla y decisiones D1 a D17.
- `../../data/raw/manifest.json`, `README.md` y `diccionario.md`: las tablas, sus filas y sus columnas, medidas el
  27/11/2026.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 0.1 | 27/11/2026 | primera versión |
| 1.0 | 27/11/2026 | aprobado: entran las veintiuna tablas como fuentes; sin reserva de validación |
| 1.1 | 27/11/2026 | llega el presupuesto de mantenimiento en tres partes: veintidós tablas; la fila del mantenimiento, con D16 |
| 1.2 | 27/11/2026 | las fuentes nombran las decisiones hasta D17 |
| 1.3 | 28/11/2026 | «desviación global» en lugar de «eficiencia» (reglas 1.11) |
| 1.4 | 30/11/2026 | la pregunta 2 usa también el registro de activos para la amortización de noviembre y diciembre (reglas 1.22) |
