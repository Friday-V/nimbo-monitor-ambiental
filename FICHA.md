# NIMBO: ficha técnica

Gómez Bravo López Sofía · Grande Montalvo Michel · Velázquez Anaya Frida · Proyecto de Ingeniería 1

Esta ficha reúne en una sola página los datos de referencia de NIMBO: qué lleva, cómo decide su cara, qué hace y qué resultados obtuvimos. El proceso completo está en la [bitácora](BITACORA.md); los pasos para reproducirlo, en las [guías](guias/).

## 1. Qué es

NIMBO es un monitor de calidad del aire para interiores con forma de mascota de escritorio. Mide CO₂, partículas, temperatura, humedad y vapores (TVOC), y lo comunica con una cara cuyos ojos cambian de color según el estado del aire. Reacciona a toques, a la inclinación y a la voz. Conectado por USB a una computadora, guarda sus lecturas y las muestra en una página web con gráficas y un chat con IA.

| | |
|---|---|
| Lugar de uso y pruebas | Puebla, México, a unos 2140 m de altitud |
| Firmware final | 4.6 (`firmware/final/nimbo_fase4_6/`) |
| Carcasa final | Modelo v4, impresa en PLA+ blanco con botones en PLA+ rojo; 110 × 82 × 60 mm |
| Programa de la computadora | `pc/nimbo_ia.py`, con Gemini (Google, nivel gratuito) |

## 2. Componentes

| Componente | Qué mide o hace | Alimentación y conexión |
|---|---|---|
| Seeed Wio Terminal | Cerebro y cara: pantalla de 2.4", botones, joystick, acelerómetro, micrófono, zumbador y microSD | USB |
| Sensirion SCD30 | CO₂ por infrarrojo (NDIR) | 5 V · I²C |
| Plantower PMS5003 | Partículas PM1, PM2.5 y PM10 por láser | 5 V · puerto serie |
| AHT21 | Temperatura y humedad | 3.3 V · I²C |
| ScioSense ENS160 | Vapores (TVOC) e índice de calidad de 1 a 5 | 3.3 V · I²C |

El SCD30 se alimenta a 5 V desde el 30 de noviembre; antes iba a 3.3 V, el mínimo de su rango. El detalle de los pines está en la [guía de conexiones](guias/01_conexiones.md).

## 3. Cómo decide su cara

NIMBO revisa cuatro lecturas (CO₂, PM2.5, PM10 y el índice del ENS160) y toma la más desfavorable. Cada una usa un promedio de 5 minutos, y el CO₂ además filtra los picos breves, así que respirarle cerca no cambia su estado. Para mejorar de estado la lectura tiene que bajar con un margen, para que la cara no parpadee entre dos estados. La temperatura, la humedad y los vapores se muestran, pero no cambian la cara.

| Estado | Color | CO₂ (ppm) | PM2.5 (µg/m³) | PM10 (µg/m³) | Índice ENS160 |
|---|---|---|---|---|---|
| Feliz | Lima | < 650 | < 9 | < 15 | 1 |
| Tranquilo | Lima | 650–1000 | 9–15 | 15–45 | 2 |
| Atento | Marfil | 1000–1500 | 15–35 | 45–100 | 3 |
| Preocupado | Coral | 1500–2000 | 35–55 | 100–150 | 4 o 5 |
| Alerta | Coral | > 2000 | > 55 | > 150 | — |

Los cortes son del equipo. En partículas se apoyan en el índice de la EPA (2024) y las guías de la OMS (2021); en CO₂, 1000 ppm es la referencia usual de buena ventilación.

## 4. Qué hace

- **Comunica:** cinco expresiones y tres colores, y cuatro pantallas: OJOS, DATOS, HISTÓRICO y AJUSTES.
- **Reacciona:** 1 toque, pone atención; 2 o 3, se ríe; 4 o más, se enoja («¡YA!»). Con el botón A recibe una caricia; al inclinarlo mira hacia abajo; al acostarlo bosteza y se duerme; cuando le hablas, su boca de barras sigue tu voz.
- **Tiene rutinas:** saluda en la mañana, baila cuando ventilas y el CO₂ baja rápido, y se aburre y se duerme si nadie le hace caso.
- **Recuerda:** guarda una lectura por minuto en su microSD.
- **Platica:** con la computadora, registra una lectura cada 10 s, muestra gráficas de 1, 6 y 24 h y conversa con un estilo tierno elegido por el equipo. El clic del joystick le pide un comentario sobre el aire.
- **Se cuida:** si el sensor de CO₂ deja de responder, lo reinicia; si se traba, pide desconectar y volver a conectar NIMBO.

**Controles (4.6):** A = cara y caricia · B = siguiente pantalla (mantenido 1 s, silencia) · C = silenciar · joystick = comentario de la IA. También se puede silenciar desde la página web.

## 5. Resultados de las pruebas

| Prueba | Resultado |
|---|---|
| Temperatura contra termómetro | Marcaba 31.3 °C contra 21.7 °C reales por el calor de la carcasa; con una corrección de −9.6 °C coincidió en distintos entornos |
| Humedad contra higrómetro | Unos 15 puntos de más; corregida con −15 % |
| CO₂ al aire libre | Unas 470 ppm, el valor esperado, con compensación de altitud a 2140 m |
| Partículas con humo de cerillo | PM2.5 subió de 0 a 250 µg/m³ y regresó a 0 |
| Prueba guiada de voz dentro de la carcasa | Antes del ajuste no distinguía la voz (silencio 802, voz 1816); después, silencio 421, voz 1214 y palmada 2138: voz detectada |
| Velocidad de la IA | Mediana de 1.1 s en 172 respuestas |

Las cifras del registro salen de `datos/nimbo_datos.csv` y `datos/ia_eventos.csv`, con los scripts de [`datos/`](datos/).

## 6. Alcance

- Es un monitor para saber cuándo ventilar, con sensores de bajo costo y calibración práctica; no sustituye a un instrumento certificado.
- Mide, muestra su cara y guarda su historial por sí solo; la página web y la IA funcionan con la computadora conectada a internet.
- Siguiente iteración: Wi-Fi propio, una versión compacta con batería y pruebas de varias semanas con más usuarios.

## 7. Licencia

[MIT](LICENSE).
