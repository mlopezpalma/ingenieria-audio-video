"""Capítulo 20 — cifras de «Corrección de color».

Cuentas con libro_av.color y libro_av.etalonaje, resultados del
laboratorio (resultados/20_lut_cdl.json y 20_e7_potencia.json) y
soluciones de la versión impresa de ejercicios/cap20.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap20 as E  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av import etalonaje as G  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- niveles legales (BT.709, 10 bits, rango estrecho) ---------------------
negro = C.a_codigos(C.rgb_a_ycbcr(np.zeros(3)), 10)
blanco = C.a_codigos(C.rgb_a_ycbcr(np.ones(3)), 10)
r["cod_negro"] = es(negro[0], 0)
r["cod_blanco"] = es(blanco[0], 0)
r["cod_cero_c"] = es(negro[1], 0)
r["cod_c_max"] = es(C.a_codigos(np.array([0, 0.5, 0.5]), 10)[1], 0)
r["cod_c_min"] = es(C.a_codigos(np.array([0, -0.5, -0.5]), 10)[1], 0)
r["cod_y_8_negro"] = es(C.a_codigos(np.zeros(3), 8)[0], 0)
r["cod_y_8_blanco"] = es(C.a_codigos(np.array([1.0, 0, 0]), 8)[0], 0)

# --- gris medio y diafragmas ------------------------------------------------
g18 = float(C.oetf_709(0.18))
r["gris18_senal"] = pc(g18, 1)
r["gris18_cod"] = es(C.a_codigos(np.array([g18, 0, 0]), 10)[0], 0)
r["gris36_senal"] = pc(float(C.oetf_709(0.36)), 1)
r["paso_senal"] = pc(float(C.oetf_709(0.36)) - g18, 1)

# --- barras al 75 % en el vectorscopio --------------------------------------
for nombre, rgb in C.barras(0.75).items():
    ycc = C.rgb_a_ycbcr(np.array(rgb, float))
    cod = C.a_codigos(ycc, 10)
    r[f"barra_{nombre}_y"] = es(cod[0], 0)
    if nombre != "blanco":
        r[f"barra_{nombre}_ang"] = es(math.degrees(math.atan2(ycc[2], ycc[1])) % 360, 1) + "°"
        r[f"barra_{nombre}_rad"] = es(math.hypot(ycc[1], ycc[2]), 3)

# --- LUT: tamaños ----------------------------------------------------------
for n in (17, 33, 65):
    r[f"lut_{n}_nodos"] = es(n ** 3, 0)
    r[f"lut_{n}_codigos"] = es(1023 / (n - 1), 1)

# --- HDR (PQ y HLG, BT.2100-3; referencia de 203 cd/m², BT.2408) -----------
for L in (100, 203, 1000):
    e = float(C.pq_inversa(L))
    r[f"pq_{L}"] = pc(e, 1)
    r[f"pq_{L}_cod"] = es(round(876 * e + 64), 0)
hlg203 = float(C.hlg_inversa_gris(203, 1000))
r["hlg_203"] = pc(hlg203, 1)
r["hlg_203_cod"] = es(round(876 * hlg203 + 64), 0)

# --- ejemplos -------------------------------------------------------------
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"ej1_{k}"] = v
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"ej2_{k}"] = v

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados" / "20_lut_cdl.json").read_text())
Er = L["errores"]
for k, v in Er.items():
    r[f"lab_{k}_medio"] = es(v["de_medio"], 3)
    r[f"lab_{k}_max"] = es(v["de_max"], 2)
    r[f"lab_{k}_p99"] = es(v["de_p99"], 2)
    r[f"lab_{k}_cod"] = es(v["codigos_max"], 1)
r["lab_ratio_17_33"] = es(Er["17_tetraedrica"]["de_medio"] / Er["33_tetraedrica"]["de_medio"], 1)
r["lab_ratio_33_65"] = es(Er["33_tetraedrica"]["de_medio"] / Er["65_tetraedrica"]["de_medio"], 1)
r["lab_ratio_tri_17_33"] = es(Er["17_trilineal"]["de_medio"] / Er["33_trilineal"]["de_medio"], 1)
r["lab_ratio_tri_33_65"] = es(Er["33_trilineal"]["de_medio"] / Er["65_trilineal"]["de_medio"], 1)
r["lab_ratio_p99_17_33"] = es(Er["17_tetraedrica"]["de_p99"] / Er["33_tetraedrica"]["de_p99"], 1)
r["lab_tet_vs_tri_33"] = pc(1 - Er["33_tetraedrica"]["de_medio"] / Er["33_trilineal"]["de_medio"], 0)
r["lab_recortes"] = pc(L["recortes_carta"], 1)
if "ffmpeg" in L:
    r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
    f = L["ffmpeg_tetrahedral"]
    r["lab_ff_vs_py"] = es(f["vs_python_codigos_max"], 3)
    r["lab_ff_vs_exacta"] = es(f["vs_exacta_codigos_max"], 2)
    r["lab_ff_de"] = es(f["de_max"], 3)
    r["lab_ff_tri_vs_py"] = es(L["ffmpeg_trilinear"]["vs_python_codigos_max"], 3)

# --- ejercicios ----------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e2"), ("p3", "e5"), ("p4", "e6")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
P7 = json.loads((REPO / "resultados" / "20_e7_potencia.json").read_text())
for k, v in P7.items():
    kk = k.replace(".", "")
    r[f"e7_{kk}_medio"] = es(v["de_medio"], 3)
    r[f"e7_{kk}_max"] = es(v["de_max"], 2)
    r[f"e7_{kk}_osc"] = es(v["de_medio_oscuros"], 3)
r["e8_pq_940"] = con(float(C.pq_eotf((940 - 64) / 876)), "cd/m²", 0)
# derivada de x^p en x = 1/32 (primer intervalo de una LUT de 33)
for p in (0.9, 0.5):
    r[f"e7_pendiente_{str(p).replace('.', '')}"] = es(p * (1 / 32) ** (p - 1), 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
