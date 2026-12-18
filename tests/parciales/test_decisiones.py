"""Pruebas parciales y de contrato para decisiones y limitaciones."""

from __future__ import annotations

import re

from verificar_decisiones import CAMPOS_ADR, DECISIONES, LIMITACIONES, main


def test_decisiones_existen_con_cinco_campos():
    assert DECISIONES.exists()
    texto = DECISIONES.read_text(encoding="utf-8")
    ids = re.findall(r"^##\s+(D-\d{2})\b", texto, re.MULTILINE)
    assert len(ids) == 6
    bloques = re.split(r"^##\s+D-\d{2}\b", texto, flags=re.MULTILINE)[1:]
    for bloque in bloques:
        for campo in CAMPOS_ADR:
            assert campo in bloque


def test_limitaciones_tabla_seis_columnas():
    assert LIMITACIONES.exists()
    filas = [
        l
        for l in LIMITACIONES.read_text(encoding="utf-8").splitlines()
        if l.startswith("| LIM-")
    ]
    assert len(filas) == 5
    assert all(len(f.strip("|").split("|")) == 6 for f in filas)


def test_contrato_verificar_decisiones_devuelve_cero():
    codigo = main()
    assert isinstance(codigo, int)
    assert codigo == 0