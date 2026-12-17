from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import httpx2
import casos

IMAGEN = "reparalab-api:0.2"
CONTENEDOR = "prueba-reparalab-api"
PUERTO = 8099
BASE_URL = f"http://127.0.0.1:{PUERTO}"


def _correr(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def main() -> int:
    resultados: list[tuple[str, str, bool]] = []

    existe = _correr(["docker", "image", "inspect", IMAGEN]).returncode == 0
    resultados.append(("IMG-1", f"Existe la imagen {IMAGEN}", existe))
    if not existe:
        for cod, desc, ok in resultados:
            print(f"{'PASA ' if ok else 'FALLA'} {cod}: {desc}")
        return 1

    _correr(["docker", "rm", "-f", CONTENEDOR])

    cmd_run = ["docker", "run", "-d", "--name", CONTENEDOR, "-p", f"{PUERTO}:8000"]
    if Path(".env").exists():
        cmd_run.extend(["--env-file", ".env"])
    cmd_run.append(IMAGEN)

    arranque = _correr(cmd_run)
    if arranque.returncode != 0:
        print("Error al arrancar el contenedor:", arranque.stderr)
        return 1

    try:
        salud_ok = False
        for _ in range(25):
            try:
                r = httpx2.get(f"{BASE_URL}/salud", timeout=3.0)
                if r.status_code == 200:
                    salud_ok = True
                    break
            except Exception:
                pass
            time.sleep(1.0)
        resultados.append(("IMG-2", "Responde GET /salud dentro del contenedor (HTTP 200)", salud_ok))

        uid_res = _correr(["docker", "exec", CONTENEDOR, "id", "-u"])
        usuario_ok = uid_res.returncode == 0 and uid_res.stdout.strip() != "0"
        resultados.append(("IMG-3", "Ejecuta con usuario no root (uid != 0)", usuario_ok))

        ls_res = _correr(["docker", "exec", CONTENEDOR, "ls", "-la", "/app"])
        archivos = ls_res.stdout.splitlines() if ls_res.returncode == 0 else []
        nombres = {line.split()[-1] for line in archivos if line.split()}
        sin_claves = ".env" not in nombres and ".git" not in nombres
        resultados.append(("IMG-4", "Sin .env ni .git dentro de /app en la imagen", sin_claves))

        lista_casos = getattr(casos, "VALIDEZ", []) + getattr(casos, "INVALIDAS", [])
        casos_ok = True
        with httpx2.Client(base_url=BASE_URL, timeout=45.0) as cliente:
            for c in lista_casos:
                ok, _ = casos.ejecutar_caso(cliente, c)
                if not ok:
                    casos_ok = False
                    break
        resultados.append(("IMG-5", "Casos de prueba de la API pasan contra el contenedor", casos_ok))

        healthy_ok = False
        for _ in range(45):
            st = _correr(
                ["docker", "inspect", "--format", "{{.State.Health.Status}}", CONTENEDOR]
            ).stdout.strip()
            if st == "healthy":
                healthy_ok = True
                break
            if st == "unhealthy":
                break
            time.sleep(1.0)
        resultados.append(("IMG-6", "HEALTHCHECK del contenedor alcanza estado healthy", healthy_ok))
    finally:
        _correr(["docker", "rm", "-f", CONTENEDOR])

    aprobadas = 0
    for cod, desc, ok in resultados:
        print(f"{'PASA ' if ok else 'FALLA'} {cod}: {desc}")
        if ok:
            aprobadas += 1

    print(f"\nResultado: {aprobadas} de {len(resultados)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())