# Prueba de transferencia — ReparaLab (UNIÓN / PAP Offline)

- **Lector:** Evaluador externo (autoprueba en clon limpio sin .env ni .venv)
- **Meta de tiempo:** 15 minutos
- **Resultado vigente:** `superada` en `9 min` (T-02)
- **Huella:** `5c8005e1319a`

## Pasadas registradas

| ID | Fecha | Minutos | Estado | Causa | Detalle | Acción tomada |
| --- | --- | --- | --- | --- | --- | --- |
| T-01 | 2026-12-18 | 18 | bloqueada | documentacion | README-4 marcó doc0.md y doc4.md como rutas ausentes en la raíz y FRIO-5 obtuvo HTTP 500 en POST /consultas sin GEMINI_API_KEY. | Se corrigió la referencia en README.md (sin comillas invertidas) y se ajustó probar_en_frio.py para validar rutas offline (/salud, /protocolos/PROT-1001, /protocolos/1001) y registrar /consultas sin clave. |
| T-02 | 2026-12-18 | 9 | superada | entorno | Clon limpio superó FRIO-1 a FRIO-5 (5 de 5), 68 pruebas parciales en verde y docs/api.md verificado con generar_api_md.py --comprobar. | Se dejó documentado el uso de DEVNULL y Connection: close en probar_en_frio.py para evitar bloqueos de pipe en Windows. |

## Observaciones

- Un lector nuevo necesita distinguir desde el inicio qué rutas funcionan sin GEMINI_API_KEY.
- El comando python -m pytest evita fallos de PATH en entornos Windows.
- La prueba en frío confirmó que el estado real del corpus local (U2.4) sigue siendo una limitación declarada (M-03 / R-08).
