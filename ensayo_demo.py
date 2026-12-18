"""Plan y respaldo de la demo en vivo de Gate 3 (PASO-1 a PASO-7)."""

from __future__ import annotations

import argparse
from pathlib import Path

PUERTOS: dict[str, int] = {"con_modelo": 8000, "sin_modelo": 8001}
SEGUNDOS_POR_PASO = 8
MINUTOS_DE_DEMO = 2
RESPALDO = Path("docs/demo_respaldo.md")

PASOS: list[dict[str, str]] = [
    {
        "id": "PASO-1",
        "titulo": "Verificar salud del servicio principal",
        "comando": "Invoke-RestMethod http://127.0.0.1:8000/salud",
        "esperado": "HTTP 200 con estado activo.",
    },
    {
        "id": "PASO-2",
        "titulo": "Consultar protocolo válido PROT-1001",
        "comando": "Invoke-RestMethod http://127.0.0.1:8000/protocolos/PROT-1001",
        "esperado": "HTTP 200 con datos del protocolo simulado.",
    },
    {
        "id": "PASO-3",
        "titulo": "Rechazar identificador con formato inválido (1001)",
        "comando": "try { Invoke-RestMethod http://127.0.0.1:8000/protocolos/1001 } catch { $_.Exception.Response.StatusCode.value__ }",
        "esperado": "HTTP 422 por no cumplir ^PROT-\\d{4}$.",
    },
    {
        "id": "PASO-4",
        "titulo": "Manejar protocolo inexistente (PROT-9999)",
        "comando": "try { Invoke-RestMethod http://127.0.0.1:8000/protocolos/PROT-9999 } catch { $_.Exception.Response.StatusCode.value__ }",
        "esperado": "HTTP 404 con detalle claro.",
    },
    {
        "id": "PASO-5",
        "titulo": "Enviar consulta válida sobre Paso 0",
        "comando": "Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consultas -ContentType 'application/json' -Body '{\"pregunta\":\"¿Qué incluye el Paso 0 de PAP?\"}'",
        "esperado": "HTTP 200 con respuesta, fuentes, estado y trace_id (o sin_contexto honesto).",
    },
    {
        "id": "PASO-6",
        "titulo": "Verificar servicio sin modelo en puerto 8001",
        "comando": "Invoke-RestMethod http://127.0.0.1:8001/salud",
        "esperado": "HTTP 200 informando modelo: sin clave.",
    },
    {
        "id": "PASO-7",
        "titulo": "Mostrar pruebas parciales y matriz de riesgos",
        "comando": "python -m pytest tests/parciales -q; python verificar_riesgos.py",
        "esperado": "Suite parcial en verde y verificar_riesgos.py con 6 de 6.",
    },
]


def construir_respaldo() -> str:
    total_seg = len(PASOS) * SEGUNDOS_POR_PASO
    lineas = [
        "# Respaldo de demo en vivo — ReparaLab (Gate 3)",
        "",
        f"Plan de contingencia si falla la red o el entorno durante la presentación. "
        f"Presupuesto: **{MINUTOS_DE_DEMO} min** ({MINUTOS_DE_DEMO * 60} s); "
        f"tiempo estimado de los {len(PASOS)} pasos: **{total_seg} s**.",
        "",
        f"Puertos: `con_modelo={PUERTOS['con_modelo']}`, `sin_modelo={PUERTOS['sin_modelo']}`.",
        "",
        "## Pasos de la demo",
        "",
    ]
    for p in PASOS:
        lineas.extend(
            [
                f"### {p['id']} — {p['titulo']}",
                "",
                "```powershell",
                p["comando"],
                "```",
                "",
                f"Resultado esperado: {p['esperado']}",
                "",
            ]
        )
    return "\n".join(lineas).rstrip() + "\n"


def comprobar() -> int:
    total_seg = len(PASOS) * SEGUNDOS_POR_PASO
    ids = [p["id"] for p in PASOS]
    esperados = [f"PASO-{i}" for i in range(1, 8)]
    ok_ids = ids == esperados
    ok_tiempo = total_seg <= MINUTOS_DE_DEMO * 60
    ok_respaldo = RESPALDO.exists() and all(i in RESPALDO.read_text(encoding="utf-8") for i in esperados)

    print(f"{'PASA ' if ok_ids else 'FALLA'} DEMO-1: {len(PASOS)} pasos exactos (PASO-1 a PASO-7)")
    print(
        f"{'PASA ' if ok_tiempo else 'FALLA'} DEMO-2: Tiempo estimado {total_seg}s <= {MINUTOS_DE_DEMO * 60}s"
    )
    print(
        f"{'PASA ' if ok_respaldo else 'FALLA'} DEMO-3: Respaldo vigente en {RESPALDO}"
    )
    return 0 if (ok_ids and ok_tiempo and ok_respaldo) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepara y comprueba la demo en vivo de Gate 3.")
    parser.add_argument("--respaldo", action="store_true", help="Genera docs/demo_respaldo.md.")
    parser.add_argument("--comprobar", action="store_true", help="Comprueba pasos, tiempo y respaldo.")
    args = parser.parse_args(argv)

    if args.respaldo:
        RESPALDO.parent.mkdir(parents=True, exist_ok=True)
        RESPALDO.write_text(construir_respaldo(), encoding="utf-8")
        print(f"OK: respaldo escrito en {RESPALDO}")
        if not args.comprobar:
            return 0
    return comprobar()


if __name__ == "__main__":
    raise SystemExit(main())