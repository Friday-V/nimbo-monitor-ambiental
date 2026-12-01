# Datos de uso de NIMBO

Estos archivos respaldan las cifras del sitio, del README y de la bitácora. Cada número se puede recalcular con los dos scripts.

| Archivo | Qué es |
|---|---|
| `nimbo_datos.csv` | Lecturas que NIMBO mandó por USB mientras el programa de la computadora estuvo abierto, del 24 al 30 de noviembre de 2026: 1963 lecturas, una cada 10 s (unas 5.5 h en total, repartidas en 31 sesiones cortas). |
| `analizar_datos.py` | Calcula el estado de cada sensor, los rangos medidos y las caídas del SCD30. |
| `resumen.txt` | Salida de `python3 analizar_datos.py nimbo_datos.csv 2026-11-29` |
| `ia_eventos.csv` | Eventos de la IA extraídos de `nimbo_ia_log.txt` (el registro del programa): hora, tipo de evento, origen, latencia y si la respuesta mencionaba el CO₂ o la ventana. Sin el texto de las conversaciones, que incluía mensajes personales. |
| `analizar_ia.py` | Calcula la latencia de la IA, los errores del servicio y qué tanto hablaba el botón del CO₂. |
| `resumen_ia.txt` | Salida de `python3 analizar_ia.py ia_eventos.csv 2026-11-29` |

Ambos scripts usan solo la biblioteca estándar de Python 3.

Las columnas de `nimbo_datos.csv` (sin encabezado) las define el firmware (función `logCSV`): hora, `ms`, estado, `co2`, `t`, `rh`, `scd_t`, `scd_rh`, `pm1`, `pm25`, `pm10`, `aqi`, `tvoc`, `eco2`, `ens_flag`, promedios, niveles, estado de cada sensor (`st_scd`, `st_aht`, `st_ens`, `st_pms`: `ok`, `calentando`, `caido` o `ausente`), `co2_pend` y `t_cruda` (temperatura del AHT21 antes de la compensación).

## Sensores

| Sensor | Lecturas en estado `ok` | Nota |
|---|---|---|
| AHT21 (temperatura y humedad) | 100 % | — |
| PMS5003 (partículas) | 99.3 % | El resto es su arranque al encender |
| SCD30 (CO₂) | 95.8 % | 5 caídas, el 24 y el 27 de noviembre; la más larga, de 10 min (27-nov, 22:35 a 22:45). Desde el 29 de noviembre, con el firmware 4.4: 409 lecturas, todas `ok` (409 × 10 s ≈ 68 min, en dos sesiones). Esas 409 son parte de las 1963, no un ensayo aparte |
| ENS160 (TVOC) | 46.3 % | 53.6 % en `calentando`. Según su hoja de datos, repite un arranque de hasta 1 h en cada encendido hasta acumular 24 h de operación continua, y casi todas las sesiones fueron más cortas |

La mediana de CO₂ es alta (1585 ppm) porque muchas sesiones se registraron de tarde y de noche, en interiores. No son mediciones controladas: son el uso real durante el desarrollo.

## IA

| Dato | Valor |
|---|---|
| Respuestas registradas | 172 |
| Latencia (solo respuestas exitosas) | mediana 1.1 s; 84 % en 3 s o menos. Con `gemini-flash-lite-latest` (desde el 26-nov 16:10, 158 respuestas): mediana 1.1 s, 87 %. Con `gemini-flash-latest` (14): mediana 3.1 s |
| Botón que habla de CO₂ o ventana | 26 de 57 antes del 29-nov; 2 de 10 después, cuando el programa ya elegía el tema de cada clic (muestra pequeña) |
| Servicio saturado (503) | 15 eventos; el 24-nov, con `gemini-flash-latest`, 105 min seguidos sin respuesta |
| Límite del nivel gratuito (429) | 44 eventos, todos la noche del 29 al 30 de noviembre; 25 min seguidos sin respuesta (00:29 a 00:54) |

Las pruebas de la IA las corrió el equipo y sus reportes (`resultados_prueba.txt`) no se conservaron, así que esas cifras vienen de la bitácora: la prueba corta (16 respuestas por ronda, con una versión anterior del script que no se conservó) y la prueba larga, que es el `pc/probar_nimbo_ia.py` actual (58 respuestas en 10 situaciones).

**Qué significa "ok".** Los porcentajes de sensores cuentan las lecturas en las que el firmware marcó al sensor como `ok` (entregó un dato válido). No miden exactitud. Las demás lecturas están en `calentando` (arranque del sensor), `caido` (dejó de mandar datos) o `ausente` (no se detectó).

Ver también la ficha de referencia del proyecto: [`FICHA.md`](../FICHA.md).

## Pendiente

La prueba larga de un día con el firmware 4.6 y el SCD30 a 5 V. Cuando esté, basta con reemplazar `nimbo_datos.csv` y volver a correr `analizar_datos.py`.
