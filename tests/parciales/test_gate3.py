"""Pruebas parciales y de contrato para los artefactos de Gate 3."""

from __future__ import annotations

from pathlib import Path

import ensayo_demo as demo
import medir_guion
import rubrica_gate3 as rub
from verificar_gate3 import construir_informe


def test_rubrica_suma_cien_y_escala_chilena():
    assert sum(c["peso"] for c in rub.CRITERIOS) == 100
    assert rub.nota_chile(0) == 1.0
    assert rub.nota_chile(rub.UMBRAL) == 4.0
    assert rub.nota_chile(100) == 7.0


def test_no_compensables_y_entregables_presentes():
    assert len(rub.NO_COMPENSABLES) == 4
    evaluador = [nc for nc in rub.NO_COMPENSABLES if nc["verificacion"] == "evaluador"]
    assert len(evaluador) == 2
    assert all(Path(ruta).exists() for ruta in rub.ENTREGABLES)


def test_ensayo_demo_siete_pasos_en_presupuesto():
    assert [p["id"] for p in demo.PASOS] == [f"PASO-{i}" for i in range(1, 8)]
    assert len(demo.PASOS) * demo.SEGUNDOS_POR_PASO <= demo.MINUTOS_DE_DEMO * 60
    assert "PASO-7" in demo.construir_respaldo()


def test_medir_guion_pasa_nueve_reglas():
    assert medir_guion.main() == 0


def test_contrato_tipos_de_retorno():
    informe = construir_informe("PROVISIONAL", [], [("demo", True, "ok")], False)
    assert isinstance(informe, str)
    assert "PROVISIONAL" in informe
    assert isinstance(rub.nota_chile(80), float)
    assert isinstance(demo.construir_respaldo(), str)