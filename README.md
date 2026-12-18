# ReparaLab — UNIÓN / PAP Offline

Servicio HTTP de orientación y derivación segura con supervisión humana (HITL) sobre protocolos simulados de Primeros Auxilios Psicológicos (OMS PAP, ABCDE, Paso 0, respiración 4-2-6, anclaje 5-4-3-2-1 y tarjeta ICE). No utiliza datos reales de pacientes ni realiza diagnóstico clínico autónomo.

## Descripción

La API expone tres rutas principales en `servicio/main.py`:

- `GET /salud`: verifica el estado del servicio (`activo`), el entorno y si existe clave de modelo (`configurado` o `sin clave`).
- `POST /consultas`: recibe un JSON con la clave `pregunta` y devuelve `respuesta`, `fuentes`, `estado` y `trace_id`.
- `GET /protocolos/{protocolo_id}`: consulta un protocolo simulado (`PROT-1001`, `PROT-1002`) exigiendo el patrón estricto `^PROT-\d{4}$` (si no cumple devuelve `422`; si no existe devuelve `404`).

Ejemplo de cuerpo JSON para `POST /consultas`:

```json
{"pregunta": "¿Qué incluye el Paso 0 de PAP?"}
```

## Requisitos

- **Python 3.14** (el contenedor en `Dockerfile` usa `FROM python:3.14-slim`).
- **Docker y Docker Compose** (opcional, para ejecutar los servicios en contenedores).
- Puertos libres: **`8000`** (ejecución local o servicio principal con modelo) y **`8080`** (servicio sin modelo en `compose.yaml`).
- **Git** para clonar el repositorio y ejecutar verificaciones sobre archivos confirmados.

## Instalación

En PowerShell, desde la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

- `requirements.txt`: dependencias de ejecución de la API y el flujo RAG.
- `requirements-dev.txt`: dependencias de desarrollo y pruebas (incluye `pytest`).

## Configuración

Copia `.env.example` a `.env` antes de usar un modelo real:

```powershell
Copy-Item .env.example .env
```

Variables definidas en `.env.example`:

| Variable | Tipo | Valor por omisión | Efecto |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | `(secreto)` | vacío | Clave API del modelo generativo. Si falta, `/salud` informa `sin clave`. |
| `ENTORNO` | `(configuración)` | `desarrollo` | Nombre del entorno reportado por `GET /salud`. |
| `MODELO` | `(configuración)` | `simulado` | Define si el servicio usa respuesta simulada o el modelo real configurado. |
| `PERMITIR_RESPALDO` | `(configuración)` | `0` | Activa (`1`) o desactiva (`0`) la ruta explícita de respaldo. |

Nunca subas el archivo `.env` ni claves API al repositorio.

## Indexar protocolos simulados

Con tu `GEMINI_API_KEY` configurada en `.env`, agrega los 6 protocolos simulados de PAP/ABCDE al índice local (`vectorstore/` está ignorado en Git):

```powershell
python indexar_protocolos.py
```

## Cómo arrancar

Opción A — Sin Docker (puerto `8000`, desarrollo local):

```powershell
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

Opción B — Con Docker Compose (`8000` y `8080` definidos en `compose.yaml`):

```powershell
docker compose up --build
```

Para detener los contenedores:

```powershell
docker compose down
```

## Cómo comprobar

Verifica el estado del servicio local en el puerto `8000`:

```powershell
Invoke-RestMethod [http://127.0.0.1:8000/salud](http://127.0.0.1:8000/salud)
```

Salida esperada sin clave configurada (modo válido para pruebas offline):

```json
{"estado":"activo","entorno":"desarrollo","modelo":"sin clave"}
```

Consulta de ejemplo en `POST /consultas`:

```powershell
Invoke-RestMethod -Method Post -Uri [http://127.0.0.1:8000/consultas](http://127.0.0.1:8000/consultas) -ContentType "application/json" -Body '{"pregunta":"¿Cómo se aplica el anclaje 5-4-3-2-1?"}'
```

Consulta de un protocolo válido (`PROT-1001`):

```powershell
Invoke-RestMethod [http://127.0.0.1:8000/protocolos/PROT-1001](http://127.0.0.1:8000/protocolos/PROT-1001)
```

## Pruebas

Las pruebas parciales no requieren red ni clave API. En Windows usa siempre `python -m pytest`:

```powershell
python -m pytest tests/parciales -q
```

Verificadores automáticos principales del proyecto:

```powershell
python verificar_parciales.py
python verificar_defectos.py
python verificar_ejecucion.py
python verificar_matriz.py
python registrar_alucinaciones.py
python verificar_mitigaciones.py
python verificar_riesgos.py
python contar_friccion.py --readme README.md
python verificar_readme.py
```

## Decisiones

- **Modo simulado y respaldo explícito**: permite probar contratos HTTP, seguridad y trazabilidad sin depender de cuotas ni disponibilidad externa.
- **Validación estricta de entrada (`PROT-XXXX`)**: evita búsquedas ambiguas en `GET /protocolos/{protocolo_id}` devolviendo `422` ante formatos inválidos.
- **Supervisión humana (HITL)**: el sistema apoya orientación estructurada y derivación segura, pero nunca emite diagnóstico clínico ni reemplaza a un profesional.
- **Capas de fundamentación y seguridad**: `servicio/fundamentacion.py` y `servicio/seguridad.py` validan cifras, citas, inyecciones y fugas antes de responder.

## Limitaciones

- **Corpus local desactualizado (M-03 / R-08 ALTO)**: el `vectorstore/` local aún indexa documentos de la Unidad 2.4 (doc0.md a doc4.md), por lo que preguntas específicas sobre protocolos PAP/ABCDE pueden devolver `sin_contexto` hasta reindexar el corpus clínico simulado.
- **Sin datos reales**: todas las pruebas y protocolos son simulados (`PROT-1001`, `PROT-1002`).
- **Control semántico parcial**: cifras escritas en letras u ofuscaciones complejas siguen mitigadas parcialmente y requieren revisión humana (`docs/matriz_riesgos.md`).

## Estructura

- `servicio/`: código de la API (`servicio/main.py`, `servicio/logica.py`, `servicio/config.py`, `servicio/fundamentacion.py`, `servicio/seguridad.py`).
- `tests/parciales/`: pruebas unitarias y de contrato aisladas sin red.
- `docs/`: documentación técnica y registros (`docs/diario_de_friccion.md`, `docs/ficha_diseno_funcional.md`, `docs/matriz_pruebas.md`, `docs/registro_alucinaciones.md`, `docs/matriz_riesgos.md`).
- Raíz del repositorio: scripts de verificación (`verificar_parciales.py`, `verificar_defectos.py`, `verificar_ejecucion.py`, `verificar_matriz.py`, `verificar_mitigaciones.py`, `verificar_riesgos.py`, `verificar_readme.py`, `contar_friccion.py`).
- Configuración de ejecución: `Dockerfile`, `compose.yaml`, `.env.example`, `requirements.txt`, `requirements-dev.txt`.

## Problemas frecuentes

- **Puerto `8000` o `8080` ocupado**: detén el proceso previo o ejecuta `docker compose down` antes de volver a arrancar.
- **`pytest` no se reconoce en Windows**: activa `.venv` y usa `python -m pytest tests/parciales -q`.
- **`GET /salud` muestra `"modelo": "sin clave"`**: no es un fallo; indica que `GEMINI_API_KEY` está vacía y el servicio opera sin llamar al modelo externo.
- **Error `422` en `GET /protocolos/...`**: el identificador debe respetar el formato exacto `PROT-0000` (cuatro dígitos).
- **Error `422` en `POST /consultas`**: asegúrate de enviar el campo exacto `pregunta` en el cuerpo JSON.