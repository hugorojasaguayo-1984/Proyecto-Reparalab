"""Pruebas parciales y de contrato para docs/api.md y generar_api_md.py."""

from __future__ import annotations

from pathlib import Path

from ejemplos_api import EJEMPLOS
from generar_api_md import construir_markdown, normalizar_json

API_MD = Path("docs/api.md")


def test_ejemplos_api_completos():
    assert len(EJEMPLOS) == 6
    ids = [e["id"] for e in EJEMPLOS]
    assert len(ids) == len(set(ids))
    metodos = {e["metodo"] for e in EJEMPLOS}
    assert metodos == {"GET", "POST"}


def test_normalizar_json_reemplaza_trace_id():
    dato = {"estado": "ok", "trace_id": "tr-e041fc6d3028", "lista": ["tr-0123456789ab"]}
    normalizado = normalizar_json(dato)
    assert normalizado["trace_id"] == "tr-<trace_id>"
    assert normalizado["lista"] == ["tr-<trace_id>"]


def test_construir_markdown_es_determinista():
    rutas = [("GET", "/salud", "Salud")]
    resultados = [
        {
            "id": "EJ-01",
            "metodo": "GET",
            "ruta": "/salud",
            "descripcion": "Verifica salud",
            "cuerpo": None,
            "estado_esperado": 200,
            "estado_real": 200,
            "respuesta": {"estado": "activo"},
        }
    ]
    md1 = construir_markdown(rutas, resultados)
    md2 = construir_markdown(rutas, resultados)
    assert md1 == md2
    assert "Huella:" in md1


def test_docs_api_contiene_rutas_y_ejemplos():
    assert API_MD.exists()
    texto = API_MD.read_text(encoding="utf-8")
    for ruta in ("/salud", "/consultas", "/protocolos/{protocolo_id}"):
        assert ruta in texto
    for ejemplo in EJEMPLOS:
        assert ejemplo["id"] in texto


def test_contrato_tipos_de_retorno():
    assert isinstance(EJEMPLOS, list)
    assert isinstance(normalizar_json({"a": 1}), dict)
    assert isinstance(construir_markdown([], []), str)