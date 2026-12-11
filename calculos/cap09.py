"""Capítulo 9 — cifras de «Acústica de salas y diseño de estudios».

Cuentas con libro_av.acustica (fórmulas del capítulo y criterios de UIT-R BS.1116-3), resultados del
laboratorio (resultados/09_reverberacion.json y 09_e6_paneles.json, que escriben laboratorios/09_*.py)
y soluciones de los ejercicios paramétricos (ejercicios/cap09.py).
Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap09 as E  # noqa: E402
from libro_av import acustica as A  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "09_reverberacion.json").read_text())
P6 = json.loads((REPO / "resultados" / "09_e6_paneles.json").read_text())
r = {}
s_ = lambda x, d=2: con(x, "s", d)        # noqa: E731
hz = lambda x, d=0: con(x, "Hz", d)       # noqa: E731
db = lambda x, d=1: con(x, "dB", d)       # noqa: E731
BANDAS = ("125", "250", "500", "1000", "2000", "4000")

# --- teoría ------------------------------------------------------------------
r["k_sabine"] = con(A.k_sabine(), "s/m", 3)
r["c_0"] = con(A.c_sonido(0), "m/s", 1)
r["c_30"] = con(A.c_sonido(30), "m/s", 1)
r["k_rc"] = es(math.sqrt(A.k_sabine() / (16 * math.pi)), 3)
r["seis_db"] = db(20 * math.log10(2), 2)
r["k_membrana"] = es(math.sqrt(A.RHO * A.C ** 2) / (2 * math.pi), 0)
r["poroso_50"] = hz(A.C / (4 * 0.05))
r["poroso_100"] = hz(A.C / (4 * 0.10))
r["membrana_5_10"] = hz(math.sqrt(A.RHO * A.C ** 2 / (5 * 0.10)) / (2 * math.pi))
r["anchura_03"] = hz(2.2 / 0.3, 1)
r["seis91"] = es(3 * math.log(10), 2)                 # 60 dB en nepers de energía: 6,91
r["k_schroeder"] = es(2000, 0)
r["dif_03"] = pc(-math.log(0.7) / 0.3 - 1, 0)
r["dif_04"] = pc(-math.log(0.6) / 0.4 - 1, 0)
r["lambda_57"] = con(A.C / 57, "m", 1)
r["fs_plato"] = hz(A.f_schroeder(0.6, 1000))
r["rho_c"] = con(A.RHO * A.C, "Pa·s/m", 0)

# --- ejemplo 9.1: tiempo de reverberación de la sala del laboratorio -----------
v = L["volumen_m3"]
areas, alfa = L["areas_m2"], L["alfa_supuestos"]
s_tot = sum(areas.values())
for i, b in ((0, "125"), (2, "500")):
    a = sum(areas[k] * alfa[k][i] for k in areas)
    r[f"ej1_a{b}"] = con(a, "m²", 1)
    r[f"ej1_t{b}"] = s_(A.sabine(v, a))
    r[f"ej1_alfa{b}"] = es(a / s_tot, 2)
    r[f"ej1_eyring{b}"] = s_(A.eyring(v, s_tot, a / s_tot))
r["ej1_v"] = con(v, "m³", 0)
r["ej1_s"] = con(s_tot, "m²", 0)
r["ej1_area_suelo"] = con(areas["suelo (tarima sobre rastreles)"], "m²", 0)
r["ej1_paneles"] = con(areas["paredes (paneles)"], "m²", 1)
r["ej1_yeso"] = con(areas["paredes (yeso)"], "m²", 1)
tm = A.tm_bs1116(v)
r["ej1_tm"] = s_(tm)
media = sum(L["sabine"][b] for b in BANDAS[1:]) / 5           # 250 Hz a 4 kHz
r["ej1_media"] = s_(media)
r["ej1_limite"] = s_(tm + 0.05)

# --- ejemplo 9.2: modos de la sala de 6,0 × 4,5 × 3,0 m y una alternativa ----
def info_modos(l, w, h):
    ax = sorted(n * A.C / (2 * x) for x in (l, w, h) for n in range(1, 9)
                if n * A.C / (2 * x) < 200)
    return ax, min(b - a for a, b in zip(ax, ax[1:])), len(A.modos(l, w, h, 100))


ax, sep, n100 = info_modos(6.0, 4.5, 3.0)
r["ej2_f100"] = hz(A.C / 12, 1)
r["ej2_f010"] = hz(A.C / 9, 1)
r["ej2_f001"] = hz(A.C / 6, 1)
r["ej2_n100"] = es(n100, 0)
r["ej2_fs"] = hz(A.f_schroeder(L["sabine"]["500"], v))
r["ej2_t500"] = s_(L["sabine"]["500"])
ax2, sep2, n100b = info_modos(5.9, 4.6, 2.8)
r["ej2_sep_alt"] = hz(sep2, 1)
r["ej2_n100_alt"] = es(n100b, 0)
r["ej2_superficie_alt"] = con(5.9 * 4.6, "m²", 1)
r["ej2_anchura"] = hz(2.2 / L["sabine"]["125"], 1)
r["ej2_t125"] = s_(L["sabine"]["125"])

# --- ejemplo 9.3: aislamiento de un tabique y de una pared de ladrillo ----------
m_placa, m_lad = 10.0, 150.0          # kg/m², supuestos del ejemplo
r["ej3_placa_500"] = db(A.ley_de_masa(2 * m_placa, 500))
r["ej3_lad_500"] = db(A.ley_de_masa(m_lad, 500))
r["ej3_lad_125"] = db(A.ley_de_masa(m_lad, 125))
r["ej3_placa_125"] = db(A.ley_de_masa(2 * m_placa, 125))
f0 = math.sqrt(A.RHO * A.C ** 2 * (2 * m_placa) / (m_placa ** 2 * 0.07)) / (2 * math.pi)
r["ej3_f0"] = hz(f0)
r["ej3_dif"] = db(A.ley_de_masa(m_lad, 500) - A.ley_de_masa(2 * m_placa, 500))
r["ej3_suma_ruido"] = db(A.suma_niveles([35, 35]), 1)

# --- ejemplo 9.4: distancia crítica y una reflexión lateral -------------------
t1k = L["sabine"]["1000"]
rc1 = A.distancia_critica(v, t1k, 1)
rc5 = A.distancia_critica(v, t1k, 5)
r["ej4_t1k"] = s_(t1k)
r["ej4_rc1"] = con(rc1, "m", 2)
r["ej4_rc5"] = con(rc5, "m", 2)
r["ej4_dr15"] = db(20 * math.log10(rc5 / 1.5))
camino = math.hypot(1.5, 2.0)
r["ej4_camino"] = con(camino, "m", 1)
r["ej4_retardo"] = con(1000 * (camino - 1.5) / A.C, "ms", 1)
nivel = 20 * math.log10(1.5 / camino)
r["ej4_nivel"] = db(nivel)
r["ej4_falta"] = db(-10 - nivel)
r["ej4_alfa"] = es(1 - 10 ** ((-10 - nivel) / 10), 2)

# --- laboratorio ------------------------------------------------------------------
r["lab_numpy"] = L["numpy"]
r["lab_scipy"] = L["scipy"]
dev = []
for b in BANDAS:
    r[f"lab_sab_{b}"] = s_(L["sabine"][b])
    for k in ("t20", "t30", "edt"):
        r[f"lab_{k}_{b}"] = s_(L["barrido"][b][k])
    r[f"lab_globo_{b}"] = s_(L["globo"][b]["t30"])
    r[f"lab_globo_sc_{b}"] = s_(L["globo_sin_compensar"][b]["t30"])
    dev.append(abs(L["barrido"][b]["t30"] / L["sabine"][b] - 1))
r["lab_dev_max"] = pc(max(dev), 0)
r["lab_snr"] = db(L["snr_barrido_db"], 0)
r["lab_inr"] = db(L["inr_globo_db"], 0)
r["lab_sesgo_1k"] = es(L["globo_sin_compensar"]["1000"]["t30"] / L["globo"]["1000"]["t30"], 0)

# --- ejercicios paramétricos ----------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e7")):
    for k, val in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = val

# 9.2: modos axiales de 5 m y 2,5 m
for n in (1, 2, 3):
    r[f"e2_l{n}"] = hz(n * A.C / 10, 1)
    r[f"e2_h{n}"] = hz(n * A.C / 5, 1)
# 9.3: distancia crítica en una sala de 200 m³ con T = 0,5 s
rc = A.distancia_critica(200, 0.5, 1)
r["e3_rc1"] = con(rc, "m", 2)
r["e3_rc4"] = con(A.distancia_critica(200, 0.5, 4), "m", 2)
r["e3_db3m"] = db(20 * math.log10(3 / rc))
# 9.4: ley de masa
for m_, f in ((10, 125), (10, 1000), (20, 125)):
    r[f"e4_{m_}_{f}"] = db(A.ley_de_masa(m_, f))
# 9.6: el laboratorio con otra superficie de paneles
for p, d in P6.items():
    k = p.replace(".", "")
    med_s = sum(d["sabine"][b] for b in BANDAS[1:]) / 5
    med_m = sum(d["t30"][b] for b in BANDAS[1:]) / 5
    r[f"e6_sab_{k}"] = s_(med_s)
    r[f"e6_t30_{k}"] = s_(med_m)
    r[f"e6_125_{k}"] = s_(d["t30"]["125"])
r["e6_tm_max"] = s_(tm + 0.05)
# 9.8: absorbente de membrana para 100 Hz con 5 kg/m²
d8 = A.RHO * A.C ** 2 / (5 * (2 * math.pi * 100) ** 2)
r["e8_d"] = con(1000 * d8, "mm", 0)
r["e8_d63"] = con(1000 * A.RHO * A.C ** 2 / (5 * (2 * math.pi * 63) ** 2), "mm", 0)
# 9.9: comprobación de BS.1116-3 de una sala de 7,0 × 5,2 × 2,9 m
l9, w9, h9 = 7.0, 5.2, 2.9
r["e9_area"] = con(l9 * w9, "m²", 1)
r["e9_lh"] = es(l9 / h9, 2)
r["e9_wh"] = es(w9 / h9, 2)
r["e9_min"] = es(1.1 * w9 / h9, 2)
r["e9_max"] = es(4.5 * w9 / h9 - 4, 2)
r["e9_v"] = con(l9 * w9 * h9, "m³", 1)
r["e9_tm"] = s_(A.tm_bs1116(l9 * w9 * h9))
r["e9_sup"] = s_(A.tm_bs1116(l9 * w9 * h9) + 0.05)
# 9.10: plató de 15 × 12 × 6 m con objetivo de 0,6 s a 500 Hz
l10, w10, h10 = 15.0, 12.0, 6.0
v10 = l10 * w10 * h10
sup = A.caja(l10, w10, h10)
a_hoy = sup["suelo"] * 0.05 + (sup["techo"] + sup["paredes_l"] + sup["paredes_w"]) * 0.10
a_obj = A.k_sabine() * v10 / 0.6
s_abs = (a_obj - a_hoy) / (0.9 - 0.10)
r["e10_v"] = con(v10, "m³", 0)
r["e10_a_hoy"] = con(a_hoy, "m²", 0)
r["e10_t_hoy"] = s_(A.sabine(v10, a_hoy), 1)
r["e10_a_obj"] = con(a_obj, "m²", 0)
r["e10_s_abs"] = con(s_abs, "m²", 0)
r["e10_frac"] = pc(s_abs / (sup["techo"] + sup["paredes_l"] + sup["paredes_w"]), 0)
s10 = sum(sup.values())
r["e10_eyring"] = s_(A.eyring(v10, s10, a_obj / s10))
r["e10_rc"] = con(A.distancia_critica(v10, 0.6, 1), "m", 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
