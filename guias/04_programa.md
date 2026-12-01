# 4. Programa de la computadora

`pc/nimbo_ia.py` lee a NIMBO por USB, guarda cada lectura, sirve una página web local con gráficas y un chat, y usa Gemini para los mensajes de NIMBO. NIMBO funciona sin él; lo que se pierde es la IA, la hora y la página web.

## Preparar

1. Python 3.
2. Dependencias:

```bash
pip install -r pc/requirements.txt
```

   `pyserial` es obligatoria; `certifi` es opcional y evita el error `CERTIFICATE_VERIFY_FAILED` en algunas Mac.
3. Clave de Gemini (Google AI Studio, nivel gratuito): crea `pc/clave_gemini.txt` con la clave en una sola línea. **Nunca la subas al repositorio**: `.gitignore` ya la excluye. También sirve la variable de entorno `GEMINI_API_KEY`.

## Ejecutar

1. Conecta NIMBO por USB y **cierra el Monitor Serie de Arduino** (solo un programa puede usar el puerto).
2. Arranca el programa:

```bash
python3 pc/nimbo_ia.py                       # busca el puerto solo
python3 pc/nimbo_ia.py --puerto COM5         # Windows
python3 pc/nimbo_ia.py --sin-ia              # solo lee datos, para probar el cable
```

   En Mac también puedes hacer doble clic en `pc/Iniciar NIMBO.command`.
3. La página se abre en `http://localhost:8000`. En el encabezado, el botón **Silenciar NIMBO** apaga o prende su sonido (útil si el botón C del dispositivo no responde). Si el sensor de CO₂ se traba, la página avisa en el chat que hay que desconectar y volver a conectar NIMBO.

El programa crea junto a él `nimbo_datos.csv` (lecturas) y `nimbo_ia_log.txt` (registro); ninguno se sube al repositorio.

## Probar la IA

```bash
python3 pc/probar_nimbo_ia.py
```

Es la prueba larga: pone a NIMBO en 10 situaciones (cuarto cerrado de noche, aire bueno, calor, frío, humo, sensores caídos, recién encendido, mensajes raros y cambios de estado) y pide 58 respuestas reales a Gemini: 23 clics del botón, 28 mensajes de chat, 4 avisos de cambio de estado y 3 saludos. Revisa cada respuesta y guarda el reporte en `pc/resultados_prueba.txt`. Tarda unos 7 minutos. Una versión anterior y más corta del script (16 respuestas) no se conservó.

## Analizar los datos

Los scripts de `datos/` recalculan las cifras de la documentación con la biblioteca estándar de Python. Ver [`datos/README.md`](../datos/README.md).
