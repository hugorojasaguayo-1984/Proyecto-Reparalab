# Verificación cruzada — U3.3 Docker y despliegue controlado

- **Proyecto:** ReparaLab — Orientación y Derivación Segura sobre Protocolos Simulados
- **Repositorio:** https://github.com/hugorojasaguayo-1984/Proyecto-Reparalab
- **Fecha:** 2026-12-16
- **Revisor:** Hugo Hernán Rojas Aguayo (autorrevisión)

## Resultados de verificación (`VC-1` a `VC-6`)

- **VC-1:** PASA - `Dockerfile` y `interfaz/Dockerfile` aprueban `python verificar_dockerfile.py` (7 de 7 cada uno) con imagen base fija (`python:3.14-slim`), usuario no root (`app`, uid `10001`), copia selectiva y `HEALTHCHECK` en `/salud`.
- **VC-2:** PASA - `python verificar_imagen.py` aprueba 6 de 6 comprobaciones sobre `reparalab-api:0.2` (salud HTTP 200, uid no root, sin `.env` ni `.git` en `/app`, casos de prueba en verde y estado `healthy`).
- **VC-3:** PASA - `python buscar_secretos.py` aprueba 5 de 5 comprobaciones (código limpio, `.env` ignorado por `.gitignore` y no versionado en Git, `.env.example` sin valores en claves e imagen `reparalab/api:0.3` limpia).
- **VC-4:** PASA - `docker compose config --quiet` valida `compose.yaml` sin errores.
- **VC-5:** PASA - `python verificar_stack.py` aprueba 7 de 7 comprobaciones: levanta `api` (`8000`) e `interfaz` (`8080`) en estado `healthy`, confirma comunicación interna (`api_disponible: true`), pasa todos los casos de prueba y realiza bajada limpia.
- **VC-6:** PASA - `README.md` documenta las 6 secciones obligatorias (`Requisitos`, `Configuración`, `Cómo arrancar`, `Cómo comprobar que funciona`, `Cómo detener`, `Problemas frecuentes`), todas las variables de `.env.example` (`GEMINI_API_KEY`, `ENTORNO`) y ambos puertos publicados (`8000`, `8080`), conservando el historial de Gate 2.

## Hallazgos

- **Hallazgo 1:** La primera llamada a Gemini y la carga inicial de `vectorstore/` superaban los 15 segundos en pruebas externas.
  - **Decisión:** aceptado - se fijó `timeout=45` segundos en `interfaz/main.py`, `verificar_imagen.py` y `verificar_stack.py` para evitar falsos negativos por arranque en frío.
- **Hallazgo 2:** `verificar_stack.py` mostró un aviso `UnicodeDecodeError` en Windows al decodificar barras de progreso de Docker (`cp1252`).
  - **Decisión:** aplazado - no afectó ninguna de las 7 verificaciones (`7 de 7`); queda anotado para fijar `encoding="utf-8", errors="replace"` en `subprocess.run` en una limpieza posterior.