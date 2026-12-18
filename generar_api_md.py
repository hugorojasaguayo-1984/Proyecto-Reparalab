"""Genera docs/api.md desde OpenAPI y ejemplos reales de ejemplos_api.py."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS
from servicio.main import app

SALIDA = Path("docs/api.md")
PATRON_TRACE = re.compile(r"tr-[0-9a-f]{12}")


def normalizar_json(dato: Any) -> Any:
    """Reemplaza valores dinámicos como trace_id para una documentación estable."""
    if isinstance(dato, dict):
        return {k: normalizar_json(v) for k, v in dato.items()}
    if isinstance(dato, list):
        return [normalizar_json(v) for v in dato]
    if isinstance(dato, str):
        return PATRON_TRACE.sub("tr-<trace_id>", dato)
    return dato


def ejecutar_ejemplo(cliente: TestClient, ejemplo: dict[str, Any]) -> dict[str, Any]:
    metodo = ejemplo["metodo"].upper()
    ruta = ejemplo["ruta"]
    cuerpo = ejemplo.get("cuerpo")
    if metodo == "GET":
        resp = cliente.get(ruta)
    elif metodo == "POST":
        resp = cliente.post(ruta, json=cuerpo)
    else:
        raise ValueError(f"Método no soportado: {metodo}")

    try:
        datos = normalizar_json(resp.json())
    except ValueError:
        datos = {"raw": resp.text[:200]}

    return {
        "id": ejemplo["id"],
        "metodo": metodo,
        "ruta": ruta,
        "descripcion": ejemplo["descripcion"],
        "cuerpo": cuerpo,
        "estado_esperado": ejemplo["estado_esperado"],
        "estado_real": resp.status_code,
        "respuesta": datos,
    }


def extraer_rutas_openapi() -> list[tuple[str, str, str]]:
    esquema = app.openapi()
    filas: list[tuple[str, str, str]] = []
    for ruta, metodos in sorted(esquema.get("paths", {}).items()):
        for metodo, info in sorted(metodos.items()):
            resumen = info.get("summary") or info.get("operationId") or ""
            filas.append((metodo.upper(), ruta, resumen))
    return filas


def construir_markdown(
    rutas: list[tuple[str, str, str]],
    resultados: list[dict[str, Any]],
) -> str:
    base_huella = json.dumps(
        {"rutas": rutas, "resultados": resultados},
        sort_keys=True,
        ensure_ascii=False,
    )
    huella = hashlib.sha256(base_huella.encode("utf-8")).hexdigest()[:12]

    lineas = [
        "# Documentación de endpoints — ReparaLab (UNIÓN / PAP Offline)",
        "",
        "Documento generado automáticamente por `generar_api_md.py` a partir del esquema OpenAPI y ejecuciones reales con `TestClient`. Los identificadores dinámicos `trace_id` se normalizan como `tr-<trace_id>`.",
        "",
        f"Huella: `{huella}`",
        "",
        "## Resumen de endpoints",
        "",
        "| Método | Ruta | Resumen |",
        "| --- | --- | --- |",
    ]
    for metodo, ruta, resumen in rutas:
        lineas.append(f"| `{metodo}` | `{ruta}` | {resumen} |")

    lineas.extend(["", "## Ejemplos ejecutados", ""])
    for item in resultados:
        estado_ok = "OK" if item["estado_real"] == item["estado_esperado"] else "REVISAR"
        lineas.append(
            f"### {item['id']} — `{item['metodo']} {item['ruta']}` ({item['estado_real']} · {estado_ok})"
        )
        lineas.append("")
        lineas.append(item["descripcion"])
        lineas.append("")
        if item["cuerpo"] is not None:
            lineas.append("Cuerpo enviado:")
            lineas.append("")
            lineas.append("```json")
            lineas.append(json.dumps(item["cuerpo"], indent=2, ensure_ascii=False))
            lineas.append("```")
            lineas.append("")
        lineas.append("Respuesta obtenida:")
        lineas.append("")
        lineas.append("```json")
        lineas.append(json.dumps(item["respuesta"], indent=2, ensure_ascii=False))
        lineas.append("```")
        lineas.append("")

    return "\n".join(lineas).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Genera o comprueba docs/api.md contra la API real."
    )
    parser.add_argument(
        "--comprobar",
        action="store_true",
        help="No escribe el archivo; comprueba que docs/api.md esté vigente.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=SALIDA,
        help="Ruta del archivo Markdown de salida.",
    )
    args = parser.parse_args(argv)

    rutas = extraer_rutas_openapi()
    with TestClient(app, raise_server_exceptions=False) as cliente:
        resultados = [ejecutar_ejemplo(cliente, ej) for ej in EJEMPLOS]

    contenido = construir_markdown(rutas, resultados)
    if args.comprobar:
        if not args.salida.exists():
            print(f"FALLA: No existe {args.salida}")
            return 1
        actual = args.salida.read_text(encoding="utf-8")
        if actual != contenido:
            print(f"FALLA: {args.salida} está desactualizado respecto a la API real.")
            return 1
        print(f"PASA: {args.salida} coincide con la API real ({len(resultados)} ejemplos).")
        return 0

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(contenido, encoding="utf-8")
    print(f"OK: {args.salida} generado con {len(rutas)} rutas y {len(resultados)} ejemplos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())