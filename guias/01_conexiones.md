# 1. Conexiones

NIMBO usa un Seeed Wio Terminal y cuatro sensores. Tres comparten el bus I²C (dos cables de datos donde cada sensor tiene su propia dirección) y el de partículas usa el puerto serie.

## Material

| Pieza | Para qué |
|---|---|
| Seeed Wio Terminal | Microcontrolador con pantalla, botones, joystick, acelerómetro, micrófono, zumbador y lector microSD |
| Sensirion SCD30 | CO₂ por infrarrojo (NDIR) |
| Plantower PMS5003 | Partículas PM1, PM2.5 y PM10 por láser |
| Placa AHT21 + ENS160 | Temperatura y humedad (AHT21) y vapores TVOC (ENS160) |
| Mini protoboard ZY-55 | Regleta: una columna por línea (5 V, GND, 3.3 V, SDA y SCL) |
| Adaptador SMD to DIP | El conector del PMS5003 es de paso fino y no acepta cables Dupont |
| Cables Dupont y microSD (opcional, 16 GB) | La microSD guarda ajustes e historial |

## Pines (conector de 40 pines del Wio Terminal)

| Pin del Wio Terminal | Conexión |
|---|---|
| 1 (3.3 V) | AHT21 y ENS160 |
| 5 V y GND | PMS5003, pines 1 (5 V) y 2 (GND), y alimentación del SCD30; tierra común para todos |
| 3 (SDA) y 5 (SCL) | Bus I²C a 50 kHz: SCD30 `0x61`, AHT21 `0x38`, ENS160 `0x53` |
| 8 (TXD) | PMS5003, pin 4 (RX) |
| 10 (RXD) | PMS5003, pin 5 (TX) |

El PMS5003 necesita 5 V para su ventilador. El SCD30 también va a 5 V: acepta de 3.3 a 5.5 V y a 3.3 V quedaba en el mínimo, con picos de consumo al medir; desde que lo alimentamos a 5 V dejaron de aparecer las fallas de comunicación que veíamos en las pruebas. Sus líneas I²C siguen trabajando a 3 V, así que el bus del Wio no cambia. El AHT21 y el ENS160 van a 3.3 V.

## Fotos

- [Wio Terminal y cableado fuera de la carcasa](../fotos/02_conexiones/03_wio_y_cableado_fuera.jpg)
- [Adaptador del cable del PMS5003](../fotos/02_conexiones/05_adaptador_cable_pms5003.jpg)
- [Conexiones vistas desde atrás](../fotos/02_conexiones/06_conexiones_vista_trasera.jpg)
- [Sensores en su lugar dentro de la carcasa](../fotos/07_ensamble/02_sensores_en_la_pieza_trasera.jpg)

Siguiente: [2. Firmware](02_firmware.md).
