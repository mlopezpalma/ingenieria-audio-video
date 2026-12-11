"""Capítulo 8 — cifras de «Iluminación».

Cuentas con libro_av.fotometria, resultados del laboratorio (resultados/08_luz.json, que escribe
laboratorios/08_luz.py) y soluciones de la versión impresa de los ejercicios paramétricos
(ejercicios/cap08.py). Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap08 as E  # noqa: E402
from libro_av import fotometria as F  # noqa: E402
from libro_av.formato import con, es, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def k(t):
    return con(t, "K", 0)


# --- V(λ) y eficacia --------------------------------------------------------------
_, v, _ = F.cmf_1931()
r["v_pico_nm"] = con(float(F.LAMBDA[np.argmax(v)]), "nm", 0)
r["v_600"] = es(float(F.cmf_1931([600.0])[1][0]), 3)
r["v_450"] = es(float(F.cmf_1931([450.0])[1][0]), 3)
r["lm_1w_555"] = con(683 * float(F.cmf_1931([555.0])[1][0]), "lm", 0)
r["lm_1w_450"] = con(683 * float(F.cmf_1931([450.0])[1][0]), "lm", 0)
r["lm_1w_650"] = con(683 * float(F.cmf_1931([650.0])[1][0]), "lm", 0)

# --- cuerpo negro --------------------------------------------------------------------
for t in (2000, 3200, 5600, 6500, 10000):
    x, y = F.cromaticidad(F.planck(F.LAMBDA, t))
    r[f"bb_{t}_x"] = es(x, 4)
    r[f"bb_{t}_y"] = es(y, 4)
    r[f"bb_{t}_mccamy"] = k(F.cct_mccamy(x, y))
    r[f"bb_{t}_ler"] = con(F.eficacia_radiacion(F.planck(F.LAMBDA, t)), "lm/W", 0)
r["wien_3200"] = con(2.897771955e-3 / 3200 * 1e9, "nm", 0)
r["wien_5600"] = con(2.897771955e-3 / 5600 * 1e9, "nm", 0)
r["mired_3200"] = es(1e6 / 3200, 0)
r["mired_5600"] = es(1e6 / 5600, 0)
r["mired_cto"] = es(1e6 / 3200 - 1e6 / 5600, 0)
r["mired_2700_3000"] = es(1e6 / 2700 - 1e6 / 3000, 0)
r["mired_6000_6500"] = es(1e6 / 6000 - 1e6 / 6500, 0)
x65, y65 = 0.3127, 0.3290            # blanco D65 de UIT-R BT.709-6
r["d65_mccamy"] = k(F.cct_mccamy(x65, y65))
t65, d65 = F.cct_duv(x65, y65)
r["d65_cct"] = k(t65)
r["d65_duv"] = es(d65, 4)

# --- fotometría geométrica (ejemplo 8.1: haz de 2000 lm supuesto) ---------------------------
r["haz_cd"] = con(F.intensidad_haz(2000, 20), "cd", 0)            # supuesto: 2000 lm en 20°
r["haz_sr"] = con(F.angulo_solido_cono(20), "sr", 3)
r["haz_lux_5m"] = con(F.iluminancia(F.intensidad_haz(2000, 20), 5), "lx", 0)
r["haz_diam_5m"] = con(2 * 5 * math.tan(math.radians(10)), "m", 2)
r["haz_cd_60"] = con(F.intensidad_haz(2000, 60), "cd", 0)
r["haz_lux_5m_60"] = con(F.iluminancia(F.intensidad_haz(2000, 60), 5), "lx", 0)
r["haz_ratio"] = es(F.intensidad_haz(2000, 20) / F.intensidad_haz(2000, 60), 1)
c_ej, p_ej = F.relacion_contraste(300, 100)
r["c_ej"] = es(c_ej, 0)
r["c_ej_pasos"] = con(p_ej, "pasos", 0)
r["lum_gris_1000"] = con(F.luminancia_lambert(0.18, 1000), "cd/m²", 1)
r["lum_blanco_1000"] = con(F.luminancia_lambert(0.9, 1000), "cd/m²", 0)
r["lum_blanco_gris_pasos"] = con(math.log2(0.9 / 0.18), "pasos", 2)
r["lum_cielo_pasos"] = con(math.log2(5000 / F.luminancia_lambert(0.18, 1000)), "pasos", 1)   # cielo supuesto: 5000 cd/m²
r["lum_ventana_lux"] = con(5000 * math.pi / 0.18, "lx", 0)

# --- DMX y sACN (ejemplo 8.3) --------------------------------------------------------------
r["dmx_bit"] = con(F.DMX_BIT_US, "µs", 0)
r["dmx_ranura"] = con(F.DMX_RANURA_BITS * F.DMX_BIT_US, "µs", 0)
r["dmx_trama_tip"] = con(F.dmx_trama_us(512) / 1000, "ms", 2)
r["dmx_hz_tip"] = con(F.dmx_refresco(512), "Hz", 1)
r["dmx_trama_min"] = con(F.dmx_trama_us(512, 92, 12) / 1000, "ms", 2)
r["dmx_hz_min"] = con(F.dmx_refresco(512, 92, 12), "Hz", 1)
r["dmx_trama_rx"] = con(F.dmx_trama_us(512, 88, 8) / 1000, "ms", 2)
r["dmx_util"] = tasa(512 * 8 * F.dmx_refresco(512), 0)
r["dmx_hz_24"] = con(F.dmx_refresco(24), "Hz", 0)
r["dmx_trama_24"] = con(F.dmx_trama_us(24) / 1000, "ms", 2)
r["dmx_latencia_media"] = con(F.dmx_trama_us(512) / 1000 * 1.5, "ms", 0)
r["sacn_carga"] = con(F.sacn_bytes(512), "bytes", 0)
r["sacn_cable"] = con(F.ethernet_bytes(F.sacn_bytes(512)), "bytes", 0)
r["sacn_1u"] = tasa(F.ethernet_bytes(F.sacn_bytes(512)) * 8 * 44, 0)
r["sacn_100u"] = tasa(F.ethernet_bytes(F.sacn_bytes(512)) * 8 * 44 * 100, 1)
r["sacn_ip_1"] = F.sacn_multidifusion(1)
r["sacn_ip_300"] = F.sacn_multidifusion(300)
r["sacn_cabecera_pc"] = con(100 * (F.ethernet_bytes(F.sacn_bytes(512)) - 512) / F.ethernet_bytes(F.sacn_bytes(512)),
                            "%", 0)

# --- parpadeo (sección de LED y ejercicio 11) -------------------------------------------------
for (f, ciclo, t, clave) in ((100, 0.5, 1 / 100, "red_100"), (100, 0.5, 1 / 60, "red_60"),
                             (100, 0.5, 1 / 120, "red_120"),
                             (1000, 0.3, 1 / 1000, "pwm_1000"), (1000, 0.3, 1 / 1500, "pwm_1500"),
                             (1000, 0.3, 1 / 2000, "pwm_2000"), (1000, 0.3, 1 / 100, "pwm_100"),
                             (1000, 0.3, 1 / 120, "pwm_120"), (25000, 0.3, 1 / 2000, "pwm25k_2000")):
    r[f"flk_{clave}"] = con(100 * F.variacion_exposicion(f, ciclo, t), "%", 1)

# --- laboratorio -----------------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "08_luz.json").read_text())
A, B = L["parte_a"], L["parte_b"]
r["lab_numpy"] = L["numpy"]
for nombre, d in A.items():
    s = {"tungsteno_3200": "tung", "luz_dia_5600": "dia", "led_calido": "ledc", "led_frio": "ledf",
         "led_rgb": "rgb"}[nombre]
    r[f"lab_{s}_x"] = es(d["x"], 4)
    r[f"lab_{s}_y"] = es(d["y"], 4)
    r[f"lab_{s}_mccamy"] = k(d["cct_mccamy_k"])
    r[f"lab_{s}_cct"] = k(d["cct_k"])
    r[f"lab_{s}_duv"] = es(d["duv"], 4)
    r[f"lab_{s}_ler"] = con(d["ler_lm_w"], "lm/W", 0)
    for m, val in d["duv_muestras"].items():
        r[f"lab_{s}_{m}"] = es(val, 3)
r["lab_rgb_vs_ledf_rojo"] = es(A["led_rgb"]["duv_muestras"]["rojo"] / A["led_frio"]["duv_muestras"]["rojo"], 1)
r["lab_n_medidas"] = es(len(B["distancias_m"]), 0)
r["lab_exponente"] = es(B["exponente_loglog"], 2)
r["lab_i"] = con(B["i_ajuste_cd"], "cd", 0)
r["lab_i_err"] = con(B["i_error_cd"], "cd", 0)
r["lab_e0"] = con(B["ambiente_ajuste_lx"], "lx", 1)
r["lab_e0_err"] = con(B["ambiente_error_lx"], "lx", 1)
r["lab_i_ingenua"] = con(B["i_sin_ambiente_cd"], "cd", 0)
r["lab_i_ingenua_pc"] = con(100 * (B["i_sin_ambiente_cd"] / 800 - 1), "%", 0)
r["lab_lux_6m"] = con(B["lux"][-1], "lx", 0)
r["lab_lux_6m_teo"] = con(800 / 36, "lx", 1)
B0 = L["parte_b_sin_ambiente"]
r["lab0_exponente"] = es(B0["exponente_loglog"], 2)
r["lab0_i"] = con(B0["i_ajuste_cd"], "cd", 0)
r["lab0_i_err"] = con(B0["i_error_cd"], "cd", 0)
r["lab0_e0"] = con(B0["ambiente_ajuste_lx"], "lx", 1)
r["lab0_i_ingenua"] = con(B0["i_sin_ambiente_cd"], "cd", 0)

# --- ejercicios con datos fijos (los paramétricos salen de ejercicios/cap08.py) ---------------
for kk, val in E.resolver("p4", E.LIBRO["p4"]).items():
    r[f"e9_{kk}"] = val
for kk, val in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"e1_{kk}"] = val
for kk, val in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"e5_{kk}"] = val
for kk, val in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"e8_{kk}"] = val
# 8.10: plató de informativos (supuestos del enunciado): 1000 lx de principal a 3 m, 45°, con 2:1
i_nec = 1000 * 3 ** 2
r["e10_cd"] = con(i_nec, "cd", 0)
r["e10_cd_45"] = con(1000 * 3 ** 2 / math.cos(math.radians(45)), "cd", 0)
r["e10_relleno"] = con(1000 / (2 - 1), "lx", 0)
r["e10_lm_30"] = con(i_nec / math.cos(math.radians(45)) * F.angulo_solido_cono(30), "lm", 0)
r["e10_w_30"] = con(i_nec / math.cos(math.radians(45)) * F.angulo_solido_cono(30) / 100 / 0.5, "W", 0)
r["e10_fondo"] = con(1000 / 2, "lx", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
