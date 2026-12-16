from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Pregunta clínica o administrativa sobre protocolos simulados de ReparaLab.",
        examples=["¿Cuál es el criterio de derivación en el protocolo simulado PROT-1001?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        ...,
        description="Respuesta generada por el sistema o declaración segura sin contexto.",
    )
    fuentes: list[str] = Field(
        default_factory=list,
        description="Lista de archivos de protocolos simulados utilizados como respaldo.",
    )
    estado: str = Field(
        ...,
        description="Estado de la atención: respondida, sin_contexto, pendiente_aprobacion_humana o bloqueada_inyeccion.",
    )
    trace_id: str = Field(
        ...,
        description="Identificador único de trazabilidad sin datos personales (RNF-02).",
    )


class EstadoProtocolo(BaseModel):
    protocolo_id: str = Field(
        ...,
        description="Identificador normalizado del protocolo simulado (formato PROT-XXXX).",
    )
    titulo: str = Field(
        ...,
        description="Nombre descriptivo del protocolo simulado.",
    )
    categoria: str = Field(
        ...,
        description="Área operativa o clínica simulada a la que pertenece el protocolo.",
    )
    vigente: bool = Field(
        ...,
        description="Indica si el protocolo simulado se encuentra activo para consulta.",
    )


class CampoInvalido(BaseModel):
    campo: str = Field(
        ...,
        description="Ruta del campo que incumplió la validación.",
    )
    motivo: str = Field(
        ...,
        description="Descripción clara del error de validación.",
    )


class ErrorRespuesta(BaseModel):
    codigo: str = Field(
        ...,
        description="Código corto y estable del error (validacion, no_encontrado, metodo_no_permitido, error_interno).",
    )
    mensaje: str = Field(
        ...,
        description="Mensaje legible del error sin exponer trazas ni datos internos.",
    )
    campos: list[CampoInvalido] = Field(
        default_factory=list,
        description="Detalle de los campos inválidos cuando corresponde a un error 422.",
    )