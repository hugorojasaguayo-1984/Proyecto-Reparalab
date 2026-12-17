"""Pruebas parciales de la función `ejecutar` de `servicio.cadena`."""

import pytest

from servicio.cadena import SIN_INFORMACION, ejecutar
from servicio.contratos import ContratoIncumplido, exigir


class ModeloRoto:
    """Doble de prueba que incumple el contrato devolviendo un número en vez de texto."""

    nombre = "roto"

    def generar(self, prompt: str):
        return 12345


def test_contrato_ejecutar_devuelve_respuesta_y_fuentes():
    resultado = ejecutar("paso 0 seguridad fisica")
    exigir(tuple[str, list[str]], resultado, "ejecutar")
    texto, fuentes = resultado
    assert "seguridad física" in texto.lower()
    assert "protocolo_pap_paso0_seguridad.txt" in fuentes


def test_ejecutar_fuera_de_alcance_no_inventa_ni_cita_fuentes():
    texto, fuentes = ejecutar("cotizar vuelo a madrid")
    assert texto == SIN_INFORMACION
    assert fuentes == []


def test_ejecutar_frena_si_modelo_incumple_contrato():
    with pytest.raises(ContratoIncumplido) as exc_info:
        ejecutar("paso 0 seguridad", modelo=ModeloRoto())  # type: ignore[arg-type]
    assert "modelo:roto" in str(exc_info.value)