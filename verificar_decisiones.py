"""Verifica coherencia de docs/decisiones.md y docs/limitaciones.md (reglas DEC-1 a DEC-7)."""

from __future__ import annotations

import re
from pathlib import Path

DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")

CAMPOS_ADR = (
    "Estado:",
    "Contexto:",
    "Decisión:",
    "Alternativas descartadas:",
    "Costo:",
)


def imprimir(codigo: str, ok: bool, detalle: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {detalle}")
    return ok


def extraer_ids(ruta: Path, patron: str) -> list[str]:
    if not ruta.exists():
        return []
    return re.findall(patron, ruta.read_text(encoding="utf-8"))


def main() -> int:
    ok1 = DECISIONES.exists() and LIMITACIONES.exists()
    if not ok1:
        imprimir("DEC-1", False, "Faltan docs/decisiones.md o docs/limitaciones.md")
        return 1

    txt_dec = DECISIONES.read_text(encoding="utf-8")
    txt_lim = LIMITACIONES.read_text(encoding="utf-8")
    txt_readme = README.read_text(encoding="utf-8") if README.exists() else ""

    # DEC-2: Al menos 5 ADR con IDs únicos D-XX
    ids_dec = re.findall(r"^##\s+(D-\d{2})\b", txt_dec, re.MULTILINE)
    ok2 = len(ids_dec) >= 5 and len(ids_dec) == len(set(ids_dec))

    # DEC-3: Cada ADR contiene los 5 campos obligatorios
    bloques = re.split(r"^##\s+D-\d{2}\b", txt_dec, flags=re.MULTILINE)[1:]
    ok3 = len(bloques) == len(ids_dec) and all(
        all(campo in bloque for campo in CAMPOS_ADR) for bloque in bloques
    )

    # DEC-4: Tabla de limitaciones con 5+ filas y exactamente 6 columnas
    filas_lim = [l for l in txt_lim.splitlines() if l.startswith("| LIM-")]
    ok4 = len(filas_lim) >= 5 and all(
        len(f.strip("|").split("|")) == 6 for f in filas_lim
    )

    # DEC-5: Referencias cruzadas a riesgos.py, ataques.py, alucinaciones.py, matriz_pruebas.py y transferencia.py
    fuentes = {
        "riesgos.py": ["R-08", "R-07", "R-06"],
        "ataques.py": ["A-01"],
        "alucinaciones.py": ["H-01"],
        "matriz_pruebas.py": ["M-03"],
        "transferencia.py": ["T-01"],
    }
    faltan_refs: list[str] = []
    for archivo, codigos in fuentes.items():
        ruta = Path(archivo)
        if not ruta.exists():
            faltan_refs.append(f"{archivo} (ausente)")
            continue
        contenido_fuente = ruta.read_text(encoding="utf-8")
        for cod in codigos:
            if cod not in txt_lim and cod not in txt_dec:
                faltan_refs.append(f"{cod} no citado en docs")
            elif cod not in contenido_fuente:
                faltan_refs.append(f"{cod} no existe en {archivo}")
    ok5 = not faltan_refs

    # DEC-6: README.md incluye las secciones Decisiones y Limitaciones
    ok6 = "## Decisiones" in txt_readme and "## Limitaciones" in txt_readme

    # DEC-7: Cobertura de severidad ALTO (R-08 / LIM-01) en limitaciones
    ok7 = "LIM-01" in txt_lim and "ALTO" in txt_lim and "HITL" in txt_lim

    checks = [
        imprimir("DEC-1", ok1, "docs/decisiones.md y docs/limitaciones.md presentes"),
        imprimir("DEC-2", ok2, f"{len(ids_dec)} decisiones ADR únicas: {', '.join(ids_dec)}"),
        imprimir("DEC-3", ok3, "Todas las decisiones incluyen los 5 campos obligatorios"),
        imprimir("DEC-4", ok4, f"{len(filas_lim)} limitaciones con 6 columnas válidas"),
        imprimir(
            "DEC-5",
            ok5,
            "Referencias cruzadas verificadas en 5 archivos fuente"
            if ok5
            else f"Inconsistencias: {', '.join(faltan_refs)}",
        ),
        imprimir("DEC-6", ok6, "README.md contiene secciones Decisiones y Limitaciones"),
        imprimir("DEC-7", ok7, "Limitación crítica LIM-01 (ALTO) con contención HITL"),
    ]
    aprobadas = sum(checks)
    print(f"\nResultado: {aprobadas} de {len(checks)} comprobaciones aprobadas.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())