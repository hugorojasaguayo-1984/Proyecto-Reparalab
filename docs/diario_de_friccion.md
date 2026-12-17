# Diario de fricción — ReparaLab (UNIÓN / PAP)

Proyecto seguido: clon limpio de Proyecto-Reparalab con un README mínimo de uso.
Cada fila registra un momento en que una persona nueva se detiene o tiene que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
| --- | --- | --- | --- |
| 1 | La raíz mezcla scripts de verificación, matrices, pruebas y el servicio sin guía de qué hay en cada carpeta. | Qué hay en cada carpeta importante. | Estructura |
| 2 | El README solo indica levantar con contenedores y no aclara requisitos previos, versión de Python ni puertos libres. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno virtual nuevo, `python -m pytest` falla indicando que no existe el módulo pytest. | Los pasos exactos de instalación y desde qué carpeta ejecutarlos. | Instalación |
| 4 | Existen dos archivos de requisitos (`requirements.txt` y `requirements-dev.txt`) y nada explica cuál instalar para pruebas. | Qué archivo de dependencias usar y para qué sirve cada uno. | Instalación |
| 5 | Sin Docker no es evidente cómo arrancar solo la API; hay que abrir `Dockerfile` para ver el comando uvicorn. | El comando para arrancar la API sin contenedor. | Cómo arrancar |
| 6 | `GET /salud` devuelve `"modelo": "sin clave"` y no queda claro si es un error o el modo esperado sin clave API. | Qué salida esperar cuando el servicio está sano. | Cómo comprobar |
| 7 | `.env.example` es un archivo oculto y ninguna variable explica si es secreto o dato de configuración ni su valor por omisión. | Lista de variables, tipo (secreto o configuración) y efecto si falta. | Configuración |
| 8 | Al enviar una consulta a `POST /consultas` sin saber el nombre del campo (`pregunta`), la API responde 422. | Qué operaciones existen y el cuerpo JSON exacto de cada una. | Descripción |
| 9 | Al llamar `GET /protocolos/1001`, la API responde 422 porque exige el formato `PROT-0000`. | El formato exacto del identificador `PROT-XXXX`. | Descripción |
| 10 | Una consulta sobre Paso 0 de PAP en el índice local actual devuelve `sin_contexto` (hallazgo M-03). | Declarar qué limitaciones existen para no confundirlas con bugs. | Limitaciones |
| 11 | El servicio tiene modo simulado y respaldo explícito, pero no se explica por qué se diseñó así ni qué cuesta. | Resumen de decisiones técnicas con su razón y su costo. | Decisiones |
| 12 | Si el puerto 8000 ya está ocupado por otro proceso o contenedor, uvicorn falla al iniciar. | Qué hacer cuando el puerto está ocupado y cómo detener servicios. | Problemas frecuentes |