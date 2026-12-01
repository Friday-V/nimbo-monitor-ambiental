# 2. Firmware del Wio Terminal

## Versión final

`firmware/final/nimbo_fase4_6/nimbo_fase4_6.ino` (versión 4.6). La primera línea que manda por USB es `# NIMBO fase 4.6`.

La 4.6 suma a la 4.5 (cara de dormido nueva: párpados pesados, cabeceo a los dos lados y boca que ronca):

- botones reasignados: B corto = siguiente pantalla; C o B mantenido 1 s = silenciar;
- silencio desde la página web (comando USB `SONIDO:0` / `SONIDO:1`; NIMBO responde `# sonido: si/no`);
- sensor de CO₂ trabado: si el SCD30 se cae 4 veces seguidas sin volver a medir, deja de reiniciarlo cada 21 s, reintenta cada minuto y pide en la pantalla y en la página desconectar y volver a conectar NIMBO.

## Cargarlo

1. Instala Arduino IDE y agrega la placa **Seeeduino Wio Terminal** (paquete de placas de Seeed).
2. Instala las bibliotecas:
   - TFT_eSPI y LIS3DHTR (vienen con el paquete de la placa)
   - Seeed Arduino FS
   - SparkFun SCD30 (`SparkFun_SCD30_Arduino_Library.h`)
   - SparkFun ENS160 (`SparkFun_ENS160.h`)
   - Adafruit PM25 AQI (`Adafruit_PM25AQI.h`)
3. Abre `firmware/final/nimbo_fase4_6/nimbo_fase4_6.ino`, elige el puerto del Wio Terminal y súbelo.
4. La microSD es opcional: si está, NIMBO guarda sus ajustes y una lectura por minuto en `/nimbo/`.

## Controles

| Control | Qué hace |
|---|---|
| Botón A | En la cara, caricia; en otra pantalla, regresa a la cara. Mantenido 1 s: pantalla TEST (inclinación, micrófono y umbrales) |
| Botón B | Siguiente pantalla: OJOS, DATOS, HISTÓRICO y AJUSTES. Mantenido 1 s: silencia el zumbador |
| Botón C | Silencia el zumbador (también desde AJUSTES → Sonido o con el botón "Silenciar NIMBO" de la página web) |
| Clic del joystick | Pide un comentario a la IA (con el programa de la computadora abierto) |
| AJUSTES → prueba guiada | Mide silencio, voz, palmada, toques e inclinación y recalcula los umbrales |

## Versiones anteriores

`firmware/historial/` guarda las versiones 2.9 a 4.5 para seguir la evolución; no hacen falta para reproducir NIMBO. Qué cambió en cada una está en [`firmware/historial/LEEME.md`](../firmware/historial/LEEME.md). Para abrir una en Arduino IDE, ponla en una carpeta con su mismo nombre (por ejemplo `nimbo_fase4_4/nimbo_fase4_4.ino`).

Siguiente: [3. Carcasa](03_carcasa.md).
