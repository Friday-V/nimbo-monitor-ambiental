# Versiones anteriores del firmware

No hacen falta para reproducir NIMBO: la versión final está en `firmware/final/`. Las guardamos para seguir cómo evolucionó. Para abrir una en Arduino IDE, ponla en una carpeta con su mismo nombre.

Las versiones 2.4 a 2.8b (firmware base: cara, cinco estados, cuatro pantallas y mensajes de la IA por USB) no se conservaron como archivos; su resultado está descrito en la bitácora.

| Versión | Qué observamos | Qué cambió |
|---|---|---|
| 2.9 → 3.0 | La interacción no funcionaba: "no es suficientemente interactivo para ser desk pet" | Reescritura: inclinación, toques, voz, caricia con el botón A, sueño y saludo |
| 3.1 | La inclinación iba al revés, el enojo no se notaba, la humedad marcaba 15 puntos de más | Eje corregido, enojo visible, prueba guiada, −15 % de humedad |
| 3.2 | Datos de la prueba guiada en el salón | Umbrales del micrófono relativos al ruido de fondo |
| 3.3 | "Con toques solo se marea" | Sacudida separada de los toques |
| 3.4 | Los toques no se detectaban siempre | Detección de toques por hardware del acelerómetro |
| 3.5 | "CO₂ muy alto" con 465 ppm después de respirarle cerca | Filtro de picos: `min(mediana_30s, promedio_5min)` |
| 3.6–3.7 | "Escucha pero no se nota"; idea del equipo: que las barras de volumen sean su boca | Reacción visible y boca de 5 barras que se inclina con la cara |
| 3.8 | El color de enojo duraba poco; queríamos guardar datos | Color más lento; ajustes e historial en la microSD |
| 3.9 | Dormir al acostarlo, "zzz" al aburrirse, gráficas planas | Sueño por posición, estado aburrido y pantalla HISTÓRICO |
| 4.0 | Elegimos cuatro rutinas de una lista | Saludo de la mañana, aviso de noche, baile al ventilar y resumen del día |
| 4.1 | Los botones contaban como toques; risa rápida; color breve | Filtro de botones, risa más lenta, color más duradero |
| 4.2 | "Ahora es muy difícil que se enoje" | 1 toque = atención, 2–3 = risa, 4 o más = enojo |
| 4.4 | El SCD30 dejaba de medir a veces mientras usábamos la IA | Detecta la falla, reinicia el sensor y reintenta a los 3 s; manda el historial de la microSD a la página web |
| 4.5 | No nos gustaba la cara de dormido (dos rayitas) | Cara nueva combinando dos de 7 propuestas: párpados pesados, cabeceo a los dos lados, boca que ronca y zetas de cuadritos |
| 4.6 (final, en `firmware/final/`) | El botón C se dañó; el SCD30 se trabó una noche con el CO₂ congelado y solo volvía al quitarle la corriente | B = siguiente pantalla; C o B largo = silenciar; silencio desde la página web; aviso de sensor trabado. En hardware, el SCD30 pasó a 5 V |

No hay versión 4.3 en el material del proyecto.
