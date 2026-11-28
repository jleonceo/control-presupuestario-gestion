# Los datos de Coureval

Coureval tiene una planta concentradora de cobre y una división de instalaciones solares.

Veintidós tablas en CSV, de enero de 2023 a octubre de 2026, coherentes entre sí, con una copia de cada una en Excel en `excel/`. El mes que se cierra es octubre de 2026. El diccionario de cada columna está en `diccionario.md`; las filas y la huella SHA-256 de cada tabla, en `manifest.json`.

## Cómo se carga

- **Power Query y Power BI:** Obtener datos, Texto o CSV, origen 65001 (UTF-8), delimitador coma. En Transformar, Usar configuración regional, «Inglés (Estados Unidos)» para las columnas decimales y de fecha.
- **Access:** vincular la carpeta como texto: el `schema.ini` que la acompaña declara la codificación, el punto decimal, el formato de fecha y el tipo de cada columna. Sin él, un importe 1234.56 entra como 123456. En el asistente de importación: página de códigos UTF-8, símbolo decimal punto, fechas en orden AMD con guion.
- **Python (pandas):** `pd.read_csv(ruta, dtype=str, keep_default_na=False)` y después cada columna a su tipo del diccionario. Las fechas, con `.astype("datetime64[s]")`: `valido_hasta` llega al 9999-12-31.
- **Excel:** abrir la copia de cada tabla en `excel/`, que se abre con doble clic con sus tildes, sus columnas, sus números y sus fechas. No abrir el CSV con doble clic: un Excel en español lo lee mal (espera punto y coma y coma decimal; tampoco reconoce el UTF-8). Para cargar el CSV en Excel, por Power Query.

## Lo que hay que saber antes de usarlos

- El importe del extracto va con signo: positivo al debe, negativo al haber. Un ingreso es negativo.
- El coste real de un pedido nace con la entrada de mercancías; comprometido = importe_pedido − importe_recibido.
- El gasto real de un centro es la suma de las partidas de las cuentas del grupo 6 con ese centro. Las horas de montaje van en `sec_horas_montaje`: se cargan al elemento PEP y se abonan al centro MONT.
- Previsión a terminación de un proyecto: por cada elemento PEP, el mayor entre su presupuesto y lo real más lo comprometido; lo real son sus partidas del extracto sin las de liquidación.
- El margen de una obra es su margen_directo; el de un mes, la suma de las obras terminadas ese mes.
- Las obras no terminadas a 31/10/2026 llevan vacíos fecha_fin, horas reales, coste de mano de obra y margen.
- Los datos son sintéticos: salen de reglas escritas al diseñar el caso.

## Filas por tabla

| Tabla | Filas |
|---|---:|
| `centros_coste` | 10 |
| `cuentas` | 20 |
| `clientes` | 521 |
| `proveedores` | 60 |
| `comerciales` | 3 |
| `proyectos` | 7 |
| `elementos_pep` | 583 |
| `proyecto_flujos` | 11 |
| `activos_fijos` | 66 |
| `actividad` | 368 |
| `energia` | 368 |
| `sucesos_mantenimiento` | 860 |
| `obras_solares` | 571 |
| `pedidos` | 4782 |
| `extracto_sap` | 11067 |
| `amortizaciones` | 1978 |
| `claves_reparto` | 736 |
| `presupuesto` | 2292 |
| `balance_inmovilizado` | 46 |
| `consumos` | 92 |
| `mayor_contable` | 669 |
| `presupuesto_mantenimiento` | 144 |
