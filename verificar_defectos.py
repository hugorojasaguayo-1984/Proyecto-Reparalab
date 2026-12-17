"""Verifica que cada prueba parcial detecte defectos reales introducidos en copia temporal."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


RAIZ = Path(__file__).resolve().parent

IGNORA_COPIA = shutil.ignore_patterns(
    ".git",
    ".venv",
    ".venv-viejo",
    "__pycache__",
    ".pytest_cache",
    "vectorstore",
    "logs",
)

# (nombre_componente, archivo_a_mutar, texto_original, texto_roto, archivo_de_prueba)
DEFECTOS: list[tuple[str, str, str, str, str]] = [
    (
        "recuperar",
        "servicio/cadena.py",
        'puntuados.append((puntaje, idx, {"fuente": frag["fuente"], "texto": frag["texto"]}))',
        'puntuados.append((puntaje, idx, {"fuente": frag["fuente"]}))',
        "tests/parciales/test_recuperar.py",
    ),
    (
        "construir_prompt",
        "servicio/cadena.py",
        'contexto = "(Sin fragmentos recuperados)"',
        'contexto = "vacio"',
        "tests/parciales/test_prompt.py",
    ),
    (
        "modelo",
        "servicio/cadena.py",
        '        if "(Sin fragmentos recuperados)" in prompt or "CONTEXTO:\\n\\n" in prompt:\n            return SIN_INFORMACION',
        '        if "(Sin fragmentos recuperados)" in prompt or "CONTEXTO:\\n\\n" in prompt:\n            return "Orientación inventada sin contexto."',
        "tests/parciales/test_modelo.py",
    ),
    (
        "empaquetar",
        "servicio/cadena.py",
        "if fuente not in vistas:",
        "if True:",
        "tests/parciales/test_empaquetar.py",
    ),
    (
        "config",
        "servicio/config.py",
        "raise ConfiguracionIncompleta(",
        "return ''  # defecto(",
        "tests/parciales/test_config.py",
    ),
    (
        "contratos",
        "servicio/contratos.py",
        'model_config = ConfigDict(extra="forbid")',
        'model_config = ConfigDict(extra="ignore")',
        "tests/parciales/test_contratos.py",
    ),
]


def verificar_un_defecto(
    nombre: str,
    rel_archivo: str,
    original: str,
    roto: str,
    rel_test: str,
) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "proyecto"
        shutil.copytree(RAIZ, copia, ignore=IGNORA_COPIA)
        objetivo = copia / rel_archivo
        contenido = objetivo.read_text(encoding="utf-8")
        apariciones = contenido.count(original)
        if apariciones != 1:
            print(f"ERROR        {nombre:<18} -> patrón encontrado {apariciones} veces en {rel_archivo}")
            return False

        objetivo.write_text(contenido.replace(original, roto, 1), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", rel_test, "-q"],
            cwd=copia,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        detectado = proc.returncode != 0
        etiqueta = "DETECTADO" if detectado else "NO DETECTADO"
        print(f"{etiqueta:<12} {nombre:<18} -> {rel_test}")
        return detectado


def main() -> int:
    filtro = sys.argv[1].strip().lower() if len(sys.argv) > 1 else None
    lista = [d for d in DEFECTOS if filtro is None or d[0].lower() == filtro]
    if not lista:
        print(f"Componente desconocido: {filtro}")
        return 1

    resultados = [verificar_un_defecto(*d) for d in lista]
    aprobados = sum(resultados)
    print(f"\nResultado: {aprobados} de {len(resultados)} defectos detectados.")
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())