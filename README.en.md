Versión en español: [README.md](README.md)

# Budget control and management accounting for an industrial group (Coureval, 2023-2026)

Budget and management control for Coureval, a fictitious industrial group with a copper concentrator plant and a solar
division. The data simulate what comes out of SAP: 22 tables from January 2023 to October 2026.

Using the October 2026 close, the project answers the finance department's eleven questions. The plant will close 2026
at €17,428,787 and needs a 2027 budget of €17,230,580. The flotation expansion will finish €350,000 above its approved
amount if a €700,000 order that has not been received yet is confirmed.

Python calculates each figure in two ways. Power BI recomputes it with its own measures and Access repeats question 3.

The 2027 depreciation of the expansion is still undecided.

[![CI](https://github.com/jleonceo/control-presupuestario-gestion/actions/workflows/ci.yml/badge.svg)](https://github.com/jleonceo/control-presupuestario-gestion/actions/workflows/ci.yml)

![Power BI "Month summary" page: expected 2026 close, cumulative variance, available budget of the ten cost centres and actual minus budget for each month of 2026](powerbi/capturas/01_resumen_del_mes.png)

Reports (in Spanish): [final report](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html) ·
[executive report](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.html)
([PDF](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.pdf))

## The eleven questions and their answers

Coureval's finance department asked for eleven questions to be answered with the October 2026 close. Each answer links
to the page of the final report that explains it. The full answer, with its recommendation, is in appendix A of the
[final report](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p16).

| Question | Answer |
|---|---|
| 1. How much should be budgeted for 2027? | [€17,230,580 for the plant](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p9) |
| 2. What will each cost centre close 2026 at? | [€17,428,787 for the plant](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p6) |
| 3. Which purchase orders have been open for more than six months? Which spending has no budget? | [26 orders worth €962,471](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p5); €120,245 of unbudgeted spending |
| 4. How much available budget does each cost centre have left? | [€3,083,308 of the annual budget](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p16) across the ten centres; maintenance, at −€101,015. November and December have €3,157,931 budgeted: if all of it is spent and every open order arrives, the year will end €74,622 short |
| 5. Which variances exceed the threshold, and why? | [297 of 2,189 combinations of cost centre, account and month](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p8); 96 are adverse |
| 6. What does a tonne cost in each production centre? | [€2.6182 in crushing and €6.3401 in grinding](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p10), January to October 2026 |
| 7. Which project will finish above its approved amount? | [The flotation area expansion, €350,000 over](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p2) |
| 8. Is the proposed investment worth it? | [Net present value of €324,173 at 8.20%; internal rate of return of 12.0%](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p11). It falls to −€151,044 if the investment costs 14.6% more and saves 10% less at the same time |
| 9. Does the fixed asset register reconcile with the balance sheet? | [To the cent, in all 46 months](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p12). Both miss an €85,000 pump that the ledger booked as repairs |
| 10. How far apart are book and tax depreciation? | [€380,272 from 2023 to 2025](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p12): tax depreciation is lower, so the taxable base goes up. This creates a deferred tax asset, with no amount because the data do not include the tax rate |
| 11. What margin does each solar installation leave, and how many extra hours does it take? | [Direct margin of 48.4%; 320 of 558 jobs with more than 10% extra hours](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html#p13) |

The plant is the eight cost centres of the concentrator: four production centres (crushing, grinding, flotation and
shipping) and four service centres (maintenance, energy and utilities, laboratory and administration). The ten
centres add the two of the solar division.

## The reports

- **Final report** ([open](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_final.html),
  [`informes/informe_final.html`](informes/informe_final.html)): fifteen pages and an appendix for the finance
  department, organised by findings, with seven limitations and seven decisions. The figures behind its charts are in
  [`informes/informe_final_graficos.csv`](informes/informe_final_graficos.csv). In Spanish.
- **Executive report** ([open](https://jleonceo.github.io/control-presupuestario-gestion/informes/informe_ejecutivo.html),
  [`informes/informe_ejecutivo.html`](informes/informe_ejecutivo.html), [PDF](informes/informe_ejecutivo.pdf)): two
  pages and an appendix for the management team, with what they are asked to approve and the money at stake. In
  Spanish.
- **The report of each step**, in [`informes/`](informes/): data quality, correction, data model check, transformation,
  exploratory analysis and indicators. Each step leaves a JSON with all its figures and a Markdown or HTML file built
  from that same JSON. In Spanish.

## How to run it

You need conda and the environment in [`environment.yml`](environment.yml). From a bash shell (Git Bash on Windows):

```bash
git clone https://github.com/jleonceo/control-presupuestario-gestion.git && cd control-presupuestario-gestion
conda env create -f environment.yml && conda activate control_presupuestario
for s in scripts/0[1-7]_*.py scripts/10_*.py; do PYTHONUTF8=1 python -W error "$s" || break; done
```

The last command rebuilds, from the input data in [`data/raw/`](data/raw/), the tables in
[`data/processed/`](data/processed/), the report of each step, the indicators and the final report. On the machine
where the project was prepared it took 39 seconds. The two steps left out of the chain depend on Windows: step `08`
needs the 32-bit Access engine and step `09` prints the executive report to PDF with Microsoft Edge (see
[The tools](#the-tools)).

The data are small: the largest table, the SAP extract, has 11,067 rows. Script `03` checks the 370,226 cells of the 22
tables one by one. In two runs it took between 2.1 and 3.3 seconds, that is, 6 to 9 microseconds per cell. That time
grows in proportion to the number of cells: an extract of one million rows would take about 2 to 3 minutes to correct.
This is an estimate, not a test. With data of that size, the three functions that walk through the cells one by one
(`censar_formato`, `celdas_distintas` and `buscar_datos_personales`) would need to work column by column.

## The data

The data are synthetic: they describe a fictitious company, Coureval, an industrial group with a copper concentrator
plant and a division that installs rooftop solar systems for self-consumption. There are no data about people:
customers, suppliers and sales staff are coded. They simulate the information that comes out of SAP: each table
follows the structure of its fields as set out in SAP's public documentation. The dictionary gives the equivalent SAP
field for each column.

- [`data/raw/`](data/raw/): the input data as the ERP delivers them, 22 CSV tables from January 2023 to October 2026,
  with their data dictionary ([`diccionario.md`](data/raw/diccionario.md)), the row count and SHA-256 hash of each
  table ([`manifest.json`](data/raw/manifest.json)), the `schema.ini` that declares them for Access, and an `.xlsx` copy
  of each table to browse it. How to load them is in its [`README.md`](data/raw/README.md). They are never modified.
- [`data/processed/`](data/processed/): the 46 Parquet tables the scripts leave behind: the corrected tables, the
  dimensions, the fact tables and the analysis working table (`real_presupuesto_mes`, one row per cost centre, account
  and month).

## The tools

**Python** runs the whole chain, in scripts numbered in process order. The header of each script states what it
reads, what it writes, which earlier step it depends on and when it stops.

| Script | What it does |
|---|---|
| [`01_diccionario_datos.py`](scripts/01_diccionario_datos.py) | profiles every column of the 22 tables and compares it with the company's data dictionary |
| [`02_calidad_datos.py`](scripts/02_calidad_datos.py) | diagnoses data quality without correcting anything |
| [`03_correccion_datos.py`](scripts/03_correccion_datos.py) | applies the two approved corrections and validates each table before saving it |
| [`04_modelado_datos.py`](scripts/04_modelado_datos.py) | checks what the data model design states and builds the calendar |
| [`05_transformacion_datos.py`](scripts/05_transformacion_datos.py) | builds the dimensions, the fact tables and the actual-versus-budget table by cost centre, account and month |
| [`06_analisis_exploratorio.py`](scripts/06_analisis_exploratorio.py) | describes actuals against budget: split, monthly pattern and variances |
| [`07_indicadores.py`](scripts/07_indicadores.py) | answers the eleven questions and the value metric, each figure along two paths |
| [`08_access_pregunta3.ps1`](scripts/08_access_pregunta3.ps1) | creates the Access database for question 3 and exports its queries (PowerShell) |
| [`09_informe_ejecutivo.py`](scripts/09_informe_ejecutivo.py) | builds the executive report in HTML and prints it to PDF |
| [`10_informe_final.py`](scripts/10_informe_final.py) | builds the final report in HTML and the CSV of its charts |

The shared report components (SVG charts, page layout, style sheet and the checker that tests an HTML file against
the formatting rules) are in [`assets/`](assets/), with the [output rules](assets/reglas_de_salida.md) and the
pattern for each report.

**Power Query and Power BI.** The semantic model in [`powerbi/control_presupuestario.pbip`](powerbi/control_presupuestario.pbip) uses
Power Query to load the tables in `data/processed/` and the control JSON files in `informes/`: 30 tables, 47
relationships and 126 DAX measures. The 79 measures of the eleven questions recompute the Python figures
([`informes/medidas_power_bi.md`](informes/medidas_power_bi.md)) and match `informes/indicadores.json` in the `comprobaciones` and `control_python` tables. The 28 dashboard measures were checked
with pandas against `data/processed/`. Another 18 write the titles and notes of the pages. The report has five pages, with the October 2026 close and year and cost
centre slicers. The pages are in Spanish:

| Page | What it answers | What it shows |
|---|---|---|
| [1. Month summary](powerbi/capturas/01_resumen_del_mes.png) | Each month's variance and the expected close (question 2) | The plant will close 2026 at €17,428,787. From January to October it spends €261,343 less than budgeted and stays below budget in six of the ten closed months. |
| [2. Available budget by cost centre](powerbi/capturas/02_disponible_por_centro.png) | What each cost centre has left (question 4) | €3,083,308 of the annual budget is left across the ten centres to pay for November and December. Maintenance is the only one below zero, at −€101,015. |
| [3. Variances](powerbi/capturas/03_desviaciones.png) | Those over the threshold by cost centre, account and month (question 5) | In 2026, 84 variances exceed both 5% and €5,000: 27 adverse and 57 favourable. |
| [4. Purchase orders and projects](powerbi/capturas/04_pedidos_y_proyectos.png) | Orders open for more than six months (question 3) and investment projects (question 7) | 26 orders with €962,471 committed, 82.58% of the commitment of all open orders. The flotation expansion will finish €350,000 above its approved amount, 14.6% more. It depends on a €700,000 order not yet received. |
| [5. Cost and checks](powerbi/capturas/05_coste_y_cuadres.png) | The cost per tonne of each month (question 6) and the fixed asset reconciliation (question 9) | The asset register reconciles with the balance sheet in all 46 months. August is the most expensive month per tonne in crushing, grinding and shipping, when between 32% and 42% less ore was processed. |

Colours: orange for adverse variances, overruns and negative available budget; blue for favourable variances and the
project forecast; amber for available budget under 5% of the annual budget; grey for approved amounts and centres
without a warning.

To open it:

1. Open `powerbi/control_presupuestario.pbip` in Power BI Desktop.
2. In **Transform data**, **Edit parameters**, set `CarpetaDatos` to the full path of the repository folder on your
   machine, ending with a backslash. The value it ships with, `<carpeta del repositorio>\`, is only a placeholder.
3. **Apply changes** and **Refresh**. The model is published without its data cache, so the first load reads every
   table.

The measures, one by one, are in the [measure dictionary](docs/modelo/diccionario-medidas.md).

The model works for any close: no measure has the date written into it. The «Mes de cierre» (closing month) measure
takes the last closed month from the calendar, which Python marks. Every other date comes from it. With the close set
to September 2026, seven measures match Python for that month
([`tests/probar_powerbi_otro_cierre.py`](tests/probar_powerbi_otro_cierre.py)). In Python, the close is set in the
header of scripts 04, 05 and 07. The titles and notes of the five pages also follow the close: with September, the
first page title reads «La planta gasta 187.615 € menos de lo presupuestado de enero a septiembre de 2026» (the plant
spends €187,615 less than budgeted from January to September 2026). No page text has a month, a year or a closing
figure written into it ([`tests/probar_powerbi_textos.py`](tests/probar_powerbi_textos.py)).

**Access.** The question 3 database links the CSV files in `data/raw/` and repeats, in Access SQL, the calculation of
the old purchase orders and of the unbudgeted spending. Its two outputs are in [`access/salidas/`](access/salidas/).
The database itself is not published because it stores the path of the data folder on the machine where it is
created; script `08` rebuilds it, as [`access/README.md`](access/README.md) explains.

## Repository layout

```
control-presupuestario-gestion/
├── data/
│   ├── raw/             the 22 input CSV files, their dictionary, their manifest and their .xlsx copies
│   └── processed/       the 46 Parquet tables the scripts leave behind
├── scripts/             the chain, from 01 to 10
├── tests/               one test per script, with its reference figures
├── informes/            the final report, the executive report and the report of each step
│   └── reconocimiento/  the notebook of the first look at the data
├── powerbi/             the Power BI model in project format (.pbip)
├── access/              the outputs of the question 3 Access database
├── assets/              the shared report components and their formatting rules
├── docs/                the project documentation: business, company, sources, model and method
└── environment.yml      the conda environment
```

The documentation is read in the order of its index, [`docs/00_indice.md`](docs/00_indice.md): first how the case
was prepared and what management asks for, then the company and its policies, then the rules and the data. The main
documents, all in Spanish:

- [Briefing](docs/negocio/00_briefing.md) and [case sheet](docs/negocio/01_ficha_del_caso.md): the problem, the
  eleven questions and the indicators.
- [Business rules](docs/negocio/reglas-negocio.md): what each term means and the seventeen management accounting
  decisions, D1 to D17.
- [Open issues](docs/negocio/cuestiones-pendientes.md): each missing criterion (CP-001 to CP-014), what was decided
  and where it was recorded. CP-014, the 2027 depreciation of the flotation expansion, is still open.
- [Data model](docs/modelo/modelo-datos.md) and [transformation log](docs/modelo/registro-transformaciones.md): what a
  row is in each table, how tables are joined and what was changed in the data.
- [Approach](docs/metodo/04_planteamientos.md): what is computed for each question and which case has to fail.

## For code reviewers

Each answer comes from an indicator in [`informes/indicadores.json`](informes/indicadores.json), which carries the
number of its question (P1 to P11), and from a function in [`scripts/07_indicadores.py`](scripts/07_indicadores.py).
Codes D1 to D17 are the management accounting decisions numbered in the
[business rules](docs/negocio/reglas-negocio.md). The indicator names are in Spanish, like the rules. The figures in
the table of the eleven questions were also recomputed with pandas for this README, from the fact tables in
`data/processed/` rather than from the analysis working table. They all match. The one partial exception is the
budgeted tonnage for November and December 2026 used by question 1, which comes from that working table.

| Question | Indicator (`preguntas`, `cifras`) | Function |
|---|---|---|
| 1. 2027 budget | P1 · presupuesto de 2027 de la planta | [`presupuesto_siguiente`](scripts/07_indicadores.py#L637) |
| 2. 2026 close | P2 · cierre previsto de 2026 de la planta | [`cierre_previsto`](scripts/07_indicadores.py#L539) |
| 3. Old orders and unbudgeted spending | P3 · comprometido de los pedidos antiguos; gasto sin presupuesto en su centro y cuenta (D10) | [`pedidos_abiertos`](scripts/07_indicadores.py#L839), [`gasto_sin_presupuesto`](scripts/07_indicadores.py#L869) |
| 4. Available budget of each centre | P4 · disponible de los diez centros | [`disponible_centros`](scripts/07_indicadores.py#L883) |
| 5. Variances over the threshold | P5 · filas que pasan el umbral de D1 | [`umbral_d1`](scripts/07_indicadores.py#L904) |
| 6. Cost per tonne | P6 · table `anual` | [`coste_por_tonelada`](scripts/07_indicadores.py#L996) |
| 7. Project over its approved amount | P7 · previsión a terminación de P2; table `proyectos` | [`prevision_proyectos`](scripts/07_indicadores.py#L1076) |
| 8. Proposed investment | P8 · valor actual neto al 8,20 %; tasa interna de rentabilidad | [`evaluar_inversion`](scripts/07_indicadores.py#L1115) |
| 9. Fixed asset reconciliation | P9 · meses que cuadran al céntimo | [`cuadre_inmovilizado`](scripts/07_indicadores.py#L1201) |
| 10. Book and tax depreciation | P10 · ajuste del impuesto de 2023 a 2025 (fiscal − contable) | [`contable_fiscal_por_clase`](scripts/07_indicadores.py#L1306) |
| 11. Solar installations | P11 · margen directo sobre el importe; obras en revisión | [`obras_terminadas`](scripts/07_indicadores.py#L1322) |

## The tests

Each script has its test in [`tests/`](tests/), with small hand-written cases that must fail and, with `--datos`, a
check of the real outputs along a different path. They run with `-W error`, which turns any warning into a failure:

```bash
PYTHONUTF8=1 python -W error tests/probar_07_indicadores.py --datos
```

Continuous integration ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs on every change the tests of
scripts 01 to 07, 09 and 10. The test of script `08` needs Windows and the Access engine, and is run locally.

## Related repositories

- [averias-discos-duros-ml](https://github.com/jleonceo/averias-discos-duros-ml): the cost per terabyte of each hard
  drive model and the monthly list of drives worth checking, with the same chain of scripts, tests and reports.
- [prevision-ventas-walmart-ml](https://github.com/jleonceo/prevision-ventas-walmart-ml): daily sales forecasting by
  department and store, measured on a year held back for the final test.

## License

[MIT](LICENSE).
