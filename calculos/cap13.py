"""Capítulo 13 — cifras de «Audio inmersivo».

Cuentas con libro_av.inmersivo y libro_av.tasas (disposiciones de UIT-R BS.2051-3; ambiX; vectores de Gerzon;
ITD de Woodworth), resultados del laboratorio (resultados/13_espacial.json) y soluciones de ejercicios/cap13.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap13 as E  # noqa: E402
from libro_av import inmersivo as I  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def grados(x, dec=0):
    return es(x, dec) + "°"


# --- canales y tasas -----------------------------------------------------------
for nombre, n in (("51", 6), ("514", 12), ("22_2", 24)):
    r[f"tasa_{nombre}"] = tasa(T.pcm(48_000, 24, n), 3)
for o in (1, 2, 3, 4, 5, 7):
    r[f"ambi_{o}"] = es(I.canales_ambisonics(o), 0)
r["ambi2d_3"] = es(I.canales_ambisonics(3, False), 0)
r["ambi_3_tasa"] = tasa(T.pcm(48_000, 24, 16), 3)
r["hueco_050"] = grados(360 - 220)

# --- psicoacústica ---------------------------------------------------------------
r["itd_90"] = con(I.itd_woodworth(90) * 1e6, "µs", 0)
r["itd_30"] = con(I.itd_woodworth(30) * 1e6, "µs", 0)
r["itd_150"] = con(I.itd_woodworth(150) * 1e6, "µs", 0)
r["itd_90_muestras"] = es(I.itd_woodworth(90) * 48_000, 1)
r["lambda_cabeza"] = con(343 / (2 * math.pi * 0.0875), "Hz", 0)
r["lambda_diam"] = con(343 / 0.175, "Hz", 0)
r["ms_por_metro"] = con(1000 / 343, "ms", 2)

# --- VBAP y vectores (ejemplos) --------------------------------------------------
alt = np.radians([30, -30])
for az in (0, 15, 30):
    g = I.vbap_2d(az, alt)
    r[f"vbap_{az}_g"] = es(g[0], 3) + " y " + es(g[1], 3)
g = I.vbap_2d(0, alt)
r["vbap_0_db"] = con(20 * math.log10(g[0]), "dB", 1)
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"ej2_{k}"] = v
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"ej1_{k}"] = v
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"ej3_{k}"] = v
r["maxre_1"] = es(I.pesos_maxre(1)[1], 3)
r["re_foa_basico"] = es(2 / 3, 3)
r["re_foa_maxre"] = es(math.cos(math.pi / 4), 3)
r["re_hoa3"] = es(math.cos(math.pi / 8), 3)
r["anchura_foa"] = grados(math.degrees(math.acos(math.cos(math.pi / 4))))
r["anchura_hoa3"] = grados(math.degrees(math.pi / 8), 1)

# --- laboratorio -------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "13_espacial.json").read_text())
r["lab_numpy"] = L["numpy"]
for k, v in L["metodos"].items():
    r[f"lab_{k}_err"] = grados(v["error_medio"], 1)
    r[f"lab_{k}_errmax"] = grados(v["error_max"], 1)
    r[f"lab_{k}_re"] = es(v["re_medio"], 2)
    r[f"lab_{k}_remin"] = es(v["re_min"], 2)
    r[f"lab_{k}_redel"] = es(v["re_delante"], 2)
    r[f"lab_{k}_redet"] = es(v["re_detras"], 2)
    r[f"lab_{k}_ancho"] = grados(v["anchura_detras"], 0)
    r[f"lab_{k}_neg"] = es(v["con_negativas"], 0)
for a, v in L["itd_s"].items():
    r[f"lab_itd_{a}"] = con(v * 1e6, "µs", 0)

# --- ejercicios ---------------------------------------------------------------------
for eid, ej in (("p1", "e5"), ("p2", "e6"), ("p3", "e7")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 13.1: canales de 2+5+0, 4+5+0 y 9+10+3 (más LFE)
for c, n in (("250", 8), ("450", 10), ("22_2", 24)):
    r[f"e1_{c}"] = es(n, 0)
# 13.2: canales ambisonics por orden
r["e2_o2"] = es(I.canales_ambisonics(2), 0)
r["e2_o4"] = es(I.canales_ambisonics(4), 0)
r["e2_o4_2d"] = es(I.canales_ambisonics(4, False), 0)
# 13.3: FOA SN3D de una fuente a 90° y a 45° de elevación
w, y, z, x = I.foa_sn3d(90, 0)
r["e3_90"] = f"W = {es(w, 2)}, Y = {es(y, 2)}, Z = {es(z, 2)}, X = {es(abs(x), 2)}"
w, y, z, x = I.foa_sn3d(0, 45)
r["e3_el45"] = f"W = {es(w, 2)}, Y = {es(abs(y), 2)}, Z = {es(z, 2)}, X = {es(x, 2)}"
# 13.4: ITD máxima con otros radios
r["e4_itd_8"] = con(I.itd_woodworth(90, 0.08) * 1e6, "µs", 0)
r["e4_itd_95"] = con(I.itd_woodworth(90, 0.095) * 1e6, "µs", 0)
r["e4_m8"] = es(I.itd_woodworth(90, 0.08) * 48_000, 1)
r["e4_m95"] = es(I.itd_woodworth(90, 0.095) * 48_000, 1)
# 13.8: huecos con traseros a ±110° y a ±135°
r["e8_hueco_135"] = grados(360 - 2 * 135)
r["e8_lat_110"] = grados(110 - 30)
r["e8_lat_135"] = grados(135 - 30)
# 13.12: ITD tras girar la cabeza 10°
r["itd_20"] = con(I.itd_woodworth(20) * 1e6, "µs", 0)
r["itd_40"] = con(I.itd_woodworth(140) * 1e6, "µs", 0)
# 13.9: HOA de orden 3 en un anillo de 8: canales 2D y 3D
r["e9_min_altavoces"] = es(2 * 3 + 2, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
