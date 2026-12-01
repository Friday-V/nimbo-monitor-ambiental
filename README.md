# NIMBO

![NIMBO](fotos/00_portada/00_portada.png)

NIMBO es un prototipo de monitor de calidad del aire para interiores con forma de mascota de escritorio. Mide CO₂, partículas de polvo, temperatura, humedad y vapores (TVOC), y lo muestra con una cara cuyos ojos cambian de color según qué tan limpio está el aire. Reacciona a toques, a la inclinación y a la voz. Conectado por USB, guarda los datos y los muestra en una página web con gráficas y un chat con IA.

Proyecto de Ingeniería 1 · Gómez Bravo López Sofía · Grande Montalvo Michel · Velázquez Anaya Frida

| Para… | Ve a |
|---|---|
| Conocer el proyecto | El sitio web: [`docs/index.html`](docs/index.html) |
| Ver cómo lo desarrollamos, qué probamos y qué decidimos | La bitácora: [`BITACORA.md`](BITACORA.md) |
| Reproducirlo | Las guías: [`guias/`](guias/) |
| Ver los datos técnicos en una página | La ficha técnica: [`FICHA.md`](FICHA.md); los datos y sus scripts, en [`datos/`](datos/) |

## Qué contiene

Lo **final** es lo que hace falta para reproducir NIMBO. Lo del **historial** son versiones anteriores que guardamos para seguir la evolución.

| Ruta | Contenido | |
|---|---|---|
| `firmware/final/nimbo_fase4_6/` | Firmware del Wio Terminal, versión 4.6 | Final |
| `firmware/historial/` | Versiones 2.9 a 4.5 y qué cambió en cada una (`LEEME.md`) | Historial |
| `carcasa/final/` | `FRENTE.stl`, `TRASERO.stl` y `BOTONES.stl` para imprimir, y `nimbo_carcasa_v4.scad`, el modelo editable en OpenSCAD | Final |
| `carcasa/historial/` | Modelos v1 a v3 | Historial |
| `pc/nimbo_ia.py` | Programa de la computadora: registro, página web local y chat con Gemini | Final |
| `pc/Iniciar NIMBO.command` | Arranque con doble clic en Mac | Final |
| `pc/probar_nimbo_ia.py` | Prueba larga de la IA con Gemini real (58 respuestas) | Pruebas |
| `pc/requirements.txt` | Dependencias de Python | Final |
| `guias/` | 1 conexiones, 2 firmware, 3 carcasa, 4 programa | Documentación |
| `BITACORA.md` | Bitácora de desarrollo | Documentación |
| `FICHA.md` | Ficha técnica: componentes, cómo decide la cara, funciones y resultados | Documentación |
| `INVENTARIO.md` | Lista de todos los archivos del paquete, con su tipo y tamaño | Documentación |
| `datos/` | Registro de uso, eventos de la IA, scripts y resúmenes | Pruebas |
| `fotos/` | Fotos y capturas, ordenadas por etapa | Documentación |
| `docs/` | Sitio web (GitHub Pages) | Sitio |
| `actividades_de_clase/` | Actividades de la materia que no forman parte de NIMBO (escaneo 3D y soldadura de la XIAO) | Otras |

**Versión final.** El firmware final es la **4.6**: la 4.5 (cara de dormido nueva) con los botones reasignados (B = siguiente pantalla; C o B mantenido 1 s = silenciar), el silencio desde la página web y el aviso de sensor de CO₂ trabado. El SCD30 se alimenta a **5 V** desde el 30 de noviembre (antes 3.3 V, el mínimo de su rango). La **4.4** es la última versión con registro de uso real.

## Cómo reproducirlo

| Paso | Qué necesitas | Guía |
|---|---|---|
| 1. Conectar los sensores | Wio Terminal, SCD30, PMS5003, placa AHT21 + ENS160, mini protoboard y cables | [`guias/01_conexiones.md`](guias/01_conexiones.md) |
| 2. Cargar el firmware | Arduino IDE, placa Seeeduino Wio Terminal y 5 bibliotecas | [`guias/02_firmware.md`](guias/02_firmware.md) |
| 3. Imprimir y armar la carcasa | Impresora 3D, PLA+, 4 tornillos M3 × 10 | [`guias/03_carcasa.md`](guias/03_carcasa.md) |
| 4. Arrancar el programa | Python 3, `pip install -r pc/requirements.txt` y una clave gratuita de Gemini | [`guias/04_programa.md`](guias/04_programa.md) |

NIMBO funciona sin el paso 4: mide, muestra la cara y guarda su historial en la microSD. El programa agrega la IA, la hora y la página web.

```bash
pip install -r pc/requirements.txt
# crea pc/clave_gemini.txt con tu clave (una línea); nunca la subas al repositorio
python3 pc/nimbo_ia.py            # en Mac también: doble clic en pc/Iniciar NIMBO.command
# la página se abre en http://localhost:8000
```

## Resultados principales

Todas las cifras salen de [`datos/`](datos/) o de la [bitácora](BITACORA.md); el resumen técnico está en la [ficha](FICHA.md).

| Qué | Resultado |
|---|---|
| Calibración contra instrumentos | Temperatura −9.6 °C (31.3 contra 21.7 °C), humedad −15 %, CO₂ exterior ≈ 470 ppm con compensación de altitud, PM2.5 de 0 a 250 µg/m³ con humo de cerillo |
| Voz dentro de la carcasa (prueba guiada) | Silencio 802 → 421 y voz 1816 → 1214 (nivel del micrófono): de "no te oye" a "voz OK" |
| Sensores en el registro (1963 lecturas por USB, unas 5.5 h del 24 al 30 de noviembre) | Lecturas con el sensor en estado `ok` (dato válido, no exactitud): AHT21 100 %, PMS5003 99.3 %, SCD30 95.8 %, ENS160 46.3 % (repite un arranque de ~1 h en cada encendido) |
| SCD30 | 5 caídas (24 y 27 de noviembre; la más larga, 10 min). Con la 4.4: 409 de 409 lecturas en estado `ok`, unos 68 min el 29 y 30 de noviembre (parte del mismo registro; prueba corta). El 30 de noviembre se trabó con CO₂ congelado; pasamos su alimentación de 3.3 V a 5 V y dejaron de aparecer las fallas de comunicación que veíamos en las pruebas. La 4.6 avisa si se vuelve a trabar |
| Personalidad de la IA | Prueba corta de 16 respuestas (versión anterior del script): errores de 3 a 0–1. Prueba larga de 58: 3 sin respuesta por saturación del servicio. Botón que habla del CO₂: 26 de 57 antes del cambio, 2 de 10 después |
| Velocidad de la IA | Mediana de 1.1 s en 172 respuestas exitosas; con el modelo final, 87 % en 3 s o menos |

## Lo que falta verificar

- El aviso de la noche y el resumen del día: programados, no comprobados.
- La cara de dormido y los controles de la 4.6 en uso prolongado.
- El SCD30 a 5 V y la estabilización del ENS160 (necesita unas 24 h) en una prueba de varios días.
- Las últimas correcciones del programa en uso prolongado.
- Si la cara se entiende sin explicación: no lo evaluamos con usuarios.

## Publicar el sitio

En GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**, rama `main`, carpeta `/docs`. El sitio queda en `https://<usuario>.github.io/<repositorio>/`. Para verlo sin publicar, sirve la carpeta en tu computadora (`python3 -m http.server -d docs`) y abre `http://localhost:8000`; abierto como archivo, el visor 3D no carga sus modelos. La carpeta `docs/descargas/` lleva los ZIP que enlaza el sitio; se regeneran con `python3 docs/descargas/empaquetar.py`.

## Qué es y qué no es

NIMBO es un prototipo de monitoreo y comunicación ambiental, no un instrumento certificado ni un dispositivo médico. Su estado lo deciden el CO₂, el PM2.5, el PM10 y el índice del ENS160 con cortes definidos por el equipo; una cara feliz no certifica que el aire sea sano.

## Licencia

[MIT](LICENSE): puedes usar, copiar, modificar y compartir el código, los modelos y los textos, siempre que conserves el aviso de copyright y la licencia.

## Uso de IA

El firmware, el programa de la computadora y el modelo de la carcasa se escribieron con Claude (Anthropic); el chat de NIMBO usa Gemini (Google). Los requerimientos, las pruebas, la calibración y las decisiones fueron del equipo. El detalle de quién hizo qué y qué propuestas rechazamos está en la [bitácora, sección 11](BITACORA.md#11-cómo-dirigimos-el-proyecto-y-el-uso-de-ia).
