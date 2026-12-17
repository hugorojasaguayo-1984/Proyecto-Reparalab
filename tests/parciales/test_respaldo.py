"""Pruebas parciales aisladas de `servicio.respaldo`."""

import pytest

from servicio.cadena import ModeloSimulado
from servicio.contratos import exigir
from servicio.respaldo import (
    ModeloNoDisponible,
    ModeloReal,
    ModeloRespaldo,
    elegir_modelo,
)


@pytest.mark.parametrize("clase_modelo", [ModeloSimulado, ModeloRespaldo, ModeloReal])
def test_contrato_todos_los_modelos_cumplen_interfaz(clase_modelo):
    if clase_modelo is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo is not None:
            pytest.skip(f"ModeloReal omitido: {motivo}")

    modelo = clase_modelo()
    prompt = (
        "INSTRUCCIÓN:\nPrueba\n\n"
        "CONTEXTO:\n[1] Fuente: protocolo_pap_paso0_seguridad.txt\n"
        "Verifica seguridad física inmediata.\n\n"
        "PREGUNTA:\nque hacer primero"
    )
    salida = modelo.generar(prompt)
    exigir(str, salida, f"modelo:{modelo.nombre}")


def test_elegir_modelo_por_defecto_es_simulado(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    assert elegir_modelo().nombre == "simulado"


def test_elegir_modelo_real_sin_respaldo_lanza_error(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    with pytest.raises(ModeloNoDisponible):
        elegir_modelo()


def test_elegir_modelo_real_con_respaldo_devuelve_respaldo(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"