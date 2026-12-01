# NIMBO: bitácora de desarrollo

Gómez Bravo López Sofía · Grande Montalvo Michel · Velázquez Anaya Frida · Proyecto de Ingeniería 1

![Portada de NIMBO](fotos/00_portada/00_portada.png)

NIMBO es un prototipo de monitor de calidad del aire para interiores con forma de mascota de escritorio. Mide CO₂, partículas de polvo, temperatura, humedad y vapores (TVOC), y lo muestra con una cara cuyos ojos cambian de color según qué tan limpio está el aire. Reacciona a toques, a la inclinación y a la voz. Conectado por USB, guarda los datos y los muestra en una página web con gráficas y un chat con IA.

**Cómo leer esta bitácora.** Está organizada por las preguntas que hicieron avanzar el proyecto, no por versión del firmware. Cada sección dice qué buscábamos, qué probamos, qué decidimos y qué resultó. El detalle de cada versión está en [`firmware/historial/LEEME.md`](firmware/historial/LEEME.md); los pasos para reproducir NIMBO, en [`guias/`](guias/); los datos que respaldan las cifras, en [`datos/`](datos/); y el estado de cada dato (confirmado, parcial o pendiente), en la [ficha de referencia](FICHA.md).

| Dato | Valor |
|---|---|
| Lugar de uso y pruebas | Puebla, México, a unos 2140 m de altitud |
| Firmware final | 4.6 (`firmware/final/`). Suma a la 4.5 (cara de dormido nueva) los botones reasignados (B = siguiente pantalla, C o B largo = silenciar), el silencio desde la página web y el aviso de sensor de CO₂ trabado |
| Última versión probada en uso real | 4.4 |
| Carcasa final | Modelo v4 (`carcasa/final/`), impresa en PLA+ |
| IA usada en el desarrollo | Claude (Anthropic), modelo Claude Opus 5.5 |
| IA dentro del producto | Gemini (Google, nivel gratuito), para el chat y los mensajes de NIMBO |

## Estado del prototipo

| Verificado en el dispositivo | Sin verificar |
|---|---|
| Lectura de los cuatro sensores y calibración contra instrumentos | Aviso de la noche (22:00) y resumen del día (20:00): programados, no comprobados |
| Cinco estados con filtro de picos de CO₂ | La cara de dormido de la 4.5 y los controles de la 4.6 en uso prolongado |
| Toques, inclinación y voz con la prueba guiada; caricia con el botón A; sueño al acostarlo | El SCD30 a 5 V en uso continuo de varios días |
| Saludo de la mañana y baile al ventilar | Estabilización del ENS160, que necesita unas 24 h encendido |
| Recuperación del SCD30: 409 de 409 lecturas en estado `ok` con la 4.4 (unos 68 min) | Las últimas correcciones del programa (pausas, avisos de CO₂ e historial en la web) en uso prolongado |
| Registro por USB, página web con gráficas y chat | Si alguien que no conoce NIMBO lo entiende solo con la cara (no lo evaluamos con usuarios) |

## 1. Qué queríamos lograr

Antes de integrar nada, comprobamos que cada componente funcionara por separado: instalamos en Arduino IDE la placa Wio Terminal y las bibliotecas de los sensores, revisamos cada lectura en el monitor serie y probamos la microSD.

Después definimos el concepto: una **mascota de escritorio** que muestre el estado del aire con una expresión, sin obligar a leer cifras. Fijamos cuatro objetivos:

1. Medir la calidad del aire con sensores reales.
2. Comunicar el estado sin cifras.
3. Responder a la interacción del usuario.
4. Registrar los datos en una computadora.

Y tres criterios para aceptar cada versión:

- umbrales basados en referencias (EPA para partículas y guías de ventilación para CO₂);
- comportamiento de mascota: reaccionar y tener rutinas;
- estabilidad: no alarmarse por picos momentáneos, como al respirar cerca.

**Decisión de diseño.** El color de los ojos representa el aire; las reacciones cambian la forma de los ojos y la boca. En el firmware 4.5, las reacciones (¡YA!, sorpresa, mareo) conservan el color del aire; la caricia, la risa y el saludo muestran unos segundos la cara Feliz, en lima. Más adelante sumamos una regla para la personalidad: NIMBO es un **monitor ambiental, no un policía del CO₂**.

## 2. Hardware: sensores y conexiones

Usamos un Seeed Wio Terminal (microcontrolador con pantalla de 2.4", botones, joystick, acelerómetro, micrófono, zumbador y microSD) y cuatro sensores: SCD30 (CO₂ por infrarrojo), PMS5003 (partículas por láser), AHT21 (temperatura y humedad) y ENS160 (vapores, estimados). Una mini protoboard ZY-55 hace de regleta, con una columna por línea (5 V, GND, 3.3 V, SDA y SCL).

| Pin del Wio Terminal | Conexión |
| --- | --- |
| 1 (3.3 V) | AHT21 y ENS160 |
| 5 V y GND | PMS5003 (pines 1 y 2) y SCD30 (desde el 30 de noviembre; antes iba a 3.3 V, ver sección 8); tierra común |
| 3 (SDA) y 5 (SCL) | Bus I²C a 50 kHz: SCD30 0x61, AHT21 0x38, ENS160 0x53 |
| 8 (TXD) y 10 (RXD) | PMS5003, pines 4 (RX) y 5 (TX) |

**Problema.** El conector del PMS5003 es de paso fino y no acepta cables Dupont. **Solución:** un adaptador SMD to DIP.

![Adaptador SMD to DIP del cable del PMS5003](fotos/02_conexiones/05_adaptador_cable_pms5003.jpg)

*Figura 1. Adaptador del cable del PMS5003.*

## 3. Primera versión: medir y mostrarlo con una cara

Las primeras versiones del firmware (2.4 a 2.8b) armaron la base: cara de ojos paramétricos, cinco estados de ánimo, cuatro pantallas (OJOS, DATOS, HISTÓRICO y AJUSTES) y mensajes de la IA por USB. Probamos varias propuestas de ojos y elegimos una.

**Problema.** Con 800 ppm de CO₂ la cara seguía en "Feliz". Para nosotros ese nivel ya no es aire bueno. **Decisión:** Feliz solo por debajo de 650 ppm (2.8b).

El estado lo deciden cuatro variables: CO₂, PM2.5, PM10 y el índice de calidad del aire (1 a 5) que calcula el ENS160. Gana la más desfavorable; el índice del ENS160 no puede llevar a NIMBO a Alerta. Temperatura, humedad, TVOC y PM1 solo se muestran.

| Estado | Color de los ojos | CO₂ (ppm) | PM2.5 (µg/m³) | PM10 (µg/m³) | Índice ENS160 |
| --- | --- | --- | --- | --- | --- |
| Feliz | Lima | < 650 | < 9 | < 15 | 1 |
| Tranquilo | Lima | 650–1000 | 9–15 | 15–45 | 2 |
| Atento | Marfil | 1000–1500 | 15–35 | 45–100 | 3 |
| Preocupado | Coral | 1500–2000 | 35–55 | 100–150 | 4 o 5 |
| Alerta | Coral | > 2000 | > 55 | > 150 | — |

Los cortes son del equipo. En PM2.5, 9, 35 y 55 µg/m³ coinciden con los cortes del índice de la EPA (2024) y 15 con la guía de 24 h de la OMS (2021); en PM10, 15 y 45 coinciden con las guías de la OMS. Esas referencias están pensadas para promedios de 24 h, y NIMBO las aplica a un promedio de 5 minutos, así que sus estados no equivalen a las categorías oficiales. Los cortes de CO₂ son nuestros: 1000 ppm se usa mucho como referencia de ventilación, pero no es un límite de salud.

Cada variable usa un promedio móvil de 5 minutos. Para empeorar de estado basta cruzar un corte; para mejorar hay que bajar un margen por debajo (por ejemplo, 50 ppm de CO₂), para que la cara no parpadee entre dos estados.

## 4. La carcasa: de las medidas a la pieza impresa

**Medir.** Hicimos un primer modelo a partir del modelo 3D oficial del Wio Terminal (publicado por Seeed) y un boceto de la idea. Medimos cada componente con los cables puestos, porque los Dupont aumentan el espacio necesario, y redactamos el encargo de diseño: 82 × 95 × 60 mm por fuera, pared de 2.5 mm, holgura de 0.2–0.3 mm y rejillas de 1.5–2 mm.

| Componente | Medida (mm) |
| --- | --- |
| Wio Terminal | 72 × 57 × 12; 30 de fondo con cables |
| SCD30 | 35 × 24 × 7; 35 × 40 con cables soldados |
| AHT21 + ENS160 | 25 × 35 × 7 |
| PMS5003 | 50 × 37 × 21 |
| Mini protoboard | 30 × 20 × 10; unos 30 de alto con cables |

**Decisión de distribución.** Wio Terminal arriba con la pantalla al frente; PMS5003 acostado en la base; SCD30 y AHT21/ENS160 de canto contra una pared perforada; protoboard a un costado.

**Modelar.** Con el modelo inicial, la foto de la idea, las medidas y el encargo, la IA generó un modelo paramétrico en OpenSCAD con tres piezas (FRENTE, TRASERO y BOTONES), clips para el Wio, ranuras para los sensores, rejillas, tornillos M3 y comprobaciones automáticas de que todo cabe. Revisamos cada versión y pedimos cambios.

**Problema.** Con 95 mm de alto no cabían los componentes; el modelo calculó un mínimo de unos 109 mm. **Decisión:** subir el alto a 110 mm y conservar el ancho y el fondo.

| Versión | Cambio principal |
| --- | --- |
| v1 | Primera distribución; posiciones de pantalla, joystick y botones provisionales |
| v2 | Posiciones reales del modelo oficial; funda del joystick, empujadores para A/B/C, micrófono y zumbador en su lugar |
| v3 | Ventana que deja ver todo el panel, más holgura para el joystick y rejillas del PMS5003 ubicadas con nuestra foto |
| v4 (final) | Geometría corregida para que el STL saliera sin errores |

```cpp
// v1: medidas provisionales          // v2: medidas del modelo oficial
pant_x = 4;    // [Medir]              pant_x = 11.6;   // [STEP]
joy_x  = 62;   // [Medir]              joy_x  = 63.57;  // [STEP]
```

![Vista 3D de las tres piezas del modelo v4](fotos/05_modelo_carcasa/render_stl_v4.png)

*Figura 2. Las tres piezas del modelo final (v4).*

**Imprimir.** Laminamos en PrusaSlicer (Prusa MK4S del laboratorio, boquilla 0.4 mm, perfil 0.20 mm SPEED, relleno 15 %, soportes solo desde la base) en PLA+ blanco. **Problema:** los dos primeros intentos se despegaron de la cama. **Decisión:** activar la balsa (*raft*); el tercer intento salió completo. Después reimprimimos los botones en PLA+ rojo como acento de color.

![Impresión en proceso](fotos/06_impresion/12_impresion_en_proceso.jpg)

*Figura 3. Impresión en la Prusa MK4S del laboratorio.*

**Armar.** Fijamos el Wio Terminal con sus clips, colocamos el PMS5003 en la base y los otros sensores contra la pared perforada, acomodamos la protoboard y cerramos con tornillos. **Problema detectado:** ya armado, NIMBO sentía los golpes pero casi no distinguía la voz, aunque la pieza frontal tiene orificios frente al micrófono. Lo resolvimos con calibración (sección 6), sin cambiar la carcasa.

![PMS5003, SCD30 y placa AHT21/ENS160 en su lugar](fotos/07_ensamble/02_sensores_en_la_pieza_trasera.jpg)

*Figura 4. Sensores en su lugar.*

![Primer encendido](fotos/07_ensamble/19_primer_armado.jpg)

*Figura 5. Primer encendido ya armado.*

## 5. Calibración contra instrumentos

Durante una semana comparamos a NIMBO armado con instrumentos en el salón, en casa y en exterior. Con cada diferencia le dimos a la IA el valor medido y el de referencia para aplicar la corrección.

| Variable | Comparamos con | Encontramos | Ajuste |
| --- | --- | --- | --- |
| Temperatura | Termómetro | 31.3 °C contra 21.7 °C reales, por el calor dentro de la carcasa | −9.6 °C |
| Humedad | Higrómetro | Unos 15 puntos de más | −15 % |
| CO₂ | Aire exterior | Unas 470 ppm, el valor esperado | Compensación de altitud a 2140 m |
| PM2.5 | Humo de cerillo | Subió de 0 a 250 µg/m³ y regresó a 0 | Ninguno |

**Resultado.** Con las compensaciones, la temperatura y la humedad coincidieron con nuestros instrumentos en los distintos entornos. El humo de cerillo comprueba que el sensor de partículas responde, no su exactitud, y nuestros instrumentos no estaban certificados: es una calibración práctica, no de laboratorio.

## 6. Hacerlo una mascota: interacción

Las primeras versiones interactivas no funcionaban como esperábamos; se lo planteamos así a la IA: "no es suficientemente interactivo para ser desk pet". En las versiones 2.9 a 3.4 se reescribió la interacción (inclinación, toques, voz, caricia con el botón A, sueño y saludo) y la probamos siempre en el dispositivo armado.

**La voz.** Para el micrófono no bastaba con decir "no me oye"; necesitábamos números. Desde la 3.1, la pantalla de AJUSTES tiene una **prueba guiada** que pide silencio, voz y una palmada, y mide también toques e inclinación. La corrimos en el salón y en casa, y con esos valores la detección de voz pasó a ser relativa al ruido del lugar: voz = 1.6 veces el ruido de fondo.

| Medición (nivel del micrófono, sin unidades) | Antes del ajuste | Después del ajuste |
| --- | --- | --- |
| Silencio | 802 | 421 |
| Voz | 1816 (no se distinguía) | 1214 (correcta) |
| Palmada | 2982 | 2138 |

![Prueba guiada en el salón](fotos/09_interaccion_prueba_guiada/20_prueba_guiada_salon.jpg)

*Figura 6. Prueba guiada en el salón, antes del ajuste: "Voz no te oye".*

![Prueba guiada después del ajuste](fotos/09_interaccion_prueba_guiada/21_prueba_guiada_ajustada.jpg)

*Figura 7. Después del ajuste: todo correcto.*

**Los toques.** No se detectaban siempre, y con muchos toques NIMBO "solo se mareaba". Separamos la sacudida de los toques (3.3) y pasamos a la detección de toques por hardware del acelerómetro (3.4); el monitor serie confirmó 19 toques contados. Luego ajustamos cuántos toques hacen falta para enojarse: con 6 no se notaba; con 8 costaba demasiado; quedó una escala de **1 toque = atención, 2–3 = risa, 4 o más = enojo ("¡YA!")** (4.2). También dejamos de contar los botones como toques, porque NIMBO se enojaba al acariciarlo (4.1).

| Acción | Respuesta de NIMBO |
| --- | --- |
| 1 toque | Pone atención: "¿sí?" |
| 2 o 3 toques | Se ríe |
| 4 o más toques | Se enoja: "¡YA!" |
| Botón A | Caricia |
| Inclinarlo | Los ojos se van al lado que queda abajo |
| Acostarlo | Se duerme; despierta al levantarlo |
| Hablarle | La boca sigue el volumen (solo mide volumen, no graba) |
| 8 min sin interacción | Se aburre; a los 20 min se duerme |

## 7. Que se le entienda: estabilidad y expresividad

**Falsas alarmas.** NIMBO marcaba "CO₂ muy alto" con 465 ppm después de respirarle cerca. Desde la 3.5 el estado usa el menor de dos valores, así que un pico breve no lo cambia pero un cuarto que se va cargando sí:

```cpp
co2Efectivo = min(mediana_ultimos_30s, promedio_5min);
```

**Una boca que escucha.** NIMBO detectaba la voz pero no se notaba. Propusimos que las barras de volumen fueran su boca: desde la 3.7 es una boca de 5 barras que sigue la voz y se inclina con la cara.

**Reacciones que se vean.** El color de enojo y la risa duraban muy poco o se movían muy rápido; los hicimos más lentos (3.8 y 4.1). Pedimos que se durmiera al acostarlo y mostrara "zzz" al aburrirse, y gráficas menos planas en su pantalla (3.9).

**Rutinas.** De una lista de propuestas elegimos cuatro (4.0): saludo de la mañana, aviso de noche, baile al ventilar y resumen del día. Comprobamos en el dispositivo el saludo y el baile; el aviso de noche y el resumen no.

**La cara de dormido.** La de dos rayitas no nos gustaba. Elegimos entre 7 propuestas y combinamos dos: párpados pesados, cabeceo a los dos lados, boca que ronca de 3 barras y zetas de cuadritos. Es el único cambio de la 4.5 y falta verlo en el dispositivo.

![Expresiones de NIMBO](fotos/10_expresividad/caras_39.png)

*Figura 8. Expresiones de NIMBO.*

![Boca de barras](fotos/10_expresividad/boca_preview.png)

*Figura 9. La boca de barras: escuchando, inclinado, pensando y hablando.*

![Pantalla HISTÓRICO](fotos/10_expresividad/historico_39.png)

*Figura 10. Pantalla HISTÓRICO.*

![Cara de dormido de la 4.5](fotos/10_expresividad/cara_dormido_45.png)

*Figura 11. Cara de dormido de la 4.5 (vista generada a partir del código).*

![NIMBO feliz](fotos/11_version_final/22_nimbo_feliz.jpg)

*Figura 12. NIMBO feliz.*

![NIMBO enojado](fotos/11_version_final/23_nimbo_enojado.jpg)

*Figura 13. Enojado después de 4 toques.*

## 8. El sensor de CO₂ que dejaba de medir

**Problema.** A veces el SCD30 dejaba de mandar datos, siempre mientras usábamos la IA. Con la IA apagada no falló, ni moviéndolo.

**Evidencia.** El registro de la computadora (`datos/nimbo_datos.csv`) muestra 5 caídas, el 24 y el 27 de noviembre; la más larga duró 10 minutos, y la 4.2 no la recuperaba sola.

**Decisión (4.4).** El firmware diagnostica la falla, reinicia el sensor por software (comando 0xD304) y vuelve a intentar a los 3 s, sin volver a calentarlo. La 4.4 también manda el historial de la microSD a la página web.

**Resultado.** Desde que usamos la 4.4, el 29 y 30 de noviembre: **409 de 409 lecturas con el SCD30 en estado `ok`** (una cada 10 s, unos 68 minutos en dos sesiones). Esas 409 lecturas son parte del registro acumulado, no un ensayo aparte. Fue una prueba corta.

**Problema (30 de noviembre).** Con la 4.4 encendida toda la noche, el SCD30 se trabó de las 01:39 a cerca de las 08:00 y otra vez a las 11:34: seguía respondiendo por I²C, pero el CO₂ se quedó congelado en 2005 ppm. El reinicio por software no lo recuperó (858 intentos), y esta vez no coincidió con respuestas de la IA ni con sonidos. Solo volvía a medir al quitarle la corriente.

**Evidencia.** Según la hoja de datos de Sensirion, el SCD30 se alimenta con 3.3 a 5.5 V y tiene picos de consumo al medir; lo teníamos a 3.3 V, justo en el mínimo.

**Decisión.** Dos cambios:

- **Hardware:** pasamos la alimentación del SCD30 de 3.3 V a 5 V. Sus líneas I²C siguen a 3 V, así que el bus del Wio no cambia.
- **Firmware 4.6:** si el sensor se traba varias veces seguidas, NIMBO deja de reiniciarlo cada pocos segundos y pide en la pantalla y en la página web desconectarlo y volverlo a conectar.

**Resultado.** Con el SCD30 a 5 V dejaron de aparecer las fallas de comunicación que veíamos en las pruebas. Lo observamos en las pruebas posteriores al cambio; no lo tomamos como prueba definitiva de la causa.

## 9. La computadora y la IA

Le pedimos a la IA un programa en Python (`pc/nimbo_ia.py`) que:

1. lee por USB las lecturas de NIMBO cada 10 s y las guarda en un CSV;
2. muestra en `http://localhost:8000` la cara, los datos, gráficas de CO₂ y PM2.5 (1, 6 y 24 h, incluido el historial de la microSD) y un chat;
3. envía las lecturas a Gemini, que responde como NIMBO en la web y en la pantalla del dispositivo;
4. le manda la hora a NIMBO y sugiere una pausa tras 50 minutos de uso continuo de la computadora.

**La personalidad de la IA fue la dificultad más larga.** Primero repetía lo mismo; luego respondía demasiado corto; luego hablaba casi solo del CO₂: cada clic del botón decía algo como "CO₂ en 1581 ppm, abre una ventana". En el registro, **26 de 57** respuestas del botón antes del 29 de noviembre hablaban del CO₂ o de ventilar. A veces contradecía los datos (llamó "sauna" a un cuarto con 19 °C).

- **Decisiones del equipo.** Comparamos cuatro estilos para el botón (ocurrente, tierno, sarcástico y dramático) y elegimos **tierno**; chat natural y cálido; explicaciones de 4–5 frases cuando se pregunta cómo funciona algo; y que hable también de temperatura, humedad, polvo y olores.
- **Cambios en el programa.** El programa, no la IA, elige el tema y el enfoque de cada clic (6 temas × 5 enfoques, sin repetir) y le pasa solo los datos de ese tema con un diagnóstico calculado; además revisa cada respuesta (largo, datos sin lectura, contradicciones) y pide otra hasta 2 veces.
- **Cómo lo medimos.** Después de cada cambio corrimos un script de prueba con Gemini real. La versión corta (un saludo, 8 clics y 7 preguntas al chat: 16 respuestas) no se conservó; con ella, las respuestas con error bajaron **de 3 a entre 0 y 1 de 16**. La versión larga es el `pc/probar_nimbo_ia.py` actual: 58 respuestas en 10 situaciones; en ella, 3 no llegaron porque el servicio estaba saturado. Los reportes no se conservaron. En el uso registrado, el botón pasó a hablar del CO₂ en **2 de 10** respuestas (muestra pequeña).

Ejemplos reales del 30 de noviembre: *"Se siente mucha humedad. Mejor no secar ropa adentro."* y *"Me da sueñito por el CO₂. ¿Abrimos la ventana un rato?"*.

Otros problemas del programa, encontrados al usarlo:

| Lo que observamos | Solución |
| --- | --- |
| Mientras la IA respondía, se congelaba la lectura del USB | La IA corre en un hilo aparte |
| No había respuesta con el Monitor Serie de Arduino abierto | Aviso de puerto ocupado; el programa no deja que otro programa use el mismo cable |
| La segunda versión de las gráficas web "se veía muy hecha por IA" | Regresamos al diseño original; ahora dibuja igual que la pantalla HISTÓRICO |
| Con el CO₂ cerca de un umbral, 7 avisos en 12 minutos | Un cambio se avisa solo si dura 2 minutos, máximo uno cada 10 |
| Sin internet, el error se repetía cada 30 s | Un solo aviso y reintento automático |
| La página no mostraba el historial guardado en NIMBO | Al conectarse pide el historial de la microSD y lo agrega a las gráficas |

![Página web de NIMBO](fotos/12_programa_pc/panel_v3.png)

*Figura 14. Página web local de NIMBO.*

![Gráfica web de 6 h](fotos/12_programa_pc/grafica_web_6h.png)

*Figura 15. Gráfica de 6 h en la página web, con el mismo dibujo que la pantalla HISTÓRICO.*

## 10. Resultados

| Objetivo | Evidencia | Estado |
| --- | --- | --- |
| Medir con sensores reales | CO₂, partículas, temperatura, humedad y vapores; los cuatro primeros, comparados con instrumentos y corregidos. En 1963 lecturas por USB (unas 5.5 h, 24 a 30 de noviembre), lecturas con el sensor en estado `ok`: AHT21 100 %, PMS5003 99.3 %, SCD30 95.8 % | Cumplido como prototipo; vapores solo como referencia (ENS160: 46.3 % `ok`, porque repite su arranque de ~1 h en cada encendido) |
| Comunicar sin cifras | Cinco estados con tres colores, umbrales del equipo apoyados en referencias, filtro de picos e histéresis | Implementado; falta evaluar con usuarios que se entienda sin explicación |
| Responder a la interacción | Toques, inclinación y voz comprobados con la prueba guiada; botón A y posición probados en el dispositivo; saludo y baile verificados | Cumplido; aviso de noche y resumen del día sin verificar |
| Registrar en una computadora | Registro por USB, página web con gráficas de 1, 6 y 24 h y chat; historial propio en la microSD. Respuesta de la IA: mediana 1.1 s en 172 respuestas exitosas (1.1 s y 87 % en 3 s o menos con el modelo final) | Cumplido; depende de la computadora y falta uso prolongado |

**Lo que aprendimos.**

- Probar cada versión en el dispositivo armado fue clave: los toques perdidos, la voz atenuada y la falsa alarma de CO₂ solo aparecieron en uso real.
- Reportar con datos funcionó mejor que describir el problema: los valores de la prueba guiada y de los instrumentos llevaron a correcciones precisas.
- La IA aceleró la programación y el modelado; las decisiones de comportamiento, estética y calibración fueron nuestras.

## 11. Cómo dirigimos el proyecto y el uso de IA

No teníamos experiencia programando microcontroladores ni con modelado paramétrico. Usamos la IA (Claude) para escribir el código y el modelo, y nos encargamos de dirigirla: qué debía hacer cada versión, cómo probarla y si se aceptaba.

**Nuestro ciclo de trabajo.**

1. **Pedir algo medible**, por ejemplo "Feliz solo por debajo de 650 ppm" o "4 toques = enojo".
2. **Probar en uso real:** cargar cada versión y usarla en el salón con gente, en casa y en exterior; para el chat, con Gemini real.
3. **Reunir evidencia:** fotos de la pantalla, lecturas del monitor serie, valores de la prueba guiada, mediciones con instrumentos, el CSV y el registro, y los reportes de prueba de la IA.
4. **Decidir:** aceptar, ajustar o rechazar, y volver a probar.

| Lo que reportamos | Evidencia que dimos | Resultado |
| --- | --- | --- |
| Temperatura demasiado alta | Termómetro: 21.7 °C reales contra 31.3 °C de NIMBO | Compensación de −9.6 °C |
| No detectaba la voz | Prueba guiada en el salón: silencio 802, voz 1816 | Umbrales relativos al ruido de fondo |
| "CO₂ muy alto" con aire limpio | Foto de la pantalla con 465 ppm | Filtro de picos |
| Se enojaba al acariciarlo | Prueba repetida con el botón A | Los botones dejaron de contar como toques |
| El SCD30 dejaba de medir | Registro con las caídas y prueba con la IA apagada | Diagnóstico y reinicio automático (4.4); alimentación a 5 V y aviso de sensor trabado (4.6) |
| El chat repetía lo mismo | Ejemplos de respuestas y reportes de prueba | Instrucciones nuevas y revisión automática |

**Ideas y decisiones del equipo:** el corte de 650 ppm para Feliz; la boca de barras; la escala de toques; que duerma al acostarlo y muestre "zzz" al aburrirse; la risa más lenta y el color más duradero; las cuatro rutinas; regresar las gráficas al diseño original; el estilo tierno de la IA; "monitor ambiental, no policía del CO₂"; la cara de dormido de la 4.5; la balsa para imprimir y los botones rojos.

**Propuestas que rechazamos o cambiamos:**

| Propuesta | Decisión | Motivo |
| --- | --- | --- |
| Feliz por debajo de 800 ppm | Cambiada a 650 ppm | 800 ppm no es aire bueno |
| Enojo con 6 y luego 8 toques | Cambiada a 4 toques | Primero no se notaba; después costaba demasiado |
| Risa rápida y color de transición breve | Modificadas | No se veían bien en el dispositivo |
| Segunda versión de las gráficas web | Rechazada | "Se veía muy hecha por IA" |
| Instrucciones del chat | Modificadas varias veces | Respuestas repetitivas, luego muy cortas, luego centradas en el CO₂ |
| "Consejo dramático" | Descartado | Repetitivo |
| Frases preparadas con un modelo más grande | Descartadas | Tardaban más de 15 s |
| Quitar el tema del aire del botón | Descartado | Se alejaba de la función de NIMBO |

**Quién hizo qué.**

| La IA (Claude) | El equipo |
| --- | --- |
| Escribió el firmware y el programa de la computadora | Definimos el concepto, los objetivos, los requerimientos y los criterios de aceptación |
| Generó el modelo paramétrico de la carcasa a partir de nuestro modelo, medidas y foto | Hicimos el modelo inicial y medimos los componentes |
| Programó la prueba guiada y el script de prueba de la IA | Diseñamos y realizamos las pruebas de calibración con termómetro, higrómetro, lectura en exterior y humo |
| Propuso soluciones a los problemas que reportamos y analizó los registros que le mandamos | Probamos cada versión en el dispositivo y con Gemini real, y dimos retroalimentación con evidencia |
| Apoyó la redacción de la documentación | Cableamos, laminamos, imprimimos y armamos; revisamos la documentación y tomamos las decisiones finales |

## 12. Limitaciones y pendientes

| Limitación | Por qué | Qué hicimos |
| --- | --- | --- |
| La IA es gratuita | No hay presupuesto para una API de pago. Usamos `gemini-flash-lite-latest`; `gemini-flash-latest` respondía mejor pero tardaba más de 15 s | Modelo rápido como principal y el otro de respaldo |
| A veces el servicio no responde | En el nivel gratuito Google responde 503 (saturado) o 429 (límite de solicitudes). En una prueba de 58 mensajes, 3 fallaron por 503; en el registro, la noche del 29 al 30 de noviembre hubo 25 min seguidos de 429 | El programa reintenta solo y avisa en el chat |
| Las respuestas varían | La IA no contesta igual dos veces y a veces se equivoca | La revisión automática reduce los errores, no los elimina |
| Necesita computadora e internet | NIMBO no usa su Wi-Fi: el Wio tiene 192 KB de RAM, la cara usa unos 100 KB y al encender quedan unos 73 KB; la conexión segura con la IA pide más memoria, la clave quedaría en el dispositivo y cada consulta congelaría la animación | Sin computadora, NIMBO sigue midiendo, guarda su historial y muestra su cara y gráficas |
| Historial de la página web | Solo guarda lo que recibe mientras el programa está abierto | Al conectarse pide a NIMBO el historial de la microSD |
| No es un instrumento certificado | Sensores de bajo costo, calibración práctica y cortes del equipo; no mide otros contaminantes como monóxido de carbono u ozono | Una cara feliz indica que CO₂, partículas y el índice del ENS160 están bajo nuestros cortes, no que el aire sea sano. NIMBO no es un dispositivo médico |

**Pendientes.** Una prueba larga de varios días con la 4.6 (para confirmar el SCD30 a 5 V, estabilizar el ENS160 y ver la cara de dormido), verificar el aviso de la noche y el resumen del día, y evaluar con usuarios si la cara comunica mejor que un número.

## Anexo: archivos del proyecto

| Carpeta | Contenido |
| --- | --- |
| [`firmware/final/`](firmware/final/) | Firmware 4.6 del Wio Terminal |
| [`firmware/historial/`](firmware/historial/) | Versiones 2.9 a 4.5 y qué cambió en cada una |
| [`carcasa/final/`](carcasa/final/) | `FRENTE.stl`, `TRASERO.stl`, `BOTONES.stl` y el modelo editable `nimbo_carcasa_v4.scad` |
| [`carcasa/historial/`](carcasa/historial/) | Modelos v1 a v3 |
| [`pc/`](pc/) | Programa de la computadora, prueba de la IA, arranque para Mac y dependencias |
| [`datos/`](datos/) | Registro de uso, eventos de la IA y los scripts que calculan las cifras de esta bitácora |
| [`guias/`](guias/) | Conexiones, firmware, carcasa y programa, paso a paso |
| [`fotos/`](fotos/) | Fotos y capturas, ordenadas por etapa |
| [`docs/`](docs/) | Sitio web del proyecto |
