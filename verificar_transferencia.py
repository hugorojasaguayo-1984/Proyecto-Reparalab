"""Verifica la integridad de la prueba de transferencia (reglas TRA-1 a TRA-6)."""

from __future__ import annotations

from pathlib import Path

import transferencia as tr
from registrar_transferencia import SALIDA, calcular_huella


def imprimir(codigo: str, ok: bool, detalle: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {detalle}")
    return ok


def main() -> int:
    # TRA-1: Lector y meta definidos
    ok1 = bool(str(tr.LECTOR).strip()) and isinstance(tr.META, int) and tr.META > 0

    # TRA-2: Al menos 2 pasadas con IDs únicos y campos obligatorios
    campos = {"id", "fecha", "minutos", "estado", "causa", "detalle", "accion"}
    ids = [p.get("id") for p in tr.PASADAS]
    ok2 = (
        len(tr.PASADAS) >= 2
        and len(ids) == len(set(ids))
        and all(campos.issubset(p.keys()) for p in tr.PASADAS)
    )

    # TRA-3: Estados y causas dentro de los catálogos válidos
    ok3 = all(
        p.get("estado") in tr.ESTADOS and p.get("causa") in tr.CAUSAS
        for p in tr.PASADAS
    )

    # TRA-4: La última pasada está superada y cumple la meta de tiempo
    ultima = tr.PASADAS[-1] if tr.PASADAS else {}
    ok4 = (
        ultima.get("estado") == "superada"
        and isinstance(ultima.get("minutos"), int)
        and 0 < ultima["minutos"] <= tr.META
    )

    # TRA-5: Observaciones registradas
    ok5 = len(tr.OBSERVACIONES) >= 2 and all(str(o).strip() for o in tr.OBSERVACIONES)

    # TRA-6: docs/prueba_transferencia.md existe y tiene la huella vigente
    huella = calcular_huella()
    ok6 = SALIDA.exists() and f"`{huella}`" in SALIDA.read_text(encoding="utf-8")

    checks = [
        imprimir("TRA-1", ok1, f"Lector definido y meta={tr.META} min"),
        imprimir("TRA-2", ok2, f"{len(tr.PASADAS)} pasadas con IDs únicos y estructura completa"),
        imprimir("TRA-3", ok3, "Todas las causas y estados pertenecen al catálogo válido"),
        imprimir(
            "TRA-4",
            ok4,
            f"Última pasada {ultima.get('id')}: {ultima.get('estado')} en {ultima.get('minutos')} min (meta {tr.META})",
        ),
        imprimir("TRA-5", ok5, f"{len(tr.OBSERVACIONES)} observaciones documentadas"),
        imprimir(
            "TRA-6",
            ok6,
            f"Registro vigente en {SALIDA} (huella {huella})"
            if ok6
            else f"{SALIDA} no existe o su huella no coincide con {huella}",
        ),
    ]
    aprobadas = sum(checks)
    print(f"\nResultado: {aprobadas} de {len(checks)} comprobaciones aprobadas.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())