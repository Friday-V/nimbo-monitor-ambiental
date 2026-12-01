"""Resume el registro de la IA de NIMBO (ia_eventos.csv).

ia_eventos.csv se generó a partir de nimbo_ia_log.txt, el registro que escribe pc/nimbo_ia.py.
Solo conserva la hora, el tipo de evento, el origen, la latencia y si la respuesta mencionaba
el CO2 o la ventana; el texto de las conversaciones se quitó porque incluía mensajes personales.

Uso:  python3 analizar_ia.py [ia_eventos.csv] [fecha_de_corte]
      fecha_de_corte (AAAA-MM-DD, por omisión 2026-11-29): separa el antes y el después del
      cambio que hizo que el programa eligiera el tema de cada clic del botón.
"""
import csv, sys, statistics
from datetime import datetime

ruta = sys.argv[1] if len(sys.argv) > 1 else "ia_eventos.csv"
corte = sys.argv[2] if len(sys.argv) > 2 else "2026-11-29"
ev = list(csv.DictReader(open(ruta, encoding="utf-8")))
resp = [e for e in ev if e["evento"] == "respuesta"]
lat = [float(e["latencia_s"]) for e in resp]

print(f"Eventos: {len(ev)}, del {ev[0]['fecha_hora']} al {ev[-1]['fecha_hora']}")
print(f"Respuestas de la IA: {len(resp)}")
print(f"  latencia mediana {statistics.median(lat):.1f} s; en 3 s o menos: {100*sum(l <= 3 for l in lat)/len(lat):.0f} %")
# el programa cambió de gemini-flash-latest a gemini-flash-lite-latest el 26-nov a las 16:10 (registro)
for nombre, f in (("gemini-flash-latest (antes del 26-nov 16:10)", lambda e: e["fecha_hora"] < "2026-11-26 16:10"),
                  ("gemini-flash-lite-latest (desde el 26-nov 16:10)", lambda e: e["fecha_hora"] >= "2026-11-26 16:10")):
    l = [float(e["latencia_s"]) for e in resp if f(e)]
    print(f"  {nombre}: {len(l)} respuestas, mediana {statistics.median(l):.1f} s, en 3 s o menos {100*sum(x <= 3 for x in l)/len(l):.0f} %")
for o in ("boton", "chat", "encender", "cambio_estado", "otro"):
    print(f"  {o:14s} {sum(e['origen'] == o for e in resp)}")
for t in ("error_503", "error_429", "sin_conexion"):
    print(f"Eventos {t}: {sum(e['evento'] == t for e in ev)}")

boton = [e for e in resp if e["origen"] == "boton"]
antes = [e for e in boton if e["fecha_hora"] < corte]
despues = [e for e in boton if e["fecha_hora"] >= corte]
co2 = lambda xs: sum(e["menciona_co2_o_ventana"] == "1" for e in xs)
print(f"Botón de la IA que menciona CO2 o ventana: antes de {corte}: {co2(antes)} de {len(antes)}; desde {corte}: {co2(despues)} de {len(despues)}")

# rachas más largas en las que el servicio rechazó todo (errores seguidos del mismo tipo, sin respuestas en medio)
for tipo in ("error_503", "error_429"):
    mejor, ini = (0, None, None), None
    for e in ev:
        t = datetime.fromisoformat(e["fecha_hora"])
        if e["evento"] in ("respuesta", "sin_conexion") or (e["evento"].startswith("error") and e["evento"] != tipo and ini is None):
            ini = None
            continue
        if e["evento"] == tipo:
            ini = ini or t
            if (t - ini).total_seconds() > mejor[0]:
                mejor = ((t - ini).total_seconds(), ini, t)
    print(f"Racha más larga de {tipo} sin ninguna respuesta: {mejor[0]/60:.0f} min ({mejor[1]} a {mejor[2]})")
