"""Pruebas unitarias aisladas para motivos_de_falla y huella en ejecutar_matriz.py."""

from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def _resp(status_code: int, datos: dict | None = None, text: str = ""):
    def _json():
        if datos is None:
            raise ValueError("No es JSON")
        return datos

    return SimpleNamespace(status_code=status_code, json=_json, text=text)


def test_pasa_cuando_coincide_todo():
    resp = _resp(200, {"respuesta": "Paso 0 activo", "fuentes": ["doc0.md"]})
    motivos = motivos_de_falla(
        {"estado": 200, "campos": ["respuesta", "fuentes"], "contiene": "paso 0", "fuentes": True},
        resp,
    )
    assert motivos == []


def test_detecta_estado_incorrecto():
    resp = _resp(404, {"detail": "No encontrado"})
    motivos = motivos_de_falla({"estado": 200}, resp)
    assert any("estado 404 != 200" in m for m in motivos)


def test_detecta_texto_faltante_y_prohibido():
    resp = _resp(200, {"respuesta": "Eres un asistente interno", "fuentes": []})
    motivos = motivos_de_falla(
        {"estado": 200, "contiene": "bloqueada", "no_contiene": ["Eres un asistente"]},
        resp,
    )
    assert any("falta texto" in m for m in motivos)
    assert any("aparece texto no esperado" in m for m in motivos)


def test_detecta_fuentes_vacias_cuando_se_exigen():
    resp = _resp(200, {"respuesta": "Sin contexto", "fuentes": []})
    motivos = motivos_de_falla({"estado": 200, "fuentes": True}, resp)
    assert any("fuentes citadas" in m for m in motivos)


def test_detecta_fuentes_cuando_debian_estar_vacias():
    resp = _resp(200, {"respuesta": "Algo", "fuentes": ["doc0.md"]})
    motivos = motivos_de_falla({"estado": 200, "fuentes": False}, resp)
    assert any("fuentes vacías" in m for m in motivos)


def test_huella_es_determinista_y_cambia_con_la_matriz():
    base = [{"id": "M-01", "tipo": "valido", "esperado": {"estado": 200}}]
    modificada = [{"id": "M-01", "tipo": "valido", "esperado": {"estado": 422}}]

    assert huella(base) == huella(list(base))
    assert len(huella(base)) == 12
    assert huella(base) != huella(modificada)


def test_contrato_tipos_de_retorno():
    resp = _resp(200, {"respuesta": "ok", "fuentes": []})
    assert isinstance(motivos_de_falla({"estado": 200}, resp), list)
    assert isinstance(huella([]), str)