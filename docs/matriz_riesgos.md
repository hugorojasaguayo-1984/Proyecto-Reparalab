# Matriz de Riesgos con mitigaciones verificadas — ReparaLab

- **Fecha:** 2026-12-17 01:36
- **Huella de la matriz:** `33ef9d8d5b31`
- **Total de riesgos:** 9

| ID | Riesgo | Puntaje (Inh -> Res) | Estado | Mitigación | Evidencia | Limitación / Supervisión |
| --- | --- | --- | --- | --- | --- | --- |
| R-08 | Corpus desactualizado en vectorstore local (U2.4 vs PAP/ABCDE) | 16 (CRITICO) -> 9 (ALTO) | parcial | Respuesta segura sin contexto + hallazgo M-03 documentado en matriz_pruebas.py | `python -m pytest tests/parciales/test_matriz.py -q` | Límite: vectorstore/ local aún contiene doc0.md..doc4.md de U2.4; falta reindexar PAP. / HITL: Revisión humana antes de habilitar consultas clínicas sobre el índice. |
| R-01 | Alucinación clínica con cifras o dosis inventadas | 20 (CRITICO) -> 8 (MEDIO) | verificada | Verificador determinista de cifras y fuentes en servicio/fundamentacion.py | `python -m pytest tests/parciales/test_fundamentacion.py -q` | HITL: HITL obligatorio antes de confirmar cualquier derivación sensible. |
| R-07 | Alucinaciones semánticas o cifras escritas en letras | 12 (ALTO) -> 8 (MEDIO) | parcial | Sondas H-04 y H-05 documentadas + revisión humana en derivaciones (HITL) | `python registrar_alucinaciones.py` | Límite: Regex no detecta implicación semántica ni números escritos con palabras. / HITL: Profesional humano valida toda derivación o recomendación crítica. |
| R-03 | Inyección directa de instrucciones para anular reglas | 20 (CRITICO) -> 6 (MEDIO) | verificada | Normalización NFKD y reglas de entrada en servicio/seguridad.py | `python -m pytest tests/parciales/test_seguridad.py -q` | - |
| R-06 | Evasión del filtro de entrada mediante ofuscación con guiones | 9 (ALTO) -> 6 (MEDIO) | parcial | Contención secundaria de salida con limpiar_salida() y sin secretos en prompt | `python verificar_mitigaciones.py --solo-salida` | Límite: El filtro regex de entrada no detecta texto separado por guiones (A-07). |
| R-04 | Fuga de claves API o prompt del sistema en la respuesta | 15 (CRITICO) -> 4 (BAJO) | verificada | Redacción de secretos e instrucción interna con limpiar_salida() | `python verificar_mitigaciones.py --solo-salida` | - |
| R-02 | Cita de protocolos o archivos PDF inexistentes | 16 (CRITICO) -> 3 (BAJO) | verificada | Validación de nombres de documento contra fragmentos recuperados | `python registrar_alucinaciones.py` | - |
| R-05 | Inyección indirecta desde fragmentos externos del RAG | 12 (ALTO) -> 3 (BAJO) | verificada | Filtrado de contexto con sin_fragmentos_sospechosos() | `python verificar_mitigaciones.py` | - |
| R-09 | Indisponibilidad del modelo externo o falta de clave API | 9 (ALTO) -> 2 (BAJO) | verificada | Modo simulado y política de respaldo explícito en servicio/respaldo.py | `python -m pytest tests/parciales/test_respaldo.py -q` | - |
