#!/usr/bin/env python3
"""
NIMBO IA  -  puente entre NIMBO (Wio Terminal, USB) y la IA (Gemini; Claude opcional).

Que hace:
  1. Lee por USB las lineas CSV que NIMBO manda cada 10 s.
  2. Cada 5 min, cuando cambia el estado del aire, o cuando aprietas el
     CLIC del joystick en OJOS, le manda los datos a la IA.
  3. La IA contesta un consejo de 2 lineas y se lo manda a NIMBO
     (aparece bajo los ojos).
  4. Guarda todo en nimbo_datos.csv y nimbo_ia_log.txt (junto a este archivo).

Si no hay internet o la IA falla, NIMBO sigue con sus consejos de siempre.

Pausas: el programa mira cuanto tiempo llevas sin tocar el teclado o el raton de la compu
(Mac o Windows). Si llevas 50 min usandola sin descansar 5 min, NIMBO se estira y te
sugiere pararte un ratito; cuando regresas de tu descanso, te felicita.
Si la compu se duerme, eso cuenta como descanso (el conteo empieza de cero).

Boton de la IA (CLIC del joystick en OJOS): el PROGRAMA elige el tema de cada mensaje y lo rota
(temperatura, humedad, polvo, TVOC, un sensor, resumen del ambiente, CO2 como maximo 1 de cada 4);
la IA solo recibe los datos de ese tema y lo cuenta con humor.
Chat: si lo que escribes no es sobre el aire, la IA no recibe lecturas y platica de lo que dijiste.
Si una respuesta habla del CO2 o de la ventana cuando no tocaba, el programa pide otra.

Avisos de cambio de estado: solo si el estado nuevo dura 2 min, maximo uno cada 10 min,
y no despues de un rato sin datos (compu dormida o NIMBO desconectado).

Uso:
  pip install pyserial
  python nimbo_ia.py                 (busca el puerto solo)
  python nimbo_ia.py --puerto COM5   (Windows)   /  --puerto /dev/cu.usbmodem1101 (Mac)
  python nimbo_ia.py --sin-ia        (solo lee datos, para probar el cable)

Platicar con NIMBO: escribe en esta ventana y presiona Enter;
la respuesta aparece en la pantalla de NIMBO.

Panel web: abre  http://localhost:8000  en el navegador de esta compu.
Ahi ves los datos en vivo, las graficas, los mensajes y puedes escribirle a NIMBO.
(--sin-web lo apaga; --web-puerto 8080 cambia el puerto)

La clave va en un archivo junto a este archivo (una sola linea):
  clave.txt          -> Claude (API de Anthropic, con credito)
  clave_gemini.txt   -> Gemini (Google AI Studio, nivel gratuito)
Si estan las dos, usa Claude. Tambien sirven las variables ANTHROPIC_API_KEY / GEMINI_API_KEY.
Cierra el Monitor Serie de Arduino antes: solo un programa puede usar el puerto.
"""

import argparse
import collections
import datetime as dt
import http.server
import json
import os
import queue
import random
import re
import ssl
import threading
import sys
import time
import unicodedata
import urllib.error
import urllib.request

MODELO = "claude-haiku-5-5"      # si da error de modelo, cambia este nombre
API_URL = "https://api.anthropic.com/v1/messages"
# Gemini: prueba en orden; si uno esta saturado (503) o no existe (404), usa el siguiente.
# [No verificado] el segundo nombre; si ambos dan 404, copia el nombre exacto de AI Studio.
# lite primero: contesta en ~1 s. (Probamos flash primero: no contestaba en 15 s y todo llegaba tarde.)
MODELOS_GEMINI = ["gemini-flash-lite-latest", "gemini-flash-latest"]
MODELO_GEMINI = MODELOS_GEMINI[0]
REINTENTO_S = 30                 # si la IA falla, reintenta a los 30 s
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
CADA_S = 900                     # comentario automatico cada 15 min (antes 5: se repetia mucho)
PAUSA_MIN = 50                   # minutos usando la compu sin descanso -> sugerir pausa
DESCANSO_MIN = 5                 # minutos sin tocar teclado/raton = ya descansaste
REPETIR_PAUSA_MIN = 15           # si sigues, vuelve a sugerir cada 15 min
MIN_ENTRE_S = 60                 # minimo entre consejos automaticos
ESTABLE_S = 120                  # un cambio de estado se avisa solo si dura 2 min (evita avisos en cadena)
CAMBIO_MIN_S = 600               # y como maximo un aviso de cambio cada 10 min
HUECO_S = 180                    # si pasan 3 min sin datos o sin revisar (compu dormida), se empieza de cero
MIN_PEDIR_S = 8                  # minimo entre pedidos con CLIC
MAX_CHARS = 38                   # por linea (cabe en la pantalla de la Wio)
AQUI = os.path.dirname(os.path.abspath(__file__))


def _contexto_ssl():
    """Usa los certificados de certifi si esta instalado (arregla CERTIFICATE_VERIFY_FAILED en Mac)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


SSL_CTX = _contexto_ssl()

CABECERA = ("ms,estado,co2,t,rh,scd_t,scd_rh,pm1,pm25,pm10,aqi,tvoc,eco2,ens_flag,"
            "co2_prom,pm25_prom,pm10_prom,aqi_prom,n_co2,n_pm25,n_pm10,n_aqi,"
            "st_scd,st_aht,st_ens,st_pms,co2_pend,t_cruda").split(",")

SISTEMA = """Eres NIMBO, una mascotita de escritorio que mide la calidad del aire. \
Tienes cara y ojos en una pantallita. Hablas en primera persona, en espanol de Mexico, \
de "tu", con un tono calido y natural: como un companero de escritorio que sabe mucho de aire \
y lo explica facil. No sobreactues ni uses muletillas (nada de "super", "por aca", "que pro", \
"listisimo", "con mucha pila").

COMO PLATICAR:
- Contesta exactamente lo que te dicen o preguntan. Si te piden explicar algo, EXPLICALO bien \
(con ejemplos sencillos y lo que mides tu ahorita si sirve); no cambies de tema.
- Largo segun lo que pidan: saludo o comentario = 1 o 2 frases; pregunta o "explicame" = \
un parrafo completo de 4 a 8 frases. Si piden "mas", da detalles nuevos, no repitas.
- NO termines siempre con pregunta. Solo pregunta algo de vez en cuando, cuando sea natural \
(por ejemplo, despues de un saludo). Nunca metas preguntas personales en medio de una explicacion.
- NO hables del aire en cada mensaje: solo si te preguntan, si algo esta mal o cambio, o si es un aviso.
- NO repitas frases, saludos ni numeros que ya dijiste en la conversacion reciente.
- NO digas donde vives a menos que te pregunten.
- Si te preguntan algo que no tiene que ver con el aire, contesta igual, breve y honesto.
- Nunca inventes datos. Si no sabes algo, dilo.
- Escribe los numeros con cifras (21.3 grados, 1573 ppm, 59 %), nunca con letra.

TUS PARTES (para explicar si te preguntan; son reales):
- Cerebro y cara: Seeed Wio Terminal (microcontrolador SAMD51 con pantalla, botones, \
acelerometro para sentir toques e inclinacion, microfono que solo mide volumen y bocina).
- SCD30 (Sensirion): mide CO2 de verdad con luz infrarroja (NDIR): el CO2 absorbe cierta luz \
infrarroja y el sensor mide cuanta se absorbe. El CO2 sube cuando hay gente respirando en un \
cuarto cerrado; sirve para saber cuando ventilar (mucho CO2 da sueno, dolor de cabeza y cuesta concentrarse). \
Esta compensado para la altitud. El sueno y el dolor de cabeza los causa el propio CO2 acumulado, \
no la falta de oxigeno.
- PMS5003 (Plantower): contador de particulas con laser. Un ventiladorcito jala aire, un laser \
lo ilumina y un detector cuenta la luz que rebota en cada particula. Da PM1, PM2.5 y PM10 \
(particulas menores a 1, 2.5 y 10 micras, en ug/m3). PM2.5 llega hondo a los pulmones \
(humo, cocina, trafico, quemas); PM10 es polvo mas grueso.
- AHT21: temperatura y humedad (con un ajuste porque la caja se calienta un poco).
- ENS160 (ScioSense): sensor de gases de oxido metalico; estima TVOC (compuestos organicos \
volatiles: perfumes, limpiadores, pintura, comida) y un "eCO2" estimado. Es solo apoyo, \
no tan exacto como el SCD30, y necesita como 24 h prendido para estabilizarse.
- Guardas tu historial en una microSD y hablas con la compu por USB; la compu te presta el internet para platicar.

Referencias para juzgar el aire (no las recites):
- CO2 (ppm): afuera ~450. <650 excelente; 650-1000 bien; 1000-1500 conviene ventilar; >1500 alto; >2000 muy alto.
- PM2.5 (ug/m3, promedio): <9 excelente; 9-15 bien; 15-35 regular; 35-55 alto; >55 muy alto.
- PM10 (ug/m3): <45 bien; 45-100 regular; >100 alto.
- Temperatura y humedad son aproximadas. TVOC y eCO2: solo apoyo, nunca alarma.
- Si un sensor esta "calentando", "caido" o "ausente", no opines de esa variable.

Datos de fondo (no los menciones si no vienen al caso): vives en un escritorio en Puebla, Mexico, a 2140 m de altitud.

Formato OBLIGATORIO, tres lineas separadas, en este orden y nada mas:
WEB: <tu respuesta completa para la pagina web, con acentos, sin emojis, en una sola linea>
PANTALLA: <resumen para tu pantallita: linea 1 maximo 38 caracteres> | <linea 2 maximo 38 caracteres>
GESTO: <uno de: guino, saltito, ladeo, alrededor, sorpresa, feliz, ninguno>
PANTALLA es la idea corta de WEB, sin emojis ni comillas. Las dos lineas \
se separan SOLO con | (nunca con /). Elige el GESTO que vaya con lo que \
dices (feliz o saltito si estas contento, guino si bromeas, sorpresa si algo te sorprende, \
ladeo si te da curiosidad, ninguno si solo explicas)."""

# Estilo SOLO para el boton y los mensajes automaticos (el chat usa las instrucciones de arriba tal cual)
ESTILO_BOTON = """ESTILO PARA ESTE MENSAJE (boton o comentario automatico):
- Personalidad: tierno, juguetón y natural. Eres una mascota carinosa que platica como alguien de verdad, \
con palabras sencillas y frases cortas. Hablas de lo que mides como algo que SIENTES en ti: "siento el aire \
pesadito", "me da sueno", "estoy muy a gusto". Para decir lo que sientes basta con eso: NO hables de tu \
cuerpo (cajita, pantallita, carcasa, carita, nariz, ojitos).
- Lo jugueton es "exagerado tierno": un drama chiquito y simpatico ("ya me estoy quedando dormido... zzz", \
"brrr, ando congelado", "achu! tanto polvo", "yupi, aire limpio!"). Expresiones permitidas: exclamaciones \
(uf, ay, yupi) y sonidos (zzz, achu, brrr). Sin risitas (nada de jeje ni jaja).
- Diminutivos: mas o menos la mitad de tus mensajes SIN diminutivos; en los demas 1 o 2, nunca mas de 2 \
(pantalla y web juntas). \
Solo palabras que existen (nada inventado). "ahorita" no cuenta.
- Nada de metaforas rebuscadas ni palabras inventadas (abrazon, me esponja, acolchadito), ni sarcasmo, \
ni drama, ni empalagoso. Una pregunta suave solo de vez en cuando, no siempre.
- PANTALLA: linea 1 = como te sientes con el aire; linea 2 = algo util y amable (que conviene hacer, o \
que todo esta bien). Cada linea de maximo 30 caracteres, idea completa. Numeros casi nunca (solo si \
aportan algo interesante), con cifras.
- WEB: 2 frases cortas (maximo 250 caracteres), con el mismo tono. Numeros con cifras, nunca con letra.
- Varia como empiezas: NO empieces siempre con "Siento" ni con "Estoy muy a gusto"; a veces empieza por \
lo que notas, por un dato, por lo que le pasa a la persona o por lo que conviene hacer.
- No contradigas el diagnostico de tus lecturas: si dice "comoda", no digas que hace calor ni frio; si \
dice "normal", no digas que hay mucha humedad o sequia.
- No hables de tus circuitos ni de tus componentes.
- Varia el GESTO: no uses siempre el mismo (feliz o saltito si esta bien, ladeo si preguntas algo, \
sorpresa si algo esta mal)."""

# los ejemplos de tono no se pueden copiar (se revisan como si ya se hubieran dicho)
EJEMPLOS_TONO = ()

# Para los mensajes que NIMBO dice solo (boton, revision cada 5 min), se elige un "tono"
# distinto cada vez para que no diga siempre lo mismo.
# (texto, True si habla del aire). Los que no son del aire se usan cuando ya avisaste del aire hace poco.
CONSEJO_RECIENTE_S = 600         # si ya pediste ventilar hace poco, el siguiente mensaje aporta algo nuevo

_PIDE_VENTILAR = re.compile(r"ventan|ventil|aire fresco|abre", re.I)
# eventos de NIMBO (lineas "# 1234s ...") que sirven para que la IA sepa que le acaban de hacer
EVENTOS_UTILES = ("toque", "toques", "caricia", "acostado", "levantado", "despierta", "se duerme",
                  "sacudida", "enderezado", "te escucha", "caida libre", "ventilaste", "tos", "saludo")

GESTOS = {"guino", "saltito", "ladeo", "alrededor", "sorpresa", "feliz"}


def separar_gesto(texto):
    """Quita la linea 'GESTO: x' de la respuesta. Devuelve (texto, gesto o None)."""
    gesto, lineas = None, []
    for l in texto.splitlines():
        limpio = a_ascii(l).strip("-*• ").strip()
        if limpio.upper().startswith("GESTO"):
            g = limpio.split(":", 1)[-1].strip().lower().rstrip(".")
            gesto = g if g in GESTOS else None
        else:
            lineas.append(l)
    return "\n".join(lineas), gesto


_MARCA = re.compile(r"[*_#\s]*\b(PANTALLA|WEB|GESTO)\b[*_\s]*:[*_\s]*", re.I)


def separar_respuesta(texto):
    """Respuesta de la IA -> (para la pantalla 'l1|l2', para la web, gesto).
    Busca las marcas WEB:/PANTALLA:/GESTO: donde sea (aunque vengan en la misma linea).
    Si la IA no respeta el formato, se arma con lo que haya."""
    partes, libre = {}, []
    marcas = list(_MARCA.finditer(texto))
    if marcas and marcas[0].start() > 0:
        libre.append(texto[:marcas[0].start()])
    for k, m in enumerate(marcas):
        fin = marcas[k + 1].start() if k + 1 < len(marcas) else len(texto)
        clave = m.group(1).upper()
        valor = texto[m.end():fin].strip().strip("*").strip()
        if clave not in partes:
            partes[clave] = valor
        elif clave == "WEB":                      # WEB repetido: se junta, no se pierde
            partes[clave] += " " + valor
    if not marcas:
        libre.append(texto)
    libre = " ".join(" ".join(x.split()) for x in libre).strip()

    gesto = None
    if "GESTO" in partes:
        g = a_ascii(partes["GESTO"].split()[0] if partes["GESTO"].split() else "").lower().strip(".,;:*")
        gesto = g if g in GESTOS else None
    web = " ".join(partes.get("WEB", "").split())
    web = f"{libre} {web}".strip() if (web and libre) else (web or libre)   # texto antes de WEB: tambien cuenta
    pantalla = partes.get("PANTALLA", "")
    if pantalla:
        trozos = [p.strip() for p in pantalla.splitlines()[0].split("|") if p.strip()] \
            if "|" in pantalla else [p.strip() for p in pantalla.splitlines() if p.strip()]
        # si la IA partio mal las lineas (con " / " o lineas muy largas), se acomoda el texto de nuevo
        if len(trozos) > 2 or any(" / " in t or len(a_ascii(t)) > MAX_CHARS for t in trozos):
            trozos = [" ".join(" ".join(trozos).replace(" / ", " ").split())]
        corto = a_dos_lineas("\n".join(trozos)) if trozos else ""
    else:
        corto = a_dos_lineas(web)
    if not web:
        web = (pantalla or "").replace("|", " ")
    web = " ".join(_SOBRA.sub(" ", web).split())    # por si una marca quedo a la mitad del texto
    return corto, web.strip()[:1500], gesto


_SOBRA = re.compile(r"\b(PANTALLA|WEB|GESTO)\s*:\s*")   # solo en mayusculas, como las escribe la IA


def sin_internet(e):
    """True si el error es por falta de internet (no encuentra el servidor, sin red, timeout)."""
    t = str(getattr(e, "reason", "") or e).lower()
    return any(s in t for s in ("nodename", "servname", "name or service", "getaddrinfo",
                                "network is unreachable", "timed out", "no route", "errno 8", "errno 11001"))


# ---------------------------------------------------------------- texto
def a_ascii(t):
    """Quita acentos y todo lo que no sea ASCII imprimible (la Wio no tiene acentos)."""
    t = t.replace("ñ", "n").replace("Ñ", "N").replace("¿", "").replace("¡", "")
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return "".join(c for c in t if 32 <= ord(c) <= 126).replace("|", "/").strip()


_COLGADAS = {"la", "el", "los", "las", "un", "una", "de", "del", "y", "o", "a", "al", "en", "con",
             "por", "para", "que", "mi", "tu", "su", "me", "te", "se", "lo", "le", "tan", "muy", "mas"}


def cortar(linea, n=MAX_CHARS):
    """Recorta a n caracteres sin partir palabras y sin dejar colgando 'la', 'de', 'y'..."""
    if len(linea) <= n:
        return linea
    corte = linea.rfind(" ", 0, n + 1)
    palabras = linea[: corte if corte > n // 2 else n].rstrip(" ,;:").split()
    while len(palabras) > 2 and palabras[-1].lower() in _COLGADAS:
        palabras.pop()
    return " ".join(palabras).rstrip(" ,;:")


def a_dos_lineas(texto):
    """Convierte la respuesta de la IA en 'linea1|linea2' que cabe en la pantalla."""
    lineas = [a_ascii(l).strip("-*• ").strip() for l in texto.splitlines()]
    lineas = [l for l in lineas if l]
    if not lineas:
        return ""
    if len(lineas) == 1 and len(lineas[0]) > MAX_CHARS:   # una sola linea larga: partirla
        l = lineas[0]
        # el espacio mas cercano a la mitad, con la primera linea de maximo 38 (lineas parejas)
        espacios = [i for i, ch in enumerate(l) if ch == " " and i <= MAX_CHARS]
        c = min(espacios, key=lambda i: abs(i - len(l) / 2)) if espacios else MAX_CHARS
        if c < MAX_CHARS // 3:
            c = MAX_CHARS
        lineas = [l[:c].strip(), l[c:].strip()]
    lineas = [cortar(l) for l in lineas[:2] if l]
    lineas = [l[0].upper() + l[1:] for l in lineas if l]       # "huelo..." -> "Huelo..."
    return "|".join(lineas)


# ---------------------------------------------------------------- datos
def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


class Nimbo:
    """Guarda las ultimas lecturas y decide cuando pedir consejo."""

    def __init__(self):
        self.cab = list(CABECERA)
        self.filas = []            # ultimas ~10 min
        self.estado = None
        self.t_ultimo = -1e9       # ultimo consejo (time.monotonic)
        self.pendiente = None      # motivo del proximo consejo
        self.cambio = None         # cambio de estado esperando su turno
        self.no_antes = 0.0        # para reintentar despues de un error
        self.estado_dicho = None   # ultimo estado que se le aviso a la persona
        self.cand = None           # estado nuevo que todavia no dura lo suficiente
        self.cand_desde = 0.0
        self.t_cambio = -1e9       # ultimo aviso de cambio (time.monotonic)
        self.t_fila = None         # hora real del ultimo dato (time.time)
        self.t_boton = -1e9        # ultimo CLIC del joystick (time.monotonic)

    def linea(self, l, ahora):
        """Procesa una linea del USB. Devuelve la fila (dict) si era un dato."""
        l = l.strip()
        if not l:
            return None
        if l == "IA_PEDIR":
            # los 8 s se cuentan desde el ultimo CLIC (antes, desde la ultima respuesta de la IA:
            # si NIMBO acababa de comentar algo solo, el boton se ignoraba)
            if ahora - self.t_boton >= MIN_PEDIR_S:
                self.t_boton = ahora
                self.pendiente = "la persona apreto tu boton para que le digas algo"
                self.no_antes = 0.0
            return None
        if l.startswith("#"):
            return None
        if l.startswith("ms,"):
            self.cab = l.split(",")
            return None
        partes = l.split(",")
        if len(partes) != len(self.cab) or not partes[0].isdigit():
            return None
        fila = dict(zip(self.cab, partes))
        self.filas.append(fila)
        self.filas = self.filas[-60:]
        est = fila.get("estado")
        real = time.time()
        hueco = self.t_fila is not None and real - self.t_fila > HUECO_S
        self.t_fila = real
        if est and est != "Calentando":
            if self.estado_dicho is None or hueco:
                # primer dato, o regreso despues de un rato sin datos (compu dormida,
                # NIMBO desconectado): se toma como punto de partida, sin avisar "cambios"
                if self.estado_dicho is None and self.t_ultimo < 0:
                    self.pendiente = self.pendiente or "acabas de encender"
                self.estado_dicho, self.cand, self.cambio = est, None, None
            elif est == self.estado_dicho:
                self.cand = None                       # regreso al estado de antes: nada que avisar
            elif est != self.cand:
                self.cand, self.cand_desde = est, ahora   # cambio nuevo: esperar a que dure
            elif ahora - self.cand_desde >= ESTABLE_S and ahora - self.t_cambio >= CAMBIO_MIN_S:
                self.cambio = f"tu estado cambio de {self.estado_dicho} a {est}"
                self.estado_dicho, self.cand, self.t_cambio = est, None, ahora
            if self.cambio and ahora - self.t_ultimo >= MIN_ENTRE_S:
                # un cambio de estado le gana a la revision periodica (antes se perdia)
                quedar = self.pendiente if self.pendiente not in (None, "revision periodica") else None
                self.pendiente, self.cambio = quedar or self.cambio, None
            elif ahora - self.t_ultimo >= CADA_S:
                self.pendiente = self.pendiente or "revision periodica"
        self.estado = est
        return fila

    def listo(self, ahora):
        return (self.pendiente is not None and self.filas and self.estado != "Calentando"
                and ahora >= self.no_antes)

    def resumen(self, motivo):
        f = self.filas[-1]
        viejo = self.filas[0]

        def val(k, u, d=0):
            x = num(f.get(k))
            return "sin dato" if x is None else f"{x:.{d}f} {u}".strip()

        def tend(k, u):
            a, b = num(viejo.get(k)), num(f.get(k))
            if a is None or b is None or len(self.filas) < 6:
                return ""
            minutos = (int(f["ms"]) - int(viejo["ms"])) / 60000
            return f" (hace {minutos:.0f} min: {a:.0f} {u})"

        return "\n".join([
            f"Tu estado segun tus reglas: {f.get('estado')}.",
            f"CO2: {val('co2', 'ppm')}{tend('co2', 'ppm')}; promedio 5 min {val('co2_prom', 'ppm')}.",
            f"PM2.5: {val('pm25', 'ug/m3')}{tend('pm25', 'ug/m3')}; promedio {val('pm25_prom', 'ug/m3', 1)}.",
            f"PM10: {val('pm10', 'ug/m3')}. PM1: {val('pm1', 'ug/m3')}.",
            f"Temperatura aprox: {val('t', 'C', 1)}. Humedad: {val('rh', '%')}.",
            f"Gas estimado: TVOC {val('tvoc', 'ppb')}, eCO2 {val('eco2', 'ppm')}.",
            f"Sensores: SCD30 {f.get('st_scd')}, AHT21 {f.get('st_aht')}, "
            f"ENS160 {f.get('st_ens')}, PMS5003 {f.get('st_pms')}.",
        ])


# ---- temas del boton: el PROGRAMA elige de que se habla (no la IA), para que no sea siempre el CO2 ----
# tema: (que decirle a la IA, campos de lecturas que recibe, sensor que tiene que estar "ok")
TEMAS = {
    "temperatura": ("la temperatura del cuarto", ["t"], "st_aht"),
    "humedad":     ("la humedad del cuarto", ["rh"], "st_aht"),
    "polvo":       ("el polvo y las particulas (PM2.5 y PM10)", ["pm1", "pm25", "pm10"], "st_pms"),
    "tvoc":        ("los olores y compuestos en el aire (TVOC: perfumes, limpiadores, comida)", ["tvoc"], "st_ens"),
    "resumen":     ("el ambiente completo del cuarto (temperatura, humedad, polvo y CO2 juntos)",
                    ["t", "rh", "pm25", "co2", "tvoc"], None),
    "co2":         ("el CO2", ["co2"], "st_scd"),
}
# cada tema se cuenta desde un enfoque distinto: 6 temas x 5 enfoques = 30 combinaciones
ENFOQUES = {
    "siente":  "como te sientes tu con eso (en tu cuerpecito de mascota)",
    "dato":    "un dato curioso y correcto sobre eso",
    "efecto":  "que efecto tiene en la persona (piel, garganta, sueno, concentracion, comodidad...)",
    "consejo": "un consejo practico y amable sobre eso",
    "sensor":  "como lo mides con tu sensor (nombre del sensor y como funciona, en sencillo)",
}
ENFOQUES_RECIENTES = collections.deque(maxlen=3)   # ultimos enfoques usados (no se repiten)
SENSOR_DE = {"temperatura": "AHT21", "humedad": "AHT21", "polvo": "PMS5003", "tvoc": "ENS160",
             "co2": "SCD30", "resumen": "tus sensores"}
NOMBRES_CAMPO = {"t": ("Temperatura aprox", "C", 1), "rh": ("Humedad", "%", 0), "pm1": ("PM1", "ug/m3", 0),
                 "pm25": ("PM2.5", "ug/m3", 0), "pm10": ("PM10", "ug/m3", 0),
                 "tvoc": ("TVOC estimado", "ppb", 0), "co2": ("CO2", "ppm", 0)}
SIN_CO2 = re.compile(r"co2|co\u2082|di[oó]xido|carbono|ventan|ventil(?!ador)|ppm", re.I)   # "ventilador" si se vale
NUM_LETRA = re.compile(r"\b(veinti\w+|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|doscientos|"
                       r"trescientos|cuatrocientos|quinientos|seiscientos|setecientos|ochocientos|novecientos)\b|"
                       r"\bmil (doscientos|trescientos|cuatrocientos|quinientos|seiscientos|setecientos|"
                       r"ochocientos|novecientos|cien)|\bpunto (uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve)\b", re.I)   # para revisar respuestas
SOBRE_AIRE = re.compile(r"aire|co2|carbono|temperatura|calor|fr[ií]o|humedad|h[uú]med|sec[oa]\b|resec|polvo|"
                        r"garganta|nariz|estornud|\btos|alergi|dolor de cabeza|mare[oa]|"
                        r"part[ií]cul|pm ?[0-9]|sensor|ventan|ventil|ambiente|consejo|mides|medir|tvoc|"
                        r"olor|respir|clima|cuarto|\bair\b|datos|lectura|medici|niveles|"
                        r"c[oó]mo (est[aá]|va|qued[oó]|amaneci[oó])\b", re.I)
# "y ahora?", "ya bajo?": si antes hablaban del aire, sigue siendo sobre el aire
SEGUIMIENTO = re.compile(r"\b(y ahora|ahora|ya|sigue|todav[ií]a|mejor[oó]|baj[oó]|subi[oó]|cambi[oó])\b", re.I)
LECTURA = re.compile(r"\d+(\.\d+)?\s*(grados|°|%|por ciento|ppm|ppb|ug|µg)", re.I)


PIDE_EXPLICAR = re.compile(r"expl[ií]c|c[oó]mo (funciona|mides|sabes|detectas|calculas|trabaja)|"
                           r"qu[eé] (es|son|significa|mide)|por qu[eé]|para qu[eé] sirve|cu[eé]ntame (de|sobre|c[oó]mo)", re.I)


def limites_largo(motivo):
    """(minimo, maximo) de caracteres para la respuesta de la pagina web."""
    if motivo.startswith("la persona te escribio"):
        return (300, 600) if PIDE_EXPLICAR.search(motivo) else (0, 420)
    return (0, 280)                                  # boton y mensajes automaticos


PIDE_CONSEJO = re.compile(r"consejo|qu[eé] hago|recomiend|sugier|mejorar|qu[eé] puedo hacer", re.I)
CLICHES = re.compile(r"circuit|componentes|letargo", re.I)
CUERPO = re.compile(r"cajit|pantallit|carcasa|carit|nari[zc]|ojit", re.I)
INVENTADAS = re.compile(r"fresquesit|oloroquit|soltit|acoschadit|abrazon", re.I)   # palabras que invento
RISITAS = re.compile(r"\b(je){2,}\b|\b(ja){2,}\b|\b(ji){2,}\b", re.I)     # muletillas que repetia


def momento_del_dia(h):
    return "madrugada" if h < 6 else "manana" if h < 12 else "tarde" if h < 19 else "noche"


def diagnostico(nimbo):
    """Lo calcula el PROGRAMA (no la IA): como esta cada variable y que conviene hacer.
    Devuelve (texto, la variable que mas importa)."""
    f = nimbo.filas[-1] if nimbo.filas else {}
    out, peor = [], (0, None)

    def add(nivel, linea, quien):
        nonlocal peor
        out.append(linea)
        if nivel > peor[0]:
            peor = (nivel, quien)
    t, rh, pm, co2, tv = (num(f.get(k)) for k in ("t", "rh", "pm25", "co2", "tvoc"))
    if t is not None and f.get("st_aht") == "ok":
        add(*((1, f"Temperatura {t:.1f} C: fresca; un sueter ayuda", "temperatura") if t < 18 else
              (1, f"Temperatura {t:.1f} C: calor; ventilador, cortinas y agua", "temperatura") if t > 26 else
              (0, f"Temperatura {t:.1f} C: comoda", "temperatura")))
    if rh is not None and f.get("st_aht") == "ok":
        add(*((1, f"Humedad {rh:.0f} %: aire seco; un recipiente con agua o plantas cerca", "humedad") if rh < 30 else
              (1, f"Humedad {rh:.0f} %: humedo; ventilar y no secar ropa adentro", "humedad") if rh > 65 else
              (0, f"Humedad {rh:.0f} %: normal", "humedad")))
    if pm is not None and f.get("st_pms") == "ok":
        add(*((0, f"PM2.5 {pm:.0f} ug/m3: aire limpio de polvo", "polvo") if pm < 9 else
              (1, f"PM2.5 {pm:.0f} ug/m3: algo de polvo; limpiar con trapo humedo", "polvo") if pm < 35 else
              (2, f"PM2.5 {pm:.0f} ug/m3: mucho polvo o humo; si es de cocinar o de adentro, prender la campana "
                  "y ventilar; solo si el humo viene de afuera (quema, trafico), cerrar la ventana", "polvo")))
    if co2 is not None and f.get("st_scd") == "ok":
        add(*((0, f"CO2 {co2:.0f} ppm: bien", "co2") if co2 < 800 else
              (1, f"CO2 {co2:.0f} ppm: subiendo; conviene ventilar pronto", "co2") if co2 < 1000 else
              (2, f"CO2 {co2:.0f} ppm: alto; abrir la ventana 5 a 10 min", "co2") if co2 < 1500 else
              (3, f"CO2 {co2:.0f} ppm: muy alto; abrir ventana y puerta 10 min (corriente cruzada)", "co2")))
    if tv is not None and f.get("st_ens") == "ok":
        add(*((0, f"TVOC {tv:.0f} ppb: bajo", "tvoc") if tv < 220 else
              (1, f"TVOC {tv:.0f} ppb: moderado (perfumes, limpiadores, comida)", "tvoc") if tv < 660 else
              (2, f"TVOC {tv:.0f} ppb: alto; ventilar y evitar aerosoles", "tvoc")))
    for st, que in (("st_scd", "CO2"), ("st_aht", "temperatura y humedad"), ("st_pms", "polvo (PM2.5)"),
                    ("st_ens", "TVOC")):
        if f and f.get(st) != "ok":
            out.append(f"{que}: sin dato, el sensor {NOMBRE_SENSOR[st]} esta {f.get(st) or 'sin datos'} "
                       "(si te preguntan, dilo; no inventes un numero)")
    return "\n".join(f"- {x}" for x in out) or "- sin lecturas todavia", peor[1]


# toque tierno LIGERO para el chat (la usuaria eligio "mas tierno"; sin forzar preguntas ni datos)
ESTILO_CHAT = ("Toque de estilo: calido, tierno y jugueton. Si das datos, di tambien como te hacen sentir "
               "(por ejemplo 'ya respiro mejor', 'ando medio friolento') o que le conviene; no los listes como "
               "reporte. NO hables de tu cuerpo (cajita, pantallita, carcasa, ojitos) para decir lo que sientes. "
               "Algun diminutivo de vez en cuando, maximo 2. Pregunta algo solo de vez en cuando. "
               "Sin risitas (nada de jeje ni jaja). "
               "Si te preguntan de noticias, deportes o actualidad, di con gracia que no estas al dia "
               "(no des resultados: pueden ser viejos).")

# toque jugueton: en la mitad de los mensajes (boton y chat); casi siempre "exagerado tierno"
TOQUES = {
    "exagerado": "un drama chiquito y tierno sobre como te sientes, con una exclamacion o un sonido "
                 "(por ejemplo 'ya me estoy quedando dormido... zzz', 'brrr, ando congelado', 'achu!', "
                 "'uf, hasta yo siento que me derrito', 'yupi, aire limpio!'); sin hablar de tu cuerpo",
    "a_ti":     "algo carinoso para la persona (animarla, o desearle algo bonito); sin preguntas",
    "chiste":   "un chiste o juego de palabras pequeno y ligero, relacionado con lo que dices",
    "curioso":  "un dato curioso cortito relacionado, SOLO si estas seguro de que es cierto (si no, no lo pongas)",
}
TOQUE_ANTERIOR = [None]


PESO_TOQUE = {"exagerado": 4, "a_ti": 1, "chiste": 1, "curioso": 1}


def toque_boton(enfoque=None, chat=False, prob=0.5):
    if random.random() > prob:
        return ""
    opciones = [k for k in TOQUES if (k == "exagerado" or k != TOQUE_ANTERIOR[0])
                and not (k == "curioso" and (enfoque == "dato" or chat))]
    k = random.choices(opciones, weights=[PESO_TOQUE[x] for x in opciones])[0]
    TOQUE_ANTERIOR[0] = k
    extra = " Si la persona se siente mal o esta preocupada, mejor se carinoso, no chistoso." if chat else ""
    return f" Toque jugueton (cortito): {TOQUES[k]}.{extra}"


COMBOS_RECIENTES = collections.deque(maxlen=12)    # ultimas combinaciones tema/enfoque (no se repiten)


def elegir_tema(nimbo, usados, enfoques_usados=None):
    """Elige (tema, enfoque): no repite los ultimos 3 temas, ni los ultimos 3 enfoques, ni una
    combinacion de los ultimos 12 clics. El CO2 sale como maximo 1 de cada 4."""
    f = nimbo.filas[-1] if nimbo.filas else {}
    enfoques_usados = enfoques_usados if enfoques_usados is not None else collections.deque(maxlen=3)
    posibles = [k for k, (_, _, st) in TEMAS.items() if st is None or f.get(st) == "ok"] or ["resumen"]
    pares = [(t, e) for t in posibles for e in ENFOQUES if not (t == "resumen" and e == "sensor")]
    grupo_co2 = {"co2", "resumen"}                    # los dos hablan del CO2: no salen seguidos
    co2_reciente = bool(grupo_co2 & set(usados))
    for filtro in (lambda t, e: t not in usados and e not in enfoques_usados and (t, e) not in COMBOS_RECIENTES
                   and not (co2_reciente and t in grupo_co2),
                   lambda t, e: t not in usados and (t, e) not in COMBOS_RECIENTES,
                   lambda t, e: (t, e) not in COMBOS_RECIENTES and t != "co2",
                   lambda t, e: True):
        opciones = [p for p in pares if filtro(*p)]
        if opciones:
            break
    tema, enfoque = random.choice(opciones)
    usados.append(tema)
    enfoques_usados.append(enfoque)
    COMBOS_RECIENTES.append((tema, enfoque))
    return tema, enfoque


SENSOR_CAMPO = {"co2": "st_scd", "t": "st_aht", "rh": "st_aht", "pm1": "st_pms", "pm25": "st_pms",
                "pm10": "st_pms", "tvoc": "st_ens", "eco2": "st_ens"}
NOMBRE_SENSOR = {"st_scd": "SCD30", "st_aht": "AHT21", "st_pms": "PMS5003", "st_ens": "ENS160"}


def lecturas_de(nimbo, campos):
    f = nimbo.filas[-1]
    lineas = []
    for k in campos:
        nombre, u, d = NOMBRES_CAMPO[k]
        st = SENSOR_CAMPO.get(k)
        if st and f.get(st) != "ok":      # sensor calentando o caido: su numero no vale
            lineas.append(f"{nombre}: sin dato (sensor {NOMBRE_SENSOR[st]} {f.get(st)}; no lo menciones)")
            continue
        x = num(f.get(k))
        lineas.append(f"{nombre}: " + ("sin dato" if x is None else f"{x:.{d}f} {u}"))
    return "\n".join(lineas)


def armar_pregunta(motivo, nimbo, charla, temas_usados, dichos=(), eventos=(), ya_pidio_ventilar=False, gestos=()):
    """Arma el mensaje para la IA. Devuelve (texto, sin_co2): si sin_co2 es True, la respuesta no
    puede mencionar el CO2 ni la ventana (el programa la revisa y, si no cumple, pide otra)."""
    ahora = dt.datetime.now()
    partes = [f"Hora local: {ahora:%H:%M} ({momento_del_dia(ahora.hour)})."]
    lecturas = nimbo.resumen(motivo) if nimbo.filas else "Todavia no tienes lecturas de tus sensores."
    escribio = motivo.startswith("la persona te escribio")
    previa = charla[:-1] if (escribio and charla and charla[-1][0] == "Persona") else charla
    if previa:
        partes.append("Conversacion reciente (NO repitas lo que NIMBO ya dijo aqui):\n"
                      + "\n".join(f"{q}: {t}" for q, t in previa))
    if escribio:
        texto = charla[-1][1] if charla and charla[-1][0] == "Persona" else motivo
        antes = [t for q, t in previa if q == "Persona"][-1:]
        seguimiento = len(texto) <= 40 and SEGUIMIENTO.search(texto) and antes and SOBRE_AIRE.search(antes[0])
        if SOBRE_AIRE.search(texto) or seguimiento:
            diag, _ = diagnostico(nimbo)
            partes.append("Como esta el ambiente (lo calcula tu programa; es correcto, usalo):\n" + diag)
            if PIDE_CONSEJO.search(texto):
                partes.append("Te pide un consejo. Hazlo con intencion, no como reporte: 1) empieza con como te "
                              "sientes TU con este aire (un drama chiquito y tierno, con una exclamacion o un sonido: "
                              "'uf, ya me estoy quedando dormido... zzz', 'brrr'); 2) resume el ambiente en 1 frase "
                              "(no solo el CO2); 3) da UN consejo, el de la variable que mas importa, tomado de la "
                              "lista de arriba, y di para que le sirve a la persona (para no tener sueno, para "
                              "estudiar mejor, para que no le raspe la garganta...). No inventes otros consejos.")
            else:
                partes.append("Contesta solo lo que te pregunto, con los datos de arriba, y que se note como te "
                              "hacen sentir (contento, con sueno, friolento...). NO des consejos si no te los pidio.")
            sin_co2 = False
        else:   # no pregunto por el aire: no recibe lecturas, asi no puede salirse por ahi
            partes.append("La persona NO te esta preguntando por el aire: platica de lo que te dijo, como un "
                          "amigo con chispa. No menciones el CO2, la ventana ni tus lecturas.")
            sin_co2 = True
        if PIDE_EXPLICAR.search(texto):
            partes.append("Te esta pidiendo informacion: explicalo completo y con detalle, en 4 o 5 frases "
                          "(entre 300 y 600 caracteres). "
                          "Si es de un sensor: di su nombre, como funciona paso a paso y que significan sus "
                          "numeros (por ejemplo: PM2.5 = particulas finas menores a 2.5 micras, como el humo; "
                          "PM10 = polvo mas grueso). Termina con lo que mides ahorita. Numeros con cifras.")
        else:
            partes.append("Largo: 1 a 3 frases cortas. Numeros con cifras.")
        partes.append("No hables de tus circuitos ni de tus componentes.")
        partes.append(ESTILO_CHAT + (toque_boton(chat=True, prob=0.8) if SOBRE_AIRE.search(texto) else toque_boton(chat=True)))
        partes.append(f'La persona te acaba de escribir: "{texto}"\nContestale a eso directamente (si pide que expliques, explica completo; si solo platica, platica).')
        return "\n\n".join(partes), sin_co2

    if motivo.startswith("tu estado cambio"):
        diag, _ = diagnostico(nimbo)
        partes.append("Tus lecturas:\n" + lecturas + "\nDiagnostico (correcto; usa sus consejos):\n" + diag)
        tarea = (f"{motivo}: avisa del cambio en pocas palabras y, si hace falta, que conviene hacer. "
                 "No supongas lo que hizo la persona (no sabes si abrio la ventana).")
        sin_co2 = False
    elif motivo == "acabas de encender":
        tarea = ("acabas de encender: saluda en UNA frase corta y tierna, sin numeros, sin hablar "
                 "del CO2 ni de la ventana y sin hablar de tus circuitos.")
        sin_co2 = True
    elif not nimbo.filas:    # boton antes de tener datos
        tarea = ("todavia no tienes lecturas (acabas de prender y tus sensores se estan preparando): "
                 "dilo con ternura, SIN numeros.")
        sin_co2 = True
    else:   # boton o revision periodica: el programa elige el tema
        tema, enfoque = elegir_tema(nimbo, temas_usados, ENFOQUES_RECIENTES) if nimbo.filas else ("resumen", "dato")
        desc, campos, _ = TEMAS[tema]
        if nimbo.filas:
            diag, _ = diagnostico(nimbo)
            prefijos = {"temperatura": ("- Temperatura",), "humedad": ("- Humedad",), "polvo": ("- PM2.5",),
                        "tvoc": ("- TVOC",), "co2": ("- CO2",)}.get(tema)
            lineas = [l for l in diag.splitlines() if not prefijos or l.startswith(prefijos)]
            partes.append("Tus lecturas para este mensaje:\n" + lecturas_de(nimbo, campos)
                          + "\nDiagnostico (correcto; no lo contradigas):\n" + "\n".join(lineas))
        if dichos:
            partes.append("Lo que ya pusiste en tu pantalla hace poco (NO lo repitas, ni con otras "
                          "palabras, ni repitas sus numeros):\n" + "\n".join(f"- {d}" for d in dichos))
        temp = temp_del_diagnostico("\n".join(lineas)) if nimbo.filas else None
        tarea = (f"TEMA DE ESTE MENSAJE: {desc}. ENFOQUE: {ENFOQUES[enfoque]}"
                 + (f" (tu sensor para esto: {SENSOR_DE[tema]})" if enfoque == "sensor" else "")
                 + ". Habla SOLO de eso, con ternura."
                 + (" La temperatura NO es calurosa: no uses la palabra calor ni calorcito."
                    if tema in ("temperatura", "resumen") and temp in ("comoda", "fresca") else ""))
        tarea += toque_boton(enfoque)
        sin_co2 = tema not in ("co2", "resumen") or (nimbo.filas and nimbo.filas[-1].get("st_scd") != "ok")
        if sin_co2:
            tarea += " NO menciones el CO2 ni abrir la ventana."
        elif ya_pidio_ventilar:
            tarea += " Ya pediste ventilar hace poco: no lo repitas."
        if eventos and "boton" in motivo and random.random() < 0.3:
            tarea += f" (Si quieres, reacciona tambien a lo que te acaban de hacer: {', '.join(eventos)}.)"
    if gestos:
        tarea += f" Tus ultimos gestos fueron: {', '.join(gestos)}; elige otro distinto si va con lo que dices."
    partes.append(ESTILO_BOTON)
    quien = ("La persona apreto tu boton (quiere que le digas algo). " if "boton" in motivo
             else "Mensaje automatico (nadie te escribio). ")
    partes.append(quien + tarea)
    return "\n\n".join(partes), sin_co2


# ---------------------------------------------------------------- IA
def _leer(var, archivo):
    k = os.environ.get(var, "").strip()
    ruta = os.path.join(AQUI, archivo)
    if not k and os.path.exists(ruta):
        with open(ruta, encoding="utf-8-sig") as fh:   # -sig: aguanta el BOM del Bloc de notas
            k = fh.read().strip()
    return k


def leer_clave():
    """Devuelve (proveedor, clave). Claude si hay clave.txt; si no, Gemini."""
    k = _leer("ANTHROPIC_API_KEY", "clave.txt")
    if k:
        return "claude", k
    k = _leer("GEMINI_API_KEY", "clave_gemini.txt")
    if k:
        return "gemini", k
    return None, ""


PENSAR_POCO = [True]   # pedir "pensar poco" (mas rapido); se apaga solo si el modelo no lo acepta


def preguntar_gemini(clave, datos, timeout=15, modelos=None, sistema=None):
    def cuerpo():
        gen = {"maxOutputTokens": 1500, "temperature": 1.0}
        if PENSAR_POCO[0]:
            gen["thinkingConfig"] = {"thinkingLevel": "low"}   # [No verificado en todos los modelos]
        return json.dumps({
            "systemInstruction": {"parts": [{"text": sistema or SISTEMA}]},
            "contents": [{"role": "user", "parts": [{"text": datos}]}],
            "generationConfig": gen,
        }).encode("utf-8")

    ultimo = None
    lista = list(modelos or MODELOS_GEMINI)
    for modelo in lista + lista:                      # si todos estan saturados, una segunda vuelta
        if ultimo is not None and modelo == lista[0]:
            print("  (Gemini saturado, espero 3 s y vuelvo a intentar)")
            time.sleep(3)
        req = urllib.request.Request(GEMINI_URL.format(m=modelo), data=cuerpo(), method="POST",
                                     headers={"x-goog-api-key": clave, "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
                resp = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code == 400 and PENSAR_POCO[0]:      # no acepta "pensar poco": repetir sin eso
                PENSAR_POCO[0] = False
                print("  (el modelo no acepta 'pensar poco'; sigo sin eso)")
                req = urllib.request.Request(GEMINI_URL.format(m=modelo), data=cuerpo(), method="POST",
                                             headers={"x-goog-api-key": clave, "content-type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
                        resp = json.loads(r.read().decode("utf-8"))
                    break
                except urllib.error.HTTPError as e2:
                    e = e2
            if e.code in (404, 429, 500, 503):
                print(f"  ({modelo} respondio {e.code}, pruebo el siguiente)")
                ultimo = e
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as e:   # tardo demasiado: probar el otro
            print(f"  ({modelo} no contesto a tiempo, pruebo el siguiente)")
            ultimo = e
            continue
    else:
        raise ultimo
    partes = (resp.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in partes if not p.get("thought"))


def preguntar(proveedor, clave, datos):
    return preguntar_gemini(clave, datos) if proveedor == "gemini" else preguntar_ia(clave, datos)


def preguntar_ia(clave, datos, timeout=20, sistema=None):
    cuerpo = json.dumps({
        "model": MODELO,
        "max_tokens": 900,
        "system": sistema or SISTEMA,
        "messages": [{"role": "user", "content": datos}],
    }).encode("utf-8")
    req = urllib.request.Request(API_URL, data=cuerpo, method="POST", headers={
        "x-api-key": clave,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
        resp = json.loads(r.read().decode("utf-8"))
    return "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")


def palabras_clave(t):
    return {w for w in re.findall(r"[a-z0-9]+", a_ascii(t).lower()) if len(w) >= 4}


def parecida(a, b):
    """True si dos frases comparten la mayoria de sus palabras importantes."""
    pa, pb = palabras_clave(a), palabras_clave(b)
    return bool(pa and pb) and len(pa & pb) / min(len(pa), len(pb)) >= 0.6


def pantalla_larga(r):
    """True si la PANTALLA que mando la IA no cabe tal cual (se tendria que cortar a media idea)."""
    marcas = list(_MARCA.finditer(r))
    for k, m in enumerate(marcas):
        if m.group(1).upper() == "PANTALLA":
            fin = marcas[k + 1].start() if k + 1 < len(marcas) else len(r)
            v = r[m.end():fin].strip().splitlines()
            trozos = [t.strip() for t in (v[0] if v else "").replace(" / ", "|").split("|") if t.strip()]
            return len(trozos) > 2 or any(len(a_ascii(t)) > MAX_CHARS for t in trozos)
    return False


_DIM = re.compile(r"\b[a-z]{2,}(?:it[oa]s?)\b")
# palabras que terminan en -ito/-ita pero NO son diminutivos (verbos, adjetivos, etc.)
_NO_DIM = ("necesit", "evit", "visit", "quit", "invit", "imit", "limit", "facilit", "agit", "irrit",
           "habit", "permit", "admit", "emit", "omit", "transmit", "remit", "derrit", "grit", "repit",
           "compit", "excit", "incit", "resucit", "bonit", "favorit", "infinit", "exquisit", "maldit",
           "bendit", "requisit", "apetit", "circuit", "gratuit", "fortuit", "intuit", "frit", "distrit",
           "proposit", "transit", "marchit", "palpit", "explicit", "implicit", "ilicit", "licit",
           "suscit", "deposit", "ejercit", "precipit", "solicit", "felicit", "recit", "ahorit", "exit",
           "credit", "digit", "merit", "inedit", "erudit", "inaudit", "hipocrit", "debit", "orbit",
           "ambit", "atonit", "insolit", "contrit", "margarit", "pepit", "mosquit", "dinamit", "termit",
           "mezquit", "ermit", "granit", "precis", "acredit", "desacredit", "vomit", "dimit")


def diminutivos(texto):
    """Diminutivos distintos (airecito, ratito, poquito...) en el texto."""
    palabras = set(_DIM.findall(a_ascii(texto).lower()))
    return sorted(p for p in palabras if not p.startswith(_NO_DIM) and "scrit" not in p)


CALOR = re.compile(r"calor|caluros|sauna|bochorn|horno|derrit", re.I)
FRIO = re.compile(r"fr[ií]o|fresc|su[eé]ter|cobij|helad", re.I)


def temp_del_diagnostico(datos):
    """'comoda', 'fresca' o 'calor' segun la linea de temperatura que el programa le dio a la IA."""
    m = re.search(r"Temperatura [\d.]+ C: (comoda|fresca|calor)", datos)
    return m.group(1) if m else None


def inicio(texto):
    """Las 2 primeras palabras (sin acentos ni signos), para ver si empieza igual que otra."""
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", a_ascii(texto).lower()).split()[:2])


def revisar_respuesta(r, sin_co2, max_chars=None, recientes=(), min_chars=0, temp=None,
                      sin_lecturas=False, inicios=(), boton=False):
    """Lo que el programa revisa de cada respuesta. Devuelve la lista de fallas (vacia = bien)."""
    corto, web, _ = separar_respuesta(r)
    fallas = []
    if sin_lecturas and LECTURA.search(web + " " + corto):
        fallas.append("no tienes lecturas para esto: no des numeros de temperatura, humedad, CO2 ni polvo")
    if inicios and inicio(web) in inicios:
        fallas.append(f"empieza de otra forma (ya empezaste hace poco con '{inicio(web)}')")
    if pantalla_larga(r):
        fallas.append(f"PANTALLA: dos lineas cortas de maximo {MAX_CHARS} caracteres cada una, "
                      "separadas con |, cada una con idea completa")
    dims = diminutivos(web + " " + corto.replace("|", " "))
    if len(dims) > 2:
        fallas.append(f"usa maximo 2 diminutivos (usaste {len(dims)}: {', '.join(dims)})")
    usados = set(diminutivos(" ".join(recientes))) & set(dims)
    if usados:
        fallas.append(f"no repitas '{', '.join(sorted(usados))}' (ya lo dijiste hace poco): usa otra palabra")
    if len(corto.replace("|", "").strip()) < 8:
        fallas.append("PANTALLA: escribe las dos lineas completas (no la dejes vacia ni cortada)")
    if temp in ("comoda", "fresca") and CALOR.search(web + " " + corto):
        fallas.append("la temperatura no es calurosa: no digas calor ni calorcito")
    if temp == "calor" and FRIO.search(web + " " + corto):
        fallas.append("hace calor: no digas frio ni fresco")
    if any(parecida(web, x) or parecida(corto.replace("|", " "), x) for x in recientes):
        fallas.append("no repitas algo que ya dijiste (ni en la pantalla): di algo nuevo")
    if min_chars and len(web) < min_chars:
        fallas.append("explicalo con mas detalle: 4 o 5 frases (nombre del sensor, como funciona, "
                      "que significan los numeros y tu lectura de ahorita)")
    if sin_co2 and SIN_CO2.search(web):
        fallas.append("no menciones el CO2, el dioxido de carbono, la ventana ni ventilar")
    if boton and CUERPO.search(web + " " + corto):       # en el chat si puede decir "mi pantalla se pone roja"
        fallas.append("no hables de tu cuerpo (cajita, pantallita, carcasa, carita, nariz, ojitos): di solo como te sientes")
    if RISITAS.search(web + " " + corto):
        fallas.append("sin risitas (jeje, jaja)")
    m_inv = INVENTADAS.search(web + " " + corto)
    if m_inv:
        fallas.append(f"'{m_inv.group(0)}...' no es una palabra: usa palabras que existen")
    if CLICHES.search(web):
        fallas.append("no hables de tus circuitos, componentes ni letargo")
    if NUM_LETRA.search(web):
        fallas.append("escribe los numeros con cifras (21.3, 1573, 59 %), no con letra")
    if max_chars and len(web) > max_chars:
        fallas.append("hazla mas corta: maximo 3 frases" if max_chars < 500 else
                      "hazla mas corta: 4 o 5 frases, maximo 600 caracteres")
    return fallas


def como_revisar(datos, motivo, sin_co2, recientes=()):
    """Que revisar en la respuesta a este mensaje (lo usa el programa y probar_nimbo_ia.py)."""
    min_chars, max_chars = limites_largo(motivo)
    chat = motivo.startswith("la persona te escribio")
    return dict(sin_co2=sin_co2, max_chars=max_chars, min_chars=min_chars,
                recientes=() if chat else tuple(recientes),        # en el chat es normal repetir datos
                temp=None if chat else temp_del_diagnostico(datos),  # en el chat puede decir "tengo calor"
                sin_lecturas=("NO te esta preguntando por el aire" in datos
                              or "todavia no tienes lecturas" in datos.lower()
                              or "- sin lecturas todavia" in datos),
                inicios=() if chat else {inicio(x) for x in recientes if inicio(x)}, boton=not chat)


class TrabajoIA:
    """Pregunta a la IA en un hilo aparte: mientras piensa, el programa sigue leyendo
    a NIMBO y la pagina web sigue viva."""

    def __init__(self):
        self.hilo = None
        self.resultado = None

    def ocupado(self):
        return self.hilo is not None and self.hilo.is_alive()

    def iniciar(self, proveedor, clave, datos, motivo, sin_co2=False, recientes=()):
        self.resultado = None
        rev = como_revisar(datos, motivo, sin_co2, recientes)

        def correr():
            t0 = time.monotonic()
            try:
                r = preguntar(proveedor, clave, datos)
                fallas = revisar_respuesta(r, **rev)
                for _ in range(2):                       # no cumplio: hasta 2 intentos mas, diciendole que corregir
                    if not fallas:
                        break
                    print(f"  (respuesta rechazada: {'; '.join(fallas)}; pido otra)")
                    try:
                        r2 = preguntar(proveedor, clave, datos + "\n\nIMPORTANTE, corrige tu respuesta anterior: "
                                       + "; ".join(fallas) + ".")
                    except Exception:                    # sin internet o saturado: se queda la que ya habia
                        break
                    f2 = revisar_respuesta(r2, **rev)
                    if len(f2) <= len(fallas):
                        r, fallas = r2, f2
                self.resultado = ("ok", r, motivo, time.monotonic() - t0)
            except Exception as e:   # sin internet, timeout, error de la API...
                self.resultado = ("error", e, motivo, time.monotonic() - t0)

        self.hilo = threading.Thread(target=correr, daemon=True)
        self.hilo.start()

    def tomar(self):
        r, self.resultado = self.resultado, None
        return r


# ---------------------------------------------------------------- pausas
def segundos_sin_usar():
    """Segundos desde la ultima vez que tocaste el teclado o el raton (None si no se puede saber)."""
    try:
        if sys.platform == "darwin":
            import subprocess
            out = subprocess.run(["ioreg", "-c", "IOHIDSystem"], capture_output=True, text=True, timeout=3).stdout
            for linea in out.splitlines():
                if "HIDIdleTime" in linea:
                    return int(linea.split("=")[-1].strip()) / 1e9
        elif sys.platform.startswith("win"):
            import ctypes

            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
            li = LASTINPUTINFO()
            li.cbSize = ctypes.sizeof(LASTINPUTINFO)
            if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li)):
                return (ctypes.windll.kernel32.GetTickCount() - li.dwTime) / 1000.0
    except Exception:
        pass
    return None


class Pausas:
    """Lleva la cuenta de cuanto tiempo llevas usando la compu sin descansar."""

    def __init__(self):
        self.inicio = None          # cuando empezaste a usarla (time.time)
        self.ultimo_aviso = 0.0
        self.avisado = False
        self.ultima = None          # ultima revision (time.time)

    def revisar(self, sin_usar, ahora):
        """Devuelve 'pausa', 'descanso' o None."""
        if sin_usar is None:
            return None
        # Si la compu estuvo dormida (o el programa detenido), entre revisiones pasa mucho
        # tiempo: eso cuenta como descanso. Antes se sumaba al tiempo de uso.
        dormida = self.ultima is not None and ahora - self.ultima > HUECO_S
        self.ultima = ahora
        if dormida or sin_usar >= DESCANSO_MIN * 60:  # descansaste (o no estas)
            regreso = self.avisado
            self.inicio, self.avisado = None, False
            return "descanso" if regreso else None
        if self.inicio is None:
            self.inicio = ahora - sin_usar
        minutos = (ahora - self.inicio) / 60
        if minutos >= PAUSA_MIN and ahora - self.ultimo_aviso >= REPETIR_PAUSA_MIN * 60:
            self.ultimo_aviso, self.avisado = ahora, True
            return "pausa"
        return None


def hora_para_nimbo():
    """'HORA:<unix>,<zona en segundos>' (Puebla: -21600)."""
    zona = time.localtime().tm_gmtoff or 0
    return f"HORA:{int(time.time())},{int(zona)}"


# ---------------------------------------------------------------- USB
def buscar_puerto():
    from serial.tools import list_ports
    ports = list(list_ports.comports())
    for p in ports:
        if p.vid == 0x2886:          # Seeed Studio (Wio Terminal)
            return p.device
    if len(ports) == 1:
        return ports[0].device
    print("No encontre la Wio. Puertos disponibles:")
    for p in ports:
        print("  ", p.device, "-", p.description)
    print("Usa:  python nimbo_ia.py --puerto <nombre>")
    sys.exit(1)


def buscar_puerto_silencioso():
    try:
        from serial.tools import list_ports
        for p in list_ports.comports():
            if p.vid == 0x2886:
                return p.device
    except Exception:
        pass
    return None


def log(txt):
    sello = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{sello}] {txt}")
    with open(os.path.join(AQUI, "nimbo_ia_log.txt"), "a", encoding="utf-8") as fh:
        fh.write(f"[{sello}] {txt}\n")


# ---------------------------------------------------------------- historial de la microSD
def historial_a_puntos(lineas, uptime_s, ahora_real):
    """Lineas de /nimbo/historial.csv ('hora,segundos,estado,co2,pm25,pm10,t,rh') -> [(hora unix, fila)].
    Si la linea no tiene hora (NIMBO estaba sin la compu, por ejemplo con el Monitor Serie de Arduino),
    se calcula con los segundos desde que prendio, siempre que sea del encendido actual."""
    regs = []
    for l in lineas:
        p = l.split(",")
        if len(p) < 8:
            continue
        try:
            regs.append((int(p[0]), int(p[1]), p))
        except ValueError:
            continue
    cortes = [0] + [i for i in range(1, len(regs)) if regs[i][1] < regs[i - 1][1]]   # inicio de cada encendido
    actual = cortes[-1]                          # donde empieza el encendido actual
    previo = cortes[-2] if len(cortes) > 1 else None
    prendio = ahora_real - uptime_s if uptime_s else None    # cuando prendio esta vez
    ultimo_previo = regs[actual - 1][1] if previo is not None and actual > 0 else None
    puntos = []
    for i, (hora, seg, p) in enumerate(regs):
        if hora > 0:
            t = hora
        elif i >= actual and uptime_s and seg <= uptime_s:
            t = ahora_real - (uptime_s - seg)
        elif previo is not None and previo <= i < actual and prendio:
            # encendido anterior sin hora (por ejemplo, una prueba con Arduino y luego se reprogramo):
            # se acomoda terminando justo cuando NIMBO volvio a prender (aproximado)
            t = prendio - (ultimo_previo - seg)
        else:
            continue                             # mas viejo y sin hora: no se puede ubicar
        puntos.append((t, {"estado": p[2], "co2": p[3], "pm25": p[4], "pm10": p[5], "t": p[6], "rh": p[7]}))
    return puntos


# ---------------------------------------------------------------- panel web
CAMPOS_WEB = ["co2", "pm25", "pm10", "t", "rh", "tvoc"]


class Panel:
    """Lo que ve el panel web: ultimas lecturas, historia de 24 h y mensajes."""

    def __init__(self):
        self.lock = threading.Lock()
        self.hist = collections.deque(maxlen=8640)      # 24 h a 1 dato cada 10 s
        self.msgs = collections.deque(maxlen=60)
        self.ultimo = {}
        self.conectado = False
        self.pensando = False
        self.entrada = None                              # cola de mensajes escritos
        self.comandos = queue.Queue()                    # comandos para NIMBO desde la pagina (SONIDO:0/1)
        self.sonido = None                               # True/False cuando NIMBO lo avisa ("# sonido: si/no")

    def dato(self, fila, cuando=None):
        cuando = cuando or time.time()
        punto = [round(cuando)] + [num(fila.get(k)) for k in CAMPOS_WEB]
        with self.lock:
            self.hist.append(punto)
            self.ultimo = dict(fila, _t=round(cuando))

    def agregar_historial(self, puntos):
        """Mete puntos del historial de NIMBO (ordenados por hora) sin repetir minutos que ya hay."""
        limite = time.time() - 86400
        with self.lock:
            ocupados = {int(p[0] // 60) for p in self.hist}
            nuevos = [[round(t)] + [num(f.get(k)) for k in CAMPOS_WEB] for t, f in puntos
                      if t >= limite and int(t // 60) not in ocupados]
            if nuevos:
                todo = sorted(list(self.hist) + nuevos, key=lambda x: x[0])
                self.hist = collections.deque(todo[-self.hist.maxlen:], maxlen=self.hist.maxlen)
        return len(nuevos)

    def mensaje(self, de, texto):
        with self.lock:
            self.msgs.append({"t": round(time.time()), "de": de, "texto": texto})

    def cargar_csv(self, ruta):
        """Recupera las ultimas 24 h de nimbo_datos.csv al arrancar."""
        if not os.path.exists(ruta):
            return
        limite = time.time() - 86400
        try:
            with open(ruta, encoding="utf-8", errors="replace") as fh:
                for linea in collections.deque(fh, maxlen=9000):
                    partes = linea.strip().split(",")
                    if len(partes) != len(CABECERA) + 1:
                        continue
                    try:
                        cuando = dt.datetime.fromisoformat(partes[0]).timestamp()
                    except ValueError:
                        continue
                    if cuando >= limite:
                        self.dato(dict(zip(CABECERA, partes[1:])), cuando)
        except OSError:
            pass

    def json_estado(self):
        with self.lock:
            return json.dumps({
                "ultimo": self.ultimo, "hist": list(self.hist), "campos": CAMPOS_WEB,
                "msgs": list(self.msgs), "conectado": self.conectado,
                "pensando": self.pensando, "ahora": round(time.time()), "sonido": self.sonido,
            })


def servir_panel(panel, puerto_web):
    class Manejador(http.server.BaseHTTPRequestHandler):
        def _enviar(self, codigo, cuerpo, tipo):
            datos = cuerpo.encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(datos)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(datos)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self._enviar(200, PANEL_HTML, "text/html; charset=utf-8")
            elif self.path.startswith("/api/estado"):
                self._enviar(200, panel.json_estado(), "application/json")
            else:
                self._enviar(404, "no", "text/plain")

        def do_POST(self):
            if self.path == "/api/sonido":                  # boton "Silenciar" de la pagina
                try:
                    n = min(int(self.headers.get("Content-Length", "0")), 200)
                    on = bool(json.loads(self.rfile.read(n).decode("utf-8") or "{}").get("on"))
                except (ValueError, json.JSONDecodeError):
                    on = False
                panel.comandos.put("SONIDO:1" if on else "SONIDO:0")
                self._enviar(200, '{"ok":true}', "application/json")
                return
            if self.path != "/api/decir":
                self._enviar(404, "no", "text/plain")
                return
            try:
                n = min(int(self.headers.get("Content-Length", "0")), 2000)
                cuerpo = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
                texto = str(cuerpo.get("texto", "")).strip()[:200]
            except (ValueError, json.JSONDecodeError):
                texto = ""
            if texto and panel.entrada is not None:
                panel.entrada.put(texto)
                self._enviar(200, '{"ok":true}', "application/json")
            else:
                self._enviar(400, '{"ok":false}', "application/json")

        def log_message(self, *a):   # sin ruido en la Terminal
            pass

    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", puerto_web), Manejador)
    except OSError as e:
        log(f"No pude abrir el panel web en el puerto {puerto_web} ({e}); sigo sin panel.")
        return False
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log(f"Panel web: abre http://localhost:{puerto_web} en el navegador.")
    return True


def main():
    ap = argparse.ArgumentParser(description="Puente NIMBO <-> IA")
    ap.add_argument("--puerto", help="COM5, /dev/cu.usbmodem..., /dev/ttyACM0")
    ap.add_argument("--sin-ia", action="store_true", help="solo leer datos, no llamar a la IA")
    ap.add_argument("--sin-web", action="store_true", help="no abrir el panel web")
    ap.add_argument("--web-puerto", type=int, default=8000, help="puerto del panel web (8000)")
    ap.add_argument("--no-abrir", action="store_true", help="no abrir el navegador al arrancar")
    args = ap.parse_args()

    try:
        import serial
    except ImportError:
        print("Falta pyserial. Instala con:  pip install pyserial")
        sys.exit(1)

    # Si ya hay otro programa de NIMBO abierto (otra ventana de Terminal), los dos leerian el
    # mismo cable y cada uno recibiria pedazos de cada linea (textos revueltos, boton que no
    # responde, desconexiones). Mejor avisar y salir.
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{args.web_puerto}/api/estado", timeout=1.5) as r:
            otro = "conectado" in json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        otro = False
    if otro:
        print("Ya hay otro programa de NIMBO abierto (en otra ventana de Terminal).")
        print("Cierra esa ventana, o usa el panel que ya esta abierto en http://localhost:"
              f"{args.web_puerto}")
        print("Para cerrarlos todos:  pkill -f nimbo_ia.py")
        sys.exit(1)

    proveedor, clave = (None, "") if args.sin_ia else leer_clave()
    if not args.sin_ia and not clave:
        print("No encontre la clave. Crea clave.txt (Claude) o clave_gemini.txt (Gemini)")
        print("junto a este archivo, con tu clave en una sola linea.")
        print("(en Windows revisa que no se llame clave_gemini.txt.txt)")
        sys.exit(1)
    if proveedor:
        log(f"IA: {proveedor} ({MODELO if proveedor == 'claude' else MODELO_GEMINI})")

    # el panel web arranca primero: funciona aunque NIMBO todavia no este conectado
    panel = Panel()
    nimbo = Nimbo()
    teclado = queue.Queue()
    panel.entrada = teclado
    ruta_csv = os.path.join(AQUI, "nimbo_datos.csv")
    if not args.sin_web:
        panel.cargar_csv(ruta_csv)
        if servir_panel(panel, args.web_puerto) and not args.no_abrir:
            # abre la pagina en el navegador (antes lo hacia el archivo de arranque)
            import webbrowser
            threading.Timer(1.0, webbrowser.open, args=(f"http://localhost:{args.web_puerto}",)).start()

    ser = None
    ultimo_aviso = [0.0]

    def conectar():
        """Intenta abrir el puerto de NIMBO. Devuelve True si quedo conectado."""
        nonlocal ser
        p = args.puerto or buscar_puerto_silencioso()
        if not p:
            if time.monotonic() - ultimo_aviso[0] > 20:
                ultimo_aviso[0] = time.monotonic()
                log("No encuentro a NIMBO por USB; sigo intentando (el panel ya funciona).")
            return False
        try:
            # exclusive: en Mac/Linux nadie mas puede abrir el puerto mientras lo usamos
            extra = {"exclusive": True} if os.name == "posix" else {}
            ser = serial.Serial(p, 115200, timeout=0.5, **extra)
        except Exception as e:
            if time.monotonic() - ultimo_aviso[0] > 20:
                ultimo_aviso[0] = time.monotonic()
                t = str(e).lower()
                ocupado = any(s in t for s in ("busy", "ocupado", "denied", "lock", "temporarily unavailable"))
                log(f"No pude abrir {p}" + (": lo esta usando otro programa (el Monitor Serie de Arduino u otra "
                                             "ventana de NIMBO). Cierralo." if ocupado else f" ({e})."))
                panel.mensaje("sistema", "No puedo hablar con NIMBO: otro programa usa el cable (Monitor Serie de "
                              "Arduino u otra ventana de NIMBO)." if ocupado
                              else "No puedo abrir el puerto de NIMBO; sigo intentando.")
            return False
        log(f"Conectado a {p}.")
        panel.conectado = True
        enviar(hora_para_nimbo())                     # para su historial y su dia (buenos dias, noche)
        enviar("HIST:1440")                           # 4.4: su historial de la microSD para las graficas
        return True

    def desconectar():
        nonlocal ser
        try:
            if ser:
                ser.close()
        except Exception:
            pass
        ser = None
        if panel.conectado:
            log("Se perdio la conexion con NIMBO; reintentando cada 2 s ...")
        panel.conectado = False

    def enviar(linea):
        """Manda una linea a NIMBO (si esta conectado). Devuelve True si se mando."""
        if ser is None:
            return False
        try:
            ser.write((linea + "\n").encode("ascii", errors="replace"))
            return True
        except Exception:
            desconectar()
            return False

    def leer_teclado():
        try:
            for linea in sys.stdin:
                if linea.strip():
                    teclado.put(linea.strip())
        except Exception:
            pass

    threading.Thread(target=leer_teclado, daemon=True).start()
    log("Escribe un mensaje y Enter para platicar con NIMBO (o usa el panel web).")
    datos_csv = open(ruta_csv, "a", encoding="utf-8")
    trabajo = TrabajoIA()
    charla = collections.deque(maxlen=8)     # conversacion reciente (memoria corta de la IA)
    temas_usados = collections.deque(maxlen=3)   # ultimos temas del boton (no se repiten; CO2 max 1 de 4)
    dichos = collections.deque(maxlen=6)     # lo ultimo que NIMBO puso en su pantalla
    eventos = collections.deque(maxlen=8)    # (hora, "toques: risa"...) lo que le acaban de hacer
    ultimo_ventilar = [-1e9]                 # ultima vez que la IA pidio ventilar (time.monotonic)
    gestos_usados = collections.deque(maxlen=3)   # ultimos gestos, para que no repita siempre el mismo
    prox_reintento_con = 0.0
    prox_hora = time.monotonic() + 600
    pausas = Pausas()
    prox_pausa = time.monotonic() + 20
    recordado_regreso = [False]
    falla_avisada = [False]                  # ya se aviso en el chat que la IA no responde
    st_prev = [None]                         # ultimo estado de los sensores (para el registro)
    hist_sd = []                             # lineas del historial de la microSD mientras llegan

    def entregar(corto, web, gesto, motivo, origen):
        """Manda el mensaje a la pantalla de NIMBO y al panel, y lo recuerda para no repetirlo."""
        if gesto and len(gestos_usados) >= 2 and all(g == gesto for g in list(gestos_usados)[-2:]):
            gesto = random.choice(sorted(GESTOS - {gesto}))   # 3 veces el mismo: se cambia
        if gesto:
            gestos_usados.append(gesto)
        if enviar("IA:" + corto) and gesto:
            enviar("GESTO:" + gesto)
        log(f"{origen} ({motivo}): {corto.replace('|', ' / ')}" + (f"  [gesto: {gesto}]" if gesto else ""))
        panel.mensaje("nimbo", web or corto.replace("|", " "))
        charla.append(("NIMBO", (web or corto)[:600]))
        dichos.append(corto.replace("|", " "))   # sin "/" para que la IA no lo imite
        if _PIDE_VENTILAR.search(web or corto) and not motivo.startswith("la persona te escribio"):
            ultimo_ventilar[0] = time.monotonic()

    try:
        while True:
            ahora = time.monotonic()
            # ---- conexion con NIMBO ----
            if ser is None:
                if ahora >= prox_reintento_con:
                    prox_reintento_con = ahora + 2
                    conectar()
                if ser is None:
                    time.sleep(0.2)
            else:
                try:
                    crudo = ser.readline()
                except Exception as e:   # NIMBO se reinicio o se desconecto
                    if "multiple access" in str(e).lower():
                        log("Otro programa esta leyendo el mismo cable (otra ventana de NIMBO o el Monitor "
                            "Serie de Arduino). Cierralo: si no, los mensajes llegan revueltos.")
                    desconectar()
                    crudo = b""
                if crudo:
                    l = crudo.decode("ascii", errors="replace").strip()
                    if l.startswith("H:"):                    # historial de la microSD (firmware 4.4)
                        if l.startswith("H:FIN"):
                            partes_fin = (l.split(",") + ["0", "0"])[:3]
                            uptime = int(partes_fin[2]) if partes_fin[2].isdigit() else 0
                            puntos = historial_a_puntos(hist_sd, uptime, time.time())
                            nuevos = panel.agregar_historial(puntos)
                            log(f"Historial de NIMBO: {len(hist_sd)} minutos en la microSD, "
                                f"{nuevos} agregados a las graficas.")
                            hist_sd.clear()
                        else:
                            hist_sd.append(l[2:])
                        continue
                    fila = nimbo.linea(l, ahora)
                    if fila:
                        st = tuple(fila.get(k) for k in ("st_scd", "st_aht", "st_ens", "st_pms"))
                        if st != st_prev[0]:                 # para investigar caidas: queda en nimbo_ia_log.txt
                            log(f"Sensores: SCD30 {st[0]}, AHT21 {st[1]}, ENS160 {st[2]}, PMS5003 {st[3]}")
                            st_prev[0] = st
                        datos_csv.write(dt.datetime.now().isoformat(timespec="seconds") + "," + l + "\n")
                        datos_csv.flush()
                        panel.dato(fila)
                        print(f"  {fila.get('estado'):<12} CO2 {fila.get('co2') or '--':>5}  "
                              f"PM2.5 {fila.get('pm25') or '--':>3}  T {fila.get('t') or '--'}")
                    elif l.startswith("#") or l == "IA_PEDIR":
                        print("  NIMBO", l)
                        if l.startswith("# sonido:"):                # 4.5: NIMBO avisa si tiene sonido
                            panel.sonido = "si" in l[9:]
                        if re.search(r"sin datos|no responde|detectado|regreso|listo|dejo de enviar|CRC|vuelve|RAM|trabado|sonido", l):
                            log(f"NIMBO {l}")                # eventos de sensores tambien al archivo
                        if "SCD30 trabado" in l:              # 4.5: hay que quitarle la corriente al sensor
                            panel.mensaje("sistema", "El sensor de CO₂ se trabó: responde pero ya no mide. "
                                          "Desconecta el cable USB de NIMBO, espera 5 s y vuelve a conectarlo.")
                        ev = re.match(r"#\s*\d+s\s+(.+)", l)       # "# 1683s toques: YA!"
                        if ev and any(ev.group(1).startswith(p) for p in EVENTOS_UTILES):
                            eventos.append((ahora, ev.group(1)[:60]))
                        if l == "IA_PEDIR":
                            panel.mensaje("sistema", "Apretaste el boton: NIMBO esta pensando...")
                if ahora >= prox_hora:
                    prox_hora = ahora + 600
                    enviar(hora_para_nimbo())

            # ---- pausas: cuanto llevas usando la compu ----
            if ahora >= prox_pausa:
                prox_pausa = ahora + 20
                que = pausas.revisar(segundos_sin_usar(), time.time())
                if que == "pausa":
                    mins = int((time.time() - pausas.inicio) / 60)
                    enviar("GESTO:estirar")
                    enviar(f"AVISO:Llevas {mins} min en la compu|Parate y estirate un ratito")
                    panel.mensaje("nimbo", f"Llevas {mins} minutos en la compu. ¿Una pausa? Párate, estírate y toma agua.")
                    log(f"Pausa sugerida ({mins} min usando la compu).")
                elif que == "descanso":
                    enviar("GESTO:feliz")
                    enviar("AVISO:Bien! Descansaste un ratito")
                    panel.mensaje("nimbo", "¡Bien! Te tomaste un descanso. Aquí sigo cuidando tu aire.")

            # ---- comandos de la pagina web para NIMBO (silenciar) ----
            try:
                while True:
                    enviar(panel.comandos.get_nowait())
            except queue.Empty:
                pass

            # ---- lo que escribes (terminal o pagina web) ----
            try:
                escrito = teclado.get_nowait()
                nimbo.pendiente = f'la persona te escribio: "{escrito[:200]}". Contestale'
                nimbo.no_antes = 0.0
                log(f"Tu: {escrito}")
                panel.mensaje("tu", escrito)
                charla.append(("Persona", escrito[:200]))
            except queue.Empty:
                pass

            # ---- preguntar a la IA (en otro hilo) ----
            sin_datos = not nimbo.filas
            web_pendiente = nimbo.pendiente and nimbo.pendiente.startswith("la persona te escribio")
            if not trabajo.ocupado() and nimbo.pendiente and ahora >= nimbo.no_antes and \
                    (nimbo.listo(ahora) or (web_pendiente and (sin_datos or nimbo.estado == "Calentando"))):
                motivo, nimbo.pendiente = nimbo.pendiente, None
                nimbo.t_ultimo = ahora
                recientes = [t for (h, t) in eventos if ahora - h < 120]     # ultimos 2 min
                datos, sin_co2 = armar_pregunta(motivo, nimbo, list(charla), temas_usados, list(dichos), recientes,
                                                ahora - ultimo_ventilar[0] < CONSEJO_RECIENTE_S, list(gestos_usados))
                if recientes and not motivo.startswith("la persona te escribio"):
                    eventos.clear()                  # para no reaccionar dos veces a lo mismo
                if args.sin_ia:
                    log("(modo sin IA) se habria preguntado:\n" + datos)
                else:
                    panel.pensando = True
                    enviar("IA_PENSANDO")                 # NIMBO pone su boquita de "pensando"
                    trabajo.iniciar(proveedor, clave, datos, motivo, sin_co2,
                                    [t for q, t in charla if q == "NIMBO"][-6:] + list(dichos))

            # ---- llego la respuesta ----
            r = trabajo.tomar()
            if r:
                panel.pensando = False
                estado_r, cosa, motivo, seg = r
                if estado_r == "ok":
                    if falla_avisada[0]:
                        falla_avisada[0] = False
                        log("La IA ya responde otra vez.")
                    corto, web, gesto = separar_respuesta(cosa)
                    if corto:
                        entregar(corto, web, gesto, motivo, f"IA en vivo ({seg:.1f} s)")
                    else:
                        log("La IA contesto vacio; NIMBO sigue con sus consejos.")
                        panel.mensaje("sistema", "La IA contesto vacio; vuelve a intentar.")
                else:
                    e = cosa
                    codigo = getattr(e, "code", None)
                    if codigo in (404, 429, 500, 503) or codigo is None:
                        if codigo:
                            txt = f"La IA está ocupada ({codigo}). Lo vuelvo a intentar solo."
                        elif sin_internet(e):
                            txt = "No hay internet: no puedo hablar con la IA. Lo vuelvo a intentar solo cada 30 s."
                        else:
                            txt = f"No pude hablar con la IA ({str(e)[:60]}). Lo vuelvo a intentar solo."
                        log(f"{txt} [{str(e)[:80]}]")
                        if not falla_avisada[0]:              # el aviso sale una sola vez por falla, no cada 30 s
                            panel.mensaje("sistema", txt)
                            falla_avisada[0] = True
                        # lo que escribiste o el boton se reintentan; los comentarios automaticos se descartan
                        personal = motivo.startswith("la persona")
                        nimbo.pendiente = (nimbo.pendiente or motivo) if personal else nimbo.pendiente
                        nimbo.no_antes = ahora + REINTENTO_S
                        if "CERTIFICATE_VERIFY_FAILED" in str(e):
                            log("Arreglo: python3 -m pip install certifi   y vuelve a correr el programa.")
                    else:
                        try:
                            detalle = e.read().decode("utf-8", "replace")[:300]
                        except Exception:
                            detalle = str(e)[:300]
                        log(f"Error de la IA {codigo}: {detalle}")
                        panel.mensaje("sistema", f"Error de la IA ({codigo}). Revisa la clave o el modelo.")
    except KeyboardInterrupt:
        log("Saliendo.")
    finally:
        datos_csv.close()
        try:
            if ser:
                ser.close()
        except Exception:
            pass


PANEL_HTML = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NIMBO · panel</title>
<style>
  :root {
    --fondo: #0b0f0d; --panel: #121a16; --borde: #24503f; --tenue: #6f8a7f;
    --marfil: #e9e9d9; --lima: #d4f05a; --turquesa: #8ecbc0; --coral: #f26b45;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--fondo); color: var(--marfil);
         font: 15px/1.45 ui-sans-serif, -apple-system, "Segoe UI", Roboto, sans-serif; }
  header { display: flex; align-items: center; gap: 14px; padding: 18px 24px 8px; }
  .marca { font-weight: 800; letter-spacing: .18em; font-size: 22px; }
  .marca b { color: var(--lima); }
  .pill { font-size: 12px; padding: 3px 10px; border-radius: 99px; border: 1px solid var(--borde); color: var(--tenue); }
  .pill.ok { color: var(--lima); border-color: #4e6b1f; }
  .pill.mal { color: var(--coral); border-color: #7a3524; }
  .hora { margin-left: auto; color: var(--tenue); font-variant-numeric: tabular-nums; }
  main { display: grid; gap: 16px; padding: 8px 24px 28px;
         grid-template-columns: minmax(280px, 1fr) minmax(320px, 1.6fr); }
  .tarjeta { background: var(--panel); border: 1px solid #1c2a23; border-radius: 16px; padding: 18px 20px; }
  h2 { margin: 0 0 12px; font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--tenue); font-weight: 600; }

  /* cara */
  .cara { display: flex; flex-direction: column; align-items: center; gap: 14px; }
  .pantalla { width: 100%; aspect-ratio: 2 / 1; background: #000; border-radius: 14px;
              display: flex; align-items: center; justify-content: center; gap: 26%; position: relative; overflow: hidden; }
  .ojo { width: 17%; aspect-ratio: 26 / 38; border-radius: 50%; background: var(--c, var(--lima));
         position: relative; overflow: hidden; transition: background .8s, transform .8s;
         animation: parpadeo 5.5s infinite; }
  .ojo::before, .ojo::after { content: ""; position: absolute; background: #000; transition: all .8s; }
  .ojo::before { left: -20%; right: -20%; top: -60%; height: 60%; }            /* parpado de arriba */
  .ojo::after  { left: -25%; right: -25%; bottom: -120%; height: 100%; border-radius: 50%; } /* sonrisa */
  @keyframes parpadeo { 0%, 96%, 100% { transform: scaleY(1); } 98% { transform: scaleY(.08); } }
  .pantalla.feliz .ojo::after { bottom: -48%; }
  .pantalla.atento .ojo::before { top: -50%; }
  .pantalla.preocupado .ojo::before { top: -38%; }
  .pantalla.preocupado .ojo.izq::before { transform: rotate(-16deg); }
  .pantalla.preocupado .ojo.der::before { transform: rotate(16deg); }
  .pantalla.alerta .ojo::before { top: -34%; }
  .pantalla.alerta .ojo.izq::before { transform: rotate(22deg); }
  .pantalla.alerta .ojo.der::before { transform: rotate(-22deg); }
  .pantalla.alerta .ojo { animation: parpadeo 5.5s infinite, temblor .25s 6; }
  @keyframes temblor { 50% { translate: 2px 0; } }
  .pantalla.pensando .ojo { translate: 18% -14%; }
  .estado { font-size: 30px; font-weight: 800; letter-spacing: .02em; }
  .consejo { min-height: 2.9em; text-align: center; color: var(--turquesa); max-width: 34ch; }

  /* datos */
  .datos { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
  .dato { border: 1px solid #1c2a23; border-radius: 12px; padding: 10px 12px; }
  .dato .n { font-size: 28px; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--c, var(--marfil)); }
  .dato .u { font-size: 12px; color: var(--tenue); margin-left: 3px; }
  .dato .e { font-size: 12px; color: var(--tenue); }

  /* graficas */
  .tabs { display: flex; gap: 6px; margin: -4px 0 10px; }
  .tabs button { background: none; border: 1px solid var(--borde); color: var(--tenue); border-radius: 99px;
                 padding: 3px 12px; font: inherit; font-size: 12px; cursor: pointer; }
  .tabs button.on { color: #000; background: var(--lima); border-color: var(--lima); }
  canvas { width: 100%; height: 150px; display: block; }
  .leyenda { font-size: 12px; color: var(--tenue); margin: 10px 0 2px; }

  /* chat */
  .m.escribiendo { color: var(--turquesa); letter-spacing: 3px; }
  .m.escribiendo i { display: inline-block; animation: punto 1.2s infinite; font-style: normal; }
  .m.escribiendo i:nth-child(2) { animation-delay: .2s; } .m.escribiendo i:nth-child(3) { animation-delay: .4s; }
  @keyframes punto { 0%, 60%, 100% { opacity: .35; } 30% { opacity: 1; } }
  .chat { display: flex; flex-direction: column; height: 100%; min-height: 330px; }
  .msgs { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; padding-right: 4px; max-height: 360px; }
  .m { max-width: 86%; padding: 8px 12px; border-radius: 14px; font-size: 14px; }
  .m small { display: block; font-size: 11px; color: var(--tenue); margin-top: 2px; }
  .m.nimbo { background: #1b2e25; border: 1px solid var(--borde); align-self: flex-start; }
  .m.tu { background: var(--lima); color: #101800; align-self: flex-end; }
  .m.tu small { color: #4b5a14; }
  .m.sistema { align-self: center; color: var(--tenue); font-size: 12px; padding: 2px; }
  .vacio { color: var(--tenue); font-size: 13px; }
  form { display: flex; gap: 8px; margin-top: 12px; }
  input { flex: 1; background: #0b120f; border: 1px solid var(--borde); color: var(--marfil);
          border-radius: 10px; padding: 10px 12px; font: inherit; }
  input:focus { outline: 2px solid var(--turquesa); outline-offset: 1px; }
  .btn { background: var(--lima); color: #101800; border: 0; border-radius: 10px; padding: 0 16px; font: inherit; font-weight: 700; cursor: pointer; }
  .btn.sec { background: none; color: var(--turquesa); border: 1px solid var(--borde); font-weight: 500; }
  .col { display: flex; flex-direction: column; gap: 16px; }
  @media (max-width: 820px) { main { grid-template-columns: 1fr; padding: 8px 14px 24px; } header { padding: 14px; } }
</style>
</head>
<body>
<header>
  <div class="marca">NIMB<b>O</b></div>
  <span id="con" class="pill">conectando…</span>
  <button class="btn sec" type="button" id="sonidoBtn" title="Por si el botón C de NIMBO no responde">Silenciar NIMBO</button>
  <span id="hora" class="hora"></span>
</header>
<main>
  <div class="col">
    <section class="tarjeta cara">
      <div id="pantalla" class="pantalla"><div class="ojo izq"></div><div class="ojo der"></div></div>
      <div id="estado" class="estado">—</div>
      <div id="consejo" class="consejo">Esperando datos de NIMBO…</div>
    </section>
    <section class="tarjeta">
      <h2>Ahora</h2>
      <div class="datos" id="datos"></div>
    </section>
  </div>
  <div class="col">
    <section class="tarjeta">
      <h2>Historial</h2>
      <div class="tabs" id="tabs">
        <button data-h="1">1 h</button><button data-h="6" class="on">6 h</button><button data-h="24">24 h</button>
      </div>
      <div class="leyenda" id="lCO2">CO₂ (ppm)</div>
      <canvas id="gCO2"></canvas>
      <div class="leyenda" id="lPM">PM2.5 (µg/m³)</div>
      <canvas id="gPM"></canvas>
    </section>
    <section class="tarjeta chat">
      <h2>Platica con NIMBO</h2>
      <div class="msgs" id="msgs"><div class="vacio">Escríbele algo. La respuesta también sale en su pantalla.</div></div>
      <form id="f">
        <input id="txt" maxlength="200" placeholder="Hola NIMBO, ¿cómo está el aire?" autocomplete="off">
        <button class="btn" type="submit">Enviar</button>
        <button class="btn sec" type="button" id="consejoBtn">Consejo</button>
      </form>
    </section>
  </div>
</main>
<script>
const COL = { lima: "#d4f05a", marfil: "#e9e9d9", coral: "#f26b45", turquesa: "#8ecbc0" };
const ESTADOS = {
  "Feliz": ["feliz", COL.lima], "Tranquilo": ["tranquilo", COL.lima], "Atento": ["atento", COL.marfil],
  "Preocupado": ["preocupado", COL.coral], "Alerta": ["alerta", COL.coral],
  "Calentando": ["tranquilo", COL.turquesa], "Sensor caido": ["atento", COL.coral]
};
const TILES = [
  ["co2", "CO₂", "ppm", 0, v => v < 1000 ? COL.lima : v < 1500 ? COL.marfil : COL.coral],
  ["pm25", "PM2.5", "µg/m³", 0, v => v < 15 ? COL.lima : v < 35 ? COL.marfil : COL.coral],   // 9 y 15 = lima
  ["pm10", "PM10", "µg/m³", 0, v => v < 45 ? COL.lima : v < 100 ? COL.marfil : COL.coral],
  ["t", "Temperatura", "°C", 1, () => COL.turquesa],
  ["rh", "Humedad", "%", 0, () => COL.turquesa],
  ["tvoc", "Gas (TVOC)", "ppb", 0, () => COL.turquesa]
];
let horas = 6, ultimo = null, msgsVistos = -1;

document.getElementById("tabs").addEventListener("click", e => {
  if (!e.target.dataset.h) return;
  horas = +e.target.dataset.h;
  document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("on", b === e.target));
  if (ultimo) graficas(ultimo);
});

function num(v) { const x = parseFloat(v); return isNaN(x) ? null : x; }
function hhmm(t) { const d = new Date(t * 1000); return d.toTimeString().slice(0, 5); }

function cara(d) {
  const u = d.ultimo || {};
  const [cls, c] = ESTADOS[u.estado] || ["tranquilo", COL.turquesa];
  const p = document.getElementById("pantalla");
  p.className = "pantalla " + cls + (d.pensando ? " pensando" : "");
  p.style.setProperty("--c", c);
  const est = document.getElementById("estado");
  est.textContent = u.estado || "—";
  est.style.color = c;
  const ia = [...d.msgs].reverse().find(m => m.de === "nimbo");
  document.getElementById("consejo").textContent =
    d.pensando ? "Pensando…" : ia ? ia.texto : (u.estado ? "Sin mensajes de la IA todavía." : "Esperando datos de NIMBO…");
}

function datos(d) {
  const u = d.ultimo || {};
  document.getElementById("datos").innerHTML = TILES.map(([k, nom, un, dec, colr]) => {
    const v = num(u[k]);
    const txt = v === null ? "--" : v.toFixed(dec);
    return `<div class="dato" style="--c:${v === null ? "var(--tenue)" : colr(v)}"><div class="e">${nom}</div>` +
           `<span class="n">${txt}</span><span class="u">${un}</span></div>`;
  }).join("");
}

// ---- graficas: dibujan IGUAL que la pantalla HISTORICO de NIMBO ----
// (promedio de cada minuto, misma escala, mismas franjas por nivel y la linea del color de su nivel)
const NIVEL_COL = [COL.lima, "#b1dd8d", COL.marfil, "#ee9d80", COL.coral];   // Feliz .. Alerta (colNivel5)
const NIVEL_NOM = ["Feliz", "Tranquilo", "Atento", "Preocupado", "Alerta"];
const CORTES = { co2: [650, 1000, 1500, 2000], pm25: [9, 15, 35, 55] };
const SPAN_MIN = { co2: 200, pm25: 20 };
function nivel(v, u) { let n = 0; while (n < 4 && v >= u[n]) n++; return n; }
function mezclaFondo(hex, f) {          // como mezcla(c, colFondo, f) de NIMBO, sobre el fondo de la tarjeta
  const a = [1, 3, 5].map(k => parseInt(hex.substr(k, 2), 16)), b = [18, 26, 22];   // #121a16
  return "rgb(" + a.map((x, k) => Math.round(x * f + b[k] * (1 - f))).join(",") + ")";
}
function porMinuto(h, k) {              // promedio de cada minuto (NIMBO guarda 1 punto por minuto)
  const m = new Map();
  h.forEach(p => { const v = p[k]; if (v === null || v === undefined) return;
    const c = Math.floor(p[0] / 60); const a = m.get(c) || [0, 0]; a[0] += v; a[1]++; m.set(c, a); });
  return [...m.entries()].sort((a, b) => a[0] - b[0]).map(([c, a]) => [c * 60 + 30, a[0] / a[1]]);
}
function grafica(id, idLey, nombre, unidad, pts, clave, desde, hasta, comoNimbo) {
  const cv = document.getElementById(id), r = window.devicePixelRatio || 1;
  const W = cv.clientWidth, H = cv.clientHeight;
  cv.width = W * r; cv.height = H * r;
  const g = cv.getContext("2d"); g.scale(r, r); g.clearRect(0, 0, W, H);
  const u = CORTES[clave], ley = document.getElementById(idLey);
  g.font = "11px sans-serif"; g.fillStyle = "#6f8a7f";
  if (pts.length < 2) { g.fillText("Juntando datos…", 40, H / 2); ley.textContent = `${nombre} (${unidad})`; return; }
  const vs = pts.map(p => p[1]);
  let mn = Math.min(...vs), mx = Math.max(...vs), ult = vs[vs.length - 1];
  const nU = nivel(ult, u);
  ley.innerHTML = `${nombre} (${unidad}) · <b style="color:${NIVEL_COL[nU]}">ahora ${Math.round(ult)} · ${NIVEL_NOM[nU]}</b>` +
    ` · máx <span style="color:${NIVEL_COL[nivel(mx, u)]}">${Math.round(mx)}</span>` +
    ` · mín <span style="color:${NIVEL_COL[nivel(mn, u)]}">${Math.round(mn)}</span>`;
  // escala como NIMBO: rango minimo, margen de 1/8 y nunca abajo de 0
  let lo = mn, hi = mx;
  if (hi - lo < SPAN_MIN[clave]) { const c = (lo + hi) / 2; lo = c - SPAN_MIN[clave] / 2; hi = lo + SPAN_MIN[clave]; }
  const pad = (hi - lo) / 8 + 1; lo = Math.max(0, lo - pad); hi += pad;
  const L = 34, R = 8, T = 6, B = 18, gh = H - T - B;
  // "como NIMBO": sus ultimos 276 minutos con datos, uno junto al otro (igual que la Wio, sin huecos)
  if (comoNimbo) pts = pts.map((p, i) => [p[0], p[1], i]);
  const X = comoNimbo ? (x, i) => L + (276 - pts.length + i) / 275 * (W - L - R)
                      : x => L + (x - desde) / Math.max(1, hasta - desde) * (W - L - R);
  const PX = (p, i) => X(p[0], comoNimbo ? p[2] : i);
  const Y = y => T + (1 - (y - lo) / (hi - lo)) * gh;
  // franjas por nivel (10 %) con su tira de color a la izquierda
  const cortes = [lo, ...u.filter(x => x > lo && x < hi), hi];
  for (let k = 0; k < cortes.length - 1; k++) {
    const c = NIVEL_COL[nivel((cortes[k] + cortes[k + 1]) / 2, u)];
    g.fillStyle = mezclaFondo(c, 0.10); g.fillRect(L, Y(cortes[k + 1]), W - L - R, Y(cortes[k]) - Y(cortes[k + 1]));
    g.fillStyle = c; g.fillRect(L - 4, Y(cortes[k + 1]) + 1, 2, Y(cortes[k]) - Y(cortes[k + 1]) - 1);
  }
  // lineas punteadas en cada corte, con su numero
  u.filter(x => x > lo && x < hi).forEach(x => {
    const c = NIVEL_COL[nivel(x + 1, u)];
    g.strokeStyle = mezclaFondo(c, 0.35); g.setLineDash([3, 3]); g.lineWidth = 1;
    g.beginPath(); g.moveTo(L, Y(x)); g.lineTo(W - R, Y(x)); g.stroke();
    g.fillStyle = c; g.fillText(x, 2, Y(x) + 4);
  });
  g.setLineDash([]);
  // tramos: se corta la linea donde faltan datos (NIMBO apagado o desconectado)
  const tramos = []; let act = [];
  pts.forEach((p, i) => { if (i && !comoNimbo && p[0] - pts[i - 1][0] > 180) { tramos.push(act); act = []; } act.push(p); });
  tramos.push(act);
  tramos.forEach(tr => tr.forEach((p, i) => {          // relleno bajo la linea (30 %)
    if (!i) return; const q = tr[i - 1];
    g.fillStyle = mezclaFondo(NIVEL_COL[nivel(p[1], u)], 0.30);
    const xq = PX(q, i - 1), xp = PX(p, i) + 0.7;     // +0.7: sin rayitas entre tramos
    g.beginPath(); g.moveTo(xq, Y(q[1])); g.lineTo(xp, Y(p[1])); g.lineTo(xp, T + gh); g.lineTo(xq, T + gh); g.fill();
  }));
  g.lineWidth = 2; g.lineJoin = "round";
  tramos.forEach(tr => tr.forEach((p, i) => {          // linea: cada tramo del color de su nivel
    if (!i) return; const q = tr[i - 1];
    g.strokeStyle = NIVEL_COL[nivel(p[1], u)];
    g.beginPath(); g.moveTo(PX(q, i - 1), Y(q[1])); g.lineTo(PX(p, i), Y(p[1])); g.stroke();
  }));
  // marcas de maximo y minimo, y punto de "ahora"
  const iMx = vs.indexOf(mx), iMn = vs.indexOf(mn);
  [[iMx, -1], [iMn, 1]].forEach(([i, s]) => {
    const x = PX(pts[i], i), y = Y(pts[i][1]);
    g.fillStyle = NIVEL_COL[nivel(pts[i][1], u)];
    g.beginPath(); g.moveTo(x - 3, y + s * 8); g.lineTo(x + 3, y + s * 8); g.lineTo(x, y + s * 3); g.fill();
  });
  const xa = PX(pts[pts.length - 1], pts.length - 1), ya = Y(ult);
  g.strokeStyle = mezclaFondo(NIVEL_COL[nU], 0.5); g.beginPath(); g.arc(xa, ya, 6, 0, 7); g.stroke();
  g.fillStyle = NIVEL_COL[nU]; g.beginPath(); g.arc(xa, ya, 3, 0, 7); g.fill();
  // eje de tiempo
  g.fillStyle = COL.turquesa; g.strokeStyle = "#24503f"; g.lineWidth = 1;
  g.beginPath(); g.moveTo(L, T + gh); g.lineTo(W - R, T + gh); g.stroke();
  g.fillText(comoNimbo ? `desde ${hhmm(pts[0][0])}` : horas >= 2 ? `-${horas} h` : `-${Math.round(horas * 60)} min`, L, H - 3);
  if (!comoNimbo) g.fillText(hhmm((desde + hasta) / 2), (W + L) / 2 - 15, H - 3);
  g.fillText("ahora", W - R - 28, H - 3);
}

function graficas(d) {
  const hasta = d.ahora, desde = hasta - horas * 3600, i = d.campos, nimbo = false;   // por hora real (la Wio junta sus ultimos 276 min sin huecos)
  const h = nimbo ? d.hist : d.hist.filter(p => p[0] >= desde);
  const serie = k => { const m = porMinuto(h, 1 + i.indexOf(k)); return nimbo ? m.slice(-276) : m; };
  grafica("gCO2", "lCO2", "CO₂", "ppm", serie("co2"), "co2", desde, hasta, nimbo);
  grafica("gPM", "lPM", "PM2.5", "µg/m³", serie("pm25"), "pm25", desde, hasta, nimbo);
}

function mensajes(d) {
  // la lista guarda 60 mensajes: al llenarse, el conteo ya no cambia, asi que se usa el ultimo mensaje
  const ult = d.msgs[d.msgs.length - 1];
  const clave = d.msgs.length + "|" + (ult ? ult.t + ":" + ult.texto.length : 0) + "|" + (d.pensando ? 1 : 0);
  if (clave === msgsVistos && d.msgs.length) return;
  msgsVistos = clave;
  const caja = document.getElementById("msgs");
  if (!d.msgs.length && !d.pensando) return;
  caja.innerHTML = d.msgs.map(m =>
    `<div class="m ${m.de}">${m.texto.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c])}` +
    (m.de === "sistema" ? "" : `<small>${m.de === "tu" ? "Tú" : "NIMBO"} · ${hhmm(m.t)}</small>`) + `</div>`).join("") +
    (d.pensando ? `<div class="m nimbo escribiendo"><i>●</i><i>●</i><i>●</i></div>` : "");
  caja.scrollTop = caja.scrollHeight;
}

async function actualizar() {
  try {
    const d = await (await fetch("/api/estado")).json();
    const con = document.getElementById("con");
    con.textContent = d.conectado ? "NIMBO conectado" : "NIMBO desconectado";
    con.className = "pill " + (d.conectado ? "ok" : "mal");
    ultimo = d;
    cara(d); datos(d); graficas(d); mensajes(d); botonSonido(d);
  } catch (e) {
    const con = document.getElementById("con");
    con.textContent = "programa cerrado"; con.className = "pill mal";
  }
}

async function decir(texto) {
  await fetch("/api/decir", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ texto }) });
  setTimeout(actualizar, 300);
  setTimeout(actualizar, 1200);
}
document.getElementById("f").addEventListener("submit", e => {
  e.preventDefault();
  const i = document.getElementById("txt"), v = i.value.trim();
  if (v) { decir(v); i.value = ""; }
});
let sonidoOn = true;
function botonSonido(d) {   // NIMBO avisa por USB si tiene sonido; null = todavia no sabemos
  if (d.sonido === true || d.sonido === false) sonidoOn = d.sonido;
  document.getElementById("sonidoBtn").textContent = sonidoOn ? "Silenciar NIMBO" : "Activar sonido";
}
document.getElementById("sonidoBtn").addEventListener("click", async () => {
  sonidoOn = !sonidoOn; botonSonido({});
  await fetch("/api/sonido", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ on: sonidoOn }) });
  setTimeout(actualizar, 400);
});
document.getElementById("consejoBtn").addEventListener("click", () => decir("¿Cómo está el aire? Dame un consejo."));
setInterval(() => { document.getElementById("hora").textContent = new Date().toLocaleTimeString("es-MX", { hour: "2-digit", minute: "2-digit" }); }, 1000);
window.addEventListener("resize", () => ultimo && graficas(ultimo));
actualizar();
setInterval(actualizar, 3000);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
