# Registro de ejecución completa — ReparaLab (U3.4 Bloque 41)

<!-- AUTO:INICIO -->
- **Fecha de registro:** 2026-12-17 01:47
- **Commit de código:** `bfbc634` (sin cambios)
- **Estado global:** APROBADO
- **Bitácora de ajustes:** 2 iteraciones (1 conservada(s))

### Resultados automáticos

- **Pruebas parciales (`verificar_parciales.py`):** `PASA` — Resultado: 5 de 5 comprobaciones aprobadas.
- **Mutación de defectos (`verificar_defectos.py`):** `PASA` — Resultado: 6 de 6 defectos detectados.
- **Escenarios E2E (`ejecutar_escenarios.py --destino local --dos-veces`):** `PASA` — Reproducibilidad (--dos-veces): COINCIDEN
- **Verificación E2E (`verificar_ejecucion.py`):** `PASA` — Resultado: 5 de 5 comprobaciones aprobadas.
<!-- AUTO:FIN -->

## Qué se observó

- Todas las pruebas parciales aisladas (`tests/parciales/`) corren sin red, sin Docker y sin leer `.env`: `30 passed, 1 skipped` (`ModeloReal` omitido con motivo explícito mientras `CLIENTE_INTEGRADO = False`).
- `verificar_defectos.py` confirmó que los 6 componentes detectan defectos reales introducidos en copia temporal (`6 de 6 defectos detectados.`).
- En los 12 escenarios end-to-end (`escenarios.py`), la línea base fue `10 de 12`; al ordenar `recuperar()` por relevancia y filtrar palabras vacías en `servicio/cadena.py`, subió a **`12 de 12`** con reproducibilidad **`COINCIDEN`** (`--dos-veces`).
- `servicio/respaldo.py` evita silencios: por defecto usa `simulado`, lanza `ModeloNoDisponible` si se pide `real` sin permiso, y usa `respaldo` solo con `PERMITIR_RESPALDO=1`.

## Qué no se probó

- Invocación directa a `ModeloReal` contra Gemini dentro de `servicio/cadena.py` (permanece desactivado con `CLIENTE_INTEGRADO = False` hasta la integración final del cliente en `cadena.py`).
- Ejecución de `ejecutar_escenarios.py` contra los contenedores Docker activos (`--destino api` e `--destino interfaz`) en esta corrida local.

## Siguiente paso

- Continuar con la unidad **U3.5** para avanzar hacia la integración final y la defensa de Gate 3.
