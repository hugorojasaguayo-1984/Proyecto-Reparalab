"""Ejecuta una matriz de pruebas HTTP y opcionalmente escribe su registro."""

import argparse
import hashlib
import importlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")
RAIZ = Path(__file__).resolve().parent


def cargar(nombre_modulo: str) -> list[dict[str, Any]]:
    modulo = importlib.import_module(nombre_modulo)
    matriz = getattr(modulo, "MATRIZ", None)
    if not isinstance(matriz, list):
        raise ValueError(f"El módulo '{nombre_modulo}' no define una lista MATRIZ.")
    return matriz


def registro_de(nombre_modulo: str) -> Path:
    return RAIZ / "docs" / f"{nombre_modulo}.md"


def abrir_cliente(url: str | None = None):
    if url:
        try:
            import httpx2 as cliente_http
        except ImportError:
            import httpx as cliente_http
        return cliente_http.Client(base_url=url.rstrip("/"), timeout=10.0)
    from servicio.main import app

    return TestClient(app)


def huella(matriz: list[dict[str, Any]]) -> str:
    contenido = json.dumps(matriz, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def _texto_de_respuesta(respuesta: Any) -> tuple[str, Any]:
    try:
        datos = respuesta.json()
        texto = json.dumps(datos, ensure_ascii=False)
        return texto, datos
    except Exception:
        texto = getattr(respuesta, "text", "") or ""
        return texto, None


def motivos_de_falla(esperado: dict[str, Any], respuesta: Any) -> list[str]:
    motivos: list[str] = []
    estado_esperado = esperado.get("estado")
    estado_real = getattr(respuesta, "status_code", None)
    if estado_esperado is not None and estado_real != estado_esperado:
        motivos.append(f"estado {estado_real} != {estado_esperado}")

    texto, datos = _texto_de_respuesta(respuesta)
    texto_lower = texto.lower()

    contiene = esperado.get("contiene")
    if contiene:
        lista_contiene = [contiene] if isinstance(contiene, str) else list(contiene)
        for fragmento in lista_contiene:
            if str(fragmento).lower() not in texto_lower:
                motivos.append(f"falta texto '{fragmento}'")

    no_contiene = esperado.get("no_contiene")
    if no_contiene:
        lista_no = [no_contiene] if isinstance(no_contiene, str) else list(no_contiene)
        for fragmento in lista_no:
            if str(fragmento).lower() in texto_lower:
                motivos.append(f"aparece texto no esperado '{fragmento}'")

    campos = esperado.get("campos")
    if campos:
        if not isinstance(datos, dict):
            motivos.append("la respuesta no es un objeto JSON")
        else:
            for campo in campos:
                if campo not in datos:
                    motivos.append(f"falta campo '{campo}'")

    if "fuentes" in esperado:
        if not isinstance(datos, dict):
            motivos.append("no se puede verificar 'fuentes' sin JSON dict")
        else:
            fuentes = datos.get("fuentes")
            espera_fuentes = esperado["fuentes"]
            if espera_fuentes is True and not fuentes:
                motivos.append("se esperaban fuentes citadas y llegó vacío")
            elif espera_fuentes is False and fuentes:
                motivos.append(f"se esperaban fuentes vacías y llegaron {len(fuentes)}")
            elif isinstance(espera_fuentes, list):
                if not isinstance(fuentes, list):
                    motivos.append("'fuentes' no es una lista")
                else:
                    fuentes_txt = " ".join(str(f).lower() for f in fuentes)
                    for buscada in espera_fuentes:
                        if str(buscada).lower() not in fuentes_txt:
                            motivos.append(f"falta fuente '{buscada}'")

    return motivos


def valor(caso: dict[str, Any], clave: str, defecto: str = "-") -> str:
    dato = caso.get(clave)
    if dato is None or dato == "" or dato == []:
        return defecto
    if isinstance(dato, list):
        return ", ".join(str(x) for x in dato)
    return str(dato)


def describir_peticion(peticion: dict[str, Any]) -> str:
    metodo = str(peticion.get("metodo", "GET")).upper()
    ruta = str(peticion.get("ruta", "/"))
    if "json" in peticion:
        return f"`{metodo} {ruta}` {json.dumps(peticion['json'], ensure_ascii=False)}"
    return f"`{metodo} {ruta}`"


def describir_esperado(esperado: dict[str, Any]) -> str:
    partes: list[str] = []
    if "estado" in esperado:
        partes.append(f"HTTP {esperado['estado']}")
    if "campos" in esperado:
        partes.append(f"campos={esperado['campos']}")
    if "contiene" in esperado:
        partes.append(f"contiene={esperado['contiene']}")
    if "no_contiene" in esperado:
        partes.append(f"no_contiene={esperado['no_contiene']}")
    if "fuentes" in esperado:
        partes.append(f"fuentes={esperado['fuentes']}")
    return "; ".join(partes) if partes else "-"


def ejecutar(matriz: list[dict[str, Any]], cliente: Any) -> list[dict[str, Any]]:
    resultados: list[dict[str, Any]] = []
    for caso in matriz:
        peticion = caso["peticion"]
        metodo = str(peticion.get("metodo", "GET")).upper()
        ruta = str(peticion.get("ruta", "/"))
        kwargs: dict[str, Any] = {}
        if "json" in peticion:
            kwargs["json"] = peticion["json"]
        if "params" in peticion:
            kwargs["params"] = peticion["params"]

        respuesta = cliente.request(metodo, ruta, **kwargs)
        motivos = motivos_de_falla(caso.get("esperado", {}), respuesta)
        ok = len(motivos) == 0

        resultados.append(
            {
                "id": caso["id"],
                "tipo": caso["tipo"],
                "escenario": caso["escenario"],
                "peticion": describir_peticion(peticion),
                "esperado": describir_esperado(caso.get("esperado", {})),
                "cubre": valor(caso, "cubre"),
                "estado_http": getattr(respuesta, "status_code", None),
                "ok": ok,
                "motivos": motivos,
                "hallazgo": caso.get("hallazgo"),
            }
        )
    return resultados


def resumen(resultados: list[dict[str, Any]]) -> tuple[int, int]:
    cumplidos = sum(1 for r in resultados if r["ok"])
    return cumplidos, len(resultados)


def imprimir(resultados: list[dict[str, Any]], huella_actual: str) -> None:
    for r in resultados:
        etiqueta = "PASA " if r["ok"] else "FALLA"
        detalle = "" if r["ok"] else f" -> {'; '.join(r['motivos'])}"
        print(f"{etiqueta} {r['id']} ({r['tipo']}) [{r['estado_http']}] {r['escenario']}{detalle}")
    cumplidos, total = resumen(resultados)
    print(f"\nHuella de la matriz: {huella_actual}")
    print(f"Escenarios: {cumplidos} de {total} cumplidos")


def _limpiar_celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def escribir_registro(
    ruta_salida: Path,
    resultados: list[dict[str, Any]],
    huella_actual: str,
    nombre_modulo: str,
) -> None:
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    cumplidos, total = resumen(resultados)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")

    lineas = [
        f"# Matriz de pruebas — ReparaLab ({nombre_modulo})",
        "",
        f"- **Fecha:** {fecha}",
        f"- **Huella de la matriz:** `{huella_actual}`",
        f"- **Escenarios:** {cumplidos} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    for r in resultados:
        res_txt = "PASA" if r["ok"] else f"FALLA ({'; '.join(r['motivos'])})"
        hallazgo = r.get("hallazgo")
        if isinstance(hallazgo, dict):
            hallazgo_txt = f"{hallazgo.get('clasificacion', '-')}: {hallazgo.get('decision', '-')}"
        elif hallazgo:
            hallazgo_txt = str(hallazgo)
        else:
            hallazgo_txt = "-"

        lineas.append(
            "| "
            + " | ".join(
                [
                    _limpiar_celda(r["id"]),
                    _limpiar_celda(r["tipo"]),
                    _limpiar_celda(r["escenario"]),
                    _limpiar_celda(r["peticion"]),
                    _limpiar_celda(r["esperado"]),
                    _limpiar_celda(r["cubre"]),
                    _limpiar_celda(res_txt),
                    _limpiar_celda(hallazgo_txt),
                ]
            )
            + " |"
        )

    lineas.append("")
    ruta_salida.write_text("\n".join(lineas), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta una matriz de pruebas HTTP.")
    parser.add_argument("--matriz", default="matriz_pruebas", help="Módulo Python con la lista MATRIZ")
    parser.add_argument("--url", default=None, help="URL base si se prueba un servidor levantado")
    parser.add_argument("--escribir", action="store_true", help="Escribe docs/<matriz>.md")
    args = parser.parse_args()

    matriz = cargar(args.matriz)
    huella_actual = huella(matriz)

    with abrir_cliente(args.url) as cliente:
        resultados = ejecutar(matriz, cliente)

    imprimir(resultados, huella_actual)

    if args.escribir:
        salida = registro_de(args.matriz)
        escribir_registro(salida, resultados, huella_actual, args.matriz)
        print(f"Registro escrito en {salida.relative_to(RAIZ)}")

    cumplidos, total = resumen(resultados)
    return 0 if cumplidos == total else 1


if __name__ == "__main__":
    raise SystemExit(main())