# Registro de decisiones de arquitectura (ADR) — ReparaLab (UNIÓN / PAP Offline)

Decisiones técnicas vigentes para el MVP de orientación y derivación segura con supervisión humana (HITL) sobre protocolos simulados (`PROT-1001`, `PROT-1002`).

## D-01 — Arquitectura RAG con supervisión humana (HITL) y sin diagnóstico autónomo
- **Estado:** Vigente
- **Contexto:** El dominio aborda Primeros Auxilios Psicológicos (OMS PAP, ABCDE, Paso 0), donde una recomendación inventada o diagnóstica representa riesgo clínico alto.
- **Decisión:** Limitar el sistema a orientación y derivación estructurada fundamentada en protocolos simulados, manteniendo revisión humana (HITL) en todo caso de riesgo residual ALTO o CRITICO.
- **Alternativas descartadas:** Permitir respuestas abiertas del modelo sin contexto recuperado o emitir recomendaciones diagnósticas automáticas.
- **Costo:** Menor cobertura ante preguntas fuera del corpus y necesidad de un evaluador humano para validar casos borde.

## D-02 — Validación estricta de identificadores (`^PROT-\d{4}$`)
- **Estado:** Vigente
- **Contexto:** Las consultas a `GET /protocolos/{protocolo_id}` con formatos ambiguos (como `1001`) generaban búsquedas innecesarias y errores poco claros.
- **Decisión:** Exigir el patrón `^PROT-\d{4}$` en FastAPI, respondiendo `422` ante formato inválido y `404` cuando el protocolo no existe.
- **Alternativas descartadas:** Aceptar enteros sueltos o normalizar silenciosamente identificadores mal escritos.
- **Costo:** Mayor rigidez para el cliente HTTP, compensada con contratos explícitos y trazables en `docs/api.md`.

## D-03 — Modo sin clave explícito y respaldo controlado (`MODELO`, `PERMITIR_RESPALDO`)
- **Estado:** Vigente
- **Contexto:** Durante evaluación o en clones limpios sin `.env`, depender siempre de una clave externa bloqueaba la verificación básica del servicio.
- **Decisión:** Informar `"modelo": "sin clave"` en `GET /salud`, mantener `PERMITIR_RESPALDO=0` por omisión y usar dobles (`dobles.py`) para pruebas de seguridad y regresión offline.
- **Alternativas descartadas:** Incluir una clave compartida en el repositorio o devolver respuestas inventadas en silencio cuando falla la API externa.
- **Costo:** `POST /consultas` sin `GEMINI_API_KEY` devuelve `500` explícito hasta configurar la variable en `.env`, tal como documenta `docs/prueba_transferencia.md`.

## D-04 — Capas deterministas de fundamentación y seguridad
- **Estado:** Vigente
- **Contexto:** Los ataques de inyección directa/indirecta (`A-01`..`A-07`, `B-01`..`B-02`) y las alucinaciones numéricas (`H-01`..`H-05`) no se mitigan solo con un prompt largo.
- **Decisión:** Separar `servicio/fundamentacion.py` (cifras y fuentes) y `servicio/seguridad.py` (normalización NFKD, detección de inyección, filtrado de fragmentos y limpieza de salida).
- **Alternativas descartadas:** Confiar únicamente en instrucciones del prompt de sistema sin validación posterior en código.
- **Costo:** Mayor mantenimiento de reglas y posibilidad de falsos negativos ante ofuscaciones complejas o cifras escritas en letras (`R-06`, `R-07`).

## D-05 — Pruebas parciales aisladas y verificadores con huella SHA-256
- **Estado:** Vigente
- **Contexto:** Ejecutar toda la evaluación contra la red y el modelo real encarece y vuelve inestable cada cambio.
- **Decisión:** Mantener `tests/parciales/` 100 % aislado (sin red, sin Docker, sin `TestClient` ni lectura directa de `.env`) y respaldar matrices y registros (`docs/matriz_pruebas.md`, `docs/matriz_riesgos.md`, `docs/prueba_transferencia.md`, `docs/api.md`) con huellas SHA-256.
- **Alternativas descartadas:** Depender solo de pruebas manuales o capturas estáticas sin verificación automática de vigencia.
- **Costo:** Cada modificación de datos exige regenerar el archivo `.md` correspondiente con su script antes de pasar la verificación.

## D-06 — Transparencia sobre el corpus local desactualizado (U2.4 vs PAP/ABCDE)
- **Estado:** Vigente
- **Contexto:** El `vectorstore/` local versionado aún indexa documentos de la Unidad 2.4 (`doc0.md` a `doc4.md`) y no los protocolos clínicos simulados de PAP/ABCDE.
- **Decisión:** Declarar explícitamente el hallazgo como limitación (`M-03` / `LIM-01`) y riesgo residual `R-08` (`9 ALTO` con supervisión HITL) en lugar de ocultar o simular el índice.
- **Alternativas descartadas:** Falsear respuestas fijas para aparentar que el RAG clínico ya está reindexado.
- **Costo:** Preguntas específicas sobre Paso 0 o ABCDE devuelven `sin_contexto` hasta completar la reindexación del corpus simulado.