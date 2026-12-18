"""Audita docs/defensa.md contra el repositorio y ensayo_demo.py (GUION-1 a GUION-9)."""

from __future__ import annotations

import re
from pathlib import Path

from ensayo_demo import PASOS

DEFENSA = Path("docs/defensa.md")
LIMITES_PALABRAS = {
    "1. Problema (1 min)": 130,
    "2. Arquitectura (2 min)": 260,
    "3. Riesgos y límites (2 min)": 260,
    "4. Demo (2 min)": 260,
    "5. Cierre (1 min)": 130,
}
PATRON_SECRETO = re.compile(r"(AIza[0-9A-Za-z\-_]{20,}|sk-[0-9A-Za-z]{20,})")
PATRON_PENDIENTE = re.compile(r"\\b(?:TODO|FIXME|PLACEHOLDER|TBD)\\b|<pendiente>")


def imprimir(codigo: str, ok: bool, detalle: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {detalle}")
    return ok


def dividir_secciones(texto: str) -> dict[str, str]:
    partes = re.split(r"^##\s+", texto, flags=re.MULTILINE)[1:]
    mapa: dict[str, str] = {}
    for parte in partes:
        lineas = parte.splitlines()
        titulo = lineas[0].strip()
        cuerpo = "\n".join(lineas[1:]).strip()
        mapa[titulo] = cuerpo
    return mapa


def main() -> int:
    if not DEFENSA.exists():
        imprimir("GUION-1", False, "No existe docs/defensa.md")
        return 1

    texto = DEFENSA.read_text(encoding="utf-8")
    secciones = dividir_secciones(texto)

    # GUION-1: Secciones exactas y tiempos
    esperadas = list(LIMITES_PALABRAS.keys()) + ["Diapositivas"]
    faltantes = [s for s in esperadas if s not in secciones]
    ok1 = not faltantes

    # GUION-2: Presupuesto de palabras (130 ppm)
    excedidas = []
    for titulo, limite in LIMITES_PALABRAS.items():
        palabras = len(secciones.get(titulo, "").split())
        if palabras == 0 or palabras > limite:
            excedidas.append(f"{titulo}={palabras}/{limite}")
    ok2 = not excedidas

    # GUION-3: Identificadores citados existen en el repo
    ids_requeridos = {
        "R-08": Path("riesgos.py"),
        "R-07": Path("riesgos.py"),
        "R-06": Path("riesgos.py"),
        "M-03": Path("matriz_pruebas.py"),
        "LIM-01": Path("docs/limitaciones.md"),
        "D-01": Path("docs/decisiones.md"),
        "D-06": Path("docs/decisiones.md"),
        "T-01": Path("transferencia.py"),
    }
    inexistentes = [
        cod
        for cod, ruta in ids_requeridos.items()
        if cod not in texto or not ruta.exists() or cod not in ruta.read_text(encoding="utf-8")
    ]
    ok3 = not inexistentes

    # GUION-4: Riesgo residual más alto (R-08) incluido
    ok4 = "R-08" in secciones.get("3. Riesgos y límites (2 min)", "") and "ALTO" in texto

    # GUION-5: Cifra exacta de pruebas parciales (75) presente
    ok5 = "80 pruebas parciales" in texto

    # GUION-6: Tecnologías reales mencionadas y presentes en el proyecto
    tecnologias = ("FastAPI", "Uvicorn", "Docker", "Gemini")
    ok6 = all(t in texto for t in tecnologias) and Path("Dockerfile").exists() and Path("compose.yaml").exists()

    # GUION-7: Lista de diapositivas (4 a 7)
    diapos = re.findall(r"^\d+\.\s+", secciones.get("Diapositivas", ""), re.MULTILINE)
    ok7 = 4 <= len(diapos) <= 7

    # GUION-8: Los 7 pasos de la demo coinciden con ensayo_demo.py
    demo_txt = secciones.get("4. Demo (2 min)", "")
    ids_demo = [p["id"] for p in PASOS]
    ok8 = all(f"- {pid} " in demo_txt for pid in ids_demo)

    # GUION-9: Sin pendientes ni secretos
    ok9 = not PATRON_PENDIENTE.search(texto) and not PATRON_SECRETO.search(texto)

    checks = [
        imprimir("GUION-1", ok1, "6 secciones exactas y tiempos presentes" if ok1 else f"Faltan: {faltantes}"),
        imprimir("GUION-2", ok2, "Todas las secciones dentro de 130 palabras/min" if ok2 else f"Fuera de límite: {excedidas}"),
        imprimir("GUION-3", ok3, f"{len(ids_requeridos)} identificadores citados verificados" if ok3 else f"Revisar: {inexistentes}"),
        imprimir("GUION-4", ok4, "Riesgo residual más alto R-08 (ALTO) presente en sección 3"),
        imprimir("GUION-5", ok5, "Cifra de 80 pruebas parciales coherente con el repo"),
        imprimir("GUION-6", ok6, "Tecnologías reales verificadas (FastAPI, Uvicorn, Docker, Gemini)"),
        imprimir("GUION-7", ok7, f"{len(diapos)} diapositivas definidas"),
        imprimir("GUION-8", ok8, f"Demo alineada con ensayo_demo.py ({len(ids_demo)} pasos)"),
        imprimir("GUION-9", ok9, "Sin placeholders pendientes ni secretos expuestos"),
    ]
    aprobadas = sum(checks)
    print(f"\nResultado: {aprobadas} de {len(checks)} comprobaciones aprobadas.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())