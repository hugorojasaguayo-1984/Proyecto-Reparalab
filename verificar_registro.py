"""Verificador automático del Bloque 41 (registro de ejecución completa y respaldo)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs" / "registro_ejecucion.md"
RESPALDOS = RAIZ / "docs" / "respaldos.md"
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}")
ASIGNACION = re.compile(
    r"(?i)(GEMINI_API_KEY|OPENAI_API_KEY|API_KEY)\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}"
)


def _git(*args: str) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.strip()


def reg_1() -> tuple[bool, str]:
    obligatorios = [
        REGISTRO,
        RESPALDOS,
        RAIZ / "servicio" / "respaldo.py",
        RAIZ / "tests" / "parciales" / "test_respaldo.py",
        RAIZ / "registrar_ejecucion.py",
    ]
    faltantes = [str(p.relative_to(RAIZ)) for p in obligatorios if not p.is_file()]
    if faltantes:
        return False, f"Faltan archivos: {', '.join(faltantes)}"
    return True, "Todos los archivos del Bloque 41 están presentes"


def reg_2() -> tuple[bool, str]:
    texto = REGISTRO.read_text(encoding="utf-8")
    if "<!-- AUTO:INICIO -->" not in texto or "<!-- AUTO:FIN -->" not in texto:
        return False, "Faltan marcas <!-- AUTO:INICIO --> o <!-- AUTO:FIN -->"
    if "APROBADO" not in texto:
        return False, "El bloque automático no muestra estado APROBADO"
    return True, "Marcas automáticas presentes y estado APROBADO"


def reg_3() -> tuple[bool, str]:
    texto = REGISTRO.read_text(encoding="utf-8")
    match = re.search(r"Commit de código:\*\*\s*`([0-9a-f]{7,40})`\s*\(([^)]+)\)", texto)
    if not match:
        return False, "No se encontró la línea de commit con estado"
    commit, estado = match.group(1), match.group(2).strip()
    if estado != "sin cambios":
        return False, f"El registro se generó con cambios pendientes ({estado})"
    rc, _ = _git("cat-file", "-e", f"{commit}^{{commit}}")
    if rc != 0:
        return False, f"El commit {commit} no existe en el historial de Git"
    _, diff = _git("diff", "--name-only", f"{commit}..HEAD")
    fuera_docs = [ln for ln in diff.splitlines() if ln.strip() and not ln.startswith("docs/")]
    if fuera_docs:
        return False, f"Hubo cambios de código después de {commit}: {', '.join(fuera_docs)}"
    return True, f"Commit {commit} limpio y sin cambios de código posteriores"


def reg_4() -> tuple[bool, str]:
    texto = REGISTRO.read_text(encoding="utf-8")
    secciones = ("## Qué se observó", "## Qué no se probó", "## Siguiente paso")
    faltantes = [s for s in secciones if s not in texto]
    if faltantes:
        return False, f"Faltan secciones manuales: {', '.join(faltantes)}"
    if "<!-- AUTO:FIN -->" in texto:
        manual = texto.split("<!-- AUTO:FIN -->", 1)[1].strip()
        if len(manual) < 80:
            return False, "Las secciones manuales son demasiado cortas"
    return True, "Las 3 secciones manuales están presentes y con contenido"


def reg_5() -> tuple[bool, str]:
    texto = REGISTRO.read_text(encoding="utf-8")
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        return False, "Se detectó un posible secreto en docs/registro_ejecucion.md"
    return True, "Sin secretos expuestos en el registro"


def reg_6() -> tuple[bool, str]:
    texto = RESPALDOS.read_text(encoding="utf-8")
    for termino in ("ModeloReal", "ModeloRespaldo", "PERMITIR_RESPALDO", "CLIENTE_INTEGRADO"):
        if termino not in texto:
            return False, f"Falta '{termino}' en docs/respaldos.md"
    return True, "docs/respaldos.md documenta respaldo, activación y condición de retiro"


def main() -> int:
    pruebas = [
        ("REG-1", reg_1),
        ("REG-2", reg_2),
        ("REG-3", reg_3),
        ("REG-4", reg_4),
        ("REG-5", reg_5),
        ("REG-6", reg_6),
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