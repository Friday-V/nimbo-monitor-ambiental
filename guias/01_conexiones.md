# 1. Conexiones

**Objetivo.** Conectar los cuatro sensores al Wio Terminal. Tres comparten el bus I²C (dos cables de datos, una dirección por sensor) y el de partículas usa el puerto serie.

## Qué necesitas

- Seeed Wio Terminal.
- Sensirion SCD30 (CO₂), Plantower PMS5003 (partículas) y una placa AHT21 + ENS160 (temperatura, humedad y vapores).
- Una mini protoboard ZY-55 como regleta, con una columna por línea: 5 V, GND, 3.3 V, SDA y SCL.
- Un adaptador SMD to DIP para el PMS5003, porque su conector es de paso fino y no acepta cables Dupont.
- Cables Dupont y, si quieres guardar historial, una microSD.

## Pasos

1. **Alimentación.** Lleva el 5 V, el GND y el 3.3 V del Wio (pin 1) a sus columnas de la protoboard. Todos los sensores comparten la tierra.
2. **Sensores a 5 V.** Conecta el PMS5003 (pin 1 a 5 V y pin 2 a GND) y el SCD30. El PMS5003 necesita 5 V para su ventilador; el SCD30 acepta de 3.3 a 5.5 V y a 5 V trabaja con margen.
3. **Sensores a 3.3 V.** Conecta el AHT21 y el ENS160 a la columna de 3.3 V.
4. **Bus I²C.** Une los SDA de los tres sensores I²C al pin 3 del Wio y los SCL al pin 5.
5. **Puerto serie del PMS5003.** Su pin 4 (RX) va al pin 8 del Wio (TXD) y su pin 5 (TX) al pin 10 (RXD).

| Pin del Wio Terminal | Va a |
|---|---|
| 1 (3.3 V) | AHT21 y ENS160 |
| 5 V y GND | PMS5003 y SCD30; tierra común |
| 3 (SDA) y 5 (SCL) | SCD30 `0x61`, AHT21 `0x38` y ENS160 `0x53` |
| 8 (TXD) y 10 (RXD) | PMS5003, pines 4 (RX) y 5 (TX) |

## Cómo saber que funcionó

Con el firmware cargado ([guía 2](02_firmware.md)), la pantalla DATOS muestra las lecturas de los cuatro sensores. El ENS160 tarda cerca de una hora en pasar de «calentando» a dar datos.

## Fotos

- [Wio Terminal y cableado fuera de la carcasa](../fotos/02_conexiones/03_wio_y_cableado_fuera.jpg)
- [Adaptador del cable del PMS5003](../fotos/02_conexiones/05_adaptador_cable_pms5003.jpg)
- [Conexiones vistas desde atrás](../fotos/02_conexiones/06_conexiones_vista_trasera.jpg)
- [Sensores en su lugar dentro de la carcasa](../fotos/07_ensamble/02_sensores_en_la_pieza_trasera.jpg)

Siguiente: [2. Firmware](02_firmware.md).
