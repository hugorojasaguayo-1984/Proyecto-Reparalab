"""Pruebas parciales aisladas del componente `recuperar`."""

import pytest

from servicio.cadena import recuperar
from servicio.contratos import Fragmento, exigir


def test_contrato_recuperar_devuelve_fragmentos_validos():
    resultado = recuperar("como aplicar paso 0 de seguridad fisica")
    assert len(resultado) >= 1
    exigir(list[Fragmento], resultado, "recuperar")


def test_recuperar_encuentra_protocolo_anclaje():
    resultado = recuperar("anclaje 5-4-3-2-1 y respiracion")
    fuentes = [f["fuente"] for f in resultado]
    assert "protocolo_anclaje_y_respiracion.txt" in fuentes


def test_recuperar_consulta_fuera_de_alcance_devuelve_lista_vacia():
    assert recuperar("cotizar vuelo a madrid") == []
    assert recuperar("   ") == []


def test_recuperar_rechaza_entrada_que_no_es_texto():
    with pytest.raises(ValueError):
        recuperar(123)  # type: ignore[arg-type]