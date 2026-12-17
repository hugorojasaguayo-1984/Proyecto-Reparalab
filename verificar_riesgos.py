"""Verifica la Matriz de Riesgos y ejecuta en vivo sus evidencias (Bloque 43 Core)."""

import shlex
import subprocess
import sys

from riesgos import (
    ESTADOS,
    RAIZ,
    RIESGOS,
    SALIDA,
    categoria,
    huella,
    inherente,
    residual,
)


def imprimir(codigo: str, ok: bool, mensaje: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {mensaje}")
    return ok


def _ejecutar_evidencia(comando: str) -> tuple[bool, str]:
    partes = shlex.split(comando)
    if partes and partes[0] in ("python", "python3"):
        partes[0] = sys.executable
    proc = subprocess.run(
        partes,
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    ok = proc.returncode == 0
    return ok, f"rc={proc.returncode}"


def main() -> int:
    ids = [r.get("id") for r in RIESGOS]
    puntajes_ok = all(
        1 <= int(r[k]) <= 5
        for r in RIESGOS
        for k in ("prob_inherente", "imp_inherente", "prob_residual", "imp_residual")
    )
    rie1 = (
        len(RIESGOS) >= 6
        and len(ids) == len(set(ids))
        and all(r.get("estado") in ESTADOS for r in RIESGOS)
        and puntajes_ok
    )

    rie2 = all(residual(r) <= inherente(r) for r in RIESGOS)

    comandos_unicos = sorted(
        {
            str(r["evidencia"]).strip()
            for r in RIESGOS
            if r.get("estado") in ("verificada", "parcial") and r.get("evidencia")
        }
    )
    evidencias_fallidas: list[str] = []
    for cmd in comandos_unicos:
        ok, detalle = _ejecutar_evidencia(cmd)
        if not ok:
            evidencias_fallidas.append(f"{cmd} ({detalle})")
    rie3 = bool(comandos_unicos) and not evidencias_fallidas

    sin_limite = [
        r["id"]
        for r in RIESGOS
        if r.get("estado") in ("parcial", "aceptada")
        and len(str(r.get("limitacion", "")).strip()) < 10
    ]
    rie4 = not sin_limite

    sin_hitl = [
        r["id"]
        for r in RIESGOS
        if categoria(residual(r)) in ("ALTO", "CRITICO")
        and len(str(r.get("supervision", "")).strip()) < 10
    ]
    rie5 = not sin_hitl

    huella_actual = huella(RIESGOS)
    rie6 = SALIDA.exists() and huella_actual in SALIDA.read_text(encoding="utf-8")

    checks = [
        imprimir("RIE-1", rie1, f"Estructura válida ({len(RIESGOS)} riesgos, IDs únicos y estados válidos)"),
        imprimir("RIE-2", rie2, "Todos los puntajes residuales son menores o iguales al inherente"),
        imprimir(
            "RIE-3",
            rie3,
            f"Evidencias ejecutadas en vivo ({len(comandos_unicos)} comandos OK)"
            if rie3
            else f"Evidencias fallidas: {evidencias_fallidas}",
        ),
        imprimir(
            "RIE-4",
            rie4,
            "Todos los riesgos parciales/aceptados documentan su limitación"
            if rie4
            else f"Faltan limitaciones en: {sin_limite}",
        ),
        imprimir(
            "RIE-5",
            rie5,
            "Todos los riesgos residuales ALTO/CRITICO tienen supervisión humana (HITL)"
            if rie5
            else f"Falta supervisión HITL en: {sin_hitl}",
        ),
        imprimir(
            "RIE-6",
            rie6,
            f"Registro vigente en docs/matriz_riesgos.md (huella {huella_actual})"
            if rie6
            else "docs/matriz_riesgos.md no existe o su huella está desactualizada",
        ),
    ]

    aprobadas = sum(checks)
    print(f"\nResultado: {aprobadas} de {len(checks)} comprobaciones aprobadas.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())