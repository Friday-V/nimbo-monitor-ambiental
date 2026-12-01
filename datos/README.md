# Datos

Lecturas reales que NIMBO registró durante el desarrollo (24 al 30 de noviembre de 2026) y los scripts que calculan las cifras de la bitácora.

| Archivo | Qué es |
|---|---|
| `nimbo_datos.csv` | 1963 lecturas por USB, una cada 10 s |
| `ia_eventos.csv` | Respuestas de la IA: hora, tiempo de respuesta y errores (sin el texto de las conversaciones) |
| `analizar_datos.py` · `analizar_ia.py` | Calculan las cifras; usan solo Python 3 |
| `resumen.txt` · `resumen_ia.txt` | Lo que imprimen los scripts |

Para recalcularlas:

```bash
python3 analizar_datos.py nimbo_datos.csv
python3 analizar_ia.py ia_eventos.csv
```
