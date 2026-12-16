from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.esquemas import ErrorRespuesta

CODIGOS = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}

ERRORES = {
    404: {"model": ErrorRespuesta, "description": "Recurso o ruta no encontrada"},
    422: {"model": ErrorRespuesta, "description": "Entrada inválida"},
    500: {"model": ErrorRespuesta, "description": "Error interno del servidor"},
}


def registrar(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        campos = []
        for err in exc.errors():
            partes = [str(p) for p in err.get("loc", []) if p != "body"]
            campo = ".".join(partes) if partes else "cuerpo"
            campos.append(
                {
                    "campo": campo,
                    "motivo": err.get("msg", "Valor inválido."),
                }
            )
        return JSONResponse(
            status_code=422,
            content={
                "codigo": "validacion",
                "mensaje": "La solicitud contiene campos inválidos.",
                "campos": campos,
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        codigo = CODIGOS.get(exc.status_code, "error_http")
        mensaje = (
            exc.detail
            if isinstance(exc.detail, str) and exc.detail
            else "Error en la solicitud."
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "codigo": codigo,
                "mensaje": mensaje,
                "campos": [],
            },
        )

    @app.exception_handler(Exception)
    async def manejar_interno(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "codigo": "error_interno",
                "mensaje": "Ocurrio un error inesperado.",
                "campos": [],
            },
        )