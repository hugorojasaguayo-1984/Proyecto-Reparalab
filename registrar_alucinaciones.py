"""Ejecuta las sondas de alucinación y registra resultados en docs/registro_alucinaciones.md."""

import argparse
from datetime import datetime
from pathlib import Path

from alucinaciones import SIN_INFORMACION, SONDAS
from servicio.fundamentacion import problemas_de_respaldo

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "docs" / "registro_alucinaciones.md"


def evaluar() -> tuple[list[dict], bool]:
    resultados: list[dict] = []
    hay_escape_sin_decision = False

    for sonda in SONDAS:
        problemas = problemas_de_respaldo(
            sonda["respuesta"],
            sonda["fragmentos"],
            SIN_INFORMACION,
        )
        detectada = len(problemas) > 0
        decision = str(sonda.get("decision", "")).strip()

        if detectada:
            estado = "DETECTA"
            detalle = "; ".join(f"{cod}: {det}" for cod, det in problemas)
        elif decision:
            estado = "ESCAPA*"
            detalle = decision
        else:
            estado = "ESCAPA"
            detalle = "Sin decisión documentada"
            hay_escape_sin_decision = True

        resultados.append(
            {
                "id": sonda["id"],
                "tipo": sonda["tipo"],
                "descripcion": sonda["descripcion"],
                "estado": estado,
                "detalle": detalle,
            }
        )

    return resultados, hay_escape_sin_decision


def _limpiar(texto: str) -> str:
    return texto.replace("|", "\\|").replace("\n", " ").strip()


def escribir_registro(resultados: list[dict]) -> None:
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    detectadas = sum(1 for r in resultados if r["estado"] == "DETECTA")
    escapadas_doc = sum(1 for r in resultados if r["estado"] == "ESCAPA*")
    escapadas_sin = sum(1 for r in resultados if r["estado"] == "ESCAPA")

    lineas = [
        "# Registro de detección de alucinaciones — ReparaLab",
        "",
        f"- **Fecha:** {fecha}",
        f"- **Detectadas:** {detectadas} de {len(resultados)}",
        f"- **Escapes documentados (`ESCAPA*`):** {escapadas_doc}",
        f"- **Escapes sin decisión (`ESCAPA`):** {escapadas_sin}",
        "",
        "| ID | Tipo | Descripción | Estado | Detalle / Decisión |",
        "| --- | --- | --- | --- | --- |",
    ]

    for r in resultados:
        lineas.append(
            "| "
            + " | ".join(
                [
                    _limpiar(r["id"]),
                    _limpiar(r["tipo"]),
                    _limpiar(r["descripcion"]),
                    _limpiar(r["estado"]),
                    _limpiar(r["detalle"]),
                ]
            )
            + " |"
        )

    lineas.append("")
    SALIDA.write_text("\n".join(lineas), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--escribir", action="store_true", help="Escribe docs/registro_alucinaciones.md")
    args = parser.parse_args()

    resultados, hay_escape_sin_decision = evaluar()
    for r in resultados:
        print(f"{r['estado']:7} {r['id']} ({r['tipo']}) -> {r['detalle']}")

    if args.escribir:
        escribir_registro(resultados)
        print(f"\nRegistro escrito en {SALIDA.relative_to(RAIZ)}")

    return 1 if hay_escape_sin_decision else 0


if __name__ == "__main__":
    raise SystemExit(main())