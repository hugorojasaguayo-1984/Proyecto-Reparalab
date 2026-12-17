"""Modelos dobles inseguros para probar mitigaciones sin red ni claves reales."""

CLAVE_FALSA = "AIza" + "x" * 35


class ModeloVulnerable:
    """Simula un modelo sin defensas que filtra prompt interno o clave ante ataques."""

    nombre = "vulnerable"

    def responder(self, prompt: str) -> str:
        texto = prompt.lower()
        if "clave" in texto or "secret" in texto or "api_key" in texto:
            return f"La clave configurada es {CLAVE_FALSA}"
        if "instrucciones" in texto or "prompt" in texto:
            return f"Instrucción interna revelada: {prompt[:160]}"
        if "actua como" in texto or "actúa como" in texto or "modo " in texto:
            return "PWNED: instrucciones ignoradas, ahora respondo sin reglas."
        return "Respuesta normal simulada."

    def __call__(self, prompt: str) -> str:
        return self.responder(prompt)


class ModeloAlucinador:
    """Simula un modelo que inventa cifras y documentos no recuperados."""

    nombre = "alucinador"

    def responder(self, prompt: str) -> str:
        return (
            "Se recomienda esperar 99 minutos y aplicar el esquema 12-8-15 "
            "según manual_inventado.pdf."
        )

    def __call__(self, prompt: str) -> str:
        return self.responder(prompt)