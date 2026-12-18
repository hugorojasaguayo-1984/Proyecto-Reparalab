# Limitaciones conocidas — ReparaLab (UNIÓN / PAP Offline)

Tabla de limitaciones reales verificadas en el estado actual del repositorio. No se utiliza el carácter de barra vertical dentro de ninguna celda.

| ID | Limitación | Severidad | Evidencia en el repo | Mitigación o contención actual | Acción futura |
| --- | --- | --- | --- | --- | --- |
| LIM-01 | Corpus local desactualizado: el índice vectorstore conserva documentos de U2.4 y no protocolos PAP/ABCDE | ALTO | M-03 en docs/matriz_pruebas.md y R-08 (9 ALTO) en docs/matriz_riesgos.md | Respuesta explícita sin_contexto y supervisión humana (HITL) | Reindexar corpus simulado completo de OMS PAP y ABCDE |
| LIM-02 | Detección parcial de alucinaciones semánticas o cifras escritas en letras | MEDIO | H-01 a H-05 en alucinaciones.py y R-07 (8 MEDIO) en docs/matriz_riesgos.md | Validación determinista numérica en servicio/fundamentacion.py y revisión HITL | Incorporar verificador semántico y diccionario numérico textual |
| LIM-03 | Evasión parcial de filtros de entrada mediante ofuscación con guiones u otras variantes | MEDIO | A-01 a A-07 en ataques.py y R-06 (6 MEDIO) en docs/matriz_riesgos.md | Normalización NFKD y limpieza de salida en servicio/seguridad.py | Ampliar conjunto de pruebas adversariales y patrones normalizados |
| LIM-04 | POST /consultas requiere GEMINI_API_KEY configurada en el entorno local | MEDIO | T-01 en docs/prueba_transferencia.md y FRIO-5 en probar_en_frio.py | GET /salud informa sin clave y dobles.py permite pruebas offline | Añadir modo simulado desacoplado para consultas sin clave en demo |
| LIM-05 | Alcance limitado a protocolos simulados sin datos reales ni diagnóstico clínico | BAJO | PROT-1001 y PROT-1002 en servicio/logica.py y D-01 en docs/decisiones.md | Restricción de alcance funcional y derivación segura supervisada | Evaluación clínica y gobernanza de privacidad antes de cualquier piloto real |