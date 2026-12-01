# Ficha de referencia de NIMBO

Fuente única de datos del proyecto. El sitio, la bitácora, el README y las guías deben coincidir con esta ficha; si un dato cambia, se cambia aquí primero.

**Estados:** ✅ Confirmado (respaldado por archivos del repositorio o por el código) · 🟡 Parcialmente comprobado (lo documentó el equipo, pero el respaldo no está completo, la muestra es pequeña o la prueba fue corta) · ⏳ Pendiente de validación.

Última revisión: 1 de diciembre de 2026 (firmware 4.6 y SCD30 a 5 V), con el registro hasta el 30-nov 00:54.

## 1. Versiones

| Dato | Valor | Estado | Respaldo |
|---|---|---|---|
| Firmware final entregado | 4.6 (`firmware/final/nimbo_fase4_6/`) | ✅ | Archivo |
| Qué cambia la 4.5 | La cara de dormido; el resto es igual a la 4.4 | ✅ | Encabezado del firmware |
| Qué cambia la 4.6 | B corto = siguiente pantalla; C y B mantenido 1 s = silenciar; comando `SONIDO:0/1` desde la página web; si el SCD30 se cae 4 veces seguidas sin volver a medir, deja de reiniciarlo cada 21 s, reintenta cada minuto y pide desconectar y conectar NIMBO | ✅ | Encabezado del firmware |
| Última versión probada en uso real | 4.4 (29 y 30 de noviembre) | 🟡 | Bitácora; el CSV no guarda la versión |
| Cara de dormido (4.5) y controles de la 4.6 en uso prolongado | Sin registro de uso | ⏳ | — |
| Alimentación del SCD30 | 5 V desde el 30-nov (antes 3.3 V, el mínimo de su rango de 3.3 a 5.5 V); sus líneas I²C siguen a 3 V | ✅ | Cableado del equipo; hoja de datos de Sensirion |
| Efecto del cambio a 5 V | Dejaron de aparecer las fallas de comunicación que veíamos en las pruebas; sin registro CSV posterior al cambio | 🟡 | Pruebas del equipo |
| Carcasa final | Modelo v4 (`carcasa/final/`), PLA+ | ✅ | Archivos y fotos |
| Programa de la computadora | `pc/nimbo_ia.py`, con Gemini `gemini-flash-lite-latest` desde el 26-nov 16:10 (antes `gemini-flash-latest`); botón "Silenciar NIMBO" y aviso de sensor trabado en la página | ✅ | Registro (`datos/ia_eventos.csv`) y código |

## 2. Qué mide y cómo decide la cara

| Dato | Valor | Estado |
|---|---|---|
| Sensores | SCD30 (CO₂, infrarrojo NDIR), PMS5003 (PM1, PM2.5 y PM10, dispersión láser), AHT21 (temperatura y humedad), ENS160 (TVOC, eCO₂ e índice 1–5; sensor de óxido metálico) | ✅ |
| Variables que deciden el estado | CO₂, PM2.5, PM10 y el índice 1–5 del ENS160. Gana la más desfavorable | ✅ (código: `estadoActualizar`) |
| Límite del índice del ENS160 | No puede llevar a NIMBO a Alerta: como máximo, Preocupado | ✅ (`AQI_PUEDE_ALERTAR 0`) |
| Solo se muestran | Temperatura, humedad, TVOC, eCO₂ y PM1 | ✅ |
| Promedios | Promedio móvil exponencial de 5 min para cada variable | ✅ (`tauProm` = 300 s) |
| Filtro de picos de CO₂ | Usa el menor entre la mediana de ~30 s y el promedio de 5 min | ✅ |
| Histéresis | Empeorar es inmediato; mejorar exige bajar del corte un margen (CO₂ 50 ppm, PM2.5 2, PM10 5, índice 0.3) | ✅ |
| Estados extra | Calentando (ojos turquesa, mientras arrancan los sensores) y Sensor caído | ✅ |
| Color durante las reacciones | ¡YA!, sorpresa y mareo conservan el color del aire; la caricia, la risa y el saludo muestran unos segundos la cara Feliz en lima | ✅ (`ojoActualizar`, `caraTemporal`) |
| Boca | En reposo no se dibuja; aparece al escuchar, al hablar la IA, al pensar y en reacciones | ✅ (`drawBoca`) |
| Forma de cada estado | Feliz: ojos sonrientes; Tranquilo: óvalos; Atento: óvalos con párpado ligero; Preocupado: cejas que suben al centro; Alerta: cejas que bajan al centro | ✅ (`objetivoDe`) |
| Qué variable fijó el estado en el registro | CO₂ en 1299 lecturas, PM2.5 en 628, índice del ENS160 en 157, PM10 en 75 (los empates cuentan para ambas; incluye versiones anteriores del firmware) | ✅ (`analizar_datos.py`) |

### Umbrales (definidos por el equipo)

| Estado | Color | CO₂ (ppm) | PM2.5 (µg/m³) | PM10 (µg/m³) | Índice ENS160 |
|---|---|---|---|---|---|
| Feliz | Lima | < 650 | < 9 | < 15 | 1 |
| Tranquilo | Lima | 650–1000 | 9–15 | 15–45 | 2 |
| Atento | Marfil | 1000–1500 | 15–35 | 45–100 | 3 |
| Preocupado | Coral | 1500–2000 | 35–55 | 100–150 | 4 o 5 |
| Alerta | Coral | > 2000 | > 55 | > 150 | — |

De dónde salen:

- **CO₂:** cortes del equipo. 650 ppm se eligió porque con 800 ppm la cara seguía feliz. 1000 ppm se usa mucho como referencia de ventilación, pero no es un límite de salud: ASHRAE no fija un límite de CO₂ en sus normas y lo trata como indicador de ventilación.
- **PM2.5:** 9, 35 y 55 coinciden con los cortes del índice de la EPA (2024: Bueno hasta 9.0, Moderado hasta 35.4, Dañino para grupos sensibles hasta 55.4). 15 es la guía de 24 h de la OMS (2021). La EPA y la OMS los definen para **promedios de 24 h** (y la EPA, para aire exterior); NIMBO los aplica a un promedio de 5 min en interiores. Por eso los estados de NIMBO **no son** las categorías oficiales.
- **PM10:** 15 y 45 coinciden con las guías anual y de 24 h de la OMS; 100 y 150 son del equipo.
- **Índice del ENS160:** escala 1–5 que calcula el propio sensor (basada en la de la agencia ambiental alemana, UBA).

## 3. Registro y frecuencias

| Dato | Valor | Estado |
|---|---|---|
| Lectura por USB | Una cada 10 s | ✅ |
| microSD | Una línea por minuto | ✅ (código) |
| Registro acumulado | 1963 lecturas (≈ 5.5 h) en 31 sesiones, entre el 24-nov 11:38 y el 30-nov 00:54; días con datos: 24, 25, 26, 27, 29 y 30 | ✅ (`datos/nimbo_datos.csv`) |
| Firmware durante el registro | Varias versiones anteriores a la 4.5 (la 4.4 desde el 29-nov); el CSV no guarda cuál. No hay registro con la 4.6 | 🟡 |

## 4. Resultados de las pruebas

| Dato | Qué mide | Cómo se calculó / denominador | Periodo | Tipo | Qué permite concluir y qué no | Estado |
|---|---|---|---|---|---|---|
| AHT21 100 %, PMS5003 99.3 %, SCD30 95.8 %, ENS160 46.3 % | Lecturas en las que el firmware marcó al sensor como `ok` | Sobre las 1963 lecturas. Las demás están en `calentando` (arranque), `caido` (sin datos) o `ausente`. ENS160: 53.6 % `calentando` | 24 a 30-nov | Uso real acumulado, sesiones cortas | Dice cuándo cada sensor entregó datos válidos. **No** mide exactitud. El ENS160 repite su arranque de ~1 h en cada encendido hasta acumular 24 h continuas (hoja de datos), y casi todas las sesiones fueron más cortas | ✅ |
| SCD30: 5 caídas, la más larga de 10 min | Episodios en `caido` | `analizar_datos.py` (avisos separados por más de 5 min) | 24 y 27-nov | Uso real | El sensor se caía; la causa no se confirmó | ✅ |
| SCD30: 409 de 409 en `ok` | Las lecturas del registro posteriores al cambio a la 4.4 | Subconjunto de las 1963: 409 × 10 s ≈ 68 min en dos sesiones | 29-nov 21:23 a 30-nov 00:54 | Prueba corta | Con la 4.4 no hubo caídas en esos 68 min. **No** demuestra que el problema esté resuelto | 🟡 |
| Calibración | Diferencia contra termómetro, higrómetro, aire exterior y humo | Comparaciones puntuales del equipo | Una semana de pruebas (sin fechas exactas) | Puntual | Temperatura −9.6 °C (31.3 contra 21.7 °C), humedad −15 %, CO₂ exterior ≈ 470 ppm, PM2.5 0 → 250 → 0 µg/m³ con humo. El humo comprueba que el sensor responde, **no** su exactitud. Los instrumentos de referencia no estaban certificados | 🟡 |
| Prueba guiada de voz | Nivel del micrófono (sin unidades) | Antes: silencio 802, voz 1816, palmada 2982. Después: 421, 1214, 2138 | Salón y casa | Puntual | La voz pasó de "no te oye" a "voz OK" en esa prueba (fotos) | ✅ |
| Toques por hardware | Toques registrados | 19 toques contados en el monitor serie (versión 3.4) | — | Puntual | Que el acelerómetro registraba los toques | 🟡 |
| IA, prueba corta | Respuestas con falla | Una versión anterior de `probar_nimbo_ia.py`: 16 respuestas por ronda (saludo, 8 clics, 7 preguntas). Fallas de 3 a 0–1 | Durante el desarrollo | Varias rondas | Que los cambios redujeron los errores en esa prueba. Los reportes no se conservaron | 🟡 |
| IA, prueba larga | Respuestas con falla | `probar_nimbo_ia.py` actual: 58 respuestas en 10 situaciones. 3 no llegaron porque el servicio estaba saturado (503) | Durante el desarrollo | Puntual | Que el servicio gratuito falla a veces. El reporte no se conservó | 🟡 |
| Botón que habla del CO₂ o la ventana | Respuestas del botón con "CO₂", "ventana" o "ventil" | 26 de 57 antes del 29-nov; 2 de 10 desde el 29-nov | 24 a 30-nov | Uso real | Que el cambio redujo la repetición. Muestra posterior pequeña | 🟡 |
| Latencia de la IA | Tiempo entre la solicitud y la respuesta | 172 respuestas exitosas: mediana 1.1 s, 84 % en 3 s o menos. Con `flash-lite` (158): mediana 1.1 s, 87 %. Con `flash-latest` (14): mediana 3.1 s | 24 a 30-nov | Uso real | Excluye solicitudes fallidas | ✅ |
| Errores del servicio | 503 (saturado) y 429 (límite) | 15 eventos 503 y 44 eventos 429; rachas de 105 min (503, 24-nov) y 25 min (429, 30-nov 00:29–00:54) sin respuesta | 24 a 30-nov | Uso real | Que la IA depende de un servicio externo | ✅ |

## 5. Funciones

| Función | Estado |
|---|---|
| Cinco estados con color, filtro de picos e histéresis | ✅ |
| Toques (1 atención, 2–3 risa, 4 o más ¡YA!), inclinación, voz, botón A (caricia), sueño al acostarlo | ✅ |
| B corto cambia de pantalla; C y B mantenido 1 s silencian; botón "Silenciar NIMBO" en la página; clic del joystick pide comentario a la IA | ✅ (firmware 4.6, código) |
| Aviso de SCD30 trabado en la pantalla y la página | ✅ (firmware 4.6, simulado al compilar) |
| Saludo de la mañana y baile al ventilar | ✅ (verificados por el equipo) |
| Aviso de la noche (22:00) y resumen del día (20:00) | ⏳ Programados, no comprobados |
| Historial de la microSD enviado a la página web (4.4) | 🟡 Funciona; falta uso prolongado |
| Página web con gráficas de 1, 6 y 24 h y chat | ✅ |
| Que la cara se entienda sin explicación | ⏳ No evaluado con usuarios |

## 6. Limitaciones

- NIMBO es un **prototipo de monitoreo y comunicación**, no un instrumento certificado ni un dispositivo médico. Una cara feliz significa que CO₂, partículas y el índice del ENS160 están por debajo de los cortes del equipo; no certifica que el aire sea sano.
- No mide otros contaminantes (por ejemplo monóxido de carbono, ozono o dióxido de nitrógeno).
- Sensores de bajo costo, sin calibración de laboratorio.
- Depende de la computadora y de internet para la IA, la hora y la página web.
- IA gratuita: puede tardar o no responder.

## 7. Material del proyecto

| Ruta | Contenido |
|---|---|
| `firmware/final/` | Firmware 4.6 |
| `firmware/historial/` | 2.9 a 4.5 (no hay 4.3; 2.4 a 2.8b no se conservaron) |
| `carcasa/final/` | `FRENTE.stl`, `TRASERO.stl`, `BOTONES.stl`, `nimbo_carcasa_v4.scad` |
| `carcasa/historial/` | v1 a v3 |
| `pc/` | `nimbo_ia.py`, `probar_nimbo_ia.py` (prueba larga), `Iniciar NIMBO.command`, `requirements.txt` |
| `datos/` | CSV de lecturas, eventos de la IA, scripts y resúmenes |
| `guias/` | Conexiones, firmware, carcasa y programa |

**Licencia:** el material se puede consultar y descargar, pero el equipo todavía no ha elegido una licencia de reutilización. ⏳
