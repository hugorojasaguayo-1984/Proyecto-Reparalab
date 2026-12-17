"""Verifica README.md contra el estado real del repositorio (reglas README-1 a README-8)."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from contar_friccion import normal, secciones

RAIZ = Path(".")
README = RAIZ / "README.md"
ENV_EXAMPLE = RAIZ / ".env.example"
COMPOSE = RAIZ / "compose.yaml"
DOCKERFILE = RAIZ / "Dockerfile"

SECCIONES_OBLIGATORIAS = [
    "Requisitos",
    "Instalación",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar",
    "Pruebas",
    "Decisiones",
    "Limitaciones",
    "Estructura",
    "Problemas frecuentes",
]

PATRON_SECRETO_FALLBACK = re.compile(
    r"(AIza[0-9A-Za-z\-_]{20,}|sk-[0-9A-Za-z]{20,}|ghp_[0-9A-Za-z]{20,})"
)
MARCAS_INVALIDAS = re.compile(
    r"(<tu[_ -]|TODO|FIXME|PLACEHOLDER|REEMPLAZAR)", re.IGNORECASE
)
RUTAS_IGNORADAS = {
    ".env",
    ".venv",
    "docs/api.md",
    "docs/prueba_transferencia.md",
    "docs/decisiones.md",
    "docs/limitaciones.md",
    "docs/defensa.md",
    "docs/demo_respaldo.md",
    "docs/gate3.md",
}


def imprimir(codigo: str, ok: bool, detalle: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {detalle}")
    return ok


def buscar_secretos_en_texto(texto: str) -> list[str]:
    """Reutiliza buscar_secretos del repo si existe; si no, usa regex base."""
    for modulo in ("verificar_registro", "servicio.seguridad"):
        try:
            mod = __import__(modulo, fromlist=["buscar_secretos"])
            fn = getattr(mod, "buscar_secretos", None)
            if callable(fn):
                return list(fn(texto))
        except Exception:
            continue
    return PATRON_SECRETO_FALLBACK.findall(texto)


def leer_variables_env(ruta: Path) -> list[str]:
    if not ruta.exists():
        return []
    vars_env: list[str] = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("#") or "=" not in limpia:
            continue
        nombre = limpia.split("=", 1)[0].strip()
        if nombre and nombre not in vars_env:
            vars_env.append(nombre)
    return vars_env


def leer_puertos_compose(ruta: Path) -> list[str]:
    if not ruta.exists():
        return []
    texto = ruta.read_text(encoding="utf-8")
    puertos = re.findall(r'"(\d+):\d+"', texto)
    vistos: list[str] = []
    for p in puertos:
        if p not in vistos:
            vistos.append(p)
    return vistos


def leer_version_python_docker(ruta: Path) -> str | None:
    if not ruta.exists():
        return None
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"FROM\s+python:(\d+\.\d+)", texto, re.IGNORECASE)
    return m.group(1) if m else None


def check_readme_1(texto: str) -> tuple[bool, str]:
    presentes = {normal(s) for s in secciones(README)}
    faltantes = [s for s in SECCIONES_OBLIGATORIAS if normal(s) not in presentes]
    if faltantes:
        return False, f"Faltan secciones obligatorias: {', '.join(faltantes)}"
    return True, f"Las {len(SECCIONES_OBLIGATORIAS)} secciones obligatorias están presentes"


def check_readme_2(texto: str) -> tuple[bool, str]:
    variables = leer_variables_env(ENV_EXAMPLE)
    if not variables:
        return False, "No se encontraron variables en .env.example"
    faltantes: list[str] = []
    sin_tipo: list[str] = []
    for var in variables:
        if var not in texto:
            faltantes.append(var)
            continue
        linea_match = next((l for l in texto.splitlines() if var in l), "")
        bajo = normal(linea_match)
        if "secreto" not in bajo and "configuracion" not in bajo:
            sin_tipo.append(var)
    if faltantes:
        return False, f"Variables faltantes en README: {', '.join(faltantes)}"
    if sin_tipo:
        return False, f"Variables sin etiqueta (secreto)/(configuración): {', '.join(sin_tipo)}"
    return True, f"{len(variables)} variables de .env.example documentadas y clasificadas"


def check_readme_3(texto: str) -> tuple[bool, str]:
    bloques = re.findall(r"```(?:powershell|pwsh|bash|sh|shell)?\n(.*?)```", texto, re.DOTALL)
    if not bloques:
        return False, "No hay bloques de comandos ejecutables en README.md"
    problemas = [
        b.strip().splitlines()[0][:60]
        for b in bloques
        if MARCAS_INVALIDAS.search(b)
    ]
    if problemas:
        return False, f"Comandos con placeholders pendientes: {problemas[0]}"
    return True, f"{len(bloques)} bloques de comandos válidos sin placeholders"


def check_readme_4(texto: str) -> tuple[bool, str]:
    candidatos = re.findall(r"`([A-Za-z0-9_./-]+\.(?:py|md|yaml|yml|txt|json|example))`", texto)
    faltantes: list[str] = []
    revisados = 0
    for ruta_str in dict.fromkeys(candidatos):
        if ruta_str in RUTAS_IGNORADAS:
            continue
        revisados += 1
        if not (RAIZ / ruta_str).exists():
            faltantes.append(ruta_str)
    if faltantes:
        return False, f"Rutas citadas que no existen: {', '.join(faltantes)}"
    return True, f"{revisados} rutas citadas verificadas en el repositorio"


def check_readme_5(texto: str) -> tuple[bool, str]:
    puertos = leer_puertos_compose(COMPOSE)
    if not puertos:
        return False, "No se detectaron puertos en compose.yaml"
    faltantes = [p for p in puertos if p not in texto]
    if faltantes:
        return False, f"Puertos de compose.yaml ausentes en README: {', '.join(faltantes)}"
    return True, f"Puertos coherentes con compose.yaml ({', '.join(puertos)})"


def check_readme_6(texto: str) -> tuple[bool, str]:
    hallazgos = buscar_secretos_en_texto(texto)
    if hallazgos:
        return False, f"Posibles secretos detectados en README.md ({len(hallazgos)})"
    return True, "Sin secretos expuestos en README.md"


def check_readme_7(texto: str) -> tuple[bool, str]:
    version = leer_version_python_docker(DOCKERFILE)
    if not version:
        return False, "No se pudo leer versión de Python desde Dockerfile"
    if version not in texto:
        return False, f"Falta la versión Python {version} de Dockerfile en README.md"
    return True, f"Versión de Python coherente con Dockerfile ({version})"


def check_readme_8(texto: str) -> tuple[bool, str]:
    if "python -m pytest" not in texto:
        return False, "README.md no documenta el comando 'python -m pytest'"
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/parciales", "-q"],
        capture_output=True,
        text=True,
    )
    ultima = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "sin salida"
    if proc.returncode != 0:
        return False, f"pytest falló ({ultima})"
    return True, f"pytest documentado y en verde ({ultima})"


def main() -> int:
    if not README.exists():
        print("FALLA README-0: No existe README.md en la raíz del repositorio.")
        return 1
    texto = README.read_text(encoding="utf-8")
    checks = [
        ("README-1", check_readme_1),
        ("README-2", check_readme_2),
        ("README-3", check_readme_3),
        ("README-4", check_readme_4),
        ("README-5", check_readme_5),
        ("README-6", check_readme_6),
        ("README-7", check_readme_7),
        ("README-8", check_readme_8),
    ]
    resultados = [imprimir(cod, *fn(texto)) for cod, fn in checks]
    aprobadas = sum(resultados)
    print(f"\nResultado: {aprobadas} de {len(resultados)} comprobaciones aprobadas.")
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())