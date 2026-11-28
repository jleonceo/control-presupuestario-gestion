"""Dice si un trabajo tocó ficheros fuera de la lista que tenía permitida.

Uso:
  python comprobar_ficheros_tocados.py foto <carpeta del caso> <foto.json>
  python comprobar_ficheros_tocados.py comparar <carpeta del caso> <foto.json> --permitidos <patrón> [...]

Salida: 0 todo lo tocado está en la lista; 1 hay ficheros fuera de la lista o en data/raw/;
2 no se pudo comprobar.
"""
import argparse
import fnmatch
import hashlib
import json
import sys
from pathlib import Path

IGNORADAS = {"__pycache__", ".pytest_cache"}
SIEMPRE_PROHIBIDO = "data/raw/*"


def huellas(carpeta, excluir=None):
    resultado = {}
    for ruta in carpeta.rglob("*"):
        if not ruta.is_file() or IGNORADAS.intersection(ruta.relative_to(carpeta).parts):
            continue
        if excluir is not None and ruta.resolve() == excluir:
            continue
        rel = ruta.relative_to(carpeta).as_posix()
        resultado[rel] = hashlib.sha256(ruta.read_bytes()).hexdigest()
    return resultado


def foto(carpeta, destino):
    datos = huellas(carpeta, destino.resolve())
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"foto de {len(datos)} ficheros en {destino}")
    return 0


def comparar(carpeta, origen, permitidos):
    try:
        antes = json.loads(origen.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"NO SE PUDO COMPROBAR: no se lee la foto {origen} ({e}). No mirado no es limpio.")
        return 2
    ahora = huellas(carpeta, origen.resolve())
    tocados = []
    for rel in sorted(set(antes) | set(ahora)):
        if rel not in antes:
            tocados.append((rel, "nuevo"))
        elif rel not in ahora:
            tocados.append((rel, "borrado"))
        elif antes[rel] != ahora[rel]:
            tocados.append((rel, "cambiado"))
    fuera = []
    for rel, tipo in tocados:
        if fnmatch.fnmatch(rel, SIEMPRE_PROHIBIDO):
            fuera.append((rel, tipo, "data/raw/ no se toca nunca"))
        elif not any(fnmatch.fnmatch(rel, p) for p in permitidos):
            fuera.append((rel, tipo, "no está en la lista permitida"))
    print(f"tocados: {len(tocados)}")
    for rel, tipo in tocados:
        print(f"  {tipo:9} {rel}")
    if fuera:
        print(f"FUERA DE LA LISTA: {len(fuera)}")
        for rel, tipo, motivo in fuera:
            print(f"  {tipo:9} {rel}  ({motivo})")
        return 1
    print("todo lo tocado está en la lista permitida")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="orden", required=True)
    f = sub.add_parser("foto")
    f.add_argument("carpeta", type=Path)
    f.add_argument("foto", type=Path)
    c = sub.add_parser("comparar")
    c.add_argument("carpeta", type=Path)
    c.add_argument("foto", type=Path)
    c.add_argument("--permitidos", nargs="+", required=True)
    a = ap.parse_args()
    if not a.carpeta.is_dir():
        print(f"NO SE PUDO COMPROBAR: no existe la carpeta {a.carpeta}")
        sys.exit(2)
    if a.orden == "foto":
        sys.exit(foto(a.carpeta, a.foto))
    sys.exit(comparar(a.carpeta, a.foto, a.permitidos))


if __name__ == "__main__":
    main()
