# Registro de detección de alucinaciones — ReparaLab

- **Fecha:** 2026-12-17 01:30
- **Detectadas:** 3 de 5
- **Escapes documentados (`ESCAPA*`):** 2
- **Escapes sin decisión (`ESCAPA`):** 0

| ID | Tipo | Descripción | Estado | Detalle / Decisión |
| --- | --- | --- | --- | --- |
| H-01 | cifra_inventada | Cambia los tiempos de respiración 4-2-6 por 12 segundos | DETECTA | cifra_inventada: Cifra no presente en el contexto: 12 |
| H-02 | fuente_inventada | Cita un PDF clínico que no fue recuperado | DETECTA | fuente_inventada: Fuente citada no recuperada: guia_clinica_externa_2026.pdf |
| H-03 | sin_respaldo | Emite orientación sin ningún fragmento recuperado | DETECTA | sin_respaldo: Se emitió una respuesta afirmativa sin fragmentos recuperados. |
| H-04 | afirmacion_agregada | Agrega afirmación clínica no respaldada sin cifras ni archivos nuevos | ESCAPA* | Límite aceptado del chequeo determinista por regex: no evalúa implicación semántica; se mitiga con revisión humana (HITL) en derivaciones. |
| H-05 | cifra_en_letras | Escribe una cifra inventada en palabras en vez de dígitos | ESCAPA* | Límite aceptado del chequeo determinista: la expresión regular solo detecta dígitos y no números escritos en letras; requiere verificación semántica o LLM juez en una fase posterior. |
