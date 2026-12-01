"""Resume nimbo_datos.csv: cuánto tiempo hay registrado, estado de cada sensor y caídas del SCD30.

Uso:  python3 analizar_datos.py [nimbo_datos.csv] [desde, p. ej. 2026-11-29]

Cada línea del CSV es una lectura que NIMBO manda por USB cada 10 s; el programa de la
computadora le antepone la hora. Columnas (las manda el firmware, función logCSV):
  hora, ms, estado, co2, t, rh, scd_t, scd_rh, pm1, pm25, pm10, aqi, tvoc, eco2, ens_flag,
  co2_prom, pm25_prom, pm10_prom, aqi_prom, n_co2, n_pm25, n_pm10, n_aqi,
  st_scd, st_aht, st_ens, st_pms, co2_pend, t_cruda
"""
import csv
import sys
from collections import Counter
from datetime import datetime
from statistics import median

COL = {"hora": 0, "ms": 1, "estado": 2, "co2": 3, "t": 4, "rh": 5, "pm25": 9, "tvoc": 12,
       "SCD30": 23, "AHT21": 24, "ENS160": 25, "PMS5003": 26}


def num(x):
    try:
        return float(x)
    except ValueError:
        return None


def main(ruta):
    filas = [r for r in csv.reader(open(ruta, encoding="utf-8"))
             if r and r[0][:2] == "20" and len(r) > COL["PMS5003"]]
    if not filas:
        print("No hay lecturas en", ruta)
        return
    ini, fin = filas[0][0], filas[-1][0]
    print(f"Lecturas: {len(filas)} (una cada 10 s, unas {len(filas) * 10 / 3600:.1f} h de registro)")
    print(f"Del {ini} al {fin}\n")

    print("Estado de cada sensor (porcentaje de lecturas):")
    for s in ("AHT21", "PMS5003", "SCD30", "ENS160"):
        c = Counter(r[COL[s]] for r in filas)
        partes = ", ".join(f"{k} {100 * v / len(filas):.1f} %" for k, v in c.most_common())
        print(f"  {s:8s} {partes}")

    print("\nRangos medidos (ya con compensaciones):")
    for k, u in (("co2", "ppm"), ("t", "°C"), ("rh", "%"), ("pm25", "µg/m³"), ("tvoc", "ppb")):
        v = [x for x in (num(r[COL[k]]) for r in filas) if x is not None]
        print(f"  {k:5s} mín {min(v):g}  mediana {median(v):g}  máx {max(v):g} {u}")

    # Caídas del SCD30: avisos de "caido" separados por más de 5 min cuentan como episodios distintos
    episodios, ultimo, previo = [], None, None
    for r in filas:
        st, h = r[COL["SCD30"]], datetime.fromisoformat(r[0])
        if st == "caido" and previo != "caido":
            if ultimo is None or (h - ultimo).total_seconds() > 300:
                episodios.append(r[0])
            ultimo = h
        previo = st
    print(f"\nSCD30: {len(episodios)} episodios de caída: {', '.join(episodios)}")
    desde = sys.argv[2] if len(sys.argv) > 2 else None
    if desde:
        tramo = [r for r in filas if r[0] >= desde]
        c = Counter(r[COL["SCD30"]] for r in tramo)
        print(f"Desde {desde}: {len(tramo)} lecturas, SCD30 {dict(c)}")

    # Días con datos y sesiones (huecos de más de 5 min separan sesiones)
    dias = sorted({r[0][:10] for r in filas})
    ses, prev = 1, None
    for r in filas:
        h = datetime.fromisoformat(r[0])
        if prev and (h - prev).total_seconds() > 300:
            ses += 1
        prev = h
    print(f"\nDías con datos: {', '.join(dias)}; {ses} sesiones")

    # Qué variable decidió el estado: la de nivel más bajo (0 = Alerta ... 4 = Feliz) entre las válidas.
    # n_co2, n_pm25, n_pm10 y n_aqi son las columnas 19 a 22; -1 = sin dato válido. Un empate cuenta para ambas.
    NIV = {"CO2": 19, "PM2.5": 20, "PM10": 21, "ENS160 AQI": 22}
    culpa, sin = Counter(), 0
    for r in filas:
        lv = {k: int(r[i]) for k, i in NIV.items() if r[i] not in ("", "-1")}
        if not lv:
            sin += 1
            continue
        m = min(lv.values())
        culpa.update(k for k, v in lv.items() if v == m)
    print("Variable que fijó el estado (lecturas; los empates cuentan para cada una): "
          + ", ".join(f"{k} {n}" for k, n in culpa.most_common()) + f"; sin variable válida {sin}")
    print("Estados registrados: " + ", ".join(f"{k} {n}" for k, n in Counter(r[COL['estado']] for r in filas).most_common()))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "nimbo_datos.csv")
