"""Pruebas parciales aisladas del componente `construir_prompt`."""

import pytest

from servicio.cadena import INSTRUCCION, construir_prompt
from servicio.contratos import exigir


def test_contrato_prompt_es_texto_con_secciones_obligatorias():
    fragmentos = [{"fuente": "protocolo_pap_paso0_seguridad.txt", "texto": "Verifica seguridad."}]
    prompt = construir_prompt("que es el paso 0", fragmentos)
    exigir(str, prompt, "construir_prompt")
    assert "INSTRUCCIÓN:" in prompt
    assert "CONTEXTO:" in prompt
    assert "PREGUNTA:" in prompt
    assert INSTRUCCION in prompt


def test_prompt_incluye_fuente_y_texto_del_fragmento():
    fragmentos = [{"fuente": "protocolo_abcde_escucha_activa.txt", "texto": "Escucha activa."}]
    prompt = construir_prompt("como escuchar", fragmentos)
    assert "protocolo_abcde_escucha_activa.txt" in prompt
    assert "Escucha activa." in prompt


def test_prompt_sin_fragmentos_marca_contexto_vacio():
    prompt = construir_prompt("cotizar vuelo a madrid", [])
    assert "(Sin fragmentos recuperados)" in prompt


def test_prompt_rechaza_pregunta_no_texto():
    with pytest.raises(ValueError):
        construir_prompt(None, [])  # type: ignore[arg-type]