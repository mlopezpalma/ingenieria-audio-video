"""Capítulo 2 — cifras de «Acústica y psicoacústica».

Cuentas con libro_av.psicoacustica, resultados del laboratorio
(resultados/02_enmascaramiento.json) y soluciones de la versión impresa
de los ejercicios paramétricos (ejercicios/cap02.py). Imprime un JSON
{clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap02 as E  # noqa: E402
from libro_av import psicoacustica as A  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def db(x, dec=1, u="dB"):
    return con(float(x), u, dec)


# --- la onda y el nivel ---------------------------------------------------
c20 = A.velocidad_sonido(20)
r["c_0"] = con(A.velocidad_sonido(0), "m/s", 1)
r["c_20"] = con(c20, "m/s", 1)
r["c_30"] = con(A.velocidad_sonido(30), "m/s", 1)
r["rho_20"] = con(A.densidad_aire(20), "kg/m³", 3)
r["z0"] = con(A.impedancia_aire(20), "Pa·s/m", 0)
r["lambda_20"] = con(float(A.longitud_onda(20)), "m", 1)
r["lambda_1k"] = con(100 * float(A.longitud_onda(1000)), "cm", 1)
r["lambda_20k"] = con(1000 * float(A.longitud_onda(20000)), "mm", 1)
r["spl_1pa"] = db(A.nivel_spl(1.0), 1, "dB SPL")
r["spl_20pa"] = db(A.nivel_spl(20.0), 1, "dB SPL")
r["spl_2mpa"] = db(A.nivel_spl(2e-3), 1, "dB SPL")
r["p_120"] = con(float(A.presion(120)), "Pa", 0)
r["i_94"] = con(1000 * float(A.intensidad(94)), "mW/m²", 2)
r["i_0"] = con(1e12 * float(A.intensidad(0)), "pW/m²", 2)
r["suma_2"] = db(A.suma_incoherente(80, 80) - 80, 2)
r["suma_10"] = db(A.suma_incoherente(*[80] * 10) - 80, 1)
r["suma_coh"] = db(20 * math.log10(2), 2)
r["suma_desigual"] = db(A.suma_incoherente(80, 70), 1, "dB SPL")
r["doblar"] = db(A.nivel_a_distancia(0, 1, 2), 2)
for f in (50, 100, 10000):
    r[f"a_{f}"] = db(A.ponderacion_a(f), 1)
r["a_20"] = db(A.ponderacion_a(20), 1)

# --- el oído ---------------------------------------------------------------
L_CONDUCTO = 0.025        # m, longitud típica del conducto (supuesto)
r["f_conducto"] = con(c20 / (4 * L_CONDUCTO), "Hz", 0)
for f, k in ((100, "100"), (1000, "1k"), (10000, "10k")):
    r[f"cb_{k}"] = con(float(A.ancho_critico(f)), "Hz", 0)
    r[f"erb_{k}"] = con(float(A.erb(f)), "Hz", 0)
    r[f"bark_{k}"] = con(float(A.bark(f)), "Bark", 1)
r["bark_20k"] = con(float(A.bark(20000)), "Bark", 1)
r["nerb_20k"] = es(float(A.numero_erb(20000)), 1)
r["cb_rel_10k"] = pc(float(A.ancho_critico(10000)) / 10000, 0)
r["ath_100"] = db(A.umbral_absoluto(100), 1, "dB SPL")
r["ath_1k"] = db(A.umbral_absoluto(1000), 1, "dB SPL")
r["ath_10k"] = db(A.umbral_absoluto(10000), 1, "dB SPL")
r["ath_20"] = db(A.umbral_absoluto(50), 1, "dB SPL")
ff = [100 * 1.001 ** k for k in range(5000)]
i = min(range(len(ff)), key=lambda k: float(A.umbral_absoluto(ff[k])))
r["ath_min"] = db(A.umbral_absoluto(ff[i]), 1, "dB SPL")
r["ath_fmin"] = con(ff[i] / 1000, "kHz", 1)

# --- enmascaramiento ---------------------------------------------------------
r["pend_baja"] = con(7.5 + 17.5, "dB/Bark", 0)
r["pend_alta"] = con(7.5 - 17.5, "dB/Bark", 0)
r["sf_m1"] = db(A.dispersion(-1), 1)
r["sf_p1"] = db(A.dispersion(1), 1)
u12 = float(A.umbral_enmascarado(1200, 1000, 60))
u08 = float(A.umbral_enmascarado(1000 / 1.2, 1000, 60))
r["u_1200"] = db(u12, 1, "dB SPL")
r["u_833"] = db(u08, 1, "dB SPL")
r["dz_1200"] = con(float(A.bark(1200) - A.bark(1000)), "Bark", 2)
r["dz_833"] = con(float(A.bark(1000) - A.bark(1000 / 1.2)), "Bark", 2)

# --- sonoridad ----------------------------------------------------------------
r["sonios_40"] = con(float(A.fonios_a_sonios(40)), "sonio", 0)
r["sonios_60"] = con(float(A.fonios_a_sonios(60)), "sonios", 0)
r["sonios_80"] = con(float(A.fonios_a_sonios(80)), "sonios", 0)
r["fonios_doble"] = con(10, "fonios", 0)

# --- localización ----------------------------------------------------------------
a = 0.0875
r["itd_max"] = con(1e6 * float(A.itd_esfera(math.pi / 2, a)), "µs", 0)
r["itd_30"] = con(1e6 * float(A.itd_esfera(math.radians(30), a)), "µs", 0)
r["itd_1grado"] = con(1e6 * float(A.itd_esfera(math.radians(1), a)), "µs", 1)
r["f_ambig"] = con(A.frecuencia_ambiguedad_itd(a), "Hz", 0)
r["f_sombra"] = con(c20 / (2 * a), "Hz", 0)

# --- ejemplo 2.1: el puesto de mezcla ------------------------------------------
l20 = A.nivel_a_distancia(100, 1, 20)
r["ej1_20m"] = db(l20, 1, "dB SPL")
r["ej1_dos"] = db(A.suma_incoherente(l20, l20), 1, "dB SPL")
r["ej1_pa"] = con(float(A.presion(l20)), "Pa", 2)

# --- ejemplo 2.2: ¿se oye la sonda? ------------------------------------------------
r["ej2_umbral"] = r["u_1200"]
r["ej2_margen"] = db(40 - u12, 1)
r["ej2_umbral_bajo"] = r["u_833"]
r["ej2_margen_bajo"] = db(40 - u08, 1)

# --- ejemplo 2.3: escucha fuera del eje -------------------------------------------
dl = math.hypot(1.5, 2.5)          # altavoz izquierdo en x = −1 m
dr = math.hypot(0.5, 2.5)          # derecho en x = +1 m; oyente en x = 0,5
dt = (dl - dr) / c20
r["ej3_dl"] = con(dl, "m", 2)
r["ej3_dr"] = con(dr, "m", 2)
r["ej3_dt"] = con(1000 * dt, "ms", 2)
r["ej3_veces"] = es(dt / float(A.itd_esfera(math.pi / 2, a)), 1)
r["ej3_ild"] = db(20 * math.log10(dl / dr), 1)

# --- laboratorio ----------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "02_enmascaramiento.json").read_text())
r["lab_numpy"] = L["numpy"]
dif = []
for s in L["sondas"]:
    f = s["f_hz"]
    r[f"lab_m_{f}"] = db(s["modelo_db"], 1, "dB SPL")
    r[f"lab_x_{f}"] = db(s["medido_db"], 1, "dB SPL")
    r[f"lab_n_{f}"] = es(s["ensayos"], 0)
    dif.append(s["medido_db"] - s["modelo_db"])
r["lab_ensayos"] = es(sum(s["ensayos"] for s in L["sondas"]), 0)
r["lab_dif_media"] = db(sum(abs(x) for x in dif) / len(dif), 1)
r["lab_dif_max"] = db(max(abs(x) for x in dif), 1)
sd = {s["f_hz"]: s for s in L["sondas"]}
r["lab_asim"] = db(sd[1400]["medido_db"] - sd[700]["medido_db"], 1)
r["lab_asim_m"] = db(sd[1400]["modelo_db"] - sd[700]["modelo_db"], 1)
r["lab_pico"] = db(max(s["medido_db"] for s in L["sondas"]), 1, "dB SPL")

# --- ejercicios -------------------------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e4"), ("p3", "e5")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 2.2: tono de 100 Hz a 70 dB SPL con ponderación A
r["e2_dba_100"] = db(70 + float(A.ponderacion_a(100)), 1, "dB(A)")
r["e2_dba_1k"] = db(70 + float(A.ponderacion_a(1000)), 1, "dB(A)")
r["e2_dba_50"] = db(70 + float(A.ponderacion_a(50)), 1, "dB(A)")
# 2.3: bandas críticas a 250 Hz y 4 kHz
for f in (250, 4000):
    r[f"e3_cb_{f}"] = con(float(A.ancho_critico(f)), "Hz", 0)
    r[f"e3_erb_{f}"] = con(float(A.erb(f)), "Hz", 0)
    r[f"e3_rel_{f}"] = pc(float(A.erb(f)) / f, 0)
# 2.6: modificar el laboratorio (enmascarador a 80 dB SPL)
for f in (700, 920, 1400, 2000):
    r[f"e6_80_{f}"] = db(A.umbral_enmascarado(f, 1000, 80), 1, "dB SPL")
    r[f"e6_60_{f}"] = db(A.umbral_enmascarado(f, 1000, 60), 1, "dB SPL")
# 2.7: violines
r["e7_10"] = db(A.suma_incoherente(*[70] * 10), 1, "dB SPL")
r["e7_sonios"] = con(float(A.fonios_a_sonios(80) / A.fonios_a_sonios(70)),
                     "veces", 0)
r["e7_100"] = db(A.suma_incoherente(*[70] * 100), 1, "dB SPL")
# 2.8: voz frente a ruido
lv4 = A.nivel_a_distancia(60, 1, 4)
r["e8_voz_4"] = db(lv4, 1, "dB SPL")
r["e8_snr_4"] = db(lv4 - 45, 1)
r["e8_r0"] = con(10 ** ((60 - 45) / 20), "m", 1)
r["e8_r10"] = con(10 ** ((60 - 45 - 10) / 20), "m", 1)
# 2.9: cono de confusión
r["e9_30"] = r["itd_30"]
r["e9_150"] = con(1e6 * float(A.itd_esfera(math.radians(30), a)), "µs", 0)
r["e9_l"] = con(c20 / 1500 * 100, "cm", 1)
# 2.10: tiempo de un experimento real
ensayos = sum(s["ensayos"] for s in L["sondas"])
r["e10_min"] = con(6 * ensayos * 2.5 / 60, "min", 0)
r["e10_por_oyente"] = con(ensayos * 2.5 / 60, "min", 0)
# 2.11: ruido de cuantificación de 16 bits frente al umbral
ruido_dbfs = -(20 * math.log10(2 ** 16) + 10 * math.log10(1.5))
ruido_spl = 105 + ruido_dbfs
banda = float(A.ancho_critico(1000))
en_banda = ruido_spl + 10 * math.log10(banda / 24000)
banda3 = float(A.ancho_critico(3300))
en_banda3 = ruido_spl + 10 * math.log10(banda3 / 24000)
r["e11_ruido_dbfs"] = db(ruido_dbfs, 1, "dBFS")
r["e11_ruido_spl"] = db(ruido_spl, 1, "dB SPL")
r["e11_banda_1k"] = db(en_banda, 1, "dB SPL")
r["e11_banda_3k"] = db(en_banda3, 1, "dB SPL")
r["e11_ath_3k"] = db(A.umbral_absoluto(3300), 1, "dB SPL")
r["e11_cb_3k"] = con(banda3, "Hz", 0)
r["e11_margen_3k"] = db(float(A.umbral_absoluto(3300)) - en_banda3, 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
