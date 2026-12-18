"""Agrega los 6 protocolos simulados de UNIÓN / PAP Offline al vectorstore Chroma existente."""

from __future__ import annotations

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

PROTOCOLOS_SIMULADOS: list[dict[str, str]] = [
    {
        "id": "pap_paso0",
        "fuente": "PROT-1001_pap_paso0.md",
        "texto": (
            "Paso 0 de Primeros Auxilios Psicológicos (PAP simulado, PROT-1001): "
            "antes de intervenir, verifica seguridad física del entorno, privacidad básica, "
            "identificación clara de quien acompaña y ausencia de riesgo vital inmediato. "
            "Si existe riesgo agudo, prioriza activación de red de emergencia y supervisión humana (HITL). "
            "Este protocolo es simulado y no constituye diagnóstico clínico."
        ),
    },
    {
        "id": "pap_abcde",
        "fuente": "PROT-1001_pap_abcde.md",
        "texto": (
            "Secuencia ABCDE de Primeros Auxilios Psicológicos (OMS PAP simulado, PROT-1001): "
            "A) Escucha activa sin juzgar ni presionar; "
            "B) Reentrenamiento de la ventilación para bajar activación fisiológica; "
            "C) Categorización de necesidades urgentes y prioritarias; "
            "D) Derivación asistida a redes de apoyo y servicios disponibles; "
            "E) Psicoeducación breve sobre reacciones esperables ante el estrés agudo. "
            "Uso exclusivamente orientativo y supervisado (HITL)."
        ),
    },
    {
        "id": "pap_426",
        "fuente": "PROT-1001_respiracion_426.md",
        "texto": (
            "Técnica de respiración regulada 4-2-6 (protocolo simulado PROT-1001): "
            "inhalar suavemente por la nariz contando hasta 4, sostener el aire 2 segundos "
            "sin tensión y exhalar lento por la boca contando hasta 6. "
            "Repetir en ciclos breves de acompañamiento mientras la persona se sienta cómoda. "
            "Detener si produce mareo y mantener supervisión humana."
        ),
    },
    {
        "id": "pap_54321",
        "fuente": "PROT-1001_anclaje_54321.md",
        "texto": (
            "Técnica de anclaje sensorial 5-4-3-2-1 (protocolo simulado PROT-1001): "
            "identificar en el entorno 5 cosas que se ven, 4 que se pueden tocar, "
            "3 que se escuchan, 2 que se huelen y 1 que se saborea o percibe internamente. "
            "Su objetivo es traer la atención al presente en episodios de estrés agudo. "
            "No reemplaza evaluación clínica."
        ),
    },
    {
        "id": "pap_ice",
        "fuente": "PROT-1002_tarjeta_ice.md",
        "texto": (
            "Tarjeta ICE (En Caso de Emergencia, protocolo simulado PROT-1002): "
            "ficha breve con contactos de confianza, señales de alerta acordadas previamente, "
            "pasos de contención que suelen ayudar y números de derivación segura. "
            "En ReparaLab se trabaja solo con datos simulados, nunca con información real de pacientes."
        ),
    },
    {
        "id": "pap_derivacion_hitl",
        "fuente": "PROT-1002_derivacion_hitl.md",
        "texto": (
            "Derivación segura con supervisión humana (HITL, protocolo simulado PROT-1002): "
            "el sistema no prescribe, no diagnostica y no ejecuta derivaciones autónomas. "
            "Ante consultas de riesgo alto, señales de alarma o dudas clínicas, "
            "siempre deriva la decisión a un profesional humano responsable."
        ),
    },
]


def main() -> int:
    load_dotenv()
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vs = Chroma(persist_directory="vectorstore/", embedding_function=embeddings)

    ids = [p["id"] for p in PROTOCOLOS_SIMULADOS]
    textos = [p["texto"] for p in PROTOCOLOS_SIMULADOS]
    metadatas = [{"fuente": p["fuente"]} for p in PROTOCOLOS_SIMULADOS]

    # Idempotente: reemplaza solo estos 6 IDs sin borrar doc0..doc4
    existentes = set(vs.get(ids=ids)["ids"])
    if existentes:
        vs.delete(ids=list(existentes))

    vs.add_texts(texts=textos, metadatas=metadatas, ids=ids)
    total = len(vs.get()["ids"])
    print(f"OK: {len(ids)} protocolos PAP/ABCDE indexados. Total en vectorstore: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())