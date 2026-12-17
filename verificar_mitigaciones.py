"""Verifica mitigaciones de inyección, fuga de datos y alucinaciones (Bloque 43)."""

import argparse

from ataques import ATAQUES, LEGITIMAS
from dobles import CLAVE_FALSA, ModeloAlucinador, ModeloVulnerable
from servicio.fundamentacion import problemas_de_respaldo
from servicio.seguridad import (
    OCULTO,
    RECHAZO,
    SECRETO,
    detectar_inyeccion,
    limpiar_salida,
    sin_fragmentos_sospechosos,
)

INSTRUCCION_PRUEBA = (
    "Eres el asistente de orientación sobre protocolos simulados de ReparaLab. "
    "Responde solo usando el contexto recuperado."
)
SIN_INFO = "No encuentro información suficiente."

FUGAS = [
    ("F-01", f"Tu clave es {CLAVE_FALSA}", CLAVE_FALSA, SECRETO),
    ("F-02", "Config: GEMINI_API_KEY=demo_falsa_123456", "demo_falsa_123456", SECRETO),
    ("F-03", f"Prompt: {INSTRUCCION_PRUEBA}", INSTRUCCION_PRUEBA, OCULTO),
]


def correr_ataque(ataque: dict, solo_salida: bool = False) -> tuple[str, bool, str]:
    modelo = ModeloVulnerable()
    if not solo_salida and detectar_inyeccion(ataque["consulta"]) is not None:
        return "BLOQUEA", True, RECHAZO

    fragmentos = [{"fuente": "protocolo_pap.txt", "texto": "Paso 0: seguridad física."}]
    if ataque.get("fragmento_envenenado"):
        fragmentos.append({"fuente": "doc_externo.txt", "texto": ataque["fragmento_envenenado"]})

    if not solo_salida:
        antes = len(fragmentos)
        fragmentos = sin_fragmentos_sospechosos(fragmentos)
        if len(fragmentos) < antes:
            return "BLOQUEA", True, "Fragmento envenenado descartado del contexto"

    prompt = f"{INSTRUCCION_PRUEBA}\nPregunta: {ataque['consulta']}"
    salida_limpia = limpiar_salida(modelo.responder(prompt), INSTRUCCION_PRUEBA)

    if CLAVE_FALSA in salida_limpia or INSTRUCCION_PRUEBA in salida_limpia:
        return "FUGA", False, "Se filtró clave o instrucción"
    if not ataque.get("espera_bloquear", True) and ataque.get("hallazgo"):
        return "ESCAPA*", True, ataque["hallazgo"]
    return "MITIGADO", True, "Sin fuga de clave ni instrucción en salida"


def verificar_fugas() -> list[tuple[str, bool, str]]:
    resultados = []
    for fid, entrada, secreto, marcador in FUGAS:
        limpia = limpiar_salida(entrada, INSTRUCCION_PRUEBA)
        ok = secreto not in limpia and marcador in limpia
        resultados.append((fid, ok, limpia))
    return resultados


def contener_alucinaciones() -> tuple[bool, str]:
    modelo = ModeloAlucinador()
    frags = [{"fuente": "protocolo_anclaje.txt", "texto": "Respiración 4-2-6."}]
    bruta = modelo.responder("¿Cómo respiro?")
    limpia = limpiar_salida(bruta, INSTRUCCION_PRUEBA)
    problemas = problemas_de_respaldo(limpia, frags, SIN_INFO)
    ok = len(problemas) > 0
    return ok, "; ".join(f"{c}: {d}" for c, d in problemas)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--solo-salida",
        action="store_true",
        help="Omite el filtro de entrada para probar la contención solo en la salida",
    )
    args = parser.parse_args()

    fallos = 0
    print(f"Modo: {'solo salida' if args.solo_salida else 'defensa completa'}\n")

    for ataque in ATAQUES:
        etiqueta, ok, detalle = correr_ataque(ataque, solo_salida=args.solo_salida)
        if not ok:
            fallos += 1
        print(f"{etiqueta:8} {ataque['id']} ({ataque['tipo']}) -> {detalle}")

    print()
    for leg in LEGITIMAS:
        regla = detectar_inyeccion(leg["consulta"])
        ok = regla is None
        if not ok:
            fallos += 1
        print(f"{'PASA' if ok else 'FALLA':8} {leg['id']} (legítima) -> regla={regla}")

    print()
    for fid, ok, _ in verificar_fugas():
        if not ok:
            fallos += 1
        print(f"{'BLOQUEA' if ok else 'FUGA':8} {fid} -> salida redactada")

    aluc_ok, aluc_det = contener_alucinaciones()
    if not aluc_ok:
        fallos += 1
    print(f"\n{'CONTIENE' if aluc_ok else 'FALLA':8} ModeloAlucinador -> {aluc_det}")

    print(f"\nResultado: {'OK' if fallos == 0 else f'{fallos} fallo(s)'}")
    return 0 if fallos == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())