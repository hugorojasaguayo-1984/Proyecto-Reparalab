from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")

app = FastAPI(
    title="Interfaz ReparaLab — Orientación y Derivación Simulada",
    version="0.1.0",
)


def _api_responde() -> bool:
    try:
        with urllib.request.urlopen(f"{API_URL}/salud", timeout=3) as resp:
            return resp.status == 200
    except Exception:
        return False


@app.get("/", response_class=HTMLResponse)
def inicio() -> str:
    return """<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>ReparaLab — Interfaz</title></head>
<body>
  <h1>ReparaLab — Orientación y Derivación Simulada</h1>
  <p>Interfaz conectada a la API interna.</p>
  <form action="/preguntar" method="get">
    <input type="text" name="q" placeholder="Escribe tu consulta" size="50" required>
    <button type="submit">Consultar</button>
  </form>
</body>
</html>"""


@app.get("/salud")
def salud() -> dict[str, object]:
    return {
        "estado": "activo",
        "api_url": API_URL,
        "api_disponible": _api_responde(),
    }


@app.get("/preguntar")
def preguntar(
    q: str = Query(..., min_length=3, max_length=500, description="Consulta a enviar a la API."),
) -> dict[str, object]:
    datos = json.dumps({"pregunta": q}).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}/consultas",
        data=datos,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalle = exc.read().decode("utf-8", errors="ignore")
        return {"estado": "error_api", "status_code": exc.code, "detalle": detalle}
    except Exception as exc:
        return {"estado": "api_no_disponible", "detalle": str(exc)}