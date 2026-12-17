from __future__ import annotations

import json
import subprocess
import sys

import httpx2
import casos

API_URL = "http://127.0.0.1:8000"
INTERFAZ_URL = "http://127.0.0.1:8080"


def _correr(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def _servicios_sanos() -> bool:
    res = _correr(["docker", "compose", "ps", "--format", "json"])
    if res.returncode != 0 or not res.stdout.strip():
        return False
    filas = []
    texto = res.stdout.strip()
    if texto.startswith("["):
        filas = json.loads(texto)
    else:
        for linea in texto.splitlines():
            if linea.strip():
                filas.append(json.loads(linea))
    estados = {f.get("Service"): str(f.get("Health", "")).lower() for f in filas}
    return estados.get("api") == "healthy" and estados.get("interfaz") == "healthy"


def main() -> int:
    stk1 = _correr(["docker", "compose", "config", "--quiet"]).returncode == 0
    stk2 = False
    stk3 = False
    stk4 = False
    stk5 = False
    stk6 = False
    stk7 = False

    if stk1:
        try:
            up = _correr(["docker", "compose", "up", "-d", "--build", "--wait"])
            stk2 = up.returncode == 0
            if not stk2:
                print("Error al levantar el stack:", up.stderr)

            if stk2:
                stk3 = _servicios_sanos()

                try:
                    r_api = httpx2.get(f"{API_URL}/salud", timeout=5.0)
                    stk4 = r_api.status_code == 200 and r_api.json().get("estado") == "activo"
                except Exception:
                    stk4 = False

                try:
                    r_int = httpx2.get(f"{INTERFAZ_URL}/salud", timeout=5.0)
                    stk5 = r_int.status_code == 200 and r_int.json().get("api_disponible") is True
                except Exception:
                    stk5 = False

                lista_casos = getattr(casos, "VALIDEZ", []) + getattr(casos, "INVALIDAS", [])
                stk6 = True
                with httpx2.Client(base_url=API_URL, timeout=45.0) as cliente:
                    for c in lista_casos:
                        ok, _ = casos.ejecutar_caso(cliente, c)
                        if not ok:
                            stk6 = False
                            break
        finally:
            down = _correr(["docker", "compose", "down", "--remove-orphans"])
            stk7 = down.returncode == 0

    comprobaciones = [
        ("STK-1", "compose.yaml válido (docker compose config --quiet)", stk1),
        ("STK-2", "Stack levantado y listo (docker compose up -d --build --wait)", stk2),
        ("STK-3", "Servicios api e interfaz reportan estado healthy", stk3),
        ("STK-4", "API responde GET /salud con estado activo en puerto 8000", stk4),
        ("STK-5", "Interfaz en puerto 8080 se comunica con la API interna", stk5),
        ("STK-6", "Todos los casos de prueba pasan contra la API del stack", stk6),
        ("STK-7", "Bajada limpia del stack (docker compose down --remove-orphans)", stk7),
    ]

    aprobadas = 0
    for cod, desc, ok in comprobaciones:
        print(f"{'PASA ' if ok else 'FALLA'} {cod}: {desc}")
        if ok:
            aprobadas += 1

    print(f"\nResultado: {aprobadas} de {len(comprobaciones)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())