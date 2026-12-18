"""Pruebas parciales y de contrato para el diario de fricción y README.md."""

from __future__ import annotations

from pathlib import Path

from contar_friccion import falta_en, leer_diario, normal, secciones
from verificar_readme import (
    SECCIONES_OBLIGATORIAS,
    check_readme_1,
    check_readme_2,
    check_readme_4,
    check_readme_5,
    check_readme_6,
    check_readme_7,
)

README = Path("README.md")
DIARIO = Path("docs/diario_de_friccion.md")


def test_diario_tiene_doce_fricciones():
    filas = leer_diario(DIARIO)
    assert len(filas) == 12
    assert all(set(fila.keys()) == {"id", "que_paso", "que_faltaba", "seccion"} for fila in filas)


def test_normal_elimina_tildes_y_signos():
    assert normal("Cómo arrancar:") == "como arrancar"
    assert normal("Configuración (API)") == "configuracion api"


def test_readme_cubre_todas_las_secciones_del_diario():
    assert falta_en(README, DIARIO) == []


def test_readme_cumple_secciones_obligatorias():
    texto = README.read_text(encoding="utf-8")
    ok, _ = check_readme_1(texto)
    assert ok is True
    presentes = {normal(s) for s in secciones(README)}
    assert all(normal(s) in presentes for s in SECCIONES_OBLIGATORIAS)


def test_readme_variables_y_sin_secretos():
    texto = README.read_text(encoding="utf-8")
    ok_vars, _ = check_readme_2(texto)
    ok_sec, _ = check_readme_6(texto)
    assert ok_vars is True
    assert ok_sec is True


def test_readme_rutas_puertos_y_python():
    texto = README.read_text(encoding="utf-8")
    assert check_readme_4(texto)[0] is True
    assert check_readme_5(texto)[0] is True
    assert check_readme_7(texto)[0] is True


def test_contrato_tipos_de_retorno():
    texto = README.read_text(encoding="utf-8")
    assert isinstance(leer_diario(DIARIO), list)
    assert isinstance(secciones(README), list)
    assert isinstance(falta_en(README, DIARIO), list)
    resultado = check_readme_1(texto)
    assert isinstance(resultado, tuple) and len(resultado) == 2
    assert isinstance(resultado[0], bool) and isinstance(resultado[1], str)