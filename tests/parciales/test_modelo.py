"""Pruebas parciales aisladas del componente `ModeloSimulado`."""

import pytest

from servicio.cadena import ModeloSimulado, SIN_INFORMACION
from servicio.contratos import exigir


def test_contrato_modelo_devuelve_texto_y_tiene_nombre():
    modelo = ModeloSimulado()
    assert modelo.nombre == "simulado"
    prompt = (
        "INSTRUCCIÓN:\nPrueba\n\n"
        "CONTEXTO:\n[1] Fuente: protocolo_pap_paso0_seguridad.txt\n"
        "Verifica seguridad física inmediata.\n\n"
        "PREGUNTA:\nque hacer primero"
    )
    salida = modelo.generar(prompt)
    exigir(str, salida, "modelo:simulado")
    assert "Verifica seguridad física inmediata." in salida
    assert "supervisión humana" in salida


def test_modelo_sin_fragmentos_devuelve_sin_informacion():
    modelo = ModeloSimulado()
    prompt = (
        "INSTRUCCIÓN:\nPrueba\n\n"
        "CONTEXTO:\n(Sin fragmentos recuperados)\n\n"
        "PREGUNTA:\ncotizar vuelo a madrid"
    )
    assert modelo.generar(prompt) == SIN_INFORMACION


def test_modelo_prompt_mal_formado_devuelve_sin_informacion():
    modelo = ModeloSimulado()
    assert modelo.generar("texto sin estructura") == SIN_INFORMACION


def test_modelo_rechaza_prompt_no_texto():
    modelo = ModeloSimulado()
    with pytest.raises(ValueError):
        modelo.generar(999)  # type: ignore[arg-type]