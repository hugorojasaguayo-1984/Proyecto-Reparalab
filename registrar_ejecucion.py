"""Genera docs/registro_ejecucion.md con evidencia verificada de U3.4 (Bloque 41)."""

from __future__ import annotations

import datetime as dt
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "docs" / "registro_ejecucion.md"
MARCA_INICIO = "<!-- AUTO:INICIO -->"
MARCA_FIN = "<!-- AUTO:FIN -->"

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}")
ASIGNACION = re.compile(
    r"(?i)(GEMINI_API_KEY|OPENAI_API_KEY|API_KEY)\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}"
)

SECCIONES_MANUALES_INICIALES = """
## Qué se observó

- Todas las pruebas parciales aisladas (`tests/parciales/`) corren sin red, sin Docker y sin leer `.env`: `30 passed, 1 skipped` (`ModeloReal` omitido con motivo explícito mientras `CLIENTE_INTEGRADO = False`).
- `verificar_defectos.py` confirmó que los 6 componentes detectan defectos reales introducidos en copia temporal (`6 de 6 defectos detectados.`).
- En los 12 escenarios end-to-end (`escenarios.py`), la línea base fue `10 de 12`; al ordenar `recuperar()` por relevancia y filtrar palabras vacías en `servicio/cadena.py`, subió a **`12 de 12`** con reproducibilidad **`COINCIDEN`** (`--dos-veces`).
- `servicio/respaldo.py` evita silencios: por defecto usa `simulado`, lanza `ModeloNoDisponible` si se pide `real` sin permiso, y usa `respaldo` solo con `PERMITIR_RESPALDO=1`.

## Qué no se probó

- Invocación directa a `ModeloReal` contra Gemini dentro de `servicio/cadena.py` (permanece desactivado con `CLIENTE_INTEGRADO = False` hasta la integración final del cliente en `cadena.py`).
- Ejecución de `ejecutar_escenarios.py` contra los contenedores Docker activos (`--destino api` e `--destino interfaz`) en esta corrida local.

## Siguiente paso

- Continuar con la unidad **U3.5** para avanzar hacia la integración final y la defensa de Gate 3.
""".strip()


def _correr(cmd: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        cmd,
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    texto = (proc.stdout + ("\n" + proc.stderr if proc.stderr.strip() else "")).strip()
    return proc.returncode, texto


def _estado_git() -> tuple[str, str]:
    _, commit = _correr(["git", "rev-parse", "--short", "HEAD"])
    _, status = _correr(["git", "status", "--short"])
    # Ignoramos cambios en docs/registro_ejecucion.md al evaluar limpieza del código
    lineas_codigo = [
        ln for ln in status.splitlines()
        if ln.strip() and "docs/registro_ejecucion.md" not in ln.replace("\\", "/")
    ]
    etiqueta_estado = "(sin cambios)" if not lineas_codigo else "(con cambios pendientes)"
    return commit.strip() or "desconocido", etiqueta_estado


def _resumen_bitacora() -> tuple[int, int]:
    ruta = RAIZ / "docs" / "bitacora_ajustes.md"
    if not ruta.is_file():
        return 0, 0
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    iteraciones = [ln for ln in lineas if ln.startswith("| ") and len(ln) > 2 and ln[2].isdigit()]
    conservadas = [ln for ln in iteraciones if "| conservar |" in ln]
    return len(iteraciones), len(conservadas)


def _leer_manual_existente() -> str:
    if not SALIDA.is_file():
        return SECCIONES_MANUALES_INICIALES
    texto = SALIDA.read_text(encoding="utf-8")
    if MARCA_FIN in texto:
        resto = texto.split(MARCA_FIN, 1)[1].strip()
        if resto:
            return resto
    return SECCIONES_MANUALES_INICIALES


def _buscar_secretos(texto: str) -> list[str]:
    hallazgos: list[str] = []
    if CLAVE_GOOGLE.search(texto):
        hallazgos.append("patrón CLAVE_GOOGLE")
    if ASIGNACION.search(texto):
        hallazgos.append("patrón ASIGNACION")
    return hallazgos


def main() -> int:
    commit, estado_git = _estado_git()
    ahora = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    comandos = [
        ("Pruebas parciales (`verificar_parciales.py`)", [sys.executable, "verificar_parciales.py"]),
        ("Mutación de defectos (`verificar_defectos.py`)", [sys.executable, "verificar_defectos.py"]),
        ("Escenarios E2E (`ejecutar_escenarios.py --destino local --dos-veces`)", [sys.executable, "ejecutar_escenarios.py", "--destino", "local", "--dos-veces"]),
        ("Verificación E2E (`verificar_ejecucion.py`)", [sys.executable, "verificar_ejecucion.py"]),
    ]

    bloques: list[str] = []
    todo_ok = True
    for titulo, cmd in comandos:
        rc, salida = _correr(cmd)
        if rc != 0:
            todo_ok = False
        ultima = [ln.strip() for ln in salida.splitlines() if ln.strip()][-1] if salida else ""
        estado = "PASA" if rc == 0 else "FALLA"
        bloques.append(f"- **{titulo}:** `{estado}` — {ultima}")

    total_it, conservadas = _resumen_bitacora()
    auto = "\n".join(
        [
            MARCA_INICIO,
            f"- **Fecha de registro:** {ahora}",
            f"- **Commit de código:** `{commit}` {estado_git}",
            f"- **Estado global:** {'APROBADO' if todo_ok else 'REVISAR'}",
            f"- **Bitácora de ajustes:** {total_it} iteraciones ({conservadas} conservada(s))",
            "",
            "### Resultados automáticos",
            "",
            *bloques,
            MARCA_FIN,
        ]
    )

    manual = _leer_manual_existente()
    documento = f"# Registro de ejecución completa — ReparaLab (U3.4 Bloque 41)\n\n{auto}\n\n{manual}\n"

    secretos = _buscar_secretos(documento)
    if secretos:
        print(f"ERROR: Se detectaron posibles secretos ({', '.join(secretos)}). No se escribió el archivo.")
        return 1

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(documento, encoding="utf-8")
    print(f"Registro generado en {SALIDA.relative_to(RAIZ)} (commit {commit} {estado_git}).")
    return 0 if todo_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())