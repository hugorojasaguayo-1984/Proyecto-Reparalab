"""Selección explícita de modelo y respaldo controlado (ReparaLab)."""

from __future__ import annotations

from servicio import config
from servicio.cadena import ModeloGenerativo, ModeloSimulado


CLIENTE_INTEGRADO = False


class ModeloNoDisponible(Exception):
    """Se lanza cuando el modelo solicitado no está disponible y no se permite respaldo."""


class ModeloReal:
    """Adaptador del modelo generativo real para la cadena modular."""

    nombre = "real"

    @classmethod
    def motivo_no_disponible(cls) -> str | None:
        if not CLIENTE_INTEGRADO:
            return "El cliente real aún no está integrado en servicio.cadena."
        if not config.modelo_configurado():
            return "Falta configurar GEMINI_API_KEY en el entorno."
        return None

    def generar(self, prompt: str) -> str:
        motivo = self.motivo_no_disponible()
        if motivo is not None:
            raise ModeloNoDisponible(motivo)
        raise ModeloNoDisponible("Invocación real pendiente de integración.")


class ModeloRespaldo(ModeloSimulado):
    """Respaldo explícito que cumple el mismo contrato que ModeloSimulado."""

    nombre = "respaldo"


def elegir_modelo() -> ModeloGenerativo:
    """Elige el modelo activo según MODELO y PERMITIR_RESPALDO."""
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return ModeloSimulado()

    if pedido == "real":
        motivo = ModeloReal.motivo_no_disponible()
        if motivo is None:
            return ModeloReal()
        if config.respaldo_permitido():
            return ModeloRespaldo()
        raise ModeloNoDisponible(
            f"El modelo 'real' no está disponible ({motivo}) y PERMITIR_RESPALDO no es '1'."
        )

    raise ModeloNoDisponible(f"Valor de MODELO no reconocido: '{pedido}'. Usa 'simulado' o 'real'.")