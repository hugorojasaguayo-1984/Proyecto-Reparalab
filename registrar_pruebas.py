import sys
from datetime import datetime
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso

BASE_URL = "http://127.0.0.1:8000"
SALIDA = Path("docs/registro_pruebas.md")


def verificar_cobertura() -> list[str]:
    errores = []
    validos = [c for c in CASOS if c["id"].startswith("V-")]
    invalidos = [c for c in CASOS if c["id"].startswith("I-")]
    estados_inv = {c["esperado_status"] for c in invalidos}

    if len(validos) < 3:
        errores.append(f"Se requieren al menos 3 casos válidos (V-), hay {len(validos)}.")
    if len(invalidos) < 5:
        errores.append(f"Se requieren al menos 5 casos inválidos (I-), hay {len(invalidos)}.")
    for codigo in (404, 405, 422):
        if codigo not in estados_inv:
            errores.append(f"Falta al menos un caso inválido con código HTTP {codigo}.")
    return errores


def main() -> int:
    faltantes = verificar_cobertura()
    if faltantes:
        for f in faltantes:
            print("ERROR cobertura:", f)
        return 1

    resultados = []
    try:
        with httpx2.Client(base_url=BASE_URL, timeout=45.0) as cliente:
            cliente.get("/salud").raise_for_status()
            for caso in CASOS:
                ok, detalle = ejecutar_caso(cliente, caso)
                resultados.append((caso, ok, detalle))
                marca = "PASA" if ok else "FALLA"
                print(f"{marca:5} {caso['id']}: {caso['descripcion']} ({detalle})")
    except httpx2.ConnectError:
        print(
            f"No se pudo conectar a {BASE_URL}. "
            "Enciende el servidor en otra terminal con: uvicorn servicio.main:app --reload"
        )
        return 1
    except httpx2.TimeoutException:
        print(f"Tiempo de espera agotado conectando a {BASE_URL}.")
        return 1

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    lineas = [
        "# Registro de Pruebas de API (U3.2)",
        "",
        f"- **Fecha de ejecución:** {fecha}",
        f"- **Servidor probado:** `{BASE_URL}`",
        f"- **Total de casos:** {len(resultados)}",
        "",
        "| ID | Método | Ruta | Esperado | Resultado | Detalle |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    fallos = 0
    for caso, ok, detalle in resultados:
        estado_txt = "PASA" if ok else "FALLA"
        if not ok:
            fallos += 1
        lineas.append(
            f"| {caso['id']} | {caso['metodo']} | `{caso['ruta']}` | "
            f"{caso['esperado_status']} | **{estado_txt}** | {detalle} |"
        )

    SALIDA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"\nEvidencia guardada en {SALIDA} (fallos: {fallos}).")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())