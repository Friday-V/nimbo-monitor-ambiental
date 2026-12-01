# 4. Programa de la computadora

**Objetivo.** Conectar NIMBO a la computadora para guardar sus lecturas, ver la página web con gráficas y platicar con él. NIMBO funciona sin este paso; el programa agrega el registro largo, la página, la IA y la hora para sus rutinas.

## Qué necesitas

- Python 3 y las dependencias: `pip install -r pc/requirements.txt`.
- Una clave gratuita de Gemini (Google AI Studio). Guárdala en `pc/clave_gemini.txt`, en una sola línea. **Nunca la subas al repositorio**: `.gitignore` ya la excluye.

## Pasos

1. Conecta NIMBO por USB y cierra el Monitor Serie de Arduino.
2. Arranca el programa con `python3 pc/nimbo_ia.py`. En Mac también puedes hacer doble clic en `pc/Iniciar NIMBO.command`. Si no encuentra el puerto, indícalo: `--puerto COM5` en Windows o `--puerto /dev/cu.usbmodem…` en Mac.
3. La página se abre sola en `http://localhost:8000`.

## Qué vas a ver

- La cara y el estado de NIMBO, sus valores en vivo y gráficas de CO₂ y PM2.5 de 1, 6 y 24 horas, que incluyen el historial de su microSD.
- Un chat para platicar con NIMBO; sus respuestas también salen en su pantalla.
- El botón **Silenciar NIMBO**, en el encabezado.

El programa guarda junto a él `nimbo_datos.csv` (las lecturas) y `nimbo_ia_log.txt` (el registro); ninguno se sube al repositorio.

## Probar la IA

`python3 pc/probar_nimbo_ia.py` pone a NIMBO en 10 situaciones y pide 58 respuestas reales a Gemini (clics del botón, mensajes de chat, avisos y saludos). Revisa cada una y guarda el reporte en `pc/resultados_prueba.txt`. Tarda unos 7 minutos.

## Analizar los datos

Los scripts de `datos/` recalculan las cifras de la documentación. Ver [`datos/README.md`](../datos/README.md).
