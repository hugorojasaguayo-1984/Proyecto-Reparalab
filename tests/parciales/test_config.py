"""Pruebas parciales aisladas del componente `servicio.config`."""

import pytest

from servicio import config


def test_contrato_config_entorno_y_modelo_configurado(monkeypatch):
    monkeypatch.setenv("ENTORNO", "pruebas")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert isinstance(config.entorno(), str)
    assert config.entorno() == "pruebas"
    assert isinstance(config.modelo_configurado(), bool)
    assert config.modelo_configurado() is False


def test_clave_modelo_lee_variable_configurada(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-ficticia-de-prueba")
    assert config.modelo_configurado() is True
    assert config.clave_modelo() == "clave-ficticia-de-prueba"


def test_clave_modelo_sin_variable_lanza_configuracion_incompleta(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(config.ConfiguracionIncompleta):
        config.clave_modelo()