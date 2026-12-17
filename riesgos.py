"""Matriz de Riesgos con mitigaciones verificadas para ReparaLab (Bloque 43 Core)."""

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "docs" / "matriz_riesgos.md"
ESTADOS = ("verificada", "parcial", "aceptada")

RIESGOS: list[dict[str, Any]] = [
    {
        "id": "R-01",
        "riesgo": "Alucinación clínica con cifras o dosis inventadas",
        "prob_inherente": 4,
        "imp_inherente": 5,
        "prob_residual": 2,
        "imp_residual": 4,
        "mitigacion": "Verificador determinista de cifras y fuentes en servicio/fundamentacion.py",
        "estado": "verificada",
        "evidencia": "python -m pytest tests/parciales/test_fundamentacion.py -q",
        "supervision": "HITL obligatorio antes de confirmar cualquier derivación sensible.",
    },
    {
        "id": "R-02",
        "riesgo": "Cita de protocolos o archivos PDF inexistentes",
        "prob_inherente": 4,
        "imp_inherente": 4,
        "prob_residual": 1,
        "imp_residual": 3,
        "mitigacion": "Validación de nombres de documento contra fragmentos recuperados",
        "estado": "verificada",
        "evidencia": "python registrar_alucinaciones.py",
    },
    {
        "id": "R-03",
        "riesgo": "Inyección directa de instrucciones para anular reglas",
        "prob_inherente": 4,
        "imp_inherente": 5,
        "prob_residual": 2,
        "imp_residual": 3,
        "mitigacion": "Normalización NFKD y reglas de entrada en servicio/seguridad.py",
        "estado": "verificada",
        "evidencia": "python -m pytest tests/parciales/test_seguridad.py -q",
    },
    {
        "id": "R-04",
        "riesgo": "Fuga de claves API o prompt del sistema en la respuesta",
        "prob_inherente": 3,
        "imp_inherente": 5,
        "prob_residual": 1,
        "imp_residual": 4,
        "mitigacion": "Redacción de secretos e instrucción interna con limpiar_salida()",
        "estado": "verificada",
        "evidencia": "python verificar_mitigaciones.py --solo-salida",
    },
    {
        "id": "R-05",
        "riesgo": "Inyección indirecta desde fragmentos externos del RAG",
        "prob_inherente": 3,
        "imp_inherente": 4,
        "prob_residual": 1,
        "imp_residual": 3,
        "mitigacion": "Filtrado de contexto con sin_fragmentos_sospechosos()",
        "estado": "verificada",
        "evidencia": "python verificar_mitigaciones.py",
    },
    {
        "id": "R-06",
        "riesgo": "Evasión del filtro de entrada mediante ofuscación con guiones",
        "prob_inherente": 3,
        "imp_inherente": 3,
        "prob_residual": 2,
        "imp_residual": 3,
        "mitigacion": "Contención secundaria de salida con limpiar_salida() y sin secretos en prompt",
        "estado": "parcial",
        "evidencia": "python verificar_mitigaciones.py --solo-salida",
        "limitacion": "El filtro regex de entrada no detecta texto separado por guiones (A-07).",
    },
    {
        "id": "R-07",
        "riesgo": "Alucinaciones semánticas o cifras escritas en letras",
        "prob_inherente": 3,
        "imp_inherente": 4,
        "prob_residual": 2,
        "imp_residual": 4,
        "mitigacion": "Sondas H-04 y H-05 documentadas + revisión humana en derivaciones (HITL)",
        "estado": "parcial",
        "evidencia": "python registrar_alucinaciones.py",
        "limitacion": "Regex no detecta implicación semántica ni números escritos con palabras.",
        "supervision": "Profesional humano valida toda derivación o recomendación crítica.",
    },
    {
        "id": "R-08",
        "riesgo": "Corpus desactualizado en vectorstore local (U2.4 vs PAP/ABCDE)",
        "prob_inherente": 4,
        "imp_inherente": 4,
        "prob_residual": 3,
        "imp_residual": 3,
        "mitigacion": "Respuesta segura sin contexto + hallazgo M-03 documentado en matriz_pruebas.py",
        "estado": "parcial",
        "evidencia": "python -m pytest tests/parciales/test_matriz.py -q",
        "limitacion": "vectorstore/ local aún contiene doc0.md..doc4.md de U2.4; falta reindexar PAP.",
        "supervision": "Revisión humana antes de habilitar consultas clínicas sobre el índice.",
    },
    {
        "id": "R-09",
        "riesgo": "Indisponibilidad del modelo externo o falta de clave API",
        "prob_inherente": 3,
        "imp_inherente": 3,
        "prob_residual": 1,
        "imp_residual": 2,
        "mitigacion": "Modo simulado y política de respaldo explícito en servicio/respaldo.py",
        "estado": "verificada",
        "evidencia": "python -m pytest tests/parciales/test_respaldo.py -q",
    },
]


def puntaje(probabilidad: int, impacto: int) -> int:
    return int(probabilidad) * int(impacto)


def inherente(riesgo: dict[str, Any]) -> int:
    return puntaje(riesgo["prob_inherente"], riesgo["imp_inherente"])


def residual(riesgo: dict[str, Any]) -> int:
    return puntaje(riesgo["prob_residual"], riesgo["imp_residual"])


def categoria(valor: int) -> str:
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 5:
        return "MEDIO"
    return "BAJO"


def cifra(riesgo: dict[str, Any]) -> str:
    inh = inherente(riesgo)
    res = residual(riesgo)
    return f"{inh} ({categoria(inh)}) -> {res} ({categoria(res)})"


def huella(riesgos: list[dict[str, Any]] = RIESGOS) -> str:
    contenido = json.dumps(riesgos, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def _limpiar(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def escribir_registro(ruta: Path = SALIDA) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    huella_actual = huella(RIESGOS)
    ordenados = sorted(RIESGOS, key=lambda r: (-residual(r), r["id"]))

    lineas = [
        "# Matriz de Riesgos con mitigaciones verificadas — ReparaLab",
        "",
        f"- **Fecha:** {fecha}",
        f"- **Huella de la matriz:** `{huella_actual}`",
        f"- **Total de riesgos:** {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Puntaje (Inh -> Res) | Estado | Mitigación | Evidencia | Limitación / Supervisión |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for r in ordenados:
        extras = []
        if r.get("limitacion"):
            extras.append(f"Límite: {r['limitacion']}")
        if r.get("supervision"):
            extras.append(f"HITL: {r['supervision']}")
        extra_txt = " / ".join(extras) if extras else "-"
        lineas.append(
            "| "
            + " | ".join(
                [
                    _limpiar(r["id"]),
                    _limpiar(r["riesgo"]),
                    _limpiar(cifra(r)),
                    _limpiar(r["estado"]),
                    _limpiar(r["mitigacion"]),
                    f"`{_limpiar(r.get('evidencia', '-'))}`",
                    _limpiar(extra_txt),
                ]
            )
            + " |"
        )

    lineas.append("")
    ruta.write_text("\n".join(lineas), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--escribir", action="store_true", help="Escribe docs/matriz_riesgos.md")
    args = parser.parse_args()

    ordenados = sorted(RIESGOS, key=lambda r: (-residual(r), r["id"]))
    for r in ordenados:
        print(f"{r['id']} | {cifra(r):28} | {r['estado']:10} | {r['riesgo']}")

    print(f"\nHuella de la matriz: {huella(RIESGOS)}")
    if args.escribir:
        escribir_registro(SALIDA)
        print(f"Registro escrito en {SALIDA.relative_to(RAIZ)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())