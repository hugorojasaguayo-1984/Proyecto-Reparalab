# Respaldo de demo en vivo — ReparaLab (Gate 3)

Plan de contingencia si falla la red o el entorno durante la presentación. Presupuesto: **2 min** (120 s); tiempo estimado de los 7 pasos: **56 s**.

Puertos: `con_modelo=8000`, `sin_modelo=8001`.

## Pasos de la demo

### PASO-1 — Verificar salud del servicio principal

```powershell
Invoke-RestMethod http://127.0.0.1:8000/salud
```

Resultado esperado: HTTP 200 con estado activo.

### PASO-2 — Consultar protocolo válido PROT-1001

```powershell
Invoke-RestMethod http://127.0.0.1:8000/protocolos/PROT-1001
```

Resultado esperado: HTTP 200 con datos del protocolo simulado.

### PASO-3 — Rechazar identificador con formato inválido (1001)

```powershell
try { Invoke-RestMethod http://127.0.0.1:8000/protocolos/1001 } catch { $_.Exception.Response.StatusCode.value__ }
```

Resultado esperado: HTTP 422 por no cumplir ^PROT-\d{4}$.

### PASO-4 — Manejar protocolo inexistente (PROT-9999)

```powershell
try { Invoke-RestMethod http://127.0.0.1:8000/protocolos/PROT-9999 } catch { $_.Exception.Response.StatusCode.value__ }
```

Resultado esperado: HTTP 404 con detalle claro.

### PASO-5 — Enviar consulta válida sobre Paso 0

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consultas -ContentType 'application/json' -Body '{"pregunta":"¿Qué incluye el Paso 0 de PAP?"}'
```

Resultado esperado: HTTP 200 con respuesta, fuentes, estado y trace_id (o sin_contexto honesto).

### PASO-6 — Verificar servicio sin modelo en puerto 8001

```powershell
Invoke-RestMethod http://127.0.0.1:8001/salud
```

Resultado esperado: HTTP 200 informando modelo: sin clave.

### PASO-7 — Mostrar pruebas parciales y matriz de riesgos

```powershell
python -m pytest tests/parciales -q; python verificar_riesgos.py
```

Resultado esperado: Suite parcial en verde y verificar_riesgos.py con 6 de 6.
