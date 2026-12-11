"""Capítulo 4 — cifras de «Vídeo y color».

Cuentas con libro_av.color y libro_av.tasas, resultados del laboratorio
(resultados/04_color.json y 04_color_bt2020.json) y soluciones de los
ejercicios paramétricos (ejercicios/cap04.py). Imprime un JSON
{clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap04 as E  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- colorimetría y gamas ----------------------------------------------------
lam, x, y = C.lugar_espectral()
areaxy = C.area_poligono(x, y)
areauv = C.area_lugar_espectral(True)
for e in ("bt709", "p3d65", "bt2020"):
    r[f"cob_xy_{e}"] = pc(C.area_gama(e) / areaxy, 0)
    r[f"cob_uv_{e}"] = pc(C.area_gama(e, True) / areauv, 0)
r["rel_709_2020_uv"] = pc(C.area_gama("bt709", True)
                          / C.area_gama("bt2020", True), 0)
i520 = int(np.argmax(y))
r["lambda_ymax"] = con(float(lam[i520]), "nm", 0)
r["d65_x"] = es(C.D65[0], 4)
r["d65_y"] = es(C.D65[1], 4)

# --- coeficientes de luminancia -----------------------------------------------
for e in ("bt709", "bt2020", "bt601_625", "bt601_525"):
    k = C.coef_luminancia(e)
    r[f"kr_{e}"] = es(float(k[0]), 4)
    r[f"kg_{e}"] = es(float(k[1]), 4)
    r[f"kb_{e}"] = es(float(k[2]), 4)
m = C.matriz_entre("bt709", "bt2020")
r["m709_2020_00"] = es(float(m[0, 0]), 4)
r["m709_2020_01"] = es(float(m[0, 1]), 4)
r["m709_2020_02"] = es(float(m[0, 2]), 4)
r["m709_2020_11"] = es(float(m[1, 1]), 4)
r["m709_2020_22"] = es(float(m[2, 2]), 4)

# --- Y'CbCr y códigos -----------------------------------------------------------
for bits in (8, 10, 12):
    e2 = 2 ** (bits - 8)
    r[f"negro_{bits}"] = es(16 * e2, 0)
    r[f"blanco_{bits}"] = es(235 * e2, 0)
    r[f"cmax_{bits}"] = es(240 * e2, 0)
    r[f"cero_{bits}"] = es(128 * e2, 0)
r["sobre_10"] = pc((1019 - 940) / (940 - 64), 0)
am = C.rgb_a_ycbcr((0.75, 0.75, 0.0))
r["amar_y"] = es(float(am[0]), 4)
r["amar_cb"] = es(float(am[1]), 4)
r["amar_cr"] = es(float(am[2]), 4)
r["amar_cod"] = " / ".join(str(int(v)) for v in C.a_codigos(am, 10))
cb_max = C.rgb_a_ycbcr((0, 0, 1.0))
r["cb_azul"] = es(float(cb_max[1]), 3)

# --- funciones de transferencia ---------------------------------------------------
r["e_18"] = es(float(C.oetf_709(0.18)), 3)
r["e_018"] = es(float(C.oetf_709(0.018)), 3)
r["l_18"] = con(float(C.eotf_1886(C.oetf_709(0.18), 100)), "cd/m²", 1)
# exponente del sistema (pendiente log-log entre 10 % y 50 % de la escena)
l1, l2 = 0.1, 0.5
d1 = float(C.eotf_1886(C.oetf_709(l1), 100))
d2 = float(C.eotf_1886(C.oetf_709(l2), 100))
r["gamma_sistema"] = es(math.log(d2 / d1) / math.log(l2 / l1), 2)
# escalón relativo entre códigos de 8 bits a un 1 % del blanco
cod_lin = 0.01 * 255
r["paso_lineal_1"] = pc(1 / cod_lin, 0)
L1 = 0.01
E1 = float(C.oetf_709(L1))
c1 = round(E1 * 255)
r["paso_gamma_1"] = pc(float(C.oetf_709_inv((c1 + 1) / 255)
                             / C.oetf_709_inv(c1 / 255)) - 1, 1)
r["cod_gamma_1"] = es(c1, 0)
r["cod_lineal_1"] = es(round(cod_lin), 0)

# --- resoluciones, cadencias, entrelazado -------------------------------------------
r["fps_2997"] = es(30 / 1.001, 3)
r["fps_5994"] = es(60 / 1.001, 3)
r["campo_50"] = con(1000 / 50, "ms", 0)
r["px_uhd"] = es(3840 * 2160, 0)
r["px_sd"] = es(720 * 576, 0)
r["px_hd"] = es(1920 * 1080, 0)
r["uhd_hd"] = es(3840 * 2160 / (1920 * 1080), 0)
r["sd_activo"] = tasa(T.video_activo(720, 576, 25, 10, "4:2:2"), 0)
r["hd_activo_420"] = tasa(T.video_activo(1920, 1080, 50, 8, "4:2:0"), 3)
r["hd_activo_422"] = tasa(T.video_activo(1920, 1080, 50, 10, "4:2:2"), 3)   # = cap01.v_activo
r["deriva_tc"] = con(3600 * 30 / 1.001 - 3600 * 30, "cuadros", 1)
r["deriva_tc_s"] = con(3600 - 3600 * 1.001, "s", 1)

# --- ejemplos --------------------------------------------------------------------------
# 4.1: la matriz de BT.709 desde sus primarios
k709 = C.coef_luminancia("bt709")
r["ej1_kr"] = es(float(k709[0]), 4)
r["ej1_kg"] = es(float(k709[1]), 4)
r["ej1_kb"] = es(float(k709[2]), 4)
# 4.3: un gris del 18 % en 8 y 10 bits
e18 = float(C.oetf_709(0.18))
r["ej3_cod8"] = es(round(219 * e18 + 16), 0)
r["ej3_cod10"] = es(round((219 * e18 + 16) * 4), 0)
r["ej3_pct"] = pc(e18, 1)

# --- laboratorio ---------------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "04_color.json").read_text())
B = L["barras"]
r["lab_numpy"] = L["numpy"]
F = L["ffmpeg"]
r["lab_ffmpeg"] = F["ffmpeg"].split()[2].split("-")[0] if F else "sin FFmpeg"
r["lab_dif_601"] = es(F["max_dif_bt601"], 0) if F else "—"
r["lab_dif_709"] = es(F["max_dif_bt709"], 0) if F else "—"
r["lab_dif_conv"] = es(F["max_dif_conversion"], 0) if F else "—"
des = []
for k, b in B.items():
    r[f"lab_{k}_de"] = es(b["de_mal"], 1)
    if b["angulo_bien"] is not None:
        r[f"lab_{k}_ab"] = es(b["angulo_bien"], 1) + "°"
        r[f"lab_{k}_am"] = es(b["angulo_mal"], 1) + "°"
        d = (b["angulo_mal"] - b["angulo_bien"] + 180) % 360 - 180
        r[f"lab_{k}_da"] = ("+" if d > 0 else "") + es(d, 1) + "°"
        r[f"lab_{k}_dm"] = pc(b["modulo_mal"] / b["modulo_bien"] - 1, 0)
        des.append(b["de_mal"])
    r[f"lab_{k}_cod"] = " / ".join(str(c) for c in b["codigos_origen"])
    r[f"lab_{k}_cod709"] = " / ".join(str(c) for c in b["codigos_709_bien"])
r["lab_de_max"] = es(max(des), 1)
r["lab_de_med"] = es(sum(des) / len(des), 1)
L20 = json.loads((REPO / "resultados" / "04_color_bt2020.json").read_text())
d20 = [b["de_mal"] for k, b in L20["barras"].items() if k != "blanco"]
r["lab20_de_max"] = es(max(d20), 1)
r["lab20_de_min"] = es(min(d20), 1)
r["lab20_verde"] = es(L20["barras"]["verde"]["de_mal"], 1)

# --- ejercicios --------------------------------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e3"), ("p3", "e4")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 4.2: gamas
for e in ("bt709", "p3d65", "bt2020"):
    r[f"e2_xy_{e}"] = es(C.area_gama(e), 4)
    r[f"e2_uv_{e}"] = es(C.area_gama(e, True), 4)
r["e2_xy_rel"] = pc(C.area_gama("bt709") / C.area_gama("bt2020"), 0)
# 4.5: coeficientes de BT.2020 y error con los de BT.709
k20 = C.coef_luminancia("bt2020")
r["e5_kr"] = es(float(k20[0]), 4)
r["e5_kb"] = es(float(k20[2]), 4)
yv = C.rgb_a_ycbcr((0.0, 0.75, 0.0), C.KRKB["bt2020"])[0]
yv709 = C.rgb_a_ycbcr((0.0, 0.75, 0.0), C.KRKB["bt709"])[0]
r["e5_y_verde_2020"] = es(float(yv), 4)
r["e5_y_verde_709"] = es(float(yv709), 4)
r["e5_dif"] = pc(float(yv709 / yv) - 1, 1)
# 4.6: el laboratorio con origen BT.2020 (resultado guardado)
for k in ("rojo", "verde", "azul", "amarillo"):
    r[f"e6_{k}"] = es(L20["barras"][k]["de_mal"], 1)
# 4.7: primarios de BT.709 mostrados en un monitor BT.2020 sin convertir
for k, rgb in (("rojo", (1, 0, 0)), ("verde", (0, 1, 0)), ("azul", (0, 0, 1))):
    ok = C.rgb_lineal_a_lab(np.array(rgb, float), "bt709")
    malo = C.xyz_a_lab(C.matriz_rgb_a_xyz("bt2020") @ np.array(rgb, float),
                       C.matriz_rgb_a_xyz("bt2020") @ np.ones(3))
    r[f"e7_{k}"] = es(float(C.delta_e76(ok, malo)), 1)
    lin = C.matriz_entre("bt709", "bt2020") @ np.array(rgb, float)
    r[f"e7_{k}_2020"] = " / ".join(es(float(v), 3) for v in lin)
# 4.8: entrelazado
r["e8_lineas"] = es(1080 // 2, 0)
r["e8_campo"] = con(1000 / 50, "ms", 0)
r["e8_peine"] = con(1920 / 4 / 50, "píxeles", 1)
r["e8_vel"] = con(1920 / 4, "píxeles/s", 0)
# 4.9: pasos de cuantificación en lineal y con gamma, a 8 bits
r["e9_lineal"] = r["paso_lineal_1"]
r["e9_gamma"] = r["paso_gamma_1"]
r["e9_codigos_lineal"] = es(round(0.01 * 255), 0)
r["e9_codigos_gamma"] = es(round(float(C.oetf_709(0.01)) * 255), 0)
# 4.11: luminancia constante frente a no constante (barras al 75 %)
for k, rgb in C.barras(0.75).items():
    if k == "blanco":
        continue
    rgb = np.array(rgb, float)
    lin = C.oetf_709_inv(rgb)
    y_real = float(C.coef_luminancia("bt709") @ lin)
    y_luma = float(C.oetf_709_inv(C.rgb_a_ycbcr(rgb)[0]))
    r[f"e11_{k}_real"] = es(y_real, 3)
    r[f"e11_{k}_luma"] = es(y_luma, 3)
    r[f"e11_{k}_err"] = pc(y_luma / y_real - 1, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
