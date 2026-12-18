"""Prueba en frío: clona el repo en un directorio temporal y verifica arranque real (FRIO-1 a FRIO-5)."""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(".").resolve()
ARCHIVOS_BASE = [
    "README.md",
    "requirements.txt",
    "requirements-dev.txt",
    ".env.example",
    "Dockerfile",
    "compose.yaml",
]


def imprimir(codigo: str, ok: bool, detalle: str) -> bool:
    etiqueta = "PASA " if ok else "FALLA"
    print(f"{etiqueta} {codigo}: {detalle}")
    return ok


def puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def peticion_json(url: str, payload: dict | None = None, timeout: float = 25.0) -> tuple[int, dict]:
    datos = None
    headers = {"Connection": "close"}
    metodo = "GET"
    if payload is not None:
        datos = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        metodo = "POST"
    req = urllib.request.Request(url, data=datos, headers=headers, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            cuerpo = resp.read().decode("utf-8")
            return resp.status, json.loads(cuerpo)
    except urllib.error.HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="ignore")
        try:
            data = json.loads(cuerpo) if cuerpo else {}
        except json.JSONDecodeError:
            data = {"raw": cuerpo[:120]}
        return exc.code, data


def esperar_salud(base_url: str, intentos: int = 30) -> tuple[bool, dict]:
    for _ in range(intentos):
        try:
            codigo, cuerpo = peticion_json(f"{base_url}/salud", timeout=2.0)
            if codigo == 200:
                return True, cuerpo
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            time.sleep(0.5)
    return False, {}


def main() -> int:
    tmp_dir = Path(tempfile.mkdtemp(prefix="reparalab_frio_"))
    clon = tmp_dir / "repo"
    servidor: subprocess.Popen[str] | None = None
    resultados: list[bool] = []

    try:
        # FRIO-1: Clonar repo limpio
        proc_clone = subprocess.run(
            ["git", "clone", "--no-hardlinks", str(RAIZ), str(clon)],
            capture_output=True,
            text=True,
        )
        ok_frio1 = proc_clone.returncode == 0 and (clon / "README.md").exists()
        resultados.append(
            imprimir(
                "FRIO-1",
                ok_frio1,
                "Clon limpio creado con README.md"
                if ok_frio1
                else f"No se pudo clonar el repo: {proc_clone.stderr.strip()[:120]}",
            )
        )
        if not ok_frio1:
            return 1

        # FRIO-2: Archivos base presentes y sin .env ni .venv versionados
        faltantes = [a for a in ARCHIVOS_BASE if not (clon / a).exists()]
        prohibidos = [p for p in (".env", ".venv") if (clon / p).exists()]
        ok_frio2 = not faltantes and not prohibidos
        if ok_frio2:
            detalle2 = f"{len(ARCHIVOS_BASE)} archivos base presentes; sin .env ni .venv en el clon"
        else:
            partes = []
            if faltantes:
                partes.append(f"faltan={faltantes}")
            if prohibidos:
                partes.append(f"no deben estar={prohibidos}")
            detalle2 = "; ".join(partes)
        resultados.append(imprimir("FRIO-2", ok_frio2, detalle2))

        # FRIO-3: Ejecutar pruebas parciales en el clon limpio
        proc_test = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/parciales", "-q"],
            cwd=str(clon),
            capture_output=True,
            text=True,
        )
        ultima = (
            proc_test.stdout.strip().splitlines()[-1]
            if proc_test.stdout.strip()
            else "sin salida"
        )
        resultados.append(
            imprimir(
                "FRIO-3",
                proc_test.returncode == 0,
                f"pytest en clon limpio: {ultima}",
            )
        )

        # FRIO-4: Levantar uvicorn en puerto libre y comprobar /salud
        puerto = puerto_libre()
        base_url = f"http://127.0.0.1:{puerto}"
        env = os.environ.copy()
        env["GEMINI_API_KEY"] = ""
        env["ENTORNO"] = "desarrollo"
        env["MODELO"] = "simulado"
        env["PERMITIR_RESPALDO"] = "0"

        servidor = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "servicio.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(puerto),
            ],
            cwd=str(clon),
            env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            text=True,
        )
        salud_ok, salud_json = esperar_salud(base_url)
        resultados.append(
            imprimir(
                "FRIO-4",
                salud_ok and salud_json.get("estado") == "activo",
                f"GET /salud respondió {salud_json}"
                if salud_ok
                else "El servidor uvicorn no respondió /salud a tiempo",
            )
        )

        # FRIO-5: Probar endpoints offline (/protocolos) y validar POST /consultas sin clave
        if salud_ok:
            try:
                cod_ok, _ = peticion_json(f"{base_url}/protocolos/PROT-1001")
                cod_422, _ = peticion_json(f"{base_url}/protocolos/1001")
                cod_c, _ = peticion_json(
                    f"{base_url}/consultas",
                    payload={"pregunta": "¿Qué incluye el Paso 0 de PAP?"},
                )
                ok_frio5 = cod_ok == 200 and cod_422 == 422 and cod_c in (200, 500, 503)
                detalle5 = (
                    f"/protocolos/PROT-1001={cod_ok}, "
                    f"/protocolos/1001={cod_422}, "
                    f"/consultas sin clave={cod_c}"
                )
            except Exception as exc:
                ok_frio5 = False
                detalle5 = f"Error consultando la API: {exc}"
        else:
            ok_frio5 = False
            detalle5 = "Omitido porque /salud no respondió"
        resultados.append(imprimir("FRIO-5", ok_frio5, detalle5))

    finally:
        if servidor is not None and servidor.poll() is None:
            servidor.terminate()
            try:
                servidor.wait(timeout=5)
            except subprocess.TimeoutExpired:
                servidor.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    aprobadas = sum(resultados)
    print(f"\nResultado: {aprobadas} de {len(resultados)} comprobaciones aprobadas.")
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())