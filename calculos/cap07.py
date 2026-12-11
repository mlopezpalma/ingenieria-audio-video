"""Capítulo 7 — cifras de «Cámaras y ópticas».

Cuentas con libro_av.camaras, resultados del laboratorio (resultados/07_sensor_ptc.json, que escribe
laboratorios/07_sensor_ptc.py) y soluciones de la versión impresa de los ejercicios paramétricos
(ejercicios/cap07.py). Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap07 as E  # noqa: E402
from libro_av import camaras as K  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def grados(x, dec=1):
    return es(x, dec) + "°"


# --- formatos y ópticas ---------------------------------------------------------
w, h = K.formato_169(K.DIAG_B4_MM)
r["b4_ancho"] = con(w, "mm", 2)
r["b4_alto"] = con(h, "mm", 2)
r["ff_diag"] = con(math.hypot(*K.FF_MM), "mm", 1)
r["recorte_b4"] = es(K.factor_recorte(K.DIAG_B4_MM), 1)
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():          # ejemplo 7.1
    r[f"e1_{k}"] = v
ZOOM = (7.6, 167.2)        # óptica de estudio supuesta: 22× (no es un modelo concreto)
r["zoom_w_hfov"] = grados(K.campo_vision(w, ZOOM[0]))
r["zoom_t_hfov"] = grados(K.campo_vision(w, ZOOM[1]), 2)
r["zoom_x"] = es(ZOOM[1] / ZOOM[0], 0)
r["ext_focal"] = con(2 * ZOOM[1], "mm", 1)
r["ext_pasos"] = con(K.pasos_entre_f(1, 2), "pasos", 0)
r["ext_t_hfov"] = grados(K.campo_vision(w, 2 * ZOOM[1]), 2)

# --- píxel, difracción ---------------------------------------------------------
pitch = w / 3840 * 1000
r["pitch_b4_uhd"] = con(pitch, "µm", 2)
r["pitch_ff_uhd"] = con(K.FF_MM[0] / 3840 * 1000, "µm", 2)
r["airy_f2"] = con(K.airy_um(2), "µm", 1)
r["airy_f8"] = con(K.airy_um(8), "µm", 1)
r["n_difraccion"] = "f/" + es(2 * pitch / (2.44 * 0.55), 1)
r["n_difraccion_ff"] = "f/" + es(2 * K.FF_MM[0] / 3840 * 1000 / (2.44 * 0.55), 1)

# --- exposición ------------------------------------------------------------------
r["t_180_25"] = "1/" + es(1 / K.tiempo_obturador(180, 25), 0) + " s"
r["t_180_50"] = "1/" + es(1 / K.tiempo_obturador(180, 50), 0) + " s"
r["t_360_50"] = "1/" + es(1 / K.tiempo_obturador(360, 50), 0) + " s"
r["t_90_50"] = "1/" + es(1 / K.tiempo_obturador(90, 50), 0) + " s"
r["t_172_50"] = "1/" + es(1 / K.tiempo_obturador(172.8, 50), 1) + " s"
r["estela_180_25"] = con(K.desenfoque_movimiento(1920, K.tiempo_obturador(180, 25)), "px", 1)
r["estela_180_50"] = con(K.desenfoque_movimiento(1920, K.tiempo_obturador(180, 50)), "px", 1)
r["estela_45_50"] = con(K.desenfoque_movimiento(1920, K.tiempo_obturador(45, 50)), "px", 1)
r["pasos_28_56"] = con(K.pasos_entre_f(2.8, 5.6), "pasos", 1)
r["pasos_28_4"] = con(K.pasos_entre_f(2.8, 4.0), "pasos", 2)
r["pasos_12db"] = con(K.ganancia_db_a_pasos(12), "pasos", 2)
r["pasos_6db"] = con(K.ganancia_db_a_pasos(6), "pasos", 2)
r["pasos_nd09"] = con(K.pasos(10 ** 0.9), "pasos", 2)
r["pasos_nd06"] = con(K.pasos(10 ** 0.6), "pasos", 2)
r["ruido_12db"] = es(10 ** (12 / 20), 1)

# --- sensor (ejemplo 7.2 = p3 del libro) --------------------------------------------
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"e2_{k}"] = v

# --- curvas (ejemplo 7.3) ---------------------------------------------------------
def cod(x):
    return es(float(x), 0)


r["bt709_0"] = cod(K.bt709_10bits(0))
r["bt709_18"] = cod(K.bt709_10bits(0.18))
r["bt709_90"] = cod(K.bt709_10bits(0.9))
r["bt709_100"] = cod(K.bt709_10bits(1.0))
r["bt709_v18"] = es(float(K.bt709_oetf(0.18)), 3)
r["bt709_pasos"] = con(K.pasos(1 / 0.18), "pasos", 1)
l_super = ((1019 - 64) / 876 + 0.099) / 1.099
l_super = l_super ** (1 / 0.45)
r["bt709_super_l"] = es(l_super, 2)
r["bt709_super_pasos"] = con(K.pasos(l_super / 0.18), "pasos", 1)
r["slog3_0"] = cod(1023 * K.slog3(0))
r["slog3_18"] = cod(1023 * K.slog3(0.18))
r["slog3_90"] = cod(1023 * K.slog3(0.9))
r["slog3_100"] = cod(1023 * K.slog3(1.0))
xmax = float(K.slog3_inversa(1.0))
r["slog3_max_refl"] = es(xmax, 1)
r["slog3_pasos"] = con(K.pasos(xmax / 0.18), "pasos", 1)
r["slog3_cod_paso"] = cod(1023 * (K.slog3(0.36) - K.slog3(0.18)))
r["bt709_cod_paso"] = cod(K.bt709_10bits(0.36) - K.bt709_10bits(0.18))
r["bt709_cod_paso_bajo"] = cod(K.bt709_10bits(0.09) - K.bt709_10bits(0.045))
r["slog3_cod_paso_bajo"] = cod(1023 * (K.slog3(0.09) - K.slog3(0.045)))
r["slog3_ida_vuelta"] = es(float(K.slog3_inversa(K.slog3(0.18))), 3)

# --- laboratorio -------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "07_sensor_ptc.json").read_text())
v = L["verdad"]
r["lab_numpy"] = L["numpy"]
r["lab_lado"] = f"{L['lado_px']} × {L['lado_px']}"
r["lab_n_exp"] = es(len(L["exposiciones_e"]), 0)
r["lab_puntos"] = es(L["puntos_ajuste"], 0)
r["lab_g"] = con(L["g_e_dn"], "e⁻/DN", 2)
r["lab_g_verdad"] = con(v["g_e_dn"], "e⁻/DN", 2)
r["lab_g_err"] = con(100 * (L["g_e_dn"] / v["g_e_dn"] - 1), "%", 1)
r["lab_lectura"] = con(L["lectura_e"], "e⁻", 2)
r["lab_lectura_verdad"] = con(v["lectura_e"], "e⁻", 1)
r["lab_var_oscura"] = con(L["var_oscura_dn2"], "DN²", 3)
r["lab_var_lectura_teo"] = con((v["lectura_e"] / v["g_e_dn"]) ** 2, "DN²", 3)
r["lab_var_cuant"] = con(1 / 12, "DN²", 3)
r["lab_lectura_sin_cuant"] = con(L["g_e_dn"] * math.sqrt(L["var_oscura_dn2"] - 1 / 12), "e⁻", 2)
r["lab_pozo"] = con(L["pozo_e"], "e⁻", 0)
r["lab_pozo_verdad"] = con(v["pozo_e"], "e⁻", 0)
r["lab_dr"] = con(L["rango_pasos"], "pasos", 1)
r["lab_dr_verdad"] = con(K.rango_dinamico(v["pozo_e"], v["lectura_e"]), "pasos", 1)
r["lab_meseta_dn"] = con(max(L["medias_dn"]), "DN", 0)
r["lab_bits"] = es(v["bits"], 0)
r["lab_negro"] = con(v["negro_dn"], "DN", 0)
r["lab_prnu"] = con(100 * v["prnu"], "%", 0)
med = L["medias_dn"]
i = max(range(len(med)), key=lambda j: med[j] if med[j] < 0.6 * max(med) else -1)
r["lab_i_media"] = con(med[i], "DN", 0)
r["lab_i_var_temp"] = con(L["varianzas_dn2"][i], "DN²", 0)
r["lab_i_var_una"] = con(L["varianza_una_imagen_dn2"][i], "DN²", 0)
r["lab_i_prnu_teo"] = con((v["prnu"] * med[i]) ** 2, "DN²", 0)
B = L["sensor_b"]
r["lab_b_g"] = con(B["g_e_dn"], "e⁻/DN", 2)
r["lab_b_lectura"] = con(B["lectura_e"], "e⁻", 2)
r["lab_b_pozo"] = con(B["pozo_e"], "e⁻", 0)
r["lab_b_dr"] = con(B["rango_pasos"], "pasos", 1)
r["lab_b_g_v"] = con(B["verdad"]["g_e_dn"], "e⁻/DN", 2)
r["lab_b_lectura_v"] = con(B["verdad"]["lectura_e"], "e⁻", 1)
r["lab_b_pozo_v"] = con(B["verdad"]["pozo_e"], "e⁻", 0)
r["lab_b_dr_v"] = con(K.rango_dinamico(B["verdad"]["pozo_e"], B["verdad"]["lectura_e"]), "pasos", 1)
r["lab_b_snr18"] = es(float(K.snr(0.18 * B["pozo_e"], B["lectura_e"])), 0)
r["lab_a_snr18"] = es(float(K.snr(0.18 * L["pozo_e"], L["lectura_e"])), 0)

# --- ejercicios con datos fijos (los paramétricos salen de ejercicios/cap07.py) ------
for eid, ej in (("p2", "e5"), ("p4", "e9")):
    for k, val in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = val
for k, val in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"e1_{k}"] = val
# 7.10: tres cámaras ante una carta gris con luz de tungsteno (valores lineales supuestos)
CAMS = {"A": (0.52, 0.40, 0.18), "B": (0.55, 0.41, 0.20), "C": (0.49, 0.39, 0.17)}
for c, rgb in CAMS.items():
    gr, _, gb = K.ganancias_balance(rgb)
    r[f"e10_{c}_gr"] = es(gr, 3)
    r[f"e10_{c}_gb"] = es(gb, 3)
    r[f"e10_{c}_gr_db"] = con(20 * math.log10(gr), "dB", 1)
    r[f"e10_{c}_gb_db"] = con(20 * math.log10(gb), "dB", 1)
    r[f"e10_{c}_pasos"] = con(K.pasos(rgb[1] / CAMS["A"][1]), "pasos", 2)
r["e10_bc_db"] = con(20 * math.log10(CAMS["B"][1] / CAMS["C"][1]), "dB", 2)
# 7.11: estadio con óptica 22× (supuesta) en un sensor B4 UHD
for dist in (80, 150):
    f = K.focal_para_objeto(1.8, dist, h, 0.5)
    r[f"e11_f_{dist}"] = con(f, "mm", 1)
r["e11_cabe_80"] = "sí" if K.focal_para_objeto(1.8, 80, h, 0.5) <= ZOOM[1] else "no"
r["e11_rampa_pasos"] = con(K.pasos_entre_f(1.8, 2.6), "pasos", 2)
r["e11_total_pasos"] = con(K.pasos_entre_f(1.8, 2 * 2.6), "pasos", 2)
r["e11_n_ext"] = "f/" + es(2 * 2.6, 1)
r["e11_fraccion_150"] = con(100 * 1.8 / (h * 150 / ZOOM[1]), "%", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
