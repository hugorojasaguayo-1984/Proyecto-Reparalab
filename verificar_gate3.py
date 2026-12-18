"""Ejecuta todos los verificadores del proyecto y genera el veredicto en docs/gate3.md."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import rubrica_gate3 as rub

SALIDA = Path("docs/gate3.md")

VERIFICADORES: list[tuple[str, list[str]]] = [
    ("verificar_parciales.py", [sys.executable, "verificar_parciales.py"]),
    ("verificar_defectos.py", [sys.executable, "verificar_defectos.py"]),
    ("verificar_ejecucion.py", [sys.executable, "verificar_ejecucion.py"]),
    ("verificar_matriz.py", [sys.executable, "verificar_matriz.py"]),
    ("verificar_mitigaciones.py", [sys.executable, "verificar_mitigaciones.py"]),
    ("verificar_riesgos.py", [sys.executable, "verificar_riesgos.py"]),
    ("verificar_readme.py", [sys.executable, "verificar_readme.py"]),
    ("verificar_transferencia.py", [sys.executable, "verificar_transferencia.py"]),
    ("verificar_decisiones.py", [sys.executable, "verificar_decisiones.py"]),
    ("medir_guion.py", [sys.executable, "medir_guion.py"]),
    ("ensayo_demo.py --comprobar", [sys.executable, "ensayo_demo.py", "--comprobar"]),
]


def ejecutar_comando(nombre: str, cmd: list[str]) -> tuple[bool, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    lineas = [l.strip() for l in proc.stdout.splitlines() if l.strip()]
    resumen = lineas[-1] if lineas else (proc.stderr.strip()[:120] or "sin salida")
    return proc.returncode == 0, resumen


def construir_informe(
    veredicto: str,
    faltantes: list[str],
    resultados: list[tuple[str, bool, str]],
    con_docker: bool,
) -> str:
    aprobados = sum(1 for _, ok, _ in resultados if ok)
    total = len(resultados)
    lineas = [
        "# Informe de verificación Gate 3 — ReparaLab (UNIÓN / PAP Offline)",
        "",
        f"- **Veredicto automático:** **{veredicto}**",
        f"- **Verificadores aprobados:** `{aprobados} de {total}`",
        f"- **Entregables presentes:** `{len(rub.ENTREGABLES) - len(faltantes)} de {len(rub.ENTREGABLES)}`",
        f"- **Modo Docker:** `{'evaluado' if con_docker else 'no solicitado (provisional)'}`",
        "",
        "## Resultados por verificador",
        "",
        "| Verificador | Estado | Resumen |",
        "| --- | --- | --- |",
    ]
    for nombre, ok, resumen in resultados:
        limpio = resumen.replace("|", "/")
        lineas.append(f"| `{nombre}` | {'PASA' if ok else 'FALLA'} | {limpio} |")

    if faltantes:
        lineas.extend(["", "## Entregables faltantes", ""])
        for ruta in faltantes:
            lineas.append(f"- `{ruta}`")

    lineas.extend(
        [
            "",
            "## Criterios evaluados por el comité en vivo",
            "",
        ]
    )
    for nc in rub.NO_COMPENSABLES:
        if nc["verificacion"] == "evaluador":
            lineas.append(f"- **{nc['id']}**: {nc['regla']}")

    return "\n".join(lineas).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verificador maestro del Gate 3.")
    parser.add_argument(
        "--con-docker",
        action="store_true",
        help="Valida también compose.yaml mediante docker compose config.",
    )
    parser.add_argument(
        "--escribir",
        action="store_true",
        help="Escribe el informe en docs/gate3.md.",
    )
    args = parser.parse_args(argv)

    faltantes = [r for r in rub.ENTREGABLES if not Path(r).exists()]
    print(
        f"{'PASA ' if not faltantes else 'FALLA'} ENTREGABLES: "
        f"{len(rub.ENTREGABLES) - len(faltantes)} de {len(rub.ENTREGABLES)} presentes"
    )

    resultados: list[tuple[str, bool, str]] = []
    for nombre, cmd in VERIFICADORES:
        ok, resumen = ejecutar_comando(nombre, cmd)
        resultados.append((nombre, ok, resumen))
        print(f"{'PASA ' if ok else 'FALLA'} {nombre}: {resumen}")

    if args.con_docker:
        try:
            ok_d, res_d = ejecutar_comando("docker compose config", ["docker", "compose", "config", "-q"])
            if ok_d:
                res_d = "compose.yaml válido"
        except FileNotFoundError:
            ok_d, res_d = False, "Docker no disponible en el PATH"
        resultados.append(("docker compose config", ok_d, res_d))
        print(f"{'PASA ' if ok_d else 'FALLA'} docker compose config: {res_d}")

    todo_ok = not faltantes and all(ok for _, ok, _ in resultados)
    if not todo_ok:
        veredicto, codigo = "NO APRUEBA", 1
    elif args.con_docker:
        veredicto, codigo = "APRUEBA", 0
    else:
        veredicto, codigo = "PROVISIONAL", 2

    print(f"\nVeredicto Gate 3: {veredicto} (salida={codigo})")

    if args.escribir:
        SALIDA.parent.mkdir(parents=True, exist_ok=True)
        SALIDA.write_text(
            construir_informe(veredicto, faltantes, resultados, args.con_docker),
            encoding="utf-8",
        )
        print(f"Informe escrito en {SALIDA}")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())