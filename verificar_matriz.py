"""Verifica la integridad, trazabilidad y vigencia de la matriz de pruebas."""

import re
from pathlib import Path

from ejecutar_matriz import (
    CLASIFICACIONES,
    RAIZ,
    abrir_cliente,
    cargar,
    ejecutar,
    huella,
    registro_de,
)

TIPOS_REQUERIDOS = {"valido", "invalido", "borde"}
FICHA = RAIZ / "docs" / "ficha_diseno_funcional.md"


def leer_imprescindibles(ruta: Path) -> set[str]:
    if not ruta.exists():
        return set()
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"Imprescindible\s*:\s*(.+)", texto, flags=re.IGNORECASE)
    if not m:
        return set()
    return set(re.findall(r"(?:RF|RNF|CA)-\d+", m.group(1)))


def imprimir(codigo: str, ok: bool, mensaje: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {mensaje}")
    return ok


def main() -> int:
    matriz = cargar("matriz_pruebas")
    huella_actual = huella(matriz)
    ruta_registro = registro_de("matriz_pruebas")

    ids = [c.get("id") for c in matriz]
    tipos = {c.get("tipo") for c in matriz}
    campos_ok = all(
        all(k in c for k in ("id", "tipo", "escenario", "peticion", "esperado", "cubre"))
        for c in matriz
    )
    mat1 = (
        len(matriz) >= 4
        and TIPOS_REQUERIDOS.issubset(tipos)
        and len(ids) == len(set(ids))
        and campos_ok
    )

    mat2 = all(
        isinstance(c.get("esperado"), dict)
        and isinstance(c["esperado"].get("estado"), int)
        and 100 <= c["esperado"]["estado"] <= 599
        for c in matriz
    )

    imprescindibles = leer_imprescindibles(FICHA)
    cubiertos = {str(cod) for c in matriz for cod in c.get("cubre", [])}
    faltantes = sorted(imprescindibles - cubiertos)
    mat3 = bool(imprescindibles) and not faltantes

    if ruta_registro.exists():
        contenido_reg = ruta_registro.read_text(encoding="utf-8")
        mat4 = f"`{huella_actual}`" in contenido_reg or huella_actual in contenido_reg
    else:
        mat4 = False

    with abrir_cliente(None) as cliente:
        resultados = ejecutar(matriz, cliente)

    fallas_invalidas: list[str] = []
    errores_5xx: list[str] = []
    for r in resultados:
        if r["estado_http"] is not None and r["estado_http"] >= 500:
            errores_5xx.append(r["id"])
        if not r["ok"]:
            h = r.get("hallazgo")
            if (
                not isinstance(h, dict)
                or h.get("clasificacion") not in CLASIFICACIONES
                or h.get("clasificacion") != "limitacion"
                or len(str(h.get("decision", "")).strip()) < 20
            ):
                fallas_invalidas.append(r["id"])

    mat5 = not fallas_invalidas
    mat6 = not errores_5xx

    checks = [
        imprimir("MAT-1", mat1, f"Estructura válida ({len(matriz)} escenarios, tipos={sorted(tipos)})"),
        imprimir("MAT-2", mat2, "Todos los escenarios definen un código HTTP esperado claro"),
        imprimir(
            "MAT-3",
            mat3,
            "Trazabilidad completa de códigos imprescindibles"
            if mat3
            else f"Faltan códigos imprescindibles: {faltantes}",
        ),
        imprimir(
            "MAT-4",
            mat4,
            f"Registro vigente en docs/matriz_pruebas.md (huella {huella_actual})"
            if mat4
            else "docs/matriz_pruebas.md no existe o su huella está desactualizada",
        ),
        imprimir(
            "MAT-5",
            mat5,
            "Todas las fallas están clasificadas como 'limitacion' con decisión documentada"
            if mat5
            else f"Fallas sin clasificación válida: {fallas_invalidas}",
        ),
        imprimir(
            "MAT-6",
            mat6,
            "Sin errores de servidor (5xx)"
            if mat6
            else f"Se detectaron errores 5xx en: {errores_5xx}",
        ),
    ]

    aprobadas = sum(checks)
    print(f"\nResultado: {aprobadas} de {len(checks)} comprobaciones aprobadas.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())