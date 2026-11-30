"""Prueba de que los textos de las páginas de Power BI no llevan escritas las conclusiones de un cierre.

Qué prueba, leyendo los ficheros del informe y del modelo (no habla con Power BI):
1. Cada medida que nombra una página existe en la tabla `_Medidas` del modelo. Una medida que falta deja el visual
   vacío al abrirlo.
2. Ningún texto fijo de las páginas (cuadros de texto, títulos, subtítulos, rótulos, textos alternativos y cabeceras de
   columna) lleva un mes, un año de 2020 en adelante, una fecha o un número de tres cifras o más. Esos textos son los
   que se quedaban con el cierre de octubre al llegar el de noviembre; ahora salen de las medidas de la carpeta
   «05 Textos de las páginas». Los que llevan una cifra de una regla de negocio, como el umbral, están en EXCEPCIONES
   con su motivo.
Que esos textos cambien con el cierre lo prueba `probar_powerbi_otro_cierre.py`.

Uso: python -W error tests/probar_powerbi_textos.py [carpeta del proyecto de Power BI]
Sin carpeta, mira `powerbi/` del proyecto. Sale con 0 si todo pasa y con 1 si falla algo, y dice qué.
"""
import json
import re
import sys
from pathlib import Path

CASO = Path(__file__).resolve().parents[1]
FALLOS = []
MESES = ("enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre"
         "|ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic")
# Un mes suelto, un año desde 2020, una fecha con barras o un número de tres cifras o más (con o sin punto de miles)
CIERRE = re.compile(rf"\b({MESES})\b|\b20[2-9]\d\b|\d{{1,2}}/\d{{1,2}}/\d{{2,4}}|\b\d{{1,3}}(\.\d{{3}})+\b|\b\d{{3,}}\b",
                    re.IGNORECASE)

# Textos fijos con cifras que no dependen del cierre: la regla que los fija y por qué se quedan escritos
EXCEPCIONES = {
    "Umbral: una desviación de centro, cuenta y mes cerrado que pasa a la vez del 5 % del presupuesto y de 5.000 €.":
        "el umbral de D1 en las reglas de negocio; cambia solo si cambia la regla, no con el cierre",
}


def comprobar(condicion, caso):
    """Apunta un caso que falla."""
    if not condicion:
        FALLOS.append(caso)
        print("FALLA:", caso)


def carpetas(pbi):
    """Las páginas del informe y el TMDL de las medidas, sea cual sea el nombre del proyecto."""
    informe = next(pbi.glob("*.Report"))
    modelo = next(pbi.glob("*.SemanticModel"))
    return informe / "definition" / "pages", modelo / "definition" / "tables" / "_Medidas.tmdl"


def medidas_del_modelo(tmdl):
    """Los nombres de las medidas de `_Medidas`, con o sin comillas en el TMDL."""
    nombres = set()
    for linea in tmdl.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\tmeasure (?:'((?:[^']|'')+)'|([^\s=]+))\s*=", linea)
        if m:
            nombres.add((m.group(1) or m.group(2)).replace("''", "'"))
    return nombres


def recorrer(x, camino=()):
    """Todos los valores de un JSON con su camino de claves."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from recorrer(v, camino + (k,))
    elif isinstance(x, list):
        for v in x:
            yield from recorrer(v, camino)
    else:
        yield camino, x


def textos_fijos(visual):
    """Los textos que el lector ve y que están escritos en el visual: el texto de los cuadros, las cabeceras y los
    literales de texto de títulos, subtítulos, rótulos y textos alternativos."""
    for camino, valor in recorrer(visual):
        if not isinstance(valor, str):
            continue
        if camino[-1] in ("value", "displayName") and "textRuns" in camino or camino[-1] == "displayName":
            yield camino, valor
        elif camino[-1] == "Value" and valor.startswith("'") and any(
                k in camino for k in ("title", "subTitle", "label", "altText", "text")):
            yield camino, valor.strip("'")


def principal(pbi):
    """Lanza las dos comprobaciones sobre el proyecto de Power BI de `pbi`."""
    paginas, tmdl = carpetas(pbi)
    existen = medidas_del_modelo(tmdl)
    comprobar(len(existen) > 0, f"no se encuentra ninguna medida en {tmdl}")
    visuales = sorted(paginas.glob("*/visuals/*/visual.json"))
    comprobar(len(visuales) > 0, f"no hay visuales en {paginas}")
    nombradas = 0
    for f in visuales:
        d = json.loads(f.read_text(encoding="utf-8"))
        donde = f"{f.parent.parent.parent.name}/{f.parent.name}"
        for camino, valor in recorrer(d):
            if camino[-2:] == ("Measure", "Property"):
                nombradas += 1
                comprobar(valor in existen, f"{donde}: nombra la medida «{valor}», que no está en el modelo")
        for camino, texto in textos_fijos(d):
            if texto in EXCEPCIONES:
                continue
            hallado = CIERRE.search(texto)
            comprobar(hallado is None, f"{donde}: el texto fijo «{texto}» lleva «{hallado.group(0) if hallado else ''}»")
    comprobar(nombradas > 0, "las páginas no nombran ninguna medida")
    print(f"{len(visuales)} visuales, {nombradas} referencias a medidas, {len(existen)} medidas en el modelo")


if __name__ == "__main__":
    principal(Path(sys.argv[1]) if len(sys.argv) > 1 else CASO / "powerbi")
    print(f"{len(FALLOS)} casos fallan" if FALLOS else "todas las pruebas pasan")
    sys.exit(1 if FALLOS else 0)
