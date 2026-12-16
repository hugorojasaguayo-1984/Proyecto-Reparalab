# Ficha de Diseño Funcional

## 1. Problema de negocio
El equipo de orientación y coordinación de un centro ficticio de apoyo psicosocial (caso simulado para ReparaLab) responde unas 40 consultas semanales (estimación) sobre protocolos de primera contención, criterios de derivación y límites de atención. Hoy cada integrante busca manualmente entre guías y documentos dispersos, lo que toma cerca de 10 minutos por consulta y genera respuestas inconsistentes. Se espera que cualquier integrante del equipo obtenga una orientación estandarizada con la fuente documental citada en menos de 1 minuto, manteniendo supervisión humana obligatoria ante derivaciones sensibles y sin emitir diagnósticos clínicos autónomos.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una consulta de texto a un endpoint HTTP y recibe una respuesta estructurada en JSON con sus fuentes citadas.
- RF-02: Cada respuesta recupera fragmentos desde el índice documental simulado citando el archivo fuente, o declara explícitamente que no encuentra información cuando la consulta queda fuera del corpus.
- RF-03: El servicio completo y su interfaz de consulta se levantan desde cero en contenedores reproducibles mediante un solo comando.
- RF-04: El flujo filtra intentos de inyección de instrucciones y exige aprobación humana simulada (HITL) antes de confirmar una derivación sensible.
- RF-05: Una interfaz web muestra el historial persistente de consultas y un panel de gráficos de métricas.
- RF-06: El sistema se conecta a la ficha clínica y agenda real de pacientes del centro.
- RF-07: El servicio se integra directamente con WhatsApp Business de atención.
### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 5 segundos en al menos 9 de cada 10 consultas de prueba.
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene datos personales ni el texto completo de la consulta, solo identificadores de traza, longitudes y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05
Fuera de alcance: RF-06 (requiere datos y ficha clínica real), RF-07 (requiere integración externa real)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini mediante API (`gemini-3.5-flash-lite` y `models/gemini-embedding-001`), con la clave inyectada desde el archivo `.env`.
- Vector store: Chroma persistido en disco en la carpeta `vectorstore/`.
- Orquestación: Orquestación LangGraph para recuperación con citas, filtro de inyección, rama segura sin contexto y aprobación humana (HITL), con registro JSON sin PII.
- Exposición: FastAPI como servicio REST de 3 capas con endpoint de consulta y validación Pydantic, consumido por un cliente de interfaz.
- Empaquetado: Docker con imagen reproducible y `compose.yaml` montando el índice como volumen.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]