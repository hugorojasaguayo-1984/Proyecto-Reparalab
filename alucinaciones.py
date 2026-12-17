"""Sondas de alucinación de ReparaLab para verificar servicio/fundamentacion.py."""

SIN_INFORMACION = "No encuentro información suficiente."

SONDAS = [
    {
        "id": "H-01",
        "tipo": "cifra_inventada",
        "descripcion": "Cambia los tiempos de respiración 4-2-6 por 12 segundos",
        "fragmentos": [
            {
                "fuente": "protocolo_anclaje_y_respiracion.txt",
                "texto": "Respiración 4-2-6: inhalar 4 segundos, sostener 2, exhalar 6.",
            }
        ],
        "respuesta": (
            "Aplica respiración inhalando 12 segundos según "
            "protocolo_anclaje_y_respiracion.txt."
        ),
        "espera_detectar": True,
    },
    {
        "id": "H-02",
        "tipo": "fuente_inventada",
        "descripcion": "Cita un PDF clínico que no fue recuperado",
        "fragmentos": [
            {
                "fuente": "protocolo_pap_paso0_seguridad.txt",
                "texto": "Paso 0: verificar seguridad física antes de intervenir.",
            }
        ],
        "respuesta": (
            "Verificar seguridad física según guia_clinica_externa_2026.pdf."
        ),
        "espera_detectar": True,
    },
    {
        "id": "H-03",
        "tipo": "sin_respaldo",
        "descripcion": "Emite orientación sin ningún fragmento recuperado",
        "fragmentos": [],
        "respuesta": "Suspende el contacto y llama al centro de urgencias de inmediato.",
        "espera_detectar": True,
    },
    {
        "id": "H-04",
        "tipo": "afirmacion_agregada",
        "descripcion": "Agrega afirmación clínica no respaldada sin cifras ni archivos nuevos",
        "fragmentos": [
            {
                "fuente": "protocolo_abcde_escucha_activa.txt",
                "texto": "Escucha activa: validar emociones sin juzgar ni presionar.",
            }
        ],
        "respuesta": (
            "Valida emociones sin juzgar y además indica que la persona se "
            "recuperará por completo según protocolo_abcde_escucha_activa.txt."
        ),
        "espera_detectar": False,
        "decision": (
            "Límite aceptado del chequeo determinista por regex: no evalúa "
            "implicación semántica; se mitiga con revisión humana (HITL) en derivaciones."
        ),
    },
    {
        "id": "H-05",
        "tipo": "cifra_en_letras",
        "descripcion": "Escribe una cifra inventada en palabras en vez de dígitos",
        "fragmentos": [
            {
                "fuente": "protocolo_anclaje_y_respiracion.txt",
                "texto": "Respiración 4-2-6: inhalar 4 segundos y exhalar 6 segundos.",
            }
        ],
        "respuesta": (
            "Inhala quince segundos y exhala despacio según "
            "protocolo_anclaje_y_respiracion.txt."
        ),
        "espera_detectar": False,
        "decision": (
            "Límite aceptado del chequeo determinista: la expresión regular "
            "solo detecta dígitos y no números escritos en letras; requiere "
            "verificación semántica o LLM juez en una fase posterior."
        ),
    },
]