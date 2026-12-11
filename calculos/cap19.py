"""Capítulo 19 — cifras de «Postproducción de sonido».

Cuentas con libro_av.postsonido y libro_av.sonoridad, resultados del
laboratorio (resultados/19_restauracion_mezcla.json y
19_e6_sustraccion.json) y soluciones de la versión impresa de
ejercicios/cap19.py. Imprime un único JSON {clave: texto formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap19 as E  # noqa: E402
from libro_av import postsonido as P  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- sumas y fundidos ----------------------------------------------------
r["suma_inc"] = con(P.suma_niveles([0, 0]), "dB", 2)
r["suma_coh"] = con(P.suma_niveles([0, 0], True), "dB", 2)
for ley in ("amplitud", "potencia"):
    for coh, n in ((True, "coh"), (False, "inc")):
        r[f"fund_{ley[:3]}_{n}"] = con(P.nivel_fundido(0.5, ley, coh), "dB", 2)
r["fund_ganancia_amp"] = con(20 * math.log10(0.5), "dB", 2)
r["fund_ganancia_pot"] = con(20 * math.log10(math.cos(math.pi / 4)), "dB", 2)

# --- muescas -------------------------------------------------------------
r["cuadro_25"] = con(1000 / 25, "ms", 0)
r["muesca_bw_50"] = con(50 / 30, "Hz", 2)
r["muesca_bw_300"] = con(300 / 30, "Hz", 0)
r["armonicos_1k"] = es(1000 // 50, 0)
r["downmix_k"] = es(10 ** (-3 / 20), 3)

# --- ejemplos ------------------------------------------------------------
# 19.1 normalizar una mezcla de −18,5 LUFS y −0,3 dBTP
r["ej1_g"] = con(-23 - (-18.5), "dB", 1)
r["ej1_tp"] = con(-0.3 + (-23 - (-18.5)), "dBTP", 1)
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"ej2_{k}"] = v
# 19.3 la suma de los stems
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"ej3_{k}"] = v

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados" / "19_restauracion_mezcla.json").read_text())
A, B = L["restauracion"], L["mezcla"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
for k in ("snr_sucia", "snr_zumbido", "snr_clics", "snr_final"):
    r[f"lab_{k}"] = con(A[k], "dB", 1)
r["lab_mejora"] = con(A["snr_final"] - A["snr_sucia"], "dB", 1)
r["lab_clics_reales"] = es(A["clics_reales"], 0)
r["lab_clics_ok"] = es(A["clics_encontrados"], 0)
r["lab_clics_marcadas"] = es(A["muestras_marcadas"], 0)
st = B["stems"]
for k in ("dialogo", "musica", "efectos", "mezcla"):
    r[f"lab_{k}_i"] = con(st[k]["integrada"], "LUFS", 1)
    r[f"lab_{k}_tp"] = con(st[k]["tp"], "dBTP", 1)
r["lab_mezcla_lra"] = con(st["mezcla"]["lra"], "LU", 1)
pred = P.suma_niveles([st[k]["integrada"] for k in ("dialogo", "musica", "efectos")])
r["lab_suma_pred"] = con(pred, "LUFS", 1)
r["lab_suma_dif"] = con(st["mezcla"]["integrada"] - pred, "LU", 1)
N = B["normalizada"]
r["lab_ganancia"] = con(N["ganancia_db"], "dB", 1)
r["lab_tp_sin_lim"] = con(st["mezcla"]["tp"] + N["ganancia_db"], "dBTP", 1)
r["lab_limitado"] = "sí" if N["limitado"] else "no"
r["lab_norm_i"] = con(N["integrada"], "LUFS", 1)
r["lab_norm_tp"] = con(N["tp"], "dBTP", 1)
r["lab_nulo_gan"] = "por debajo de −300 dB" if B["nulo_ganancia_db"] < -300 else con(B["nulo_ganancia_db"], "dB", 0)
r["lab_nulo_entrega"] = con(B["nulo_entrega_db"], "dB", 1)
r["lab_me_i"] = con(B["me_integrada"], "LUFS", 1)
F = B["ffmpeg_ebur128"] or {}
r["lab_ff_i"] = con(F.get("integrada", float("nan")), "LUFS", 1)
r["lab_ff_tp"] = con(F.get("tp", float("nan")), "dBTP", 1)
r["lab_ff_lra"] = con(F.get("lra", float("nan")), "LU", 1)

# --- ejercicios ----------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e2"), ("p3", "e5"), ("p4", "e7")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 19.3 muescas: ancho de banda y armónicos
r["e3_bw_100"] = con(100 / 30, "Hz", 2)
r["e3_bw_q10"] = con(50 / 10, "Hz", 0)
r["e3_n"] = es(1000 // 50, 0)
# 19.6 sustracción espectral
S6 = json.loads((REPO / "resultados" / "19_e6_sustraccion.json").read_text())
for k, v in S6.items():
    r["e6_" + k.replace(".", "").replace("_", "")] = con(v, "dB", 1)
# 19.9 clics
r["e9_por_clic"] = es(A["muestras_marcadas"] / A["clics_reales"], 0)
print(json.dumps(r, ensure_ascii=False, indent=1))
