# Registro de diagnósticos — ReparaLab (U3.4)

## Diagnóstico 1: Contrato de salida en `recuperar` (campos faltantes o extra)

- **Sintoma:** Al pasar un fragmento mal formado (sin el campo `texto` y con una clave `extra` no permitida) por `exigir(list[Fragmento], ...)`, la validación detuvo la ejecución con `ContratoIncumplido: Contrato incumplido en 'recuperar': problema en [0.extra, 0.texto].` sin exponer el contenido recibido.
- **Donde se rompio:** Frontera de salida del componente `recuperar` hacia `construir_prompt`, verificada en `servicio/contratos.py`.
- **Causa:** Un diccionario incompleto o con claves no declaradas no cumple el esquema estricto `Fragmento(fuente: str, texto: str)` con `extra="forbid"`.
- **Arreglo:** Se mantiene `recuperar()` devolviendo únicamente diccionarios con las claves exactas `{"fuente", "texto"}` y se valida la salida dentro de `servicio/cadena.py` (`ejecutar`).
- **Que lo evita:** La combinación de `servicio/contratos.py` (`exigir` + `ConfigDict(extra="forbid")`), el chequeo paso a paso en `diagnostico.py` y las pruebas parciales aisladas en `tests/parciales/`.