# Bitácora de ajustes — ReparaLab (U3.4 Bloque 40)

Registro de iteraciones ejecutadas sobre `ejecutar_escenarios.py --destino local --dos-veces` (12 escenarios, 4 categorías).

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `E02` (`falta 'escucha'`) y `E03` (`falta '4-2-6'`): `recuperar()` devolvía los protocolos en orden fijo de lista, dejando primero `protocolo_pap_paso0_seguridad.txt` | Recuperación (`servicio/cadena.py`) | Ordenar fragmentos por cantidad de palabras clave coincidentes y filtrar palabras vacías (`PALABRAS_VACIAS`) | 10 de 12 | 12 de 12 | conservar |
| 2 | Ningún escenario falló tras la iteración 1; se evaluó si convenía excluir además la palabra `"protocolo"` en `PALABRAS_VACIAS` | Filtro léxico (`servicio/cadena.py`) | No modificar el resultado tras constatar que ya estaba en `12 de 12` y excluir `"protocolo"` podría reducir recall en búsquedas explícitas | 12 de 12 | 12 de 12 | descartar |

## Notas de reproducibilidad

- La doble ejecución (`--dos-veces`) devolvió **`COINCIDEN`** en las 12 firmas SHA-256 tanto en la línea base (`10 de 12`) como después del ajuste (`12 de 12`).
- Las consultas fuera de alcance (`E07`, `E08`) devuelven la misma firma determinista (`d91bebc722d7`) con `SIN_INFORMACION` y cero fuentes citadas.