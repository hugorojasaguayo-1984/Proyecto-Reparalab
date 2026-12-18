"""Datos estructurados de la prueba de transferencia de ReparaLab (Bloque 45)."""

from __future__ import annotations

LECTOR = "Evaluador externo (autoprueba en clon limpio sin .env ni .venv)"
META = 15  # minutos máximos esperados para instalar, arrancar y comprobar

CAUSAS = ("documentacion", "configuracion", "entorno", "codigo")
ESTADOS = ("superada", "bloqueada", "en_curso")

PASADAS: list[dict] = [
    {
        "id": "T-01",
        "fecha": "2026-12-18",
        "minutos": 18,
        "estado": "bloqueada",
        "causa": "documentacion",
        "detalle": (
            "README-4 marcó doc0.md y doc4.md como rutas ausentes en la raíz "
            "y FRIO-5 obtuvo HTTP 500 en POST /consultas sin GEMINI_API_KEY."
        ),
        "accion": (
            "Se corrigió la referencia en README.md (sin comillas invertidas) "
            "y se ajustó probar_en_frio.py para validar rutas offline (/salud, "
            "/protocolos/PROT-1001, /protocolos/1001) y registrar /consultas sin clave."
        ),
    },
    {
        "id": "T-02",
        "fecha": "2026-12-18",
        "minutos": 9,
        "estado": "superada",
        "causa": "entorno",
        "detalle": (
            "Clon limpio superó FRIO-1 a FRIO-5 (5 de 5), 68 pruebas parciales "
            "en verde y docs/api.md verificado con generar_api_md.py --comprobar."
        ),
        "accion": (
            "Se dejó documentado el uso de DEVNULL y Connection: close en "
            "probar_en_frio.py para evitar bloqueos de pipe en Windows."
        ),
    },
]

OBSERVACIONES: list[str] = [
    "Un lector nuevo necesita distinguir desde el inicio qué rutas funcionan sin GEMINI_API_KEY.",
    "El comando python -m pytest evita fallos de PATH en entornos Windows.",
    "La prueba en frío confirmó que el estado real del corpus local (U2.4) sigue siendo una limitación declarada (M-03 / R-08).",
]