# Pruebas parciales por componente — ReparaLab (U3.4 Bloque 39)

Todas las pruebas viven en `tests/parciales/` y se ejecutan de forma aislada (`python -m pytest tests/parciales`), sin red, sin Docker, sin `TestClient` y sin leer el archivo `.env` real.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `recuperar` | Consulta en texto (`str`) | `list[dict]` con claves `fuente` y `texto` | Ninguno (protocolos simulados locales) | `tests/parciales/test_recuperar.py` | Omitir la clave `texto` en el diccionario devuelto | sí |
| `construir_prompt` | Pregunta (`str`) + lista de fragmentos | Prompt estructurado (`str`) con `INSTRUCCIÓN`, `CONTEXTO` y `PREGUNTA` | Fragmentos fijos en memoria | `tests/parciales/test_prompt.py` | Cambiar la marca `(Sin fragmentos recuperados)` por `vacio` | sí |
| `modelo` (`ModeloSimulado`) | Prompt (`str`) | Respuesta (`str`) o `SIN_INFORMACION` | Doble determinista local | `tests/parciales/test_modelo.py` | Devolver una orientación inventada cuando el contexto está vacío | sí |
| `empaquetar` | Texto (`str`) + lista de fragmentos | Tupla `(texto, fuentes_unicas)` | Fragmentos con fuentes repetidas | `tests/parciales/test_empaquetar.py` | Desactivar la deduplicación de fuentes (`if True:`) | sí |
| `config` (`servicio.config`) | Variables de entorno simuladas | `entorno()`, `modelo_configurado()`, `clave_modelo()` | `monkeypatch` de pytest | `tests/parciales/test_config.py` | Devolver cadena vacía en vez de lanzar `ConfiguracionIncompleta` | sí |
| `contratos` (`servicio.contratos`) | Valor Python + tipo esperado + nombre de componente | Valor validado o `ContratoIncumplido` sin filtrar datos | Datos sintéticos con campos extra/faltantes | `tests/parciales/test_contratos.py` | Permitir campos extra (`extra="ignore"`) en `Fragmento` | sí |

## Verificación de defectos (`verificar_defectos.py`)

- Ejecución: `python verificar_defectos.py`
- Resultado obtenido: `6 de 6 defectos detectados.`