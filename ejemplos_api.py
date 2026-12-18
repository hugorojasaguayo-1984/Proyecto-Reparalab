"""Casos de ejemplo oficiales para documentar los endpoints reales de ReparaLab en docs/api.md."""

from __future__ import annotations

EJEMPLOS: list[dict] = [
    {
        "id": "EJ-01",
        "metodo": "GET",
        "ruta": "/salud",
        "descripcion": "Verifica que la API esté activa y si hay clave de modelo configurada.",
        "cuerpo": None,
        "estado_esperado": 200,
    },
    {
        "id": "EJ-02",
        "metodo": "POST",
        "ruta": "/consultas",
        "descripcion": "Consulta válida sobre protocolos simulados de PAP.",
        "cuerpo": {"pregunta": "¿Qué incluye el Paso 0 de PAP?"},
        "estado_esperado": 200,
    },
    {
        "id": "EJ-03",
        "metodo": "POST",
        "ruta": "/consultas",
        "descripcion": "Cuerpo inválido sin el campo obligatorio 'pregunta'.",
        "cuerpo": {},
        "estado_esperado": 422,
    },
    {
        "id": "EJ-04",
        "metodo": "GET",
        "ruta": "/protocolos/PROT-1001",
        "descripcion": "Consulta de un protocolo simulado existente con formato válido.",
        "cuerpo": None,
        "estado_esperado": 200,
    },
    {
        "id": "EJ-05",
        "metodo": "GET",
        "ruta": "/protocolos/PROT-9999",
        "descripcion": "Identificador con formato válido pero protocolo inexistente.",
        "cuerpo": None,
        "estado_esperado": 404,
    },
    {
        "id": "EJ-06",
        "metodo": "GET",
        "ruta": "/protocolos/1001",
        "descripcion": "Identificador inválido que no cumple el patrón ^PROT-\\d{4}$.",
        "cuerpo": None,
        "estado_esperado": 422,
    },
]