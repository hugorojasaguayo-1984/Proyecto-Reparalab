from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SECCIONES_OBLIGATORIAS = [
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
]


def _correr(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _variables_env_example() -> list[str]:
    ruta = Path(".env.example")
    if not ruta.exists():
        return []
    variables = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("#") or "=" not in limpia:
            continue
        variables.append(limpia.split("=", 1)[0].strip())
    return variables


def _puertos_compose() -> list[str]:
    ruta = Path("compose.yaml")
    if not ruta.exists():
        return []
    texto = ruta.read_text(encoding="utf-8")
    return sorted(set(re.findall(r'["\']?(\d{2,5}):\d{2,5}["\']?', texto)))


def main() -> int:
    readme_ruta = Path("README.md")
    readme = readme_ruta.read_text(encoding="utf-8") if readme_ruta.exists() else ""
    titulos_h2 = {
        m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", readme, re.MULTILINE)
    }
    ent1 = all(sec in titulos_h2 for sec in SECCIONES_OBLIGATORIAS)

    variables = _variables_env_example()
    ent2 = bool(variables) and all(v in readme for v in variables)

    puertos = _puertos_compose()
    ent3 = bool(puertos) and all(p in readme for p in puertos)

    vc_ruta = Path("docs/verificacion_cruzada.md")
    vc = vc_ruta.read_text(encoding="utf-8") if vc_ruta.exists() else ""
    ent4 = (
        vc_ruta.exists()
        and all(f"VC-{i}" in vc for i in range(1, 7))
        and ("Decisión" in vc or "Sin hallazgos" in vc)
    )

    ent5 = _correr(["docker", "compose", "config", "--quiet"]).returncode == 0

    df_api = _correr([sys.executable, "verificar_dockerfile.py"]).returncode == 0
    df_int = _correr(
        [sys.executable, "verificar_dockerfile.py", "interfaz/Dockerfile"]
    ).returncode == 0
    ent6 = df_api and df_int

    ent7 = _correr([sys.executable, "buscar_secretos.py"]).returncode == 0

    comprobaciones = [
        ("ENT-1", "README.md contiene las 6 secciones ## obligatorias", ent1),
        ("ENT-2", f"README.md documenta las variables de .env.example ({', '.join(variables)})", ent2),
        ("ENT-3", f"README.md documenta los puertos publicados ({', '.join(puertos)})", ent3),
        ("ENT-4", "docs/verificacion_cruzada.md contiene VC-1..VC-6 y decisiones", ent4),
        ("ENT-5", "compose.yaml es válido (docker compose config --quiet)", ent5),
        ("ENT-6", "Dockerfile e interfaz/Dockerfile aprueban verificar_dockerfile.py", ent6),
        ("ENT-7", "buscar_secretos.py aprueba sin secretos expuestos", ent7),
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