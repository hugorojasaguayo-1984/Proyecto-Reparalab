"""Lectura y validación de configuración por variables de entorno (ReparaLab)."""

from __future__ import annotations

import os


class ConfiguracionIncompleta(Exception):
    """Se lanza cuando falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Devuelve el nombre del entorno actual (por defecto: 'desarrollo')."""
    return os.getenv("ENTORNO", "desarrollo").strip() or "desarrollo"


def modelo_configurado() -> bool:
    """Indica si hay una clave de modelo real configurada en el entorno."""
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    """Devuelve la clave del modelo real o lanza ConfiguracionIncompleta si falta."""
    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta(
            "Falta la variable GEMINI_API_KEY. Configúrala en el entorno o en tu archivo .env local."
        )
    return clave


def modelo_pedido() -> str:
    """Devuelve el modo de modelo solicitado ('simulado' o 'real')."""
    valor = os.getenv("MODELO", "simulado").strip().lower()
    return valor or "simulado"


def respaldo_permitido() -> bool:
    """Indica si se autorizó usar el modelo de respaldo cuando el real no está disponible."""
    return os.getenv("PERMITIR_RESPALDO", "0").strip() == "1"