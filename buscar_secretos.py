from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

IMAGEN = "reparalab/api:0.3"
IGNORAR_DIRS = {".git", ".venv", ".venv-viejo", "__pycache__", "vectorstore", "logs"}
EXTENSIONES = {".py", ".md", ".yaml", ".yml", ".json", ".txt", ".toml", ".env"}

PATRONES_SECRETO = [
    re.compile(r"AI" + r"za[0-9A-Za-z_\-]{20,}"),
    re.compile(r"sk-" + r"[0-9A-Za-z]{20,}"),
    re.compile(r"ghp_" + r"[0-9A-Za-z]{20,}"),
    re.compile(r"AKIA" + r"[0-9A-Z]{16}"),
]


def _correr(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def _archivos_limpios() -> bool:
    for ruta in Path(".").rglob("*"):
        if not ruta.is_file():
            continue
        if any(parte in IGNORAR_DIRS for parte in ruta.parts):
            continue
        if ruta.name == ".env":
            continue
        if ruta.suffix not in EXTENSIONES and ruta.name != "Dockerfile":
            continue
        try:
            texto = ruta.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for patron in PATRONES_SECRETO:
            if patron.search(texto):
                print(f"  [!] Posible secreto en: {ruta}")
                return False
    return True


def _ejemplo_sin_valores() -> bool:
    ejemplo = Path(".env.example")
    if not ejemplo.exists():
        return False
    for linea in ejemplo.read_text(encoding="utf-8").splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("#") or "=" not in limpia:
            continue
        clave, valor = limpia.split("=", 1)
        if any(p in clave.upper() for p in ("KEY", "TOKEN", "SECRET", "PASSWORD")):
            if valor.strip():
                return False
    return True


def _imagen_limpia() -> bool:
    insp = _correr(["docker", "image", "inspect", IMAGEN])
    hist = _correr(["docker", "history", "--no-trunc", IMAGEN])
    if insp.returncode != 0 or hist.returncode != 0:
        return False
    combinado = insp.stdout + "\n" + hist.stdout
    return not any(patron.search(combinado) for patron in PATRONES_SECRETO)


def main() -> int:
    sec1 = _archivos_limpios()
    sec2 = _correr(["git", "check-ignore", "-q", ".env"]).returncode == 0
    sec3 = _correr(["git", "ls-files", "--error-unmatch", ".env"]).returncode != 0
    sec4 = _ejemplo_sin_valores()
    sec5 = _imagen_limpia()

    comprobaciones = [
        ("SEC-1", "Código y archivos del proyecto sin secretos expuestos", sec1),
        ("SEC-2", "El archivo .env está ignorado por .gitignore", sec2),
        ("SEC-3", "El archivo .env no está versionado en Git", sec3),
        ("SEC-4", ".env.example no contiene valores en claves/tokens", sec4),
        ("SEC-5", f"Imagen {IMAGEN} sin secretos en capas ni metadatos", sec5),
    ]

    aprobadas = 0
    for cod, desc, ok in comprobaciones:
        print(f"{'PASA ' if ok else 'FALLA'} {cod}: {desc}")
        if ok:
            aprobadas += 1

    print(f"\nResultado: {aprobadas} de {len(comprobaciones)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())