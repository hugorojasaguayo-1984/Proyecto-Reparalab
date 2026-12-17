"""Contratos de datos entre los componentes de la cadena de ReparaLab.

Usa Pydantic v2 para verificar la forma exacta de cada dato que circula entre
recuperar, construir_prompt, el modelo y empaquetar, sin filtrar valores recibidos.
"""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


T = TypeVar("T")


class ContratoIncumplido(Exception):
    """Se lanza cuando la salida de un componente no cumple su contrato esperado."""


class Fragmento(BaseModel):
    """Estructura obligatoria de cada fragmento recuperado."""

    model_config = ConfigDict(extra="forbid")

    fuente: str
    texto: str


def exigir(tipo: Any, valor: Any, componente: str) -> Any:
    """Valida que `valor` cumpla con `tipo`. No incluye el contenido recibido en el error."""
    adaptador = TypeAdapter(tipo)
    try:
        adaptador.validate_python(valor, strict=True)
    except ValidationError as exc:
        campos = sorted({".".join(str(p) for p in err["loc"]) or "valor" for err in exc.errors()})
        detalle = ", ".join(campos)
        raise ContratoIncumplido(
            f"Contrato incumplido en '{componente}': problema en [{detalle}]."
        ) from None
    return valor