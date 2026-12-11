"""Capítulo 5 — cifras de «HDR y gama amplia».

Cuentas con libro_av.color (PQ, HLG, ICtCp, ΔE ITP), resultados del
laboratorio (resultados/05_hdr.json y 05_hdr_destello4000.json) y
soluciones de los ejercicios paramétricos (ejercicios/cap05.py).
Imprime un JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap05 as E  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def cd(x):
    x = float(x)
    return con(x, "cd/m²", 4 if x < 0.01 else 3 if x < 1 else 1 if x < 100 else 0)


def pasos(lmin, lmax):
    return es(math.log2(lmax / lmin), 1)


# --- rango dinámico ------------------------------------------------------------
r["pasos_sdr"] = pasos(0.1, 100)
r["pasos_hdr"] = pasos(0.005, 1000)
r["pasos_pq"] = pasos(0.0001, 10_000)
r["rel_sdr"] = es(100 / 0.1, 0)
r["rel_hdr"] = es(1000 / 0.005, 0)

# --- PQ ------------------------------------------------------------------------------
r["m1"] = es(C.M1, 7)
r["m2"] = es(C.M2, 5)
r["c1"] = es(C.C1, 7)
r["c2"] = es(C.C2, 7)
r["c3"] = es(C.C3, 4)
for L in (0.1, 1, 10, 100, 203, 1000, 4000, 10000):
    k = str(L).replace(".", "_")
    e = float(C.pq_inversa(L))
    r[f"pq_{k}"] = pc(e, 1)
    r[f"pq_{k}_cod"] = es(round((219 * e + 16) * 4), 0)
r["pq_mitad"] = cd(C.pq_eotf(0.5))
r["pq_frac_1000"] = pc(float(C.pq_inversa(1000)), 0)
r["pq_codigos_sobre_1000"] = pc(1 - float(C.pq_inversa(1000)), 0)

# --- HLG -------------------------------------------------------------------------------
r["hlg_a"] = es(C.HLG_A, 8)
r["hlg_b"] = es(C.HLG_B, 8)
r["hlg_c"] = es(float(C.HLG_C), 8)
r["hlg_doce"] = pc(float(C.hlg_oetf(1 / 12)), 0)
for lw in (400, 1000, 2000, 4000):
    r[f"hlg_gamma_{lw}"] = es(C.hlg_gamma(lw), 3)
for L in (203, 100, 1000):
    e = float(C.hlg_inversa_gris(L, 1000))
    r[f"hlg_{L}"] = pc(e, 1)
    r[f"hlg_{L}_cod"] = es(round((219 * e + 16) * 4), 0)
for lw in (500, 1000, 2000):
    r[f"hlg75_{lw}"] = cd(C.hlg_eotf_gris(0.75, lw))
r["hlg_escena_75"] = pc(float(C.hlg_oetf_inv(0.75)), 1)
r["hlg_1_escena_75"] = pc(float(C.hlg_oetf_inv(0.75)) ** 1.2, 1)

# --- gama y diferencias ----------------------------------------------------------------
lab = C.rgb_lineal_a_lab
r["p3_en_2020"] = " / ".join(es(float(v), 3) for v in
                             C.matriz_entre("p3d65", "bt2020") @ [0, 1, 0])
r["dei_jnd"] = es(1, 0)
d = C.delta_e_itp(C.rgb2020_a_ictcp(np.full(3, 100.0)),
                  C.rgb2020_a_ictcp(np.full(3, 101.0)))
r["dei_100_1"] = es(float(d), 2)
d = C.delta_e_itp(C.rgb2020_a_ictcp(np.full(3, 1.0)),
                  C.rgb2020_a_ictcp(np.full(3, 1.01)))
r["dei_1_1"] = es(float(d), 2)

# --- niveles de referencia (BT.2408) ------------------------------------------------------
r["ref_blanco"] = con(203, "cd/m²", 0)

# --- ejemplos ----------------------------------------------------------------------------
# 5.1: blanco de referencia y pico de 1000 cd/m² en PQ de 10 bits
r["ej1_203"] = r["pq_203_cod"]
r["ej1_1000"] = r["pq_1000_cod"]
r["ej1_codigos"] = es(round((219 * float(C.pq_inversa(1000)) + 16) * 4)
                      - round((219 * float(C.pq_inversa(203)) + 16) * 4), 0)
r["ej1_total"] = es(940 - 64, 0)
r["ej1_frac"] = pc((round((219 * float(C.pq_inversa(1000)) + 16) * 4)
                    - round((219 * float(C.pq_inversa(203)) + 16) * 4))
                   / (940 - 64), 0)
# 5.2: HLG al 75 % en pantallas distintas
r["ej2_500"] = r["hlg75_500"]
r["ej2_1000"] = r["hlg75_1000"]
r["ej2_2000"] = r["hlg75_2000"]
r["ej2_rel"] = es(float(C.hlg_eotf_gris(0.75, 2000)
                        / C.hlg_eotf_gris(0.75, 500)), 2)
# 5.3: SDR en HDR
r["ej3_sdr_pq_100"] = r["pq_100"]
r["ej3_sdr_pq_203"] = r["pq_203"]
r["ej3_sdr_hlg_203"] = r["hlg_203"]

# --- laboratorio ---------------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "05_hdr.json").read_text())
r["lab_numpy"] = L["numpy"]
M = L["metadatos"]
r["lab_maxcll"] = cd(M["maxcll"])
r["lab_maxfall"] = cd(M["maxfall"])
r["lab_maxfall_sin"] = cd(M["maxfall_sin_destello"])
r["lab_sobre"] = pc(M["fraccion_sobre_blanco_media"], 0)
r["lab_destello"] = cd(L["destello_cdm2"])
for f in L["niveles"]:
    k = str(f["cdm2"]).replace(".", "_")
    r[f"lab_pq_{k}"] = pc(f["pq"], 1)
    r[f"lab_pqc_{k}"] = es(f["pq_cod"], 0)
    if "hlg" in f:
        r[f"lab_hlg_{k}"] = pc(f["hlg"], 1)
        r[f"lab_hlgc_{k}"] = es(f["hlg_cod"], 0)
for f in L["escalones"]:
    k = str(f["cdm2"]).replace(".", "_")
    r[f"lab_esc_pq10_{k}"] = es(f["pq10"], 2)
    r[f"lab_esc_pq12_{k}"] = es(f["pq12"], 2)
    r[f"lab_esc_g_{k}"] = es(f["gamma10_1000"], 2)
    r[f"lab_rel_pq10_{k}"] = pc(f["pq10_rel"], 1)
    r[f"lab_rel_g_{k}"] = pc(f["gamma10_rel"], 1)

# --- ejercicios ------------------------------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e3"), ("p3", "e5")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 5.2: HLG
r["e2_doce"] = r["hlg_doce"]
r["e2_media"] = pc(float(C.hlg_oetf(0.5)), 1)
r["e2_1"] = pc(float(C.hlg_oetf(1.0)), 0)
r["e2_raiz"] = es(math.sqrt(3 * 0.01), 3)
# 5.4: pasos de diafragma
r["e4_sdr"] = r["pasos_sdr"]
r["e4_hdr"] = r["pasos_hdr"]
r["e4_dif"] = es(math.log2(1000 / 0.005) - math.log2(100 / 0.1), 1)
r["e4_pq"] = r["pasos_pq"]
# 5.6: el laboratorio con un destello de 4000 cd/m²
L4 = json.loads((REPO / "resultados" / "05_hdr_destello4000.json").read_text())
r["e6_maxcll"] = cd(L4["metadatos"]["maxcll"])
r["e6_maxfall"] = cd(L4["metadatos"]["maxfall"])
r["e6_maxfall_sin"] = cd(L4["metadatos"]["maxfall_sin_destello"])
# 5.7: escalones en ΔE ITP
for k in ("0_1", "100_0", "1000_0"):
    r[f"e7_pq10_{k}"] = r[f"lab_esc_pq10_{k}"]
    r[f"e7_pq12_{k}"] = r[f"lab_esc_pq12_{k}"]
    r[f"e7_g_{k}"] = r[f"lab_esc_g_{k}"]
r["e7_pq_formula"] = es(720 / 1023, 3)
r["e7_pq12_formula"] = es(720 / 4095, 3)
# 5.8: gráfico SDR al 100 % en HDR
r["e8_pq_100"] = r["pq_100_cod"]
r["e8_pq_203"] = r["pq_203_cod"]
r["e8_hlg_203"] = r["hlg_203_cod"]
r["e8_hlg_100"] = r["hlg_100_cod"]
r["e8_rel"] = es(203 / 100, 2)
r["e8_pasos"] = es(math.log2(203 / 100), 2)
# 5.9: recorte HDR → SDR
r["e9_sobre"] = r["lab_sobre"]
# 5.11: estirar SDR de 10 bits a 1000 cd/m²
r["e11_g_0_1"] = r["lab_esc_g_0_1"]
r["e11_g_1000"] = r["lab_esc_g_1000_0"]
r["e11_rel_g_0_1"] = r["lab_rel_g_0_1"]
r["e11_rel_pq_0_1"] = r["lab_rel_pq10_0_1"]
e0 = L["escalones"][0]
r["e11_bits_g"] = es(math.log2(1023 * e0["gamma10_1000"] / e0["pq10"]), 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
