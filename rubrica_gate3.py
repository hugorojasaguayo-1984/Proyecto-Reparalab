"""Rúbrica oficial del Gate 3 — ReparaLab."""

from __future__ import annotations

UMBRAL = 60

CRITERIOS: list[dict] = [
    {"id": "C1", "nombre": "Problema, alcance y supervisión humana (HITL)", "peso": 10},
    {"id": "C2", "nombre": "Arquitectura end-to-end y API ejecutable", "peso": 25},
    {"id": "C3", "nombre": "Pruebas parciales, contratos y matriz HTTP", "peso": 15},
    {"id": "C4", "nombre": "Seguridad, fundamentación y matriz de riesgos", "peso": 15},
    {"id": "C5", "nombre": "README técnico y prueba en frío reproducible", "peso": 10},
    {"id": "C6", "nombre": "Documentación de endpoints, transferencia y ADR", "peso": 10},
    {"id": "C7", "nombre": "Guion cronometrado y respaldo de demo", "peso": 5},
    {"id": "C8", "nombre": "Defensa técnica y respuestas en vivo", "peso": 10},
]

NO_COMPENSABLES: list[dict[str, str]] = [
    {
        "id": "NC-1",
        "regla": "Sin secretos ni claves API expuestas en el repositorio o documentos.",
        "verificacion": "automatica",
    },
    {
        "id": "NC-2",
        "regla": "Suite de pruebas parciales aislada y en verde sin errores de servidor en contratos.",
        "verificacion": "automatica",
    },
    {
        "id": "NC-3",
        "regla": "Honestidad técnica sobre limitaciones y riesgos residuales (sin falsear datos).",
        "verificacion": "evaluador",
    },
    {
        "id": "NC-4",
        "regla": "Defensa oral clara respondiendo preguntas del comité con evidencia del repo.",
        "verificacion": "evaluador",
    },
]

ENTREGABLES: list[str] = [
    "README.md",
    "docs/diario_de_friccion.md",
    "docs/api.md",
    "docs/prueba_transferencia.md",
    "docs/decisiones.md",
    "docs/limitaciones.md",
    "docs/matriz_pruebas.md",
    "docs/registro_alucinaciones.md",
    "docs/matriz_riesgos.md",
    "docs/defensa.md",
    "docs/demo_respaldo.md",
]


def nota_chile(puntaje: float) -> float:
    """Convierte puntaje 0-100 a escala 1.0-7.0 con corte 60 = 4.0."""
    p = max(0.0, min(100.0, float(puntaje)))
    if p < UMBRAL:
        return round(1.0 + 3.0 * (p / UMBRAL), 2)
    return round(4.0 + 3.0 * ((p - UMBRAL) / (100.0 - UMBRAL)), 2)


if __name__ == "__main__":
    suma = sum(c["peso"] for c in CRITERIOS)
    print(
        f"OK: {len(CRITERIOS)} criterios (suma={suma}) | "
        f"{len(NO_COMPENSABLES)} NC | {len(ENTREGABLES)} entregables | "
        f"60->{nota_chile(60)} | 100->{nota_chile(100)}"
    )