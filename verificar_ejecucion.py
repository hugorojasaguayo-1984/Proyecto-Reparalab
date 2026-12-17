"""Verificador automático del Bloque 40 (ejecución end-to-end y bitácora)."""

from __future__ import annotations

import ast
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def eje_1() -> tuple[bool, str]:
    requeridos = [
        RAIZ / "escenarios.py",
        RAIZ / "ejecutar_escenarios.py",
        RAIZ / "docs" / "bitacora_ajustes.md",
    ]
    faltantes = [str(p.relative_to(RAIZ)) for p in requeridos if not p.is_file()]
    if faltantes:
        return False, f"Faltan archivos: {', '.join(faltantes)}"
    return True, "Archivos obligatorios presentes"


def eje_2() -> tuple[bool, str]:
    from escenarios import ESCENARIOS

    if len(ESCENARIOS) < 10:
        return False, f"Se requieren al menos 10 escenarios, hay {len(ESCENARIOS)}"
    ids = [e.get("id") for e in ESCENARIOS]
    if len(set(ids)) != len(ids):
        return False, "Hay IDs de escenario duplicados"
    cats = {e.get("categoria") for e in ESCENARIOS}
    obligatorias = {"fuera de alcance", "error esperado", "control"}
    faltantes = sorted(obligatorias - cats)
    if faltantes:
        return False, f"Faltan categorías obligatorias: {faltantes}"
    if len(cats) < 4:
        return False, f"Se requieren al menos 4 categorías, hay {len(cats)}"
    return True, f"{len(ESCENARIOS)} escenarios, IDs únicos y {len(cats)} categorías válidas"


def eje_3() -> tuple[bool, str]:
    ruta = RAIZ / "ejecutar_escenarios.py"
    tree = ast.parse(ruta.read_text(encoding="utf-8"), filename=str(ruta))
    nombres_fn = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    necesarias = {"enviar", "evaluar", "correr", "imprimir", "firma"}
    faltan_fn = sorted(necesarias - nombres_fn)
    if faltan_fn:
        return False, f"Faltan funciones en ejecutar_escenarios.py: {faltan_fn}"
    texto = ruta.read_text(encoding="utf-8")
    if "DESTINOS" not in texto:
        return False, "Falta la constante DESTINOS en ejecutar_escenarios.py"
    return True, "DESTINOS y funciones requeridas presentes"


def eje_4() -> tuple[bool, str]:
    ruta = RAIZ / "docs" / "bitacora_ajustes.md"
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    filas = [
        ln.strip() for ln in lineas
        if re.match(r"^\|\s*\d+\s*\|", ln.strip())
    ]
    if len(filas) < 2:
        return False, f"Se requieren al menos 2 iteraciones en la tabla, hay {len(filas)}"
    invalidas = [
        f for f in filas
        if not re.search(r"\|\s*(conservar|descartar)\s*\|\s*$", f)
    ]
    if invalidas:
        return False, "Cada iteración debe terminar en 'conservar' o 'descartar'"
    conservadas = [f for f in filas if re.search(r"\|\s*conservar\s*\|\s*$", f)]
    if not conservadas:
        return False, "Debe haber al menos una iteración marcada como 'conservar'"
    return True, f"{len(filas)} iteraciones válidas ({len(conservadas)} conservada(s))"


def eje_5() -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "ejecutar_escenarios.py", "--destino", "local", "--dos-veces"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return False, "La ejecución de escenarios falló o las firmas no coincidieron"
    match_res = re.search(r"Resultado:\s*(\d+\s+de\s+\d+\s+escenarios\s+aprobados\.)", proc.stdout)
    resumen = match_res.group(1) if match_res else "ejecución aprobada"
    coincide = "COINCIDEN" in proc.stdout
    if not coincide:
        return False, "No se confirmó reproducibilidad (--dos-veces)"
    return True, f"{resumen} | reproducibilidad: COINCIDEN"


def main() -> int:
    pruebas = [
        ("EJE-1", eje_1),
        ("EJE-2", eje_2),
        ("EJE-3", eje_3),
        ("EJE-4", eje_4),
        ("EJE-5", eje_5),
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