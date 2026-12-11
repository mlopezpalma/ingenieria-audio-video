"""Capítulo 12 — cifras de «Sonoridad y medida».

Cuentas con libro_av.sonoridad (UIT-R BS.1770-5, EBU Tech 3341 y 3342, EBU R 128), resultados del
laboratorio (resultados/12_sonoridad.json y 12_e6_objetivos.json, que escriben laboratorios/12_*.py)
y soluciones de los ejercicios paramétricos (ejercicios/cap12.py).
Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap12 as E  # noqa: E402
from libro_av import sonoridad as S  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "12_sonoridad.json").read_text())
P6 = json.loads((REPO / "resultados" / "12_e6_objetivos.json").read_text())
r = {}
lufs = lambda x, d=1: con(x, "LUFS", d)    # noqa: E731
lu = lambda x, d=1: con(x, "LU", d)        # noqa: E731
db = lambda x, d=1: con(x, "dB", d)        # noqa: E731
dbtp = lambda x, d=1: con(x, "dBTP", d)    # noqa: E731

# --- teoría ------------------------------------------------------------------
r["k_997"] = db(float(S.respuesta_k(np.array([997.0]))[0]), 3)
r["k_100"] = db(float(S.respuesta_k(np.array([100.0]))[0]), 1)
r["k_20"] = db(float(S.respuesta_k(np.array([20.0]))[0]), 1)
r["k_4k"] = db(float(S.respuesta_k(np.array([4000.0]))[0]), 1)
r["seno_rms"] = db(10 * math.log10(0.5), 2)
r["peso_surround"] = db(10 * math.log10(1.41), 2)
r["bloques_s"] = es(1 / (0.4 * 0.25), 0)
r["tp_fs4"] = dbtp(20 * math.log10(1.0), 1)
r["mp_fs4"] = con(20 * math.log10(math.sin(math.pi / 4)), "dBFS", 2)

# --- ejemplo 12.1: tonos de referencia --------------------------------------------
T = L["tech3341"]
r["ej1_estereo"] = lufs(T["caso1"])
r["ej1_ffmpeg"] = lufs(T["caso1_ffmpeg"])
r["ej1_mono"] = lufs(-23 + 10 * math.log10(0.5))
r["ej1_ls"] = lufs(-23 + 10 * math.log10(0.5) + 10 * math.log10(1.41))

# --- ejemplo 12.2: las puertas con la señal 4 de Tech 3341 -----------------------
tr4 = [(-72.0, 10), (-36.0, 10), (-23.0, 60), (-36.0, 10), (-72.0, 10)]
ig, sin = E.integrada_tramos(tr4)
r["ej2_i"] = lufs(T["caso4"])
r["ej2_ffmpeg"] = lufs(T["caso4_ffmpeg"])
r["ej2_sin"] = lufs(sin)
sin_abs = E.integrada_tramos([(n, d) for n, d in tr4 if n > -70])[1]
r["ej2_solo_abs"] = lufs(sin_abs)
r["ej2_rel"] = lufs(sin_abs - 10)

# --- laboratorio y ejemplos 12.3 y 12.4 ---------------------------------------
r["lab_numpy"] = L["numpy"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
r["lab_seg"] = con(L["segundos"], "s", 0)
dif = []
for nombre, d in L["piezas"].items():
    o = d["original"]
    r[f"lab_{nombre}_i"] = lufs(o["i"])
    r[f"lab_{nombre}_lra"] = lu(o["lra"])
    r[f"lab_{nombre}_tp"] = dbtp(o["tp"])
    r[f"lab_{nombre}_pico"] = con(o["pico"], "dBFS", 1)
    r[f"lab_{nombre}_maxs"] = lufs(o["max_s"])
    f = d["ffmpeg"]
    r[f"lab_{nombre}_ff_i"] = lufs(f["i"])
    r[f"lab_{nombre}_ff_lra"] = lu(f["lra"])
    r[f"lab_{nombre}_ff_tp"] = dbtp(f["tp"])
    dif += [abs(o["i"] - f["i"]), abs(o["lra"] - f["lra"]), abs(o["tp"] - f["tp"])]
    for c in ("r128", "m14"):
        x = d[c]
        r[f"lab_{nombre}_{c}_g"] = db(x["ganancia_db"])
        r[f"lab_{nombre}_{c}_i"] = lufs(x["i"])
        r[f"lab_{nombre}_{c}_tp"] = dbtp(x["tp"])
        r[f"lab_{nombre}_{c}_lra"] = lu(x["lra"])
        r[f"lab_{nombre}_{c}_maxs"] = lufs(x["max_s"])
        r[f"lab_{nombre}_{c}_lim"] = "sí" if x["limitado"] else "no"
        r[f"lab_{nombre}_{c}_ff_i"] = lufs(x["ffmpeg"]["i"])
        r[f"lab_{nombre}_{c}_ff_tp"] = dbtp(x["ffmpeg"]["tp"])
        r[f"lab_{nombre}_{c}_tp_sin"] = dbtp(d["original"]["tp"] + x["ganancia_db"])
r["lab_dif_max"] = con(max(dif), "dB", 1)
r["lab_isp_musica"] = db(L["piezas"]["musica"]["original"]["tp"] - L["piezas"]["musica"]["original"]["pico"])
doc = L["piezas"]["documental"]
r["lab_doc_lim_r128"] = db(doc["original"]["tp"] + doc["r128"]["ganancia_db"] - doc["r128"]["tp"])
r["lab_doc_lim_m14"] = db(doc["original"]["tp"] + doc["m14"]["ganancia_db"] - doc["m14"]["tp"])
r["lab_spread"] = lu(max(d["original"]["i"] for d in L["piezas"].values())
                     - min(d["original"]["i"] for d in L["piezas"].values()))

# --- ejercicios paramétricos ----------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e7")):
    for k, val in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = val
# 12.2: tonos de 1 kHz a −20 dBFS
r["e2_estereo"] = lufs(-20.0)
r["e2_mono"] = lufs(-20 + 10 * math.log10(0.5))
r["e2_ls"] = lufs(-20 + 10 * math.log10(0.5) + 10 * math.log10(1.41))
# 12.3: picos entre muestras
r["e3_fs4"] = con(20 * math.log10(math.sin(math.pi / 4)), "dBFS", 2)
r["e3_fs8"] = con(20 * math.log10(math.cos(math.pi / 8)), "dBFS", 2)
r["e3_dif8"] = db(-20 * math.log10(math.cos(math.pi / 8)), 2)
# 12.4: escala relativa
r["e4_rel"] = lu(-20.5 + 23)
# 12.6: objetivos de AES TD1008
for nombre, d in P6.items():
    r[f"e6_{nombre}_g"] = db(d["ganancia_db"])
    r[f"e6_{nombre}_tp"] = dbtp(d["tp"])
    r[f"e6_{nombre}_lra"] = lu(d["lra"])
    r[f"e6_{nombre}_lra0"] = lu(d["lra_original"])
    r[f"e6_{nombre}_lim"] = "sí" if d["limitado"] else "no"
# 12.8: LRA de la señal 4 de Tech 3342
r["e8_lra"] = lu(E.lra_tramos([(-50.0, 20), (-35.0, 20), (-20.0, 20), (-35.0, 20), (-50.0, 20)]))
r["e8_rel"] = lufs(E._l(np.mean(E._p([-50.0] * 2 + [-35.0] * 2 + [-20.0]))) - 20)
# 12.9: 16 bits
r["e9_rd16"] = db(6.02 * 16 + 1.76, 1)
r["e9_ruido"] = con(-(6.02 * 16 + 1.76), "dBFS", 1)
r["e9_margen"] = db(-23 + (6.02 * 16 + 1.76), 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
