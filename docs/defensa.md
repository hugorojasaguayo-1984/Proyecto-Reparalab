# Guion de defensa técnica — ReparaLab (UNIÓN / PAP Offline)

Duración total: **8 minutos** (ritmo objetivo: 130 palabras por minuto).

## 1. Problema (1 min)

En una situación de estrés agudo, una persona o un acompañante necesita orientación breve, clara y segura basada en Primeros Auxilios Psicológicos. El riesgo principal al usar inteligencia artificial generativa en salud o apoyo psicosocial es que el modelo invente dosis, protocolos o diagnósticos que induzcan a error.

ReparaLab aborda este problema con **UNIÓN / PAP Offline**, un MVP de orientación y derivación segura con supervisión humana (HITL). Opera exclusivamente sobre protocolos simulados como OMS PAP, ABCDE, Paso 0, respiración 4-2-6, anclaje 5-4-3-2-1 y tarjeta ICE (`PROT-1001`, `PROT-1002`), sin datos reales de pacientes y sin diagnóstico clínico autónomo.

## 2. Arquitectura (2 min)

La solución está construida como una API HTTP con **FastAPI** y **Uvicorn**, empaquetada con **Docker** (`Dockerfile` con Python 3.14 y `compose.yaml` con puertos 8000 y 8080) y conectada a **Gemini** mediante variables en `.env`.

El flujo separa claramente las responsabilidades en `servicio/main.py`, `servicio/logica.py`, `servicio/config.py`, `servicio/fundamentacion.py` y `servicio/seguridad.py`. La API expone tres rutas documentadas automáticamente en `docs/api.md`: `GET /salud`, `POST /consultas` y `GET /protocolos/{protocolo_id}`, donde el identificador exige el patrón estricto `^PROT-\d{4}$`.

Antes de responder, el servicio aplica dos capas deterministas. Primero, `servicio/seguridad.py` normaliza con NFKD, detecta intentos de inyección directa o indirecta, filtra fragmentos sospechosos y limpia posibles fugas de claves API en la salida. Segundo, `servicio/fundamentacion.py` verifica cifras y fuentes contra el contexto recuperado.

Para probar sin depender de red ni cuotas, el diseño incluye dobles en `dobles.py`, configuración explícita de `MODELO` y `PERMITIR_RESPALDO`, y 75 pruebas parciales aisladas en `tests/parciales/`. Todas las matrices y registros —`docs/matriz_pruebas.md`, `docs/matriz_riesgos.md`, `docs/prueba_transferencia.md` y `docs/api.md`— incorporan huella SHA-256 para asegurar que la evidencia siga vigente.

## 3. Riesgos y límites (2 min)

En lugar de ocultar fallas, el proyecto mide y declara sus riesgos en `docs/matriz_riesgos.md` y sus limitaciones en `docs/limitaciones.md`, respaldados por las seis decisiones de arquitectura `D-01` a `D-06` en `docs/decisiones.md`.

El riesgo residual más alto es **R-08** (`9 ALTO`, documentado como `M-03` y `LIM-01`): el índice local `vectorstore/` aún contiene documentos de la Unidad 2.4 y no los protocolos simulados de PAP y ABCDE. Por eso, consultas específicas pueden devolver `sin_contexto`, y no se ocultan con respuestas fijas.

Le siguen **R-07** (`8 MEDIO`, `LIM-02`), por detección parcial de alucinaciones semánticas o cifras escritas en letras en `alucinaciones.py`, y **R-06** (`6 MEDIO`, `LIM-03`), por evasión parcial del filtro mediante ofuscación con guiones en `ataques.py`. Además, en un clon limpio sin `GEMINI_API_KEY` (`T-01`, `LIM-04`), `POST /consultas` devuelve `500` explícito mientras `GET /salud` informa `"sin clave"`. Todos los riesgos residuales ALTO o CRITICO mantienen contención mediante supervisión humana (HITL) y verificación automática en `verificar_riesgos.py`.

## 4. Demo (2 min)

- PASO-1 Mostrar `GET /salud` en el puerto 8000 confirmando estado activo.
- PASO-2 Consultar `GET /protocolos/PROT-1001` y verificar respuesta 200 con datos simulados.
- PASO-3 Consultar `GET /protocolos/1001` y verificar rechazo 422 por formato inválido.
- PASO-4 Consultar `GET /protocolos/PROT-9999` y verificar respuesta 404 para protocolo inexistente.
- PASO-5 Enviar `POST /consultas` válido con pregunta sobre Paso 0 y mostrar `trace_id` y estado honesto.
- PASO-6 Mostrar `GET /salud` en el servicio sin modelo (puerto 8001) reportando `"sin clave"`.
- PASO-7 Mostrar el resultado de `python -m pytest tests/parciales -q` y `docs/matriz_riesgos.md`.

## 5. Cierre (1 min)

ReparaLab demuestra cómo llevar una aplicación generativa de extremo a extremo con disciplina de ingeniería: contratos HTTP verificados, capas de fundamentación y seguridad probadas con dobles, documentación generada desde código real, prueba en frío en clon limpio y trazabilidad completa con huellas SHA-256.

El siguiente paso concreto antes de cualquier piloto es reindexar el `vectorstore/` con el corpus simulado completo de OMS PAP y ABCDE para cerrar `R-08`, ampliar la detección semántica para `R-07` y `R-06`, y ejecutar una evaluación clínica con supervisión humana. Muchas gracias, quedo atento a sus preguntas.

## Diapositivas

1. Portada: ReparaLab — UNIÓN / PAP Offline (problema, alcance simulado y HITL).
2. Arquitectura y flujo de datos: FastAPI, capas de seguridad y fundamentación, endpoints.
3. Evidencia de calidad: 75 pruebas parciales, prueba en frío, matriz HTTP y huellas SHA-256.
4. Riesgos y limitaciones honestas: R-08 (9 ALTO), R-07 (8 MEDIO), R-06 (6 MEDIO) y decisiones D-01 a D-06.
5. Demo en vivo (7 pasos) y hoja de ruta de mejora.