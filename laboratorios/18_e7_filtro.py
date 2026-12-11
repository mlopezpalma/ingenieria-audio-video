"""Ejercicio 18.7 — el micrófono de la cámara B con otros filtros.

Repite la parte B del laboratorio 18 cambiando el paso bajo que
simula el micrófono de la cámara B (sin filtro, Butterworth de orden
4 y 8 a 3000 Hz y a 1000 Hz). Para cada uno guarda el error del
desfase medido, en muestras, y el retardo de grupo del filtro a
500 Hz. Escribe resultados/18_e7_filtro.json.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
lab = import_module("18_proxies_sincro")
FS = lab.FS
res = {}
for nombre, orden, fc in (("sin_filtro", 0, 0), ("o4_3000", 4, 3000),
                          ("o8_3000", 8, 3000), ("o4_1000", 4, 1000),
                          ("o8_1000", 8, 1000)):
    rng = np.random.default_rng(81)
    n = int(12 * FS)
    x = lab.escena(12 + lab.DESFASE_REAL)
    a = x[:n] + 0.01 * rng.normal(size=n)
    gd = 0.0
    if orden:
        b, aa = signal.butter(orden, fc, fs=FS)
        y = signal.lfilter(b, aa, x)
        gd = float(signal.group_delay((b, aa), w=[500], fs=FS)[1][0])
    else:
        y = x.copy()
    ret = int(round(lab.DESFASE_REAL * FS))
    bsen = np.concatenate((np.zeros(ret), 0.4 * y))[:n]
    bsen = bsen + 0.02 * rng.normal(size=n)
    d = lab.M.desfase_correlacion(a, bsen, FS)
    res[nombre] = {"error_muestras": int(round((d - lab.DESFASE_REAL) * FS)),
                   "retardo_grupo_500hz_muestras": round(gd, 2)}
salida = lab.REPO / "resultados" / "18_e7_filtro.json"
salida.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
