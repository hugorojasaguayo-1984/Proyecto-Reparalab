"""Cuenta fricciones en docs/diario_de_friccion.md y verifica cobertura en README.md."""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path

DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto: str) -> str:
    """Normaliza texto: minúsculas, sin tildes y con espacios simples."""
    sin_tildes = "".join(
        c
        for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )
    limpio = re.sub(r"[^a-z0-9\s]", " ", sin_tildes.lower())
    return re.sub(r"\s+", " ", limpio).strip()


def secciones(ruta: Path) -> list[str]:
    """Devuelve los encabezados de nivel 2 (## ...) de un archivo Markdown."""
    if not ruta.exists():
        return []
    resultado: list[str] = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.startswith("## "):
            titulo = linea[3:].strip()
            if titulo:
                resultado.append(titulo)
    return resultado


def leer_diario(ruta: Path = DIARIO) -> list[dict[str, str]]:
    """Lee filas numeradas de 4 columnas: Nº | Qué pasó | Qué faltaba | Sección."""
    if not ruta.exists():
        return []
    filas: list[dict[str, str]] = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if "|" not in linea:
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 4 and celdas[0].isdigit():
            filas.append(
                {
                    "id": celdas[0],
                    "que_paso": celdas[1],
                    "que_faltaba": celdas[2],
                    "seccion": celdas[3],
                }
            )
    return filas


def falta_en(ruta_readme: Path, ruta_diario: Path = DIARIO) -> list[str]:
    """Devuelve las secciones del diario que aún no aparecen como ## en el README."""
    filas = leer_diario(ruta_diario)
    presentes = {normal(s) for s in secciones(ruta_readme)}
    faltantes: list[str] = []
    vistas: set[str] = set()
    for fila in filas:
        clave = normal(fila["seccion"])
        if clave not in presentes and clave not in vistas:
            faltantes.append(fila["seccion"])
            vistas.add(clave)
    return faltantes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cuenta fricciones del diario y compara con README."
    )
    parser.add_argument(
        "--diario",
        type=Path,
        default=DIARIO,
        help="Ruta al diario de fricción.",
    )
    parser.add_argument(
        "--readme",
        type=Path,
        default=None,
        help="Ruta al README.md para verificar cobertura.",
    )
    args = parser.parse_args(argv)

    filas = leer_diario(args.diario)
    conteo = Counter(fila["seccion"] for fila in filas)
    print(f"Total: {len(filas)} fricciones en {len(conteo)} secciones")
    for seccion, cantidad in conteo.items():
        print(f"- {seccion}: {cantidad}")

    if args.readme is not None:
        faltantes = falta_en(args.readme, args.diario)
        if faltantes:
            print("\nFaltan en", args.readme, ":", ", ".join(faltantes))
            return 1
        print(f"\nOK: todas las secciones del diario están cubiertas en {args.readme}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())