# NIMBO: bitácora de desarrollo

Gómez Bravo López Sofía · Grande Montalvo Michel · Velázquez Anaya Frida

Proyecto de Ingeniería 1 · Ingeniería en Sistemas Computacionales · Prof. Rafael Pérez Aguirre · IDIT, IBERO Puebla

![Portada de NIMBO](fotos/00_portada/00_portada.png)

## 01. El punto de partida

NIMBO surgió de la idea de hacer que la calidad del aire en un espacio interior fuera algo fácil de percibir, sin depender exclusivamente de números o de tener que consultar constantemente un monitor. Queríamos construir un dispositivo que pudiera medir las condiciones ambientales y comunicarlas de una forma más intuitiva.

La propuesta fue convertirlo en una especie de mascota de escritorio. En lugar de limitarse a mostrar datos, NIMBO tendría una cara, expresiones y respuestas a distintas interacciones. Su apariencia cambiaría dependiendo de las condiciones del ambiente, y también podría reaccionar a los movimientos y acciones de quien lo utilizara.

Para construirlo elegimos el Wio Terminal como plataforma principal, acompañándolo de sensores para medir temperatura, humedad, CO₂ y partículas suspendidas. La pantalla integrada nos permitió desarrollar las expresiones y las distintas interfaces sin necesidad de añadir otra pantalla al dispositivo.

**Lo que queríamos conseguir:**

- Un monitor ambiental capaz de realizar mediciones reales.
- Una interfaz que comunicara las condiciones del ambiente mediante expresiones.
- Interacciones que hicieran al dispositivo más dinámico.
- Un registro de datos que permitiera consultar las mediciones.

## 02. De los componentes a las primeras mediciones

Antes de integrar todos los elementos, trabajamos con los componentes por separado para comprobar sus lecturas y familiarizarnos con su funcionamiento. Esto nos permitió identificar qué información podía obtener cada sensor y preparar el sistema para su integración.

Utilizamos el Wio Terminal y el entorno Arduino IDE para realizar las primeras pruebas. Instalamos las bibliotecas necesarias y verificamos las lecturas mediante el monitor serie.

Los componentes que integran el sistema de medición son:

| Componente | Función |
|---|---|
| SCD30 | Medición de CO₂ |
| PMS5003 | Medición de partículas suspendidas |
| AHT21 | Temperatura y humedad |
| ENS160 | Medición de TVOC |

También comprobamos el funcionamiento de la microSD de 16 GB, con la intención de almacenar información directamente en el dispositivo.

Una vez que las pruebas individuales funcionaron, comenzamos a reunir los componentes en un mismo sistema. Para organizar las conexiones utilizamos una mini protoboard ZY-55 como regleta de distribución, compartiendo el bus I²C entre los sensores compatibles y utilizando comunicación serial para el PMS5003.

El conector del PMS5003 requirió un adaptador SMD a DIP para poder trabajar con el cableado que teníamos disponible.

![Wio Terminal y cableado](fotos/02_conexiones/03_wio_y_cableado_fuera.jpg)

![Adaptador SMD a DIP del cable del PMS5003](fotos/02_conexiones/05_adaptador_cable_pms5003.jpg)

### Integración eléctrica

| Conexión | Componentes |
|---|---|
| 3.3 V | AHT21 y ENS160 |
| 5 V y GND | PMS5003 y SCD30 |
| SDA y SCL | Bus I²C compartido |
| TXD y RXD | Comunicación serial con PMS5003 |

Al principio el SCD30 también estaba conectado a 3.3 V. Más adelante lo pasamos a 5 V (sección 05).

Con los componentes funcionando y las conexiones organizadas, comenzamos a desarrollar la interfaz y el comportamiento del dispositivo.

## 03. Darle forma a NIMBO

Además de la parte electrónica, necesitábamos resolver cómo acomodar los componentes dentro de una carcasa que protegiera el sistema y permitiera utilizarlo cómodamente.

Partimos del modelo tridimensional oficial del Wio Terminal publicado por Seeed y de un modelo inicial de NIMBO que hicimos nosotros. La primera versión que generó la IA estaba mal diseñada: no respetaba las medidas reales de los componentes. Le pasamos ambos modelos y después medimos cada componente, considerando también el espacio que ocupaban los cables y conectores.

La distribución que definimos colocaba el Wio Terminal en la parte superior, con la pantalla al frente. El PMS5003 se acomodaría en la base, mientras que los sensores restantes quedarían próximos a una zona perforada que permitiera el contacto con el ambiente. La protoboard y el cableado se organizarían en el espacio restante.

Con estas medidas desarrollamos un modelo paramétrico en OpenSCAD, dividido en tres piezas: FRENTE, TRASERO y BOTONES.

### Evolución del modelo

- **Versión 1.** Primeras posiciones de la pantalla, el joystick y los botones. No respetaba las medidas reales.
- **Versión 2.** Rehicimos la distribución a partir del modelo oficial del Wio Terminal, nuestro modelo inicial y nuestras medidas.
- **Versión 3.** Modificamos la ventana frontal, las holguras del joystick y la distribución de las rejillas tomando como referencia la ubicación de los componentes.
- **Versión 4.** Corregimos la geometría para obtener archivos STL que pudieran exportarse correctamente.

Durante el desarrollo también encontramos que la altura inicialmente propuesta no era suficiente para acomodar los componentes. Por ello, aumentamos la altura de 95 a 110 mm, conservando las dimensiones de ancho y fondo.

El modelo final quedó en 82 × 110 × 60 mm.

![Las tres piezas del modelo final (versión 4)](fotos/05_modelo_carcasa/render_stl_v4.png)

### Fabricación

Una vez terminado el modelo, exportamos las piezas y las preparamos en PrusaSlicer para imprimirlas en la impresora del laboratorio.

Utilizamos PLA+ blanco para la carcasa y PLA+ rojo para los botones, buscando mantener una apariencia sencilla y destacar algunos elementos del dispositivo.

| Parámetro | Configuración |
|---|---|
| Impresora | Prusa MK4S n.º 2 |
| Boquilla | HF 0.4 mm |
| Perfil | 0.20 mm SPEED |
| Relleno | 15 % |
| Material | Elegoo Rapid PLA+ blanco y PLA+ rojo |
| Soportes | Desde la base |

Los primeros intentos no lograron adherirse correctamente a la cama de impresión. Incorporamos una balsa de impresión y, con este ajuste, obtuvimos las piezas completas. Posteriormente imprimimos los botones en rojo para añadir un contraste visual a la carcasa.

![Laminado en PrusaSlicer](fotos/06_impresion/09_laminado_prusaslicer.jpg)

![Impresión en proceso](fotos/06_impresion/12_impresion_en_proceso.jpg)

### Ensamble

Con las piezas impresas, montamos el Wio Terminal en la estructura posterior y acomodamos los sensores, la protoboard y el cableado en sus posiciones.

El PMS5003 quedó ubicado en la base, mientras que el SCD30 y la placa que integra el AHT21 y el ENS160 se colocaron cerca de las perforaciones de la carcasa.

Después de cerrar el dispositivo y colocar los botones, realizamos el primer encendido con todos los componentes integrados.

![Sensores en la pieza trasera](fotos/07_ensamble/02_sensores_en_la_pieza_trasera.jpg)

![Ensamble interior](fotos/07_ensamble/14_armado_por_dentro.jpg)

![Primer encendido con todo integrado](fotos/07_ensamble/19_primer_armado.jpg)

## 04. Construir su personalidad

La pantalla del Wio Terminal se convirtió en el elemento principal de comunicación de NIMBO. Desde las primeras versiones trabajamos en una interfaz que pudiera representar el estado ambiental mediante expresiones, en lugar de depender únicamente de cifras.

Desarrollamos diferentes estados de ánimo y una organización de pantallas que permitiera consultar información, revisar el historial y acceder a los ajustes.

La expresión de NIMBO se relaciona con las mediciones ambientales. Para establecer los estados, definimos una escala que combina los valores de CO₂ y PM2.5, tomando como referencia el valor más desfavorable entre ambos.

| Estado | CO₂ | PM2.5 |
|---|---|---|
| Feliz | Menos de 650 ppm | Menos de 9 µg/m³ |
| Tranquilo | 650–1000 ppm | 9–15 µg/m³ |
| Atento | 1000–1500 ppm | 15–35 µg/m³ |
| Preocupado | 1500–2000 ppm | 35–55 µg/m³ |
| Alerta | Más de 2000 ppm | Más de 55 µg/m³ |

Estos valores nos permitieron establecer una referencia para el comportamiento visual de NIMBO y ajustar las expresiones durante las pruebas.

![Expresiones de NIMBO](fotos/10_expresividad/caras_39.png)

### Las primeras interacciones

Después de desarrollar las expresiones, comenzamos a trabajar en la manera en que NIMBO podía responder a las acciones del usuario.

Queríamos que no se limitara a cambiar de estado según las mediciones, sino que también tuviera comportamientos que reforzaran su carácter de mascota de escritorio.

Incorporamos interacciones mediante toques, inclinación, voz y botones, además de comportamientos relacionados con el descanso y la actividad.

A lo largo de las pruebas modificamos las respuestas para que fueran más reconocibles en la pantalla y para que cada acción tuviera una reacción diferenciada.

| Interacción | Respuesta |
|---|---|
| Un toque | Pone atención y ladea la cabeza |
| Dos o tres toques | Se ríe |
| Cuatro o más toques | Se enoja |
| Botón A | Caricia |
| Inclinarlo | Desplaza los ojos hacia el lado de la inclinación |
| Acostarlo | Se duerme |
| Levantarlo | Despierta |
| Hablarle | La boca sigue el volumen de la voz |

También incorporamos comportamientos que ocurren sin una interacción directa. Después de ocho minutos sin actividad, NIMBO muestra una expresión de aburrimiento y, a los veinte minutos, entra en estado de sueño.

![NIMBO feliz](fotos/11_version_final/22_nimbo_feliz.jpg)

![NIMBO enojado después de cuatro toques](fotos/11_version_final/23_nimbo_enojado.jpg)

## 05. Refinar el comportamiento y las mediciones

A medida que comenzamos a utilizar NIMBO con todos sus componentes integrados, realizamos ajustes en el firmware para mejorar la respuesta de los sensores y de las interacciones.

Las modificaciones surgieron de observar el comportamiento del dispositivo en el salón y en casa, y de revisar las lecturas obtenidas durante las pruebas.

### Ajustes de medición

Durante las pruebas encontramos diferencias entre las lecturas de temperatura del dispositivo y las de un termómetro de referencia. La temperatura medida por NIMBO era mayor, principalmente por las condiciones dentro de la carcasa.

También comparamos la humedad con un higrómetro y revisamos la lectura de CO₂ en exterior.

| Variable | Observación | Ajuste |
|---|---|---|
| Temperatura | 31.3 °C en NIMBO frente a 21.7 °C de referencia | Compensación de −9.6 °C |
| Humedad | Aproximadamente 15 puntos por encima | Ajuste de −15 % |
| CO₂ | Lectura exterior cercana a 470 ppm | Compensación de altitud |
| PM2.5 | Incremento durante prueba con humo de cerillo | Sin ajuste |

Estas comparaciones nos permitieron ajustar las lecturas y continuar con las pruebas del dispositivo.

En pruebas largas, el sensor de CO₂ llegó a trabarse: seguía respondiendo, pero dejaba de medir. Lo teníamos alimentado a 3.3 V, el mínimo de su rango de operación, así que pasamos su alimentación a 5 V. Con ese cambio dejaron de aparecer las fallas de comunicación que veíamos en las pruebas. Además, la versión final del firmware detecta si el sensor se traba y lo avisa.

### Mejoras en las interacciones

La respuesta a la voz, los toques y la inclinación fue una de las partes que más modificamos durante el desarrollo.

En las primeras pruebas, algunas interacciones no se reconocían correctamente o no se distinguían visualmente. Por ello, incorporamos una prueba guiada en el menú de ajustes que permitía observar los valores registrados por el micrófono durante diferentes situaciones.

Con esta información ajustamos los umbrales de detección y modificamos el comportamiento de las expresiones.

También diferenciamos los toques de las sacudidas, modificamos la respuesta de enojo y ajustamos la duración de algunas animaciones.

![Prueba guiada en el salón: la voz no se distinguía del ruido](fotos/09_interaccion_prueba_guiada/20_prueba_guiada_salon.jpg)

![Prueba guiada después del ajuste](fotos/09_interaccion_prueba_guiada/21_prueba_guiada_ajustada.jpg)

### Evolución del firmware

En lugar de desarrollar cada función de forma aislada, fuimos incorporando modificaciones sobre las versiones existentes y comprobando su comportamiento en el dispositivo.

Así avanzó en cuatro etapas:

- **2.9 a 3.4, interacción:** toques, inclinación, voz, caricia, sueño y la prueba guiada.
- **3.5 a 3.9, expresividad:** filtro para que un respiro cercano no dispare el CO₂, boca animada con barras de volumen, historial en la microSD y pantalla de gráficas.
- **4.0 a 4.2, rutinas:** saludo de la mañana, aviso de noche, baile al ventilar, resumen diario y escala de toques.
- **4.4 a 4.6, versión final:** recuperación del sensor de CO₂ y aviso cuando se traba, historial en la página web, nueva cara de dormido y botones reasignados.

![Boca animada con barras](fotos/10_expresividad/boca_preview.png)

![Pantalla del historial](fotos/10_expresividad/historico_39.png)

## 06. NIMBO conectado a la computadora

Finalmente, desarrollamos un programa en Python para conectar NIMBO con una computadora mediante USB. Esta integración permitió ampliar la consulta de información y añadir una interfaz web.

![Página web de NIMBO](fotos/12_programa_pc/panel_v3.png)

### Funciones integradas

- Registro de mediciones mediante USB.
- Almacenamiento de datos en CSV.
- Página local con la expresión de NIMBO y las lecturas en vivo.
- Gráficas de CO₂ y PM2.5.
- Consulta de periodos de 1, 6 y 24 horas.
- Chat con IA (Gemini).
- Comunicación entre la computadora y la pantalla del dispositivo.
- Aviso para realizar pausas después de periodos prolongados de uso.

Durante las pruebas de integración ajustamos la comunicación USB, la ejecución de las respuestas del chat y el comportamiento de las gráficas. También modificamos la interfaz para conservar un diseño más sencillo y acorde con el resto del proyecto.

## Versiones y archivos

Todo el material está en este repositorio. Cada versión anterior se conserva para poder abrir cualquier etapa y comparar cómo cambió el código o el modelo.

| Qué | Versión final | Versiones anteriores |
|---|---|---|
| Firmware del Wio Terminal | 4.6: `firmware/final/nimbo_fase4_6/` | 2.9 a 4.5: `firmware/historial/` |
| Carcasa | v4: `carcasa/final/` (STL y modelo OpenSCAD) | v1 a v3: `carcasa/historial/` |
| Programa de la computadora | `pc/nimbo_ia.py` y `pc/Iniciar NIMBO.command` | — |
| Prueba del chat | `pc/probar_nimbo_ia.py` | — |
| Instrucciones paso a paso | `guias/` | — |
| Fotos y capturas por etapa | `fotos/` | — |
| Mediciones registradas | `datos/` | — |

## NIMBO terminado

NIMBO reúne un sistema de medición ambiental, una interfaz gráfica basada en expresiones, un conjunto de interacciones y una plataforma de consulta de datos.

El desarrollo permitió integrar sensores, programación de microcontroladores, modelado paramétrico, fabricación mediante impresión 3D y programación de una interfaz para computadora en un solo prototipo.

### Lo que conseguimos

| Propósito | Resultado |
|---|---|
| Medir el ambiente | Lecturas de CO₂, PM1, PM2.5, PM10, temperatura, humedad y TVOC |
| Comunicar el estado | Cinco estados de ánimo representados por expresiones |
| Interactuar | Toques, inclinación, voz, botón y posición |
| Registrar información | Historial en microSD y registro en computadora |
| Consultar datos | Página web con gráficas y chat |
| Fabricar el dispositivo | Carcasa de tres piezas impresa en PLA+ |

### Lo que aprendimos durante el desarrollo

La integración de los componentes fue una parte fundamental del proyecto. Las pruebas nos permitieron identificar diferencias entre el funcionamiento individual de los sensores y su comportamiento dentro del dispositivo terminado.

También aprendimos que el diseño físico, la programación y la interfaz no podían trabajarse completamente por separado. Las modificaciones de la carcasa influían en el espacio disponible, en la distribución de los sensores y en el funcionamiento de las interacciones.

El desarrollo de NIMBO fue un proceso de diseño, prueba y ajuste. Cada modificación surgió de observar el prototipo, identificar qué queríamos mejorar y comprobar el resultado en el dispositivo.

### Limitaciones

- **IA gratuita.** El chat usa Gemini en su nivel gratuito, porque el proyecto no tiene presupuesto para un servicio de pago. A veces tarda o no responde porque el servicio está saturado o se acabó la cuota del día; el programa reintenta solo.
- **Sensor de CO₂.** Después del cambio a 5 V no hicimos una prueba de varios días. Si vuelve a trabarse, la versión final lo detecta y pide desconectar y volver a conectar NIMBO.
- **Depende de la computadora.** La IA, la hora y la página web llegan por USB. Sin computadora, NIMBO sigue midiendo, guarda su historial y muestra su cara.
- **Sin verificar.** El aviso de noche y el resumen diario están programados, pero no los comprobamos. El sensor de TVOC necesita tiempo encendido para dar valores confiables.

## Cómo dirigimos el proyecto y el uso de IA

Ninguno de nosotros tenía experiencia programando microcontroladores ni con modelado 3D profesional, así que usamos la IA (Claude) para escribir el código y el modelo de la carcasa. Nuestro trabajo fue dirigirla: decidir qué debía hacer cada versión, probarla y aceptarla o rechazarla.

Trabajamos siempre con el mismo ciclo. Primero pedíamos algo concreto y medible, como que NIMBO estuviera feliz solo por debajo de 650 ppm. Después cargábamos la versión en NIMBO y la usábamos en el salón, en casa y en exterior. Con lo que observábamos reuníamos evidencia: fotos de la pantalla, lecturas del monitor serie, mediciones con instrumentos y los registros de la computadora. Con esa evidencia decidíamos si el cambio se quedaba, se ajustaba o se descartaba. También revisábamos los archivos y la documentación para que fueran claros y entendibles.

Así resolvimos los problemas más importantes:

| Lo que encontramos | La evidencia que dimos | El resultado |
|---|---|---|
| El primer modelo de la carcasa estaba mal diseñado | Le pasamos el modelo 3D oficial del Wio Terminal y nuestro modelo inicial de NIMBO, y después las medidas de cada componente | Una carcasa a la medida, que pasó de 95 a 110 mm de alto para que todo cupiera |
| La temperatura salía muy alta | Termómetro: 21.7 °C reales contra 31.3 °C de NIMBO | Compensación de −9.6 °C |
| No distinguía la voz dentro de la carcasa | Valores de la prueba guiada en el salón | Detección de voz según el ruido del lugar |
| El sensor de CO₂ dejaba de medir | Pruebas con la IA apagada y una noche completa de registro que mostró el sensor trabado | Reinicio automático, alimentación a 5 V y aviso de sensor trabado |
| El chat repetía lo mismo y a veces contradecía los datos | Pruebas del chat después de cada cambio, marcando qué respuestas fallaban | Errores de 3 a entre 0 y 1 de cada 16 respuestas |

Las propuestas de la IA las evaluamos con criterios propios. Bajamos el corte de Feliz de 800 a 650 ppm, porque para nosotros ese estado tenía que significar aire realmente bueno. Ajustamos el enojo a 4 toques para que se notara sin costar trabajo. Y pedimos que, en el chat, NIMBO hablara de todo el ambiente y no solo del CO₂.

Las ideas que implementó el equipo fueron sobre todo criterios estéticos: la boca hecha con las barras de volumen, la paleta de colores, la escala de toques, que se durmiera al acostarlo, las rutinas del día, el estilo tierno de sus mensajes, la cara de dormido y los botones rojos. También resolvimos los problemas técnicos y físicos que fueron surgiendo en el camino, como las fallas de adherencia en la impresora, que corregimos con una balsa de impresión.

| La IA (Claude) | El equipo |
|---|---|
| Escribió el firmware y el programa de la computadora | Definimos el concepto, los objetivos y los criterios de aceptación |
| Generó el modelo de la carcasa a partir de nuestro modelo inicial y nuestras medidas | Hicimos el modelo inicial, medimos los componentes, corregimos el modelo, imprimimos y armamos |
| Programó la prueba guiada y la prueba del chat | Hicimos las pruebas de calibración y probamos cada versión en el dispositivo y en la página web |
| Propuso soluciones a los problemas que reportamos | Dimos retroalimentación con evidencia y tomamos las decisiones finales |

En el producto, Gemini (Google) genera las respuestas del chat de NIMBO.
