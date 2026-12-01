#!/bin/bash
# Doble clic para arrancar NIMBO en la Mac (cierra antes el Monitor Serie de Arduino).
# Primero cierra cualquier copia anterior del programa: si quedan dos abiertas,
# las dos leen el mismo cable y los mensajes llegan revueltos.
pkill -f "nimbo_ia.py" 2>/dev/null && sleep 1
cd "$(dirname "$0")"
python3 nimbo_ia.py
