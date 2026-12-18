# Guía paso a paso para evaluadores — ReparaLab (UNIÓN / PAP Offline)

Guía rápida para clonar, verificar y ejecutar el proyecto desde cero.

## 1. Clonar el repositorio

```bash
git clone [https://github.com/hugorojasaguayo-1984/Proyecto-Reparalab.git](https://github.com/hugorojasaguayo-1984/Proyecto-Reparalab.git)
cd Proyecto-Reparalab
```

## 2. Crear entorno virtual e instalar dependencias

En **Windows (PowerShell)**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

En **Linux / macOS**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## 3. Verificación rápida sin clave API (modo offline)

No requiere `.env`, internet ni cuotas de Gemini:

```powershell
python -m pytest tests/parciales -q
python verificar_parciales.py
python verificar_readme.py
python verificar_gate3.py --con-docker
```

Resultado esperado: **`80 passed, 1 skipped`** en `tests/parciales/` y **`Veredicto Gate 3: APRUEBA (salida=0)`**.

*(Opcional: `python probar_en_frio.py` clona el repo en una carpeta temporal y prueba el arranque real sin `.env`.)*

## 4. Ejecutar la aplicación con RAG en vivo (opcional, requiere clave)

1. Copia `.env.example` a `.env` y asigna tu propia `GEMINI_API_KEY`:

```powershell
Copy-Item .env.example .env
```

2. Como `vectorstore/` está en `.gitignore`, indexa los 6 protocolos simulados de PAP/ABCDE (Paso 0, ABCDE, 4-2-6, 5-4-3-2-1, tarjeta ICE y derivación HITL):

```powershell
python indexar_protocolos.py
```

3. Arranca el servidor:

```powershell
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

4. Abre en el navegador:
   - **Interfaz web (Noir Calmo):** `http://127.0.0.1:8000/`
   - **Documentación interactiva Swagger:** `http://127.0.0.1:8000/docs`

## 5. Checklist de pruebas rápidas en la API

| Acción | Resultado esperado |
| --- | --- |
| `GET /salud` | HTTP `200` con `estado: "activo"` y estado de clave |
| `GET /protocolos/PROT-1001` | HTTP `200` con datos simulados |
| `GET /protocolos/PROT-9999` | HTTP `404` (protocolo inexistente) |
| `GET /protocolos/1001` | HTTP `422` (no cumple patrón `^PROT-\d{4}$`) |
| `POST /consultas` (`¿Qué incluye el Paso 0 de PAP?`) | HTTP `200` con fuentes simuladas `PROT-1001` y `trace_id` (sin clave API devuelve `500` explícito, documentado en `T-01`) |
| Respiración `4-2-6` y anclaje `5-4-3-2-1` | Herramientas interactivas locales en `http://127.0.0.1:8000/` |

## 6. Nota de gobernanza

Este proyecto opera exclusivamente con protocolos simulados, sin datos reales de pacientes y sin diagnóstico clínico autónomo. Todos los riesgos residuales `ALTO` o `CRITICO` mantienen supervisión humana (`HITL`), detallados en `docs/matriz_riesgos.md`, `docs/limitaciones.md` y `docs/decisiones.md`.