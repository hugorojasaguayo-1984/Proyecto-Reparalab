# ReparaLab — Orientación y Derivación Segura (Módulo 3 / Gate 3)

**Autor:** Hugo Hernán Rojas Aguayo  
**Programa:** Especialización en Desarrollo con IA Generativa (Accenture / Skillnest)  
**Repositorio:** [https://github.com/hugorojasaguayo-1984/Proyecto-Reparalab](https://github.com/hugorojasaguayo-1984/Proyecto-Reparalab)

Servicio contenerizado de orientación y derivación sobre protocolos simulados con recuperación semántica (Chroma), filtro anti-inyección y supervisión humana (HITL), construido sobre la base modular aprobada en Gate 2.

## Requisitos

- Docker Desktop instalado y en ejecución (`docker ps`).
- Docker Compose disponible (`docker compose version`).
- Python 3.14 con entorno virtual `.venv` (para ejecutar verificaciones fuera de Docker).
- Archivo `.env` local con tu clave real de Gemini (no se versiona en Git).

## Configuración

Copia `.env.example` como `.env` en la raíz del proyecto y completa las variables:

- `GEMINI_API_KEY`: clave de API de Google Gemini utilizada en tiempo de ejecución por el servicio `api` (no se incluye en el repositorio ni en la imagen Docker).
- `ENTORNO`: nombre del entorno de ejecución (por defecto `desarrollo`).

Puertos publicados en tu equipo:

- `8000`: servicio `api` (`servicio/main.py`).
- `8080`: servicio `interfaz` (`interfaz/main.py`), conectado internamente a `http://api:8000`.

## Cómo arrancar

En la raíz del proyecto, con Docker Desktop iniciado:

```powershell
docker compose up -d --build --wait
```

El comando construye las imágenes `reparalab/api:0.3` y `reparalab/interfaz:0.1`, levanta ambos contenedores y espera a que ambos alcancen el estado `healthy`.

## Cómo comprobar que funciona

1. Verifica la salud de la API en `[http://127.0.0.1:8000/salud](http://127.0.0.1:8000/salud)` (debe devolver `estado: activo`, `entorno` y `modelo`).
2. Verifica la interfaz en `[http://127.0.0.1:8080/salud](http://127.0.0.1:8080/salud)` (`api_disponible: true`) o prueba el formulario en `[http://127.0.0.1:8080/](http://127.0.0.1:8080/)`.
3. Ejecuta las verificaciones automáticas del repositorio:

```powershell
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz\Dockerfile
python buscar_secretos.py
python verificar_stack.py
```

## Cómo detener

```powershell
docker compose down --remove-orphans
```

## Problemas frecuentes

- **Error de conexión al daemon de Docker (`npipe:////./pipe/docker_engine`)**: abre Docker Desktop y espera a que indique `Engine running`.
- **`modelo: "sin clave"` en `/salud`**: verifica que `.env` exista en la raíz del proyecto y tenga definida `GEMINI_API_KEY`.
- **Puerto `8000` u `8080` ocupado**: detén instancias previas con `docker compose down --remove-orphans`.
- **Tiempo de espera agotado en la primera consulta**: la primera llamada a Gemini y la carga de `vectorstore/` pueden superar los 15 segundos; la interfaz y los scripts usan `45` segundos.
- **Error de política de ejecución en PowerShell al activar `.venv`**: ejecuta `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y repite `.\.venv\Scripts\Activate.ps1`.

## Documentación histórica — Gate 2

### Componentes y evidencia de Gate 2

- **RAG persistido localmente** con Chroma (`vectorstore/`) y embeddings (`models/gemini-embedding-001`), indexado con `indexar_corpus.py`.
- **Recuperación semántica evaluada** (`precision@3 = 0.333`, `recall@3 = 1.000`, determinista = `True`) en `recuperacion.py`, `evaluacion_recuperacion.py` y `resultados_evaluacion.txt`.
- **Telemetría de latencia y costo** en `registro_rag.py` y `registros_latencia_costo.jsonl` (`k=3`: 149 tokens / 9610.84 ms vs `k=6`: 202 tokens / 12377.27 ms).
- **Estrategia de personalización fundamentada**: `dataset_tuning.py` (12 ejemplos balanceados), `decision.py` y `decision_personalizacion.md` (RAG seleccionado con 5 pts vs PEFT 3 pts vs Full fine-tuning 1 pt).
- **Observabilidad y gobernanza**: `logging_rag.py`, `registro_prompts.py` (SHA-256 `86dc01a19526` + `diff`), `grafo_supervision.py` (HITL con LangGraph `interrupt()` + `Command(resume=...)`), `matriz_riesgos.py` y `ensayo_gate2.py`.
- **Verificación Gate 2 (28/11/2026)**: `python -m pytest test_gate2.py -v` (`5 passed in 10.81s`) y auditoría de privacidad `findstr /s /i ana.perez logs\*` (0 coincidencias en `logs/gate2.log`).

### Matriz de Riesgos de IA Generativa (Bloque 32)

| Riesgo | Probabilidad (1-5) | Impacto (1-5) | Severidad | Mitigación implementada | Punto de supervisión humana (HITL) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| Inyección de prompt indirecta vía documento o comentario recuperado en Chroma | 4 | 4 | **CRÍTICO (16)** | Filtro regex `detectar_inyeccion` + delimitadores `<contexto>` + rama segura `RESPUESTA_SIN_CONTEXTO` en `ensayo_gate2.py` y `logging_rag.py` | Revisión humana antes de responder cuando el filtro descarta documentos |
| Ejecución autónoma de reembolso monetario sin autorización humana | 3 | 5 | **CRÍTICO (15)** | Validación Pydantic y bloqueo `esperar_aprobacion()` en `agente_supervision.py` | Confirmación explícita del supervisor humano antes de ejecutar `generar_reembolso` |
| Filtración de datos personales (PII) de clientes en logs de producción sin redactar | 3 | 4 | **ALTO (12)** | Logging estructurado JSON registrando `pregunta_len` y `pregunta_hash` (SHA-256) en vez de texto crudo en `ensayo_gate2.py` | Aprobación humana para acceso a logs y auditoría periódica de `logs/gate2.log` |
| Despliegue a producción de una nueva versión de prompt sin revisión ni diff | 3 | 3 | **ALTO (9)** | Registro de huellas SHA-256 (`86dc01a19526`) y `diff_prompts` en `registro_prompts.py` | `interrupt()` de LangGraph con `Command(resume=...)` en `ensayo_gate2.py` y `grafo_supervision.py` |
| Degradación silenciosa en recuperación RAG por cambio de embeddings o chunks obsoletos | 2 | 4 | **MEDIO (8)** | Evaluación periódica `precision@k`/`recall@k` en `evaluacion_recuperacion.py` e `ids` explícitos en `indexar_corpus.py` | Revisión al actualizar el corpus o el modelo de embeddings |
| Inconsistencia menor de formato JSON en consultas informativas de bajo impacto | 1 | 2 | **BAJO (2)** | Dataset balanceado de 12 ejemplos en `dataset_tuning.py` y estrategia RAG documentada en `decision_personalizacion.md` | Revisión por muestreo en pruebas de regresión |
| Set-Content -Path README.md -Encoding UTF8