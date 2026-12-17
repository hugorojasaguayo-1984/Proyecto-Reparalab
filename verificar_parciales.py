"""Verificador automático del Bloque 39 (pruebas parciales y contratos)."""

from __future__ import annotations

import ast
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
DIR_PARCIALES = RAIZ / "tests" / "parciales"
PROHIBIDOS = (
    "httpx",
    "requests",
    "socket",
    "urllib",
    "subprocess",
    "docker",
    "TestClient",
    "servicio.main",
    "os.environ",
    "os.getenv",
    "dotenv",
)


def par_1() -> tuple[bool, str]:
    obligatorios = [
        RAIZ / "servicio" / "cadena.py",
        RAIZ / "servicio" / "contratos.py",
        RAIZ / "diagnostico.py",
        RAIZ / "docs" / "diagnosticos.md",
        RAIZ / "docs" / "pruebas_parciales.md",
    ]
    faltantes = [str(p.relative_to(RAIZ)) for p in obligatorios if not p.is_file()]
    archivos_test = sorted(DIR_PARCIALES.glob("test_*.py")) if DIR_PARCIALES.is_dir() else []
    if faltantes:
        return False, f"Faltan archivos: {', '.join(faltantes)}"
    if len(archivos_test) < 4:
        return False, f"Se requieren al menos 4 archivos test_*.py, hay {len(archivos_test)}"
    return True, f"Archivos obligatorios presentes y {len(archivos_test)} módulos en tests/parciales/"


def par_2() -> tuple[bool, str]:
    archivos_test = sorted(DIR_PARCIALES.glob("test_*.py"))
    if not archivos_test:
        return False, "No hay archivos en tests/parciales/"
    problemas: list[str] = []
    for archivo in archivos_test:
        tree = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        funciones = [
            node.name for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        ]
        if len(funciones) < 3:
            problemas.append(f"{archivo.name}: {len(funciones)} tests (<3)")
        if not any(f.startswith("test_contrato") for f in funciones):
            problemas.append(f"{archivo.name}: falta test_contrato*")
    if problemas:
        return False, "; ".join(problemas)
    return True, "Todos los archivos tienen 3+ pruebas y al menos un test_contrato*"


def par_3() -> tuple[bool, str]:
    archivos_test = sorted(DIR_PARCIALES.glob("test_*.py"))
    hallazgos: list[str] = []
    for archivo in archivos_test:
        texto = archivo.read_text(encoding="utf-8")
        for termino in PROHIBIDOS:
            if termino in texto:
                hallazgos.append(f"{archivo.name} usa '{termino}'")
    if hallazgos:
        return False, "; ".join(hallazgos)
    return True, "Aislamiento estricto cumplido (sin red, Docker, TestClient ni lectura directa de .env)"


def par_4() -> tuple[bool, str]:
    doc = RAIZ / "docs" / "pruebas_parciales.md"
    lineas = doc.read_text(encoding="utf-8").splitlines()
    filas_si = [
        ln for ln in lineas
        if ln.strip().startswith("|")
        and re.search(r"\|\s*s[ií]\s*\|\s*$", ln.strip(), re.IGNORECASE)
    ]
    if len(filas_si) < 4:
        return False, f"Se requieren al menos 4 componentes detectados ('sí'), hay {len(filas_si)}"
    return True, f"Tabla válida con {len(filas_si)} componentes detectados ('sí')"


def par_5() -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/parciales", "-q"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return False, f"pytest falló: {proc.stdout.strip() or proc.stderr.strip()}"
    resumen = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()][-1]
    return True, resumen


def main() -> int:
    pruebas = [
        ("PAR-1", par_1),
        ("PAR-2", par_2),
        ("PAR-3", par_3),
        ("PAR-4", par_4),
        ("PAR-5", par_5),
    ]
    aprobadas = 0
    for codigo, fn in pruebas:
        ok, detalle = fn()
        estado = "PASA" if ok else "FALLA"
        print(f"{estado:<5} {codigo}: {detalle}")
        if ok:
            aprobadas += 1

    print(f"\nResultado: {aprobadas} de {len(pruebas)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(pruebas) else 1


if __name__ == "__main__":
    raise SystemExit(main())