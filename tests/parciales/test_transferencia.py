"""Pruebas parciales y de contrato para la prueba de transferencia."""

from __future__ import annotations

import transferencia as tr
from registrar_transferencia import SALIDA, calcular_huella, construir_markdown


def test_pasadas_tienen_estructura_y_catalogos_validos():
    assert len(tr.PASADAS) >= 2
    campos = {"id", "fecha", "minutos", "estado", "causa", "detalle", "accion"}
    for p in tr.PASADAS:
        assert campos.issubset(p.keys())
        assert p["estado"] in tr.ESTADOS
        assert p["causa"] in tr.CAUSAS
        assert isinstance(p["minutos"], int) and p["minutos"] > 0


def test_ultima_pasada_superada_en_meta():
    ultima = tr.PASADAS[-1]
    assert ultima["estado"] == "superada"
    assert ultima["minutos"] <= tr.META


def test_huella_y_registro_vigente():
    huella = calcular_huella()
    assert len(huella) == 12
    assert calcular_huella() == huella
    assert SALIDA.exists()
    assert f"`{huella}`" in SALIDA.read_text(encoding="utf-8")


def test_contrato_tipos_de_retorno():
    assert isinstance(calcular_huella(), str)
    assert isinstance(construir_markdown("000000000000"), str)
    assert isinstance(tr.PASADAS, list)
    assert isinstance(tr.OBSERVACIONES, list)