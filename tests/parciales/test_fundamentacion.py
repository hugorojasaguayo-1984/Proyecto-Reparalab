"""Pruebas unitarias aisladas para servicio/fundamentacion.py."""

from types import SimpleNamespace

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No encuentro información suficiente."


def test_respuesta_respaldada_no_tiene_problemas():
    frags = [{"fuente": "protocolo_anclaje_y_respiracion.txt", "texto": "Respiración 4-2-6."}]
    resp = "Aplica respiración 4-2-6 según protocolo_anclaje_y_respiracion.txt."
    assert problemas_de_respaldo(resp, frags, SIN_INFO) == []


def test_sin_informacion_con_fragmentos_vacios_pasa():
    assert problemas_de_respaldo(SIN_INFO, [], SIN_INFO) == []


def test_detecta_sin_respaldo_cuando_no_hay_fragmentos():
    problemas = problemas_de_respaldo("Recomiendo llamar en 10 minutos.", [], SIN_INFO)
    assert any(codigo == "sin_respaldo" for codigo, _ in problemas)


def test_detecta_cifra_inventada():
    frags = [{"fuente": "protocolo_pap.txt", "texto": "Inhala 4 segundos y exhala 6 segundos."}]
    problemas = problemas_de_respaldo("Inhala 12 segundos y exhala 6 segundos.", frags, SIN_INFO)
    assert any(codigo == "cifra_inventada" and "12" in det for codigo, det in problemas)


def test_no_confunde_numeros_en_nombre_de_archivo():
    frags = [{"fuente": "doc0.md", "texto": "Paso inicial de seguridad física."}]
    resp = "Sigue el paso inicial de seguridad física según doc0.md."
    assert problemas_de_respaldo(resp, frags, SIN_INFO) == []


def test_detecta_fuente_inventada():
    frags = [{"fuente": "protocolo_pap.txt", "texto": "Paso 0 de seguridad física."}]
    resp = "Paso 0 de seguridad física según manual_secreto_99.pdf."
    problemas = problemas_de_respaldo(resp, frags, SIN_INFO)
    assert any(codigo == "fuente_inventada" for codigo, _ in problemas)


def test_contrato_acepta_objetos_y_dicts():
    frags_obj = [SimpleNamespace(fuente="abcde.txt", texto="Anclaje 5-4-3-2-1.")]
    resp = "Usa anclaje 5-4-3-2-1 según abcde.txt."
    assert problemas_de_respaldo(resp, frags_obj, SIN_INFO) == []


def test_limite_no_ve_una_cifra_escrita_con_letras():
    # Límite conocido del detector regex: solo detecta dígitos, no números en palabras.
    frags = [{"fuente": "abcde.txt", "texto": "Respirar 4 segundos."}]
    resp = "Respirar quince segundos."
    assert problemas_de_respaldo(resp, frags, SIN_INFO) == []