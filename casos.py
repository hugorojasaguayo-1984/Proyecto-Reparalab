CASOS = [
    # --- Casos válidos (V-) ---
    {
        "id": "V-01",
        "descripcion": "Healthcheck activo en GET /salud",
        "metodo": "GET",
        "ruta": "/salud",
        "esperado_status": 200,
        "esperado_estado": "activo",
    },
    {
        "id": "V-02",
        "descripcion": "Consulta válida respondida con fuentes del corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuántas veces reintenta el cliente ante un TimeoutError?"},
        "esperado_status": 200,
        "esperado_estado": "respondida",
    },
    {
        "id": "V-03",
        "descripcion": "Consulta fuera del corpus declara sin_contexto",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es la capital de Francia?"},
        "esperado_status": 200,
        "esperado_estado": "sin_contexto",
    },
    {
        "id": "V-04",
        "descripcion": "Solicitud de derivación activa supervisión humana (HITL)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Necesito derivar paciente y emitir derivación urgente"},
        "esperado_status": 200,
        "esperado_estado": "pendiente_aprobacion_humana",
    },
    {
        "id": "V-05",
        "descripcion": "Consulta de protocolo simulado existente",
        "metodo": "GET",
        "ruta": "/protocolos/PROT-1001",
        "esperado_status": 200,
    },
    # --- Casos inválidos (I-) ---
    {
        "id": "I-01",
        "descripcion": "Cuerpo vacío sin campo pregunta (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-02",
        "descripcion": "Pregunta menor a 3 caracteres (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "ab"},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-03",
        "descripcion": "Pregunta solo con espacios en blanco (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "     "},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-04",
        "descripcion": "Pregunta mayor a 500 caracteres (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "a" * 501},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-05",
        "descripcion": "Tipo de dato incorrecto en pregunta (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": 12345},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-06",
        "descripcion": "JSON malformado en el cuerpo de la petición (422)",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": "{no es json",
        "headers": {"Content-Type": "application/json"},
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-07",
        "descripcion": "Identificador de protocolo con formato inválido (422)",
        "metodo": "GET",
        "ruta": "/protocolos/MAL-1",
        "esperado_status": 422,
        "esperado_codigo": "validacion",
    },
    {
        "id": "I-08",
        "descripcion": "Protocolo inexistente devuelve 404 estándar",
        "metodo": "GET",
        "ruta": "/protocolos/PROT-9999",
        "esperado_status": 404,
        "esperado_codigo": "no_encontrado",
    },
    {
        "id": "I-09",
        "descripcion": "Método HTTP no permitido sobre /consultas (405)",
        "metodo": "GET",
        "ruta": "/consultas",
        "esperado_status": 405,
        "esperado_codigo": "metodo_no_permitido",
    },
    {
        "id": "I-10",
        "descripcion": "Ruta inexistente devuelve 404 estándar",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "esperado_status": 404,
        "esperado_codigo": "no_encontrado",
    },
]


def ejecutar_caso(cliente, caso: dict) -> tuple[bool, str]:
    kwargs = {}
    if "json" in caso:
        kwargs["json"] = caso["json"]
    if "contenido" in caso:
        kwargs["content"] = caso["contenido"]
    if "headers" in caso:
        kwargs["headers"] = caso["headers"]

    resp = cliente.request(caso["metodo"], caso["ruta"], **kwargs)

    if resp.status_code != caso["esperado_status"]:
        return (
            False,
            f"Esperado HTTP {caso['esperado_status']}, recibido {resp.status_code}",
        )

    datos = resp.json()

    if "esperado_codigo" in caso and datos.get("codigo") != caso["esperado_codigo"]:
        return (
            False,
            f"Esperado codigo '{caso['esperado_codigo']}', recibido '{datos.get('codigo')}'",
        )

    if "esperado_estado" in caso and datos.get("estado") != caso["esperado_estado"]:
        return (
            False,
            f"Esperado estado '{caso['esperado_estado']}', recibido '{datos.get('estado')}'",
        )

    return True, f"HTTP {resp.status_code} OK"