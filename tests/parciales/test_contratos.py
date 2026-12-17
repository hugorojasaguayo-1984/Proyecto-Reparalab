"""Pruebas parciales aisladas del componente `servicio.contratos`."""

import pytest

from servicio.contratos import ContratoIncumplido, Fragmento, exigir


def test_contrato_fragmento_valido_pasa():
    datos = [{"fuente": "protocolo_pap_paso0_seguridad.txt", "texto": "Seguridad física."}]
    assert exigir(list[Fragmento], datos, "recuperar") == datos


def test_exigir_rechaza_campo_extra_y_campo_faltante():
    with pytest.raises(ContratoIncumplido) as exc_info:
        exigir(list[Fragmento], [{"fuente": "a.txt", "extra": 1}], "recuperar")
    mensaje = str(exc_info.value)
    assert "recuperar" in mensaje
    assert "extra" in mensaje
    assert "texto" in mensaje


def test_exigir_no_filtra_valores_recibidos_en_el_error():
    valor_sensible = "RUT-FICTICIO-99999"
    with pytest.raises(ContratoIncumplido) as exc_info:
        exigir(str, [valor_sensible], "modelo:simulado")
    assert valor_sensible not in str(exc_info.value)