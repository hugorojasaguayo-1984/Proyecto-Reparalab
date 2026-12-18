"""Genera docs/prueba_transferencia.md a partir de transferencia.py con huella SHA-256."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import transferencia as tr

SALIDA = Path("docs/prueba_transferencia.md")


def calcular_huella() -> str:
    payload = {
        "lector": tr.LECTOR,
        "meta": tr.META,
        "causas": list(tr.CAUSAS),
        "estados": list(tr.ESTADOS),
        "pasadas": tr.PASADAS,
        "observaciones": tr.OBSERVACIONES,
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def construir_markdown(huella: str) -> str:
    ultima = tr.PASADAS[-1]
    lineas = [
        "# Prueba de transferencia — ReparaLab (UNIÓN / PAP Offline)",
        "",
        f"- **Lector:** {tr.LECTOR}",
        f"- **Meta de tiempo:** {tr.META} minutos",
        f"- **Resultado vigente:** `{ultima['estado']}` en `{ultima['minutos']} min` ({ultima['id']})",
        f"- **Huella:** `{huella}`",
        "",
        "## Pasadas registradas",
        "",
        "| ID | Fecha | Minutos | Estado | Causa | Detalle | Acción tomada |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for p in tr.PASADAS:
        lineas.append(
            f"| {p['id']} | {p['fecha']} | {p['minutos']} | {p['estado']} | "
            f"{p['causa']} | {p['detalle']} | {p['accion']} |"
        )
    lineas.extend(["", "## Observaciones", ""])
    for obs in tr.OBSERVACIONES:
        lineas.append(f"- {obs}")
    return "\n".join(lineas).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Registra la prueba de transferencia en docs/prueba_transferencia.md."
    )
    parser.add_argument(
        "--escribir",
        action="store_true",
        help="Escribe docs/prueba_transferencia.md.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=SALIDA,
        help="Ruta del Markdown de salida.",
    )
    args = parser.parse_args(argv)

    huella = calcular_huella()
    contenido = construir_markdown(huella)
    if args.escribir:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(contenido, encoding="utf-8")
        print(f"OK: registro escrito en {args.salida} (huella {huella})")
    else:
        print(f"Huella calculada: {huella} | pasadas: {len(tr.PASADAS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())