# NIMBO

![NIMBO](fotos/00_portada/00_portada.png)

NIMBO es un monitor de calidad del aire para interiores con forma de mascota de escritorio. Mide CO₂, partículas, temperatura, humedad y vapores (TVOC), y lo muestra con una cara cuyos ojos cambian de color según el estado del aire. Reacciona a toques, a la inclinación y a la voz. Conectado por USB, guarda sus lecturas y las muestra en una página web con gráficas y un chat con IA.

Gómez Bravo López Sofía · Grande Montalvo Michel · Velázquez Anaya Frida

Proyecto de Ingeniería 1 · Ingeniería en Sistemas Computacionales · Prof. Rafael Pérez Aguirre · IDIT, IBERO Puebla

**Sitio del proyecto:** [friday-v.github.io/nimbo-monitor-ambiental](https://friday-v.github.io/nimbo-monitor-ambiental/)

## Qué hay aquí

| Carpeta o archivo | Qué es |
|---|---|
| [`BITACORA.md`](BITACORA.md) | Cómo desarrollamos NIMBO: pruebas, problemas y decisiones |
| [`guias/`](guias/) | Cómo reproducirlo, en 4 pasos |
| [`firmware/`](firmware/) | Programa del Wio Terminal: la versión final (4.6) y las anteriores |
| [`carcasa/`](carcasa/) | Modelos 3D para imprimir (STL) y el modelo editable (OpenSCAD) |
| [`pc/`](pc/) | Programa de la computadora: registro, página web y chat |
| [`datos/`](datos/) | Lecturas registradas y los scripts que calculan las cifras |
| [`fotos/`](fotos/) | Fotos del proceso, por etapa |
| [`docs/`](docs/) | El sitio web |
| [`actividades_de_clase/`](actividades_de_clase/) | Trabajos de la materia y la propuesta inicial de NIMBO |

## Cómo funciona

Cuatro sensores miden el aire y un Seeed Wio Terminal hace de cerebro y cara:

| Sensor | Qué mide |
|---|---|
| SCD30 | CO₂ |
| PMS5003 | Partículas PM1, PM2.5 y PM10 |
| AHT21 | Temperatura y humedad |
| ENS160 | Vapores (TVOC) |

NIMBO toma la lectura más desfavorable entre CO₂ y partículas y pone una de cinco caras:

| Cara | Color | CO₂ (ppm) | PM2.5 (µg/m³) |
|---|---|---|---|
| Feliz | Lima | < 650 | < 9 |
| Tranquilo | Lima | 650–1000 | 9–15 |
| Atento | Marfil | 1000–1500 | 15–35 |
| Preocupado | Coral | 1500–2000 | 35–55 |
| Alerta | Coral | > 2000 | > 55 |

**Controles:** A = caricia · B = siguiente pantalla (mantenido, silencia) · C = silenciar · joystick = comentario de la IA. Con 1 toque pone atención, con 2 o 3 se ríe y con 4 o más se enoja; al acostarlo se duerme y cuando le hablas su boca sigue tu voz.

## Cómo reproducirlo

1. [Conectar los sensores](guias/01_conexiones.md)
2. [Cargar el firmware](guias/02_firmware.md)
3. [Imprimir y armar la carcasa](guias/03_carcasa.md)
4. [Arrancar el programa de la computadora](guias/04_programa.md) (opcional)

## Resultados

- Temperatura y humedad corregidas contra termómetro e higrómetro (−9.6 °C y −15 %).
- CO₂ al aire libre de unas 470 ppm, el valor esperado, con compensación de altitud a 2140 m.
- Voz detectada dentro de la carcasa cerrada, gracias a una prueba guiada en su pantalla.
- La IA responde en 1.1 s (mediana de 172 respuestas).

## Licencia y uso de IA

[MIT](LICENSE). El firmware, el programa y el modelo de la carcasa se escribieron con apoyo de Claude (Anthropic); el chat de NIMBO usa Gemini (Google). Los requerimientos, las pruebas y las decisiones fueron del equipo; el detalle está en la [bitácora](BITACORA.md).
