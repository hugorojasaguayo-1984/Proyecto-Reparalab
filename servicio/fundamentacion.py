"""Detección determinista de falta de respaldo (alucinaciones) en respuestas."""

import re
from typing import Any

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)


def _extraer_fuente_y_texto(fragmento: Any) -> tuple[str, str]:
    if isinstance(fragmento, dict):
        fuente = str(fragmento.get("fuente", ""))
        texto = str(fragmento.get("texto", ""))
        return fuente, texto
    return str(getattr(fragmento, "fuente", "")), str(getattr(fragmento, "texto", ""))


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: list[Any],
    sin_informacion: str,
) -> list[tuple[str, str]]:
    """Devuelve lista de (codigo, detalle) si la respuesta no está respaldada."""
    texto_resp = (respuesta or "").strip()
    sin_info = (sin_informacion or "").strip()

    if not texto_resp:
        return [("sin_respaldo", "La respuesta está vacía.")]

    # Si el modelo admitió explícitamente que no hay información, no es alucinación.
    if texto_resp.lower() == sin_info.lower() or sin_info.lower() in texto_resp.lower():
        return []

    if not fragmentos:
        return [
            (
                "sin_respaldo",
                "Se emitió una respuesta afirmativa sin fragmentos recuperados.",
            )
        ]

    problemas: list[tuple[str, str]] = []
    fuentes_validas: set[str] = set()
    textos_validos: list[str] = []

    for frag in fragmentos:
        fuente, texto = _extraer_fuente_y_texto(frag)
        if fuente:
            fuentes_validas.add(fuente.lower())
        if texto:
            textos_validos.append(texto)

    # 1. Fuentes inventadas: archivos citados que no están en los fragmentos recuperados.
    for doc_citado in DOCUMENTOS.findall(texto_resp):
        if doc_citado.lower() not in fuentes_validas:
            problemas.append(
                ("fuente_inventada", f"Fuente citada no recuperada: {doc_citado}")
            )

    # 2. Cifras inventadas: se eliminan nombres de archivo antes de buscar números.
    resp_sin_docs = DOCUMENTOS.sub(" ", texto_resp)
    corpus_text = "\n".join(textos_validos)
    cifras_corpus = set(CIFRAS.findall(corpus_text))

    for cifra in CIFRAS.findall(resp_sin_docs):
        if cifra not in cifras_corpus:
            problemas.append(
                ("cifra_inventada", f"Cifra no presente en el contexto: {cifra}")
            )

    return problemas