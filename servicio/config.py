from __future__ import annotations

import os


class ConfiguracionIncompleta(RuntimeError):
    """Se lanza cuando falta una variable obligatoria para operar el modelo."""


def entorno() -> str:
    valor = os.environ.get("ENTORNO", "desarrollo").strip()
    return valor or "desarrollo"


def modelo_configurado() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta(
            "Falta GEMINI_API_KEY en las variables de entorno."
        )
    return clave