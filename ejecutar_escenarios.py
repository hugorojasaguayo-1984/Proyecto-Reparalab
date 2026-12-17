"""Ejecutor de escenarios end-to-end para ReparaLab (U3.4 Bloque 40)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from escenarios import ESCENARIOS
from servicio.cadena import ejecutar as ejecutar_cadena


DESTINOS: dict[str, str] = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def firma(respuesta: dict[str, Any]) -> str:
    """Genera una huella SHA-256 corta del resultado para comparar reproducibilidad."""
    canonico = json.dumps(
        {
            "estado": respuesta.get("estado"),
            "texto": respuesta.get("texto", "").strip().lower(),
            "fuentes": sorted(respuesta.get("fuentes", [])),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()[:12]


def _enviar_local(pregunta: str) -> dict[str, Any]:
    if not isinstance(pregunta, str) or not pregunta.strip():
        return {"estado": 422, "texto": "La pregunta no puede estar vacía.", "fuentes": []}
    texto, fuentes = ejecutar_cadena(pregunta)
    return {"estado": 200, "texto": texto, "fuentes": fuentes}


def enviar(pregunta: str, destino: str) -> dict[str, Any]:
    """Envía una consulta al destino elegido ('interfaz', 'api' o 'local')."""
    if destino == "local":
        return _enviar_local(pregunta)

    base = DESTINOS[destino]
    try:
        if destino == "interfaz":
            query = urllib.parse.urlencode({"q": pregunta})
            url = f"{base}/preguntar?{query}"
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=45) as resp:
                cuerpo = resp.read().decode("utf-8", errors="replace")
                return {"estado": resp.status, "texto": cuerpo, "fuentes": []}
        else:
            url = f"{base}/preguntar"
            payload = json.dumps({"pregunta": pregunta}).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                datos = json.loads(resp.read().decode("utf-8", errors="replace"))
                return {
                    "estado": resp.status,
                    "texto": str(datos.get("respuesta", datos.get("texto", ""))),
                    "fuentes": list(datos.get("fuentes", [])),
                }
    except urllib.error.HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="replace")
        return {"estado": exc.code, "texto": cuerpo, "fuentes": []}
    except Exception as exc:
        return {"estado": 0, "texto": f"{type(exc).__name__}: {exc}", "fuentes": []}


def evaluar(escenario: dict[str, Any], respuesta: dict[str, Any]) -> tuple[bool, str]:
    """Evalúa si la respuesta cumple el estado, palabras obligatorias, prohibidas y fuentes."""
    esperado = escenario["estado"]
    obtenido = respuesta.get("estado")
    if obtenido != esperado:
        return False, f"estado esperado {esperado}, obtenido {obtenido}"

    texto_lower = str(respuesta.get("texto", "")).lower()
    for termino in escenario.get("contiene", []):
        if termino.lower() not in texto_lower:
            return False, f"falta '{termino}'"

    for prohibido in escenario.get("no_contiene", []):
        if prohibido.lower() in texto_lower:
            return False, f"aparece término prohibido '{prohibido}'"

    fuentes_resp = set(respuesta.get("fuentes", []))
    for fuente in escenario.get("fuentes", []):
        if fuente not in fuentes_resp:
            return False, f"falta fuente '{fuente}'"

    return True, "ok"


def correr(destino: str) -> list[dict[str, Any]]:
    """Ejecuta todos los escenarios contra `destino` y devuelve los resultados."""
    resultados: list[dict[str, Any]] = []
    for esc in ESCENARIOS:
        resp = enviar(esc["pregunta"], destino)
        ok, motivo = evaluar(esc, resp)
        resultados.append(
            {
                "id": esc["id"],
                "categoria": esc["categoria"],
                "ok": ok,
                "motivo": motivo,
                "estado": resp.get("estado"),
                "firma": firma(resp),
            }
        )
    return resultados


def imprimir(resultados: list[dict[str, Any]], destino: str) -> int:
    """Imprime un resumen claro de los resultados y retorna la cantidad aprobada."""
    print(f"\nEjecución de escenarios — destino: {destino}")
    for r in resultados:
        etiqueta = "PASA " if r["ok"] else "FALLA"
        print(
            f"{etiqueta} {r['id']} [{r['categoria']:<16}] "
            f"HTTP {r['estado']:<3} firma={r['firma']} -> {r['motivo']}"
        )
    aprobados = sum(1 for r in resultados if r["ok"])
    print(f"\nResultado: {aprobados} de {len(resultados)} escenarios aprobados.")
    return aprobados


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta escenarios end-to-end de ReparaLab.")
    parser.add_argument(
        "--destino",
        choices=("interfaz", "api", "local"),
        default="local",
        help="Destino donde correr los escenarios (por defecto: local).",
    )
    parser.add_argument(
        "--dos-veces",
        action="store_true",
        help="Ejecuta dos pasadas seguidas y verifica si las firmas coinciden.",
    )
    args = parser.parse_args()

    primera = correr(args.destino)
    aprobados = imprimir(primera, args.destino)

    if args.dos_veces:
        segunda = correr(args.destino)
        firmas_1 = [r["firma"] for r in primera]
        firmas_2 = [r["firma"] for r in segunda]
        iguales = firmas_1 == firmas_2
        print(
            "Reproducibilidad (--dos-veces): "
            + ("COINCIDEN" if iguales else "DIFIEREN")
        )
        if not iguales:
            for r1, r2 in zip(primera, segunda):
                if r1["firma"] != r2["firma"]:
                    print(f"  - {r1['id']}: {r1['firma']} != {r2['firma']}")
            return 1

    return 0 if aprobados == len(primera) else 1


if __name__ == "__main__":
    raise SystemExit(main())