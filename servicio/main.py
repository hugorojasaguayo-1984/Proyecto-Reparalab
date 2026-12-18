from pathlib import Path as FilePath
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import FileResponse

from servicio import config
from servicio.errores import ERRORES, registrar
from servicio.esquemas import Consulta, EstadoProtocolo, Respuesta
from servicio.logica import obtener_protocolo, procesar_consulta

INDEX_HTML = FilePath(__file__).resolve().parent / "static" / "index.html"

app = FastAPI(
    title="Servicio ReparaLab — Orientación y Derivación Simulada",
    description=(
        "API REST de 3 capas para orientación sobre protocolos simulados "
        "con recuperación semántica, filtro anti-inyección y supervisión humana (HITL)."
    ),
    version="0.1.0",
)

registrar(app)


@app.get("/", include_in_schema=False)
def inicio() -> FileResponse:
    return FileResponse(INDEX_HTML)


@app.get(
    "/salud",
    summary="Verificar estado del servicio",
    responses=ERRORES,
)
def salud() -> dict[str, str]:
    return {
        "estado": "activo",
        "entorno": config.entorno(),
        "modelo": "configurado" if config.modelo_configurado() else "sin clave",
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    summary="Consultar protocolos simulados",
    responses=ERRORES,
)
def consultar(consulta: Consulta) -> Respuesta:
    resultado = procesar_consulta(consulta.pregunta)
    return Respuesta(**resultado)


@app.get(
    "/protocolos/{protocolo_id}",
    response_model=EstadoProtocolo,
    summary="Consultar estado de un protocolo simulado",
    responses=ERRORES,
)
def leer_protocolo(
    protocolo_id: Annotated[
        str,
        Path(
            pattern=r"^PROT-\d{4}$",
            description="Identificador del protocolo simulado en formato PROT-XXXX.",
        ),
    ],
) -> EstadoProtocolo:
    protocolo = obtener_protocolo(protocolo_id)
    if protocolo is None:
        raise HTTPException(status_code=404, detail="Protocolo no encontrado.")
    return EstadoProtocolo(**protocolo)