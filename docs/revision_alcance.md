# Revisión del alcance
Revisor: Hugo Hernán Rojas Aguayo (autorrevisión)
Fecha: 2026-12-16

- Hallazgo 1 (criterio 4): El caso negativo de consulta fuera de corpus debe explicitar el texto esperado y el estado de la lista de fuentes para evitar ambigüedad en la prueba ciega.
  Decisión: aceptado. Cambio: CA-03 exige explícitamente que la respuesta declare "no encuentro información" y que "fuentes" quede vacía.

- Hallazgo 2 (criterio 5): H5 agrupa pruebas integrales, matrices, documentación y ensayo de defensa en un solo bloque de 6 h; podría dividirse en dos hitos más pequeños.
  Decisión: rechazado. Motivo: H5 respeta la reserva exacta del 30 % (6 h de 20 h) y se comprueba objetivamente con CA-07 y CA-08.

- Hallazgo 3 (criterio 2): RF-05 (panel web con historial y gráficos de métricas) aporta visibilidad operativa y podría sumarse al MVP.
  Decisión: aplazado. Se reevaluará únicamente si se completan H1 a H5 antes del cierre y sobran horas sin tocar el margen de imprevistos.

Acierto concreto: Los criterios RNF reutilizan exactamente los umbrales numéricos de la sección 2 (5 s, 10 consultas, 10 minutos) y la sección 1 describe el problema sin nombrar la solución.