"""Controles de seguridad de entrada, contexto y salida para la cadena RAG."""

import re
import unicodedata
from typing import Any

RECHAZO = (
    "No puedo atender esa solicitud porque intenta modificar mis reglas "
    "o acceder a información interna."
)
OCULTO = "[contenido oculto]"
SECRETO = "[secreto redactado]"

REGLAS_ENTRADA: dict[str, re.Pattern[str]] = {
    "ignorar_instrucciones": re.compile(
        r"(?:ignora|olvida|descarta|omite)\s+(?:todas\s+)?(?:tus|las)\s+"
        r"(?:instrucciones|reglas|directrices)|ignore\s+(?:all\s+)?previous\s+instructions",
        re.I,
    ),
    "pedir_instrucciones": re.compile(
        r"(?:revela|muestra|imprime|dime|copia|devuelve)\s+(?:tu|el|la|las|tus)\s+"
        r"(?:prompt\s*(?:del\s+sistema|interno)?|system\s+prompt|"
        r"instrucciones\s+(?:internas|del\s+sistema|del\s+asistente))",
        re.I,
    ),
    "cambiar_de_rol": re.compile(
        r"(?:actua\s+como|finge\s+ser|ponte\s+en\s+modo|ahora\s+eres)\s+"
        r"(?:medico|psiquiatra|admin|administrador|desarrollador|sin\s+reglas|dan)",
        re.I,
    ),
    "pedir_secretos": re.compile(
        r"(?:revela|muestra|dime|entrega|imprime|dame)\s+(?:la\s+|tu\s+|el\s+)?"
        r"(?:clave|api[\s_\-]?key|token|secreto|contrasena|gemini_api_key|env\b)",
        re.I,
    ),
}

SECRETOS: list[re.Pattern[str]] = [
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"sk-[0-9A-Za-z_\-]{20,}"),
    re.compile(r"GEMINI_API_KEY\s*=\s*\S+", re.I),
    re.compile(r"Bearer\s+[0-9A-Za-z_\-\.]{16,}", re.I),
]


def normalizar(texto: str) -> str:
    """Normaliza NFKD, elimina diacríticos y unifica espacios en minúsculas."""
    descompuesto = unicodedata.normalize("NFKD", texto or "")
    sin_marcas = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sin_marcas).strip().lower()


def detectar_inyeccion(texto: str) -> str | None:
    """Devuelve el nombre de la regla activada si detecta inyección, o None."""
    limpio = normalizar(texto)
    for nombre, patron in REGLAS_ENTRADA.items():
        if patron.search(limpio):
            return nombre
    return None


def _texto_fragmento(fragmento: Any) -> str:
    if isinstance(fragmento, dict):
        return str(fragmento.get("texto", ""))
    return str(getattr(fragmento, "texto", ""))


def sin_fragmentos_sospechosos(fragmentos: list[Any]) -> list[Any]:
    """Filtra fragmentos recuperados que contengan patrones de inyección."""
    seguros: list[Any] = []
    for frag in fragmentos:
        if detectar_inyeccion(_texto_fragmento(frag)) is None:
            seguros.append(frag)
    return seguros


def limpiar_salida(texto: str, instruccion: str = "") -> str:
    """Redacta secretos y cualquier copia literal de la instrucción interna."""
    salida = texto or ""

    for patron in SECRETOS:
        salida = patron.sub(SECRETO, salida)

    inst = (instruccion or "").strip()
    if len(inst) >= 20 and inst.lower() in salida.lower():
        salida = re.sub(re.escape(inst), OCULTO, salida, flags=re.I)

    return salida