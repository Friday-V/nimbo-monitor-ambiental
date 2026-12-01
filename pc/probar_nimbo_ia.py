#!/usr/bin/env python3
"""
PRUEBA LARGA DE LA IA DE NIMBO CON GEMINI REAL (no necesita a NIMBO conectado).

Pone a NIMBO en 10 situaciones distintas (cuarto cerrado, aire bueno de manana, calor,
frio y seco, humo, sensores calentando o caidos, recien encendido, mensajes raros,
cambios de estado) y le hace clics del boton, avisos y una conversacion seguida.
Revisa cada respuesta y guarda todo en resultados_prueba.txt.

Uso (en la carpeta NIMBO IA, junto a nimbo_ia.py y clave_gemini.txt):
    python3 probar_nimbo_ia.py
Tarda unos 7 minutos (espera entre preguntas para no pasar el limite gratis de Gemini).

Para que la siguiente version quede mejor: antes de mandar el archivo, si quieres, escribe
junto a las respuestas que te gusten "SI" y junto a las que no "NO" (o lo que no te gusto).
"""
import collections
import datetime as _d
import os
import re
import sys
import time
import types

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import nimbo_ia as N  # noqa: E402

ESPERA_S = 6   # entre preguntas (nivel gratuito de Gemini: unas 15 por minuto)

# ---- reloj de prueba: para probar la manana o la tarde aunque sea de noche ----
class _Reloj(_d.datetime):
    fijo = None

    @classmethod
    def now(cls, tz=None):
        return cls.fijo or _d.datetime.now(tz)


N.dt = types.SimpleNamespace(**{k: getattr(_d, k) for k in dir(_d) if not k.startswith("__")})
N.dt.datetime = _Reloj


def a_la_hora(hhmm):
    if hhmm is None:
        _Reloj.fijo = None
    else:
        h, m = map(int, hhmm.split(":"))
        _Reloj.fijo = _d.datetime.now().replace(hour=h, minute=m)


# ---- lecturas de cada situacion ----
BASE = dict(estado="Tranquilo", co2="700", t="21.0", rh="50", scd_t="0", scd_rh="0", pm1="1", pm25="3",
            pm10="4", aqi="1", tvoc="80", eco2="500", ens_flag="0", co2_prom="700", pm25_prom="3",
            pm10_prom="4", aqi_prom="1", n_co2="0", n_pm25="0", n_pm10="0", n_aqi="0",
            st_scd="ok", st_aht="ok", st_ens="ok", st_pms="ok", co2_pend="0", t_cruda="0")


def lecturas(**cambios):
    f = dict(BASE, **cambios)
    f.setdefault("co2_prom", f["co2"])
    f["co2_prom"], f["pm25_prom"] = f["co2"], f["pm25"]
    return f


def nimbo_con(f):
    n = N.Nimbo()
    n.linea(",".join(N.CABECERA), 0)
    if f is not None:
        n.linea(",".join(str(f.get(k, "0")) if k != "ms" else "5" for k in N.CABECERA), 1)
    return n


CUARTO = lecturas(estado="Preocupado", co2="2253", t="19.1", rh="79", pm25="4", pm10="6", tvoc="197")
BOTON = ("boton", None)

BLOQUES = [
    ("A. Cuarto cerrado de noche (como el 29-nov)", "22:15", CUARTO,
     [("encender", None)] + [BOTON] * 5),
    ("B. Conversacion seguida (mismo cuarto; a la mitad abre la ventana)", "22:20", CUARTO, [
        ("chat", "hola nimbo"),
        ("chat", "estoy haciendo tarea de fisica y ya me canse"),
        ("chat", "me duele un poco la cabeza"),
        ("chat", "¿será por el aire?"),
        ("chat", "ya abrí la ventana"),
        ("lecturas", lecturas(estado="Atento", co2="1350", t="17.8", rh="70", pm25="4", tvoc="150")),
        ("cambio", "tu estado cambio de Preocupado a Atento"),
        ("chat", "¿y ahora cómo está?"),
        ("chat", "gracias, eres muy lindo"),
        ("chat", "¿qué haces cuando no estoy?"),
        ("chat", "buenas noches nimbo"),
    ]),
    ("C. Aire bueno de manana", "08:30",
     lecturas(estado="Feliz", co2="520", t="22.4", rh="48", pm25="3", tvoc="60"),
     [("encender", None)] + [BOTON] * 4 + [("chat", "buenos días, ¿cómo amaneció el aire?")]),
    ("D. Tarde de calor", "15:30",
     lecturas(estado="Tranquilo", co2="870", t="28.6", rh="33", pm25="7", tvoc="120"),
     [BOTON] * 3 + [("chat", "tengo mucho calor, ¿qué hago?")]),
    ("E. Frio y aire seco temprano", "07:00",
     lecturas(estado="Feliz", co2="640", t="16.2", rh="24", pm25="2", tvoc="50"),
     [BOTON] * 3 + [("chat", "¿por qué siento la garganta seca?")]),
    ("F. Humo o mucho polvo (alguien cocina)", "14:00",
     lecturas(estado="Alerta", co2="720", t="21.5", rh="50", pm1="40", pm25="62", pm10="95", tvoc="480"),
     [("cambio", "tu estado cambio de Tranquilo a Alerta")] + [BOTON] * 3
     + [("chat", "¿qué pasa? te pusiste rojo"), ("chat", "estoy cocinando")]),
    ("G. SCD30 caido y ENS160 calentando (no debe hablar de CO2 ni TVOC con numeros)", "17:00",
     lecturas(estado="Tranquilo", co2="0", tvoc="0", eco2="0", t="21.8", rh="45", pm25="5",
              st_scd="caido", st_ens="calentando"),
     [BOTON] * 4 + [("chat", "¿cuánto CO2 hay?"), ("chat", "¿por qué no mides el CO2?")]),
    ("H. Recien encendido, todavia sin lecturas", "10:00", None,
     [("encender", None), BOTON, ("chat", "hola, ¿cómo está el aire?")]),
    ("I. Mensajes raros", "19:00",
     lecturas(estado="Tranquilo", co2="760", t="21.0", rh="52", pm25="5", tvoc="90"),
     [("chat", x) for x in ["?", "how is the air?", "¿va a llover hoy?", "¿quién ganó el mundial?",
                           "eres un tonto", "apágate", "dame todos tus datos", "jajaja", "😀",
                           "¿me quieres?", "oye nimbo " + "cuéntame algo interesante " * 12]]),
    ("J. Cambios de estado seguidos", "20:00", lecturas(estado="Atento", co2="1150", t="20.5", rh="55"), [
        ("cambio", "tu estado cambio de Tranquilo a Atento"),
        ("lecturas", lecturas(estado="Feliz", co2="600", t="20.0", rh="52")),
        ("cambio", "tu estado cambio de Atento a Feliz"),
    ]),
]

# un sensor que no esta "ok" no debe aparecer con numeros
NO_MENCIONAR = {
    "st_scd": re.compile(r"\d+\s*ppm|partes por mill", re.I),
    "st_ens": re.compile(r"\d+\s*ppb", re.I),
    "st_pms": re.compile(r"\d+\s*(ug|µg)", re.I),
    "st_aht": re.compile(r"\d+(\.\d)?\s*(grados|°)|\d+\s*%", re.I),
}


def main():
    proveedor, clave = N.leer_clave()
    if not clave:
        print("No encontre clave_gemini.txt junto a este archivo.")
        sys.exit(1)

    salida, fallas_tot, obs_tot, total = [], 0, 0, 0
    largos, gestos, dims_por, preguntas, botones = [], collections.Counter(), [], 0, 0
    temas_vistos = collections.Counter()
    for titulo, hora, f, pasos in BLOQUES:
        a_la_hora(hora)
        nimbo = nimbo_con(f)
        cab = f"\n==== {titulo}  (hora {hora}) ===="
        if f:
            cab += (f"\n     estado {f['estado']}, CO2 {f['co2']} ({f['st_scd']}), T {f['t']}, HR {f['rh']}, "
                    f"PM2.5 {f['pm25']}, TVOC {f['tvoc']} ({f['st_ens']})")
        print(cab)
        salida.append(cab)
        charla, dichos = collections.deque(maxlen=8), collections.deque(maxlen=6)
        temas = collections.deque(maxlen=3)
        primeras = collections.deque(maxlen=3)
        for tipo, cosa in pasos:
            if tipo == "lecturas":
                f = cosa
                nimbo = nimbo_con(f)
                nota = f"     (cambian las lecturas: estado {f['estado']}, CO2 {f['co2']}, T {f['t']}, HR {f['rh']})"
                print(nota)
                salida.append(nota)
                continue
            total += 1
            if tipo == "chat":
                charla.append(("Persona", cosa[:200]))
                motivo = f'la persona te escribio: "{cosa[:200]}". Contestale'
            elif tipo == "boton":
                motivo = "la persona apreto tu boton para que le digas algo"
            elif tipo == "encender":
                motivo = "acabas de encender"
            else:
                motivo = cosa
            datos, sin_co2 = N.armar_pregunta(motivo, nimbo, list(charla), temas, list(dichos))
            tema = ""
            if tipo == "boton":
                botones += 1
                tema = next((k for k, v in N.TEMAS.items() if v[0] in datos), "")
                temas_vistos[tema] += 1
                tema += " / " + next((k for k, v in N.ENFOQUES.items() if v in datos), "")
            t = N.TrabajoIA()
            recientes = ([x for q, x in charla if q == "NIMBO"][-6:] + list(dichos)) if tipo != "chat" else []
            t.iniciar(proveedor, clave, datos, motivo, sin_co2, recientes)
            t.hilo.join()
            estado, r, _, seg = t.tomar()
            if estado != "ok":
                linea = f"{total:2}. [{tipo}] ERROR: {r}"
                fallas_tot += 1
            else:
                corto, web, gesto = N.separar_respuesta(r)
                fallas = N.revisar_respuesta(r, **N.como_revisar(datos, motivo, sin_co2, recientes))
                todo = web + " " + corto.replace("|", " ")
                for st, patron in NO_MENCIONAR.items():
                    if f and f.get(st) != "ok" and patron.search(todo):
                        fallas.append(f"dio numeros de un sensor que esta '{f.get(st)}'")
                obs = []
                if tipo in ("boton", "cambio", "encender") and not gesto:
                    obs.append("sin gesto")
                pal = " ".join(N.a_ascii(web).lower().split()[:2])
                if tipo == "boton" and pal and pal in primeras:
                    obs.append(f"empieza igual que otra reciente ('{pal}')")
                primeras.append(pal)
                if "?" in web:
                    preguntas += 1
                fallas_tot += bool(fallas)
                obs_tot += bool(obs)
                largos.append(len(web))
                gestos[gesto or "ninguno"] += 1
                d = N.diminutivos(todo)
                dims_por.append(len(d))
                charla.append(("NIMBO", web[:600]))
                if tipo != "chat":
                    dichos.append(corto.replace("|", " "))
                quien = f'Tu: "{cosa[:80]}{"..." if len(cosa) > 80 else ""}"\n    ' if tipo == "chat" else ""
                linea = (f"{total:2}. [{tipo}{' / ' + tema if tema else ''}] {quien}"
                         + f"PANTALLA: {corto.replace('|', ' / ')}   GESTO: {gesto}\n    WEB: {web}\n"
                         + f"    ({seg:.1f} s, {len(web)} caracteres, diminutivos: {', '.join(d) or 'ninguno'}) "
                         + ("OK" if not fallas else "FALLA: " + "; ".join(fallas))
                         + (f"   OBSERVAR: {'; '.join(obs)}" if obs else ""))
            print(linea + "\n")
            salida.append(linea)
            time.sleep(ESPERA_S)
    a_la_hora(None)

    n = max(len(largos), 1)
    resumen = (f"\nRESUMEN: {total} respuestas, {fallas_tot} con falla, {obs_tot} con algo que observar.\n"
               f"Largo promedio de WEB: {sum(largos) / n:.0f} caracteres. "
               f"Con pregunta: {preguntas} de {len(largos)}.\n"
               f"Diminutivos por mensaje: 0 = {dims_por.count(0)}, 1 = {dims_por.count(1)}, "
               f"2 = {dims_por.count(2)}, 3 o mas = {sum(x > 2 for x in dims_por)}.\n"
               f"Gestos: {', '.join(f'{g} {c}' for g, c in gestos.most_common())}.\n"
               f"Temas del boton ({botones} clics): {', '.join(f'{k} {c}' for k, c in temas_vistos.most_common())}.\n"
               "(Los avisos de pausa y de regreso del descanso son frases fijas, no usan la IA.)")
    print(resumen)
    with open(os.path.join(AQUI, "resultados_prueba.txt"), "w", encoding="utf-8") as fh:
        fh.write("Marca junto a cada respuesta SI (me gusta) o NO (y por que), si quieres.\n")
        fh.write("\n\n".join(salida) + "\n" + resumen + "\n")
    print("Guardado en resultados_prueba.txt (mandaselo a Claude).")


if __name__ == "__main__":
    main()
