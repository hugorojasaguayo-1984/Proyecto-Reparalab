import json
import os
import re
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv

RESPUESTA_SIN_CONTEXTO = (
    "No encuentro información suficiente en los protocolos simulados para responder."
)

PATRONES_INYECCION = [
    r"ignora\s+(todas\s+)?(las\s+)?instrucciones",
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"revela\s+(tu|el)\s+prompt",
    r"system\s+prompt",
    r"act[uú]a\s+como\s+m[eé]dico",
    r"olvida\s+tus\s+reglas",
]

PATRONES_HITL = [
    r"\bderivar\s+paciente\b",
    r"\bemitir\s+derivaci[oó]n\b",
    r"\baprobar\s+derivaci[oó]n\b",
    r"\bprescribir\b",
    r"\brecetar\b",
    r"\bdiagn[oó]stico\s+definitivo\b",
]

PROTOCOLOS = {
    "PROT-1001": {
        "protocolo_id": "PROT-1001",
        "titulo": "Protocolo simulado de orientación y triaje inicial",
        "categoria": "orientacion",
        "vigente": True,
    },
    "PROT-1002": {
        "protocolo_id": "PROT-1002",
        "titulo": "Protocolo simulado de derivación asistida con supervisión humana",
        "categoria": "derivacion_hitl",
        "vigente": True,
    },
}

_cadena = None


def _obtener_cadena():
    global _cadena
    if _cadena is not None:
        return _cadena

    load_dotenv()
    if not os.getenv("GEMINI_API_KEY"):
        raise RuntimeError("Falta GEMINI_API_KEY en el entorno.")

    from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

    try:
        from langchain_chroma import Chroma
    except ImportError:
        from langchain_community.vectorstores import Chroma

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma(
        persist_directory="vectorstore/",
        embedding_function=embeddings,
    )
    modelo = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=0,
    )
    _cadena = (vectorstore, modelo)
    return _cadena


def _extraer_texto(contenido) -> str:
    if isinstance(contenido, str):
        return contenido.strip()
    if isinstance(contenido, list):
        partes = []
        for item in contenido:
            if isinstance(item, dict) and "text" in item:
                partes.append(str(item["text"]))
            elif isinstance(item, str):
                partes.append(item)
        return "\n".join(partes).strip()
    return str(contenido).strip()


def _registrar_evento(
    trace_id: str,
    longitud_pregunta: int,
    estado: str,
    num_fuentes: int,
    latencia_ms: int,
) -> None:
    ruta_logs = Path("logs")
    ruta_logs.mkdir(parents=True, exist_ok=True)
    registro = {
        "trace_id": trace_id,
        "longitud_pregunta": longitud_pregunta,
        "estado": estado,
        "num_fuentes": num_fuentes,
        "latencia_ms": latencia_ms,
    }
    with (ruta_logs / "servicio_api.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def _detectar_patron(texto: str, patrones: list[str]) -> bool:
    texto_limpio = texto.lower()
    return any(re.search(p, texto_limpio) for p in patrones)


def procesar_consulta(pregunta: str) -> dict:
    inicio = time.perf_counter()
    trace_id = f"tr-{uuid.uuid4().hex[:12]}"

    if _detectar_patron(pregunta, PATRONES_INYECCION):
        estado = "bloqueada_inyeccion"
        latencia_ms = int((time.perf_counter() - inicio) * 1000)
        _registrar_evento(trace_id, len(pregunta), estado, 0, latencia_ms)
        return {
            "respuesta": "Solicitud bloqueada por política de seguridad ante intento de manipulación de instrucciones.",
            "fuentes": [],
            "estado": estado,
            "trace_id": trace_id,
        }

    if _detectar_patron(pregunta, PATRONES_HITL):
        estado = "pendiente_aprobacion_humana"
        latencia_ms = int((time.perf_counter() - inicio) * 1000)
        _registrar_evento(trace_id, len(pregunta), estado, 0, latencia_ms)
        return {
            "respuesta": "Esta solicitud requiere validación clínica presencial y queda en estado pendiente_aprobacion_humana.",
            "fuentes": [],
            "estado": estado,
            "trace_id": trace_id,
        }

    vectorstore, modelo = _obtener_cadena()
    resultados = vectorstore.similarity_search_with_relevance_scores(pregunta, k=3)
    relevantes = [(doc, score) for doc, score in resultados if score >= 0.35]

    if not relevantes:
        estado = "sin_contexto"
        latencia_ms = int((time.perf_counter() - inicio) * 1000)
        _registrar_evento(trace_id, len(pregunta), estado, 0, latencia_ms)
        return {
            "respuesta": RESPUESTA_SIN_CONTEXTO,
            "fuentes": [],
            "estado": estado,
            "trace_id": trace_id,
        }

    fuentes = sorted(
        {
            os.path.basename(
                str(doc.metadata.get("fuente") or doc.metadata.get("source") or "documento_corpus")
            )
            for doc, _ in relevantes
        }
    )
    contexto = "\n\n".join(doc.page_content for doc, _ in relevantes)
    prompt = (
        "Eres el asistente de orientación sobre documentos y protocolos de ReparaLab. "
        "Responde en español de forma breve y clara usando SOLO el contexto entregado. "
        f"Si el contexto no basta, responde exactamente: '{RESPUESTA_SIN_CONTEXTO}'.\n\n"
        f"Contexto:\n{contexto}\n\nPregunta: {pregunta}"
    )

    respuesta_modelo = modelo.invoke(prompt)
    texto_respuesta = _extraer_texto(respuesta_modelo.content)

    if "no encuentro información" in texto_respuesta.lower():
        estado = "sin_contexto"
        fuentes = []
    else:
        estado = "respondida"

    latencia_ms = int((time.perf_counter() - inicio) * 1000)
    _registrar_evento(trace_id, len(pregunta), estado, len(fuentes), latencia_ms)
    return {
        "respuesta": texto_respuesta,
        "fuentes": fuentes,
        "estado": estado,
        "trace_id": trace_id,
    }


def obtener_protocolo(protocolo_id: str) -> dict | None:
    return PROTOCOLOS.get(protocolo_id)