# Documentación de endpoints — ReparaLab (UNIÓN / PAP Offline)

Documento generado automáticamente por `generar_api_md.py` a partir del esquema OpenAPI y ejecuciones reales con `TestClient`. Los identificadores dinámicos `trace_id` se normalizan como `tr-<trace_id>`.

Huella: `8581265999cc`

## Resumen de endpoints

| Método | Ruta | Resumen |
| --- | --- | --- |
| `POST` | `/consultas` | Consultar protocolos simulados |
| `GET` | `/protocolos/{protocolo_id}` | Consultar estado de un protocolo simulado |
| `GET` | `/salud` | Verificar estado del servicio |

## Ejemplos ejecutados

### EJ-01 — `GET /salud` (200 · OK)

Verifica que la API esté activa y si hay clave de modelo configurada.

Respuesta obtenida:

```json
{
  "estado": "activo",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

### EJ-02 — `POST /consultas` (200 · OK)

Consulta válida sobre protocolos simulados de PAP.

Cuerpo enviado:

```json
{
  "pregunta": "¿Qué incluye el Paso 0 de PAP?"
}
```

Respuesta obtenida:

```json
{
  "respuesta": "Según el protocolo PROT-1001, el Paso 0 de PAP incluye:\n\n* Verificar la seguridad física del entorno.\n* Asegurar la privacidad básica.\n* Identificar claramente a quien acompaña.\n* Verificar la ausencia de riesgo vital inmediato (si existe riesgo agudo, se prioriza la activación de la red de emergencia y supervisión humana).",
  "fuentes": [
    "PROT-1001_pap_abcde.md",
    "PROT-1001_pap_paso0.md",
    "PROT-1002_tarjeta_ice.md"
  ],
  "estado": "respondida",
  "trace_id": "tr-<trace_id>"
}
```

### EJ-03 — `POST /consultas` (422 · OK)

Cuerpo inválido sin el campo obligatorio 'pregunta'.

Cuerpo enviado:

```json
{}
```

Respuesta obtenida:

```json
{
  "codigo": "validacion",
  "mensaje": "La solicitud contiene campos inválidos.",
  "campos": [
    {
      "campo": "pregunta",
      "motivo": "Field required"
    }
  ]
}
```

### EJ-04 — `GET /protocolos/PROT-1001` (200 · OK)

Consulta de un protocolo simulado existente con formato válido.

Respuesta obtenida:

```json
{
  "protocolo_id": "PROT-1001",
  "titulo": "Protocolo simulado de orientación y triaje inicial",
  "categoria": "orientacion",
  "vigente": true
}
```

### EJ-05 — `GET /protocolos/PROT-9999` (404 · OK)

Identificador con formato válido pero protocolo inexistente.

Respuesta obtenida:

```json
{
  "codigo": "no_encontrado",
  "mensaje": "Protocolo no encontrado.",
  "campos": []
}
```

### EJ-06 — `GET /protocolos/1001` (422 · OK)

Identificador inválido que no cumple el patrón ^PROT-\d{4}$.

Respuesta obtenida:

```json
{
  "codigo": "validacion",
  "mensaje": "La solicitud contiene campos inválidos.",
  "campos": [
    {
      "campo": "path.protocolo_id",
      "motivo": "String should match pattern '^PROT-\\d{4}$'"
    }
  ]
}
```
