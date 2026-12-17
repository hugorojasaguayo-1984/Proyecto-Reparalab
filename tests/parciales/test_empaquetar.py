"""Pruebas parciales aisladas del componente `empaquetar`."""

import pytest

from servicio.cadena import empaquetar
from servicio.contratos import exigir


def test_contrato_empaquetar_devuelve_tupla_texto_y_lista_de_fuentes():
    fragmentos = [{"fuente": "protocolo_pap_paso0_seguridad.txt", "texto": "Paso 0."}]
    resultado = empaquetar("  Orientación segura  ", fragmentos)
    exigir(tuple[str, list[str]], resultado, "empaquetar")
    assert resultado == ("Orientación segura", ["protocolo_pap_paso0_seguridad.txt"])


def test_empaquetar_elimina_fuentes_repetidas_respetando_orden():
    fragmentos = [
        {"fuente": "protocolo_abcde_escucha_activa.txt", "texto": "Parte 1."},
        {"fuente": "protocolo_anclaje_y_respiracion.txt", "texto": "Parte 2."},
        {"fuente": "protocolo_abcde_escucha_activa.txt", "texto": "Parte 3."},
    ]
    _, fuentes = empaquetar("Respuesta", fragmentos)
    assert fuentes == [
        "protocolo_abcde_escucha_activa.txt",
        "protocolo_anclaje_y_respiracion.txt",
    ]


def test_empaquetar_sin_fragmentos_devuelve_lista_vacia():
    texto, fuentes = empaquetar("Sin información", [])
    assert texto == "Sin información"
    assert fuentes == []


def test_empaquetar_rechaza_respuesta_no_texto():
    with pytest.raises(ValueError):
        empaquetar(42, [])  # type: ignore[arg-type]