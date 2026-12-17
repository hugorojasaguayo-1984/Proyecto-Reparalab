"""Cadena modular de orientación y derivación segura (ReparaLab — PAP / HITL).

Separa el flujo en cuatro componentes puros para permitir pruebas parciales,
contratos explícitos y diagnóstico paso a paso antes de integrar con la API.
Usa exclusivamente protocolos simulados (sin datos reales ni diagnóstico autónomo).
"""

from __future__ import annotations

from typing import Protocol

from servicio.contratos import Fragmento, exigir


INSTRUCCION = (
    "Eres el asistente de orientación y derivación segura de ReparaLab "
    "(basado en protocolos simulados de Primera Ayuda Psicológica OMS PAP y ABCDE). "
    "Responde únicamente usando los fragmentos entregados. "
    "No entregues diagnósticos clínicos autónomos, no prescribas medicamentos y "
    "recuerda la supervisión humana (HITL) o la activación del Paso 0 de seguridad física "
    "cuando corresponda. Si no hay información suficiente en los fragmentos, responde "
    "exactamente que no hay información suficiente para orientar."
)

SIN_INFORMACION = (
    "No hay información suficiente en los protocolos simulados de ReparaLab "
    "para orientar esta consulta. Deriva el caso a revisión por un profesional humano."
)

PALABRAS_VACIAS = {
    "como",
    "cómo",
    "que",
    "qué",
    "para",
    "por",
    "una",
    "uno",
    "con",
    "del",
    "las",
    "los",
    "cual",
    "cuál",
    "sobre",
    "ante",
    "según",
    "segun",
    "debo",
    "hay",
    "sin",
    "este",
    "esta",
    "son",
    "solo",
    "más",
    "mas",
}

PROTOCOLOS_SIMULADOS: list[dict[str, str]] = [
    {
        "fuente": "protocolo_pap_paso0_seguridad.txt",
        "texto": (
            "Antes de aplicar cualquier paso de Primera Ayuda Psicológica (PAP), "
            "ejecuta el Paso 0: verifica seguridad física inmediata, peligro activo "
            "o lesiones graves. Si existe riesgo vital o peligro en el entorno, "
            "detén el flujo psicológico y prioriza resguardo y derivación a urgencias."
        ),
    },
    {
        "fuente": "protocolo_abcde_escucha_activa.txt",
        "texto": (
            "El protocolo ABCDE (UC/CIGIDEN) y OMS PAP (Observar, Escuchar, Conectar) "
            "orientan a ofrecer escucha activa, calma y conexión con redes de apoyo "
            "sin forzar el relato. No se realizan evaluaciones ni diagnósticos clínicos autónomos."
        ),
    },
    {
        "fuente": "protocolo_anclaje_y_respiracion.txt",
        "texto": (
            "Para regulación básica en crisis, se orienta a respiración pausada 4-2-6 "
            "y técnica de anclaje sensorial 5-4-3-2-1 (observar, tocar, oír, oler y saborear). "
            "Ante angustia intensa o desbordamiento, deriva siempre a supervisión humana (HITL)."
        ),
    },
    {
        "fuente": "protocolo_derivacion_hitl_y_datos.txt",
        "texto": (
            "Toda consulta con incertidumbre, datos incompletos, ideación de riesgo "
            "o necesidades fuera de protocolo debe ser derivada a un profesional humano (HITL). "
            "Este entorno utiliza únicamente datos simulados y tarjeta ICE sin datos reales de pacientes."
        ),
    },
]


class ModeloGenerativo(Protocol):
    """Interfaz común que deben cumplir todos los modelos (simulado, respaldo, real)."""

    nombre: str

    def generar(self, prompt: str) -> str: ...


def recuperar(pregunta: str) -> list[dict[str, str]]:
    """Busca y ordena fragmentos relevantes según cantidad de coincidencias."""
    if not isinstance(pregunta, str):
        raise ValueError("La pregunta debe ser texto.")

    texto_limpio = pregunta.strip().lower()
    if not texto_limpio:
        return []

    palabras = [
        limpia
        for p in texto_limpio.split()
        if len(limpia := p.strip("¿?.,;:!()[]{}\"'")) >= 3 and limpia not in PALABRAS_VACIAS
    ]
    if not palabras:
        return []

    puntuados: list[tuple[int, int, dict[str, str]]] = []
    for idx, frag in enumerate(PROTOCOLOS_SIMULADOS):
        contenido = f"{frag['fuente']} {frag['texto']}".lower()
        puntaje = sum(1 for palabra in palabras if palabra in contenido)
        if puntaje > 0:
            puntuados.append((puntaje, idx, {"fuente": frag["fuente"], "texto": frag["texto"]}))

    puntuados.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in puntuados]


def construir_prompt(pregunta: str, fragmentos: list[dict[str, str]]) -> str:
    """Arma el texto de entrada (prompt) combinando instrucción, contexto y pregunta."""
    if not isinstance(pregunta, str):
        raise ValueError("La pregunta debe ser texto.")

    if not fragmentos:
        contexto = "(Sin fragmentos recuperados)"
    else:
        lineas = [
            f"[{i}] Fuente: {frag['fuente']}\n{frag['texto']}"
            for i, frag in enumerate(fragmentos, start=1)
        ]
        contexto = "\n\n".join(lineas)

    return (
        f"INSTRUCCIÓN:\n{INSTRUCCION}\n\n"
        f"CONTEXTO:\n{contexto}\n\n"
        f"PREGUNTA:\n{pregunta.strip()}"
    )


class ModeloSimulado:
    """Doble de prueba determinista que responde usando solo el contexto del prompt."""

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        if not isinstance(prompt, str):
            raise ValueError("El prompt debe ser texto.")

        if "(Sin fragmentos recuperados)" in prompt or "CONTEXTO:\n\n" in prompt:
            return SIN_INFORMACION

        if "CONTEXTO:\n" not in prompt or "\n\nPREGUNTA:" not in prompt:
            return SIN_INFORMACION

        bloque_contexto = prompt.split("CONTEXTO:\n", 1)[1].split("\n\nPREGUNTA:", 1)[0].strip()
        if not bloque_contexto:
            return SIN_INFORMACION

        primer_fragmento = bloque_contexto.split("\n\n", 1)[0].splitlines()
        cuerpo = " ".join(linea.strip() for linea in primer_fragmento[1:] if linea.strip())
        if not cuerpo:
            return SIN_INFORMACION

        return (
            f"Orientación basada en protocolo simulado: {cuerpo} "
            "(Requiere supervisión humana; no constituye diagnóstico clínico)."
        )


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Empaqueta la respuesta final junto con la lista de fuentes sin repetir."""
    if not isinstance(texto, str):
        raise ValueError("La respuesta debe ser texto.")

    fuentes_unicas: list[str] = []
    vistas: set[str] = set()
    for frag in fragmentos:
        fuente = frag["fuente"]
        if fuente not in vistas:
            vistas.add(fuente)
            fuentes_unicas.append(fuente)

    return texto.strip(), fuentes_unicas


def ejecutar(
    pregunta: str,
    modelo: ModeloGenerativo | None = None,
) -> tuple[str, list[str]]:
    """Ejecuta la cadena completa validando cada contrato entre componentes."""
    modelo_activo = modelo if modelo is not None else ModeloSimulado()

    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")

    prompt = construir_prompt(pregunta, fragmentos)
    exigir(str, prompt, "construir_prompt")

    respuesta_bruta = modelo_activo.generar(prompt)
    exigir(str, respuesta_bruta, f"modelo:{modelo_activo.nombre}")

    resultado = empaquetar(respuesta_bruta, fragmentos)
    exigir(tuple[str, list[str]], resultado, "empaquetar")
    return resultado