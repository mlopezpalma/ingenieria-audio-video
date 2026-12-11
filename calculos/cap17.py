"""Capítulo 17 — cifras de «Compresión y códecs».

Cuentas con libro_av.compresion y libro_av.tasas, resultados del
laboratorio (resultados/17_tasa_calidad.json y 17_e7_preset.json) y
soluciones de la versión impresa de ejercicios/cap17.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios import cap17 as E  # noqa: E402
from libro_av import compresion as K  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def bloques():
    """Bloque suave (rampa y una ondulación lenta) y el mismo con
    ruido gaussiano de σ = 10 códigos (semilla fija)."""
    i, j = np.mgrid[0:8, 0:8]
    suave = 100 + 4 * i + 3 * j + 6 * np.cos(np.pi * j / 8)
    ruido = np.random.default_rng(17).normal(0, 10, (8, 8))
    return suave, suave + ruido


# --- transformada --------------------------------------------------------
suave, ruidoso = bloques()
cs, cr = K.dct2(suave - 128), K.dct2(ruidoso - 128)
r["dct_suave_6"] = pc(K.energia_acumulada(cs)[6], 1)
r["dct_ruido_6"] = pc(K.energia_acumulada(cr)[6], 1)
paso28 = K.qstep(28)
r["qstep_22"] = es(K.qstep(22), 0)
r["qstep_28"] = es(paso28, 0)
r["qstep_34"] = es(K.qstep(34), 0)
r["qstep_1"] = pc(2 ** (1 / 6) - 1, 0)
r["nz_suave"] = es(int(np.count_nonzero(K.cuantificar(cs, paso28))), 0)
r["nz_ruido"] = es(int(np.count_nonzero(K.cuantificar(cr, paso28))), 0)
rec = K.idct2(K.cuantificar(cs, paso28) * paso28) + 128
r["psnr_bloque_suave"] = con(K.psnr(suave, rec), "dB", 1)
assert np.allclose(K.idct2(cs), suave - 128)        # transformada sin pérdidas

# --- tasas de partida ----------------------------------------------------
bruto1080 = T.video_activo(1920, 1080, 50, 8, "4:2:0")
r["bruto_1080p50_420"] = tasa(bruto1080, 3)
r["bpp_bruto_420"] = es(12, 0)
r["bpp_bruto_422_10"] = es(20, 0)

# --- ejemplos resueltos --------------------------------------------------
# 17.1 bits por píxel de una emisión de 8 Mb/s en 1080p50
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"ej1_{k}"] = v
# 17.2 retardo de un codificador con B y análisis anticipado
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"ej2_{k}"] = v
ej2_total = 3 / 50 + 40 / 50
r["ej2_total"] = con(1000 * ej2_total, "ms", 0)
r["ej2_cuadros"] = es(ej2_total * 50, 0)

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados" / "17_tasa_calidad.json").read_text())
C = L["curvas"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
r["lab_seg"] = con(L["segundos"], "s", 0)
r["lab_vmaf"] = L["vmaf"]
for cod, pts in C.items():
    for q, m in pts.items():
        r[f"lab_{cod}_{q}_tasa"] = tasa(m["bit_rate"], 2)
        r[f"lab_{cod}_{q}_psnr"] = con(m["psnr_y"], "dB", 1)
        r[f"lab_{cod}_{q}_ssim"] = es(m["ssim_y"], 3)


def curva(cod):
    pts = C[cod].values()
    return [p["bit_rate"] for p in pts], [p["psnr_y"] for p in pts]


h, x5, a1 = curva("h264"), curva("hevc"), curva("av1")
r["lab_bd_hevc"] = pc(K.bd_rate(h[0], h[1], x5[0], x5[1]), 0)
r["lab_bd_av1"] = pc(K.bd_rate(h[0], h[1], a1[0], a1[1]), 0)
r["lab_bd_hevc_abs"] = pc(-K.bd_rate(h[0], h[1], x5[0], x5[1]), 0)
r["lab_bd_av1_abs"] = pc(-K.bd_rate(h[0], h[1], a1[0], a1[1]), 0)
s = [p["ssim_y"] for p in C["h264"].values()]
r["lab_ssim_rango"] = f"{es(min(s), 3)} a {es(max(s), 3)}"
r["lab_h264_db_por_dup"] = con(
    (h[1][0] - h[1][-1]) / math.log2(h[0][0] / h[0][-1]), "dB", 1)
bruto720 = T.video_activo(1280, 720, 25, 8, "4:2:0")
bruto720_422 = T.video_activo(1280, 720, 25, 10, "4:2:2")
r["lab_bruto720"] = tasa(bruto720, 1)
r["lab_comp_h264_28"] = es(bruto720 / C["h264"]["28"]["bit_rate"], 0) + ":1"
r["lab_bpp_h264_28"] = es(K.bpp(C["h264"]["28"]["bit_rate"], 1280, 720, 25), 2)
it, gop = L["h264_intra_crf23"], C["h264"]["23"]
r["lab_intra_tasa"] = tasa(it["bit_rate"], 2)
r["lab_intra_psnr"] = con(it["psnr_y"], "dB", 1)
r["lab_intra_veces"] = es(it["bit_rate"] / gop["bit_rate"], 1)
for k in ("prores_hq", "dnxhr_hq"):
    m = L[k]
    r[f"lab_{k}_tasa"] = tasa(m["bit_rate"], 1)
    r[f"lab_{k}_psnr"] = con(m["psnr_y"], "dB", 1)
    r[f"lab_{k}_ssim"] = es(m["ssim_y"], 3)
    r[f"lab_{k}_comp"] = es(bruto720_422 / m["bit_rate"], 1) + ":1"
r["lab_bruto720_422"] = tasa(bruto720_422, 1)
r["lab_prores_vs_h264"] = es(L["prores_hq"]["bit_rate"] / C["h264"]["18"]["bit_rate"], 0)

# --- ejercicios ----------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e2"), ("p3", "e5"), ("p4", "e8")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 17.3 pasos de cuantificación
r["e3_razon_6"] = es(K.qstep(28) / K.qstep(22), 0)
r["e3_razon_12"] = es(K.qstep(34) / K.qstep(22), 0)
r["e3_qp_mitad"] = es(6, 0)
r["e3_var"] = es(4, 0)
r["e3_db"] = con(10 * math.log10(4), "dB", 2)
# 17.6 compactación de la energía (los bloques de bloques())
r["e6_suave_dc"] = es(cs[0, 0], 1)
r["e6_suave_media"] = es(suave.mean() - 128, 3)
r["e6_suave_10"] = pc(K.energia_acumulada(cs)[10], 1)
r["e6_ruido_10"] = pc(K.energia_acumulada(cr)[10], 1)
# 17.7 presets de libx264 con CRF 28
P = json.loads((REPO / "resultados" / "17_e7_preset.json").read_text())
for k, m in P.items():
    r[f"e7_{k}_tasa"] = tasa(m["bit_rate"], 2)
    r[f"e7_{k}_psnr"] = con(m["psnr_y"], "dB", 1)
r["e7_ahorro_vs"] = pc(1 - P["veryslow"]["bit_rate"] / P["medium"]["bit_rate"], 0)
r["e7_uf_veces"] = es(P["ultrafast"]["bit_rate"] / P["medium"]["bit_rate"], 1)
# 17.9 BD-rate con los cuatro puntos de más tasa (sin el extremo de baja tasa)
k4 = slice(0, 4)
r["e9_bd_hevc_4"] = pc(K.bd_rate(h[0][k4], h[1][k4], x5[0][k4], x5[1][k4]), 0)
r["e9_bd_av1_4"] = pc(K.bd_rate(h[0][k4], h[1][k4], a1[0][k4], a1[1][k4]), 0)
r["e9_ssim_bd_hevc"] = pc(K.bd_rate(h[0], s, x5[0], [p["ssim_y"] for p in C["hevc"].values()]), 0)
# 17.10 contribución: flujos 1080p50 4:2:2 10 bits en 10 Gb/s, al 90 %
act = T.video_activo(1920, 1080, 50, 10, "4:2:2")
r["e10_activo"] = tasa(act, 3)
r["e10_sin"] = es(math.floor(0.9 * 10e9 / act), 0)
r["e10_xs"] = es(math.floor(0.9 * 10e9 / (act / 10)), 0)
r["e10_xs_tasa"] = tasa(act / 10, 1)
r["e10_hevc"] = es(math.floor(0.9 * 10e9 / 50e6), 0)
r["e10_linea"] = con(1e6 / (1125 * 50), "µs", 2)
r["e10_cuadro"] = con(1000 / 50, "ms", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
