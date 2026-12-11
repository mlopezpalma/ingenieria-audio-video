"""Capítulo 26 — cifras de «IA en la producción audiovisual».

Cuentas con libro_av.medida_ia; medidas del laboratorio
(resultados/26_transcripcion.json, de laboratorios/26_transcripcion.py);
soluciones de ejercicios/cap26.py. Imprime un único JSON.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap26 as E  # noqa: E402
from libro_av import medida_ia as M  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- ejemplo 26.1: una WER a mano --------------------------------------------
ref = M.normalizar("El tráfico ferroviario se ha interrumpido")
hip = M.normalizar("El tráfico ferroviario sea interrumpido")
a = M.alinear(ref, hip)
r["ej1_N"] = es(a["N"], 0)
r["ej1_S"], r["ej1_D"], r["ej1_I"] = (es(a[k], 0) for k in "SDI")
r["ej1_wer"] = pc(M.wer(ref, hip), 0)
r["ej1_cer"] = pc(M.cer("El tráfico ferroviario se ha interrumpido",
                        "El tráfico ferroviario sea interrumpido"), 1)
# una WER mayor que 1: hipótesis con muchas inserciones
r["ej1_wer_max"] = pc(M.wer(["sí"], "sí sí sí".split()), 0)

# --- ejemplo 26.2: coste de corregir (supuestos del texto) ------------------
for k, v in E.resolver("p2", {"minutos": 60, "ppm": 150, "wer": 0.08,
                              "s_error": 10.0,
                              "factor_manual": 5.0}).items():
    r[f"ej2_{k}"] = v

# --- ejemplo 26.3: SI-SDR frente a SNR ingenua (señales sintéticas) ---------
rng = np.random.default_rng(26)
s = rng.standard_normal(48_000)
ruido = rng.standard_normal(48_000)
ruido *= np.sqrt(np.mean(s ** 2) / np.mean(ruido ** 2)) * 10 ** (-20 / 20)
est = 0.5 * (s + ruido)
r["ej3_si"] = con(M.si_sdr(s, est), "dB", 1)
r["ej3_ingenua"] = con(10 * np.log10(np.sum(s ** 2)
                                     / np.sum((est - s) ** 2)), "dB", 1)

# --- ejemplo 26.4: palabras para estimar una WER con ±1 punto --------------
for p in (0.05, 0.10):
    n = math.ceil((1.96 / 0.01) ** 2 * p * (1 - p))
    r[f"ej4_n_{int(100 * p)}"] = es(n, 0)
r["ej4_min_5"] = con(math.ceil((1.96 / 0.01) ** 2 * 0.05 * 0.95) / 150,
                     "min", 0)

# --- laboratorio -----------------------------------------------------------
L = json.loads((REPO / "resultados" / "26_transcripcion.json").read_text())
r["lab_fw"] = L["faster_whisper"]
r["lab_dur"] = con(L["duracion_s"], "s", 1)
r["lab_palabras"] = es(L["palabras_ref"], 0)
r["lab_ppm"] = es(L["palabras_ref"] / L["duracion_s"] * 60, 0)
P = {(p["modelo"], p["snr_db"]): p for p in L["pruebas"]}
for (mod, snr), p in P.items():
    k = f"{mod}_{'limpio' if snr is None else str(snr).replace('-', 'm')}"
    r[f"lab_{k}_wer"] = pc(p["wer"], 1)
    r[f"lab_{k}_crudo"] = pc(p["wer_sin_cifras"], 1)
    r[f"lab_{k}_cer"] = pc(p["cer"], 1)
    for e in "SDI":
        r[f"lab_{k}_{e}"] = es(p[e], 0)
    r[f"lab_{k}_err"] = es(p["S"] + p["D"] + p["I"], 0)
r["lab_cifras_pts"] = con(100 * (P[("tiny", None)]["wer_sin_cifras"]
                                 - P[("tiny", None)]["wer"]), "puntos", 1)
r["lab_tiny_m5_vs_small"] = es(P[("tiny", -5)]["wer"]
                               / P[("small", -5)]["wer"], 1)

# nombres propios de la referencia y su parte de los errores
PROPIOS = {"tarragona", "barcelona", "valencia", "ebro"}
for mod in ("tiny", "small"):
    tot = prop = 0
    for snr in (None, 20, 10, 5, 0, -5):
        for o in P[(mod, snr)]["errores"]:
            tot += 1
            prop += o[1] in PROPIOS
    r[f"lab_{mod}_err_total"] = es(tot, 0)
    r[f"lab_{mod}_err_propios"] = es(prop, 0)
    r[f"lab_{mod}_frac_propios"] = pc(prop / tot, 0)
r["lab_frac_ref_propios"] = pc(
    sum(w in PROPIOS for w in M.normalizar(
        (REPO / "laboratorios" / "26_datos" / "referencia.txt")
        .read_text())) / L["palabras_ref"], 1)

# --- ejercicios paramétricos -------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e7")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 26.8: velocidad de lectura de un subtítulo (supuesto: 15 car./s)
for car, t in ((74, 4.0), (74, 6.0), (37, 1.5)):
    r[f"e8_{car}_{int(10 * t)}"] = con(car / t, "car./s", 1)
r["e8_t_min"] = con(74 / 15, "s", 1)
# 26.9: etiquetado automático (cifras inventadas del enunciado)
vp, fp, fn = 180, 45, 60
prec, rec = vp / (vp + fp), vp / (vp + fn)
r["e9_prec"] = pc(prec, 0)
r["e9_rec"] = pc(rec, 0)
r["e9_f1"] = es(2 * prec * rec / (prec + rec), 2)
# 26.10: tamaño de muestra para la validación (ver ejemplo 26.4)
n10 = math.ceil((1.96 / 0.005) ** 2 * 0.05 * 0.95)
r["e10_n"] = es(n10, 0)
r["e10_min"] = con(n10 / 150, "min", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
