"""Capítulo 11 — cifras de «Procesado de audio».

Cuentas con libro_av.dinamica (filtros del Audio EQ Cookbook, compresor de Giannoulis et al. y reverberador
de Schroeder), resultados del laboratorio (resultados/11_compresor.json y 11_e6_relacion.json, que escriben
laboratorios/11_*.py) y soluciones de los ejercicios paramétricos (ejercicios/cap11.py).
Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap11 as E  # noqa: E402
from libro_av import dinamica as D  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "11_compresor.json").read_text())
P6 = json.loads((REPO / "resultados" / "11_e6_relacion.json").read_text())
FS = 48_000
r = {}
db = lambda x, d=1: con(x, "dB", d)          # noqa: E731
dbfs = lambda x, d=1: con(x, "dBFS", d)      # noqa: E731
ms = lambda x, d=1: con(1000 * x, "ms", d)   # noqa: E731


def g_en(tipo, f0, q, g, f):
    b, a = D.biquad(tipo, f0, FS, q, g)
    return float(D.respuesta(b, a, np.array([f]), FS)[0])


def bw_oct(q):
    return 2 / math.log(2) * math.asinh(1 / (2 * q))


# --- teoría ------------------------------------------------------------------
r["us_muestra"] = con(1e6 / FS, "µs", 1)
r["coef_5ms"] = es(D.coef(0.005, FS), 5)
r["ln10"] = es(math.log(10), 2)
r["fir_4096"] = ms((4096 - 1) / 2 / FS)
r["anticipo_15"] = es(0.0015 * FS, 0)
r["ops_mesa"] = con(64 * 4 * 5 * FS / 1e6, "millones de multiplicaciones por segundo", 1)
r["bw_q4"] = con(bw_oct(4), "octavas", 2)
r["bw_q07"] = con(bw_oct(0.7), "octavas", 2)
r["peines_ecos"] = es(sum(1 / d for d in D.PEINES), 0)
for d in D.PEINES:
    r[f"g_{int(round(d * 1e4))}"] = es(D.g_peine(d, 1.5), 3)
r["hp80_40"] = db(g_en("pasoalto", 80, 0.7071, 0, 40))
r["hp80_20"] = db(g_en("pasoalto", 80, 0.7071, 0, 20))
r["hp80_80"] = db(g_en("pasoalto", 80, 0.7071, 0, 80))

# --- ejemplo 11.1: una campana estrecha -----------------------------------------
r["ej1_2500"] = db(g_en("campana", 2500, 4.0, -8, 2500))
r["ej1_2800"] = db(g_en("campana", 2500, 4.0, -8, 2800))
r["ej1_2000"] = db(g_en("campana", 2500, 4.0, -8, 2000))
r["ej1_5000"] = db(g_en("campana", 2500, 4.0, -8, 5000))

# --- ejemplo 11.2: un compresor de voz y su ganancia de compensación ------------
y = float(D.curva_estatica(-6.0, -20.0, 4.0))
r["ej2_salida"] = dbfs(y)
r["ej2_gr"] = db(-6.0 - y)
r["ej2_ruido"] = dbfs(-60 + (-6.0 - y))
r["ej2_snr0"] = db(-6.0 - -60.0)
r["ej2_snr1"] = db(-6.0 - (-60 + (-6.0 - y)))
r["ej2_rodilla"] = dbfs(float(D.curva_estatica(-20.0, -20.0, 4.0, 10.0)))
r["ej2_m8"] = dbfs(float(D.curva_estatica(-8.0, -20.0, 4.0)))

# --- ejemplo 11.3: constantes de tiempo ------------------------------------------
r["ej3_n"] = es(0.005 * FS, 0)
r["ej3_t90"] = ms(0.005 * math.log(10))
r["ej3_periodo50"] = ms(1 / 50, 0)

# --- ejemplo 11.4: reverberador de Schroeder -------------------------------------
r["ej4_g297"] = es(D.g_peine(0.0297, 1.5), 3)
r["ej4_caida"] = db(-20 * math.log10(D.g_peine(0.0297, 1.5)), 2)
r["ej4_reps"] = es(60 / (-20 * math.log10(D.g_peine(0.0297, 1.5))), 0)

# --- laboratorio -------------------------------------------------------------------
n = L["niveles"]
a = L["ajustes"]
r["lab_numpy"] = L["numpy"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
for lvl in (-30, -20, -10, 0):
    i = n.index(lvl)
    r[f"lab_teo_{abs(lvl)}"] = dbfs(float(D.curva_estatica(lvl, a["umbral"], a["ratio"])))
    r[f"lab_libro_{abs(lvl)}"] = dbfs(L["curva_libro"][i])
    r[f"lab_ffmpeg_{abs(lvl)}"] = dbfs(L["curva_ffmpeg"][i])
dl = [L["curva_libro"][i] - float(D.curva_estatica(x, a["umbral"], a["ratio"])) for i, x in enumerate(n)]
df = [L["curva_ffmpeg"][i] - float(D.curva_estatica(x, a["umbral"], a["ratio"])) for i, x in enumerate(n)]
r["lab_dev_libro"] = db(max(dl))
r["lab_dev_ffmpeg"] = db(max(df))
for k in ("libro", "ffmpeg"):
    t = L[f"tiempos_{k}"]
    r[f"lab_{k}_gr"] = db(-t["gr_final"])
    r[f"lab_{k}_ataque"] = ms(t["ataque_63"], 0)
    r[f"lab_{k}_suelta"] = ms(t["suelta_63"], 0)
    r[f"lab_thd_{k}_5"] = pc(L[f"thd_{k}_5ms"] / 100, 1)
    r[f"lab_thd_{k}_100"] = pc(L[f"thd_{k}_100ms"] / 100, 1)
r["lab_gr_teo"] = db(-10 - float(D.curva_estatica(-10, a["umbral"], a["ratio"])))

# --- ejercicios paramétricos ----------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e7")):
    for k, val in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = val
# 11.2: latencias
r["e2_anticipo"] = es(0.0015 * FS, 0)
r["e2_fir"] = ms((2048 - 1) / 2 / FS)
r["e2_total"] = ms(0.0015 + (2048 - 1) / 2 / FS + 256 / FS)
r["e2_256"] = ms(256 / FS, 2)
# 11.3: paso alto de 80 Hz (en la teoría)
# 11.4: puerta
r["e4_ruido"] = dbfs(-60 - 20, 0)
# 11.6: relaciones 2:1 y 10:1
for ratio, d in P6.items():
    r[f"e6_teo_{ratio}"] = dbfs(float(D.curva_estatica(0.0, -20.0, float(ratio))))
    for k in ("libro", "ffmpeg"):
        r[f"e6_{k}_{ratio}"] = dbfs(d["salida_0"][k])
# 11.8: estantería de graves +6 dB a 150 Hz
for f in (50, 150, 500):
    r[f"e8_{f}"] = db(g_en("grave", 150, 1.0, 6, f))
# 11.9: eco con realimentación 0,5 cada 120 ms
caida = -20 * math.log10(0.5)
r["e9_caida"] = db(caida, 2)
r["e9_reps"] = es(math.ceil(60 / caida), 0)
r["e9_g240"] = es(0.5 ** 2, 2)
r["e9_t"] = con(math.ceil(60 / caida) * 0.12, "s", 2)
# 11.10: cadena de una emisora
r["e10_lat"] = ms(1023 / 2 / FS + 0.0015 + 0.005)

print(json.dumps(r, ensure_ascii=False, indent=1))
