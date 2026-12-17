"""Diagnóstico paso a paso de la cadena modular de ReparaLab.

Ejecuta cada componente por separado, valida su contrato e imprime 'ok' o 'FALLA'
junto con la forma del resultado (sin imprimir datos sensibles completos).
"""

from __future__ import annotations

import sys
from typing import Any

from servicio.cadena import (
    ModeloSimulado,
    construir_prompt,
    empaquetar,
    recuperar,
)
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


def forma(valor: Any) -> str:
    """Resume el tipo y estructura del valor sin exponer contenido sensible."""
    if isinstance(valor, list):
        if not valor:
            return "list(len=0)"
        primero = type(valor[0]).__name__
        extra = ""
        if isinstance(valor[0], dict):
            claves = sorted(valor[0].keys())
            extra = f", claves={claves}"
        return f"list(len={len(valor)}, elem={primero}{extra})"
    if isinstance(valor, tuple):
        tipos = ", ".join(type(v).__name__ for v in valor)
        return f"tuple({tipos})"
    if isinstance(valor, str):
        return f"str(len={len(valor)})"
    return type(valor).__name__


def ejecutar_diagnostico(pregunta: str) -> int:
    modelo = ModeloSimulado()
    paso = "recuperar"
    try:
        fragmentos = recuperar(pregunta)
        exigir(list[Fragmento], fragmentos, paso)
        print(f"ok     {paso:<18} -> {forma(fragmentos)}")

        paso = "construir_prompt"
        prompt = construir_prompt(pregunta, fragmentos)
        exigir(str, prompt, paso)
        print(f"ok     {paso:<18} -> {forma(prompt)}")

        paso = f"modelo:{modelo.nombre}"
        respuesta = modelo.generar(prompt)
        exigir(str, respuesta, paso)
        print(f"ok     {paso:<18} -> {forma(respuesta)}")

        paso = "empaquetar"
        resultado = empaquetar(respuesta, fragmentos)
        exigir(tuple[str, list[str]], resultado, paso)
        print(f"ok     {paso:<18} -> {forma(resultado)}")
        return 0
    except ContratoIncumplido as exc:
        print(f"FALLA  {paso:<18} -> {exc}")
        return 1
    except Exception as exc:
        print(f"FALLA  {paso:<18} -> {type(exc).__name__}: {exc}")
        return 1


def main() -> int:
    pregunta = (
        " ".join(sys.argv[1:]).strip()
        if len(sys.argv) > 1
        else "como aplicar paso 0 de seguridad fisica y anclaje 5-4-3-2-1"
    )
    print(f"Diagnostico para consulta (len={len(pregunta)}):")
    return ejecutar_diagnostico(pregunta)


if __name__ == "__main__":
    raise SystemExit(main())