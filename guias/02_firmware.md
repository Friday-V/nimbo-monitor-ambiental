# 2. Firmware

**Objetivo.** Cargar en el Wio Terminal el programa que lee los sensores, dibuja la cara y reacciona. La versión final es la 4.6: `firmware/final/nimbo_fase4_6/nimbo_fase4_6.ino`.

## Qué necesitas

- Arduino IDE con la placa **Seeeduino Wio Terminal** (paquete de placas de Seeed).
- Estas bibliotecas: TFT_eSPI y LIS3DHTR (vienen con la placa), Seeed Arduino FS, SparkFun SCD30, SparkFun ENS160 y Adafruit PM25 AQI.
- Opcional: una microSD, para guardar ajustes e historial.

## Pasos

1. Instala la placa y las bibliotecas.
2. Abre `nimbo_fase4_6.ino` dentro de su carpeta `nimbo_fase4_6/`.
3. Elige el puerto del Wio Terminal y súbelo.
4. Abre el Monitor Serie a 115200 baudios: la primera línea dice `# NIMBO fase 4.6`. Ciérralo antes de usar el programa de la computadora, porque solo un programa puede usar el puerto a la vez.

## Cómo se usa

| Control | Qué hace |
|---|---|
| Botón A | En la cara, caricia; en otra pantalla, regresa a la cara. Mantenido 1 s, pantalla TEST |
| Botón B | Siguiente pantalla: OJOS, DATOS, HISTÓRICO y AJUSTES. Mantenido 1 s, silencia |
| Botón C | Silencia |
| Clic del joystick | Pide un comentario de la IA (con el programa de la computadora abierto) |
| AJUSTES → prueba guiada | Mide silencio, voz, palmada, toques e inclinación y ajusta los umbrales al lugar |

**Cómo saber que funcionó.** NIMBO muestra su cara y, tras unos minutos, se pone en un estado de color según el aire. Si lo tocas una vez, pone atención; si le hablas, su boca se mueve.

## Versiones anteriores

`firmware/historial/` guarda las versiones 2.9 a 4.5 para seguir la evolución; no hacen falta para reproducir NIMBO. Qué cambió en cada una está en [`firmware/historial/LEEME.md`](../firmware/historial/LEEME.md). Para abrir una en Arduino IDE, ponla en una carpeta con su mismo nombre.

Siguiente: [3. Carcasa](03_carcasa.md).
