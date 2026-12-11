"""Capítulo 14 — cifras de «Interfaces clásicas y sincronismo».

Cuentas con libro_av.tasas y libro_av.codigo_tiempo (parámetros de AES3, AES10, SMPTE ST 274, ST 292-1,
ST 424, ST 2081-1, ST 2082-1, ST 299-1 y ST 12-1, en investigacion/fuentes-verificadas.md), resultados del
laboratorio (resultados/14_ltc.json) y soluciones de ejercicios/cap14.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap14 as E  # noqa: E402
from libro_av import codigo_tiempo as C  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- AES3 y MADI -----------------------------------------------------------
r["aes3_48"] = tasa(T.aes3(48_000), 3)
r["aes3_96"] = tasa(T.aes3(96_000), 3)
r["aes3_simbolos"] = con(2 * T.aes3(48_000) / 1e6, "Mbaudios", 3)
r["aes3_celda_ns"] = con(1e9 / (2 * T.aes3(48_000)), "ns", 1)
r["aes3_bloque_ms"] = con(192 / 48_000 * 1000, "ms", 0)
r["aes3_cs_bytes"] = es(192 // 8, 0)
r["madi_util"] = tasa(T.madi(48_000, 64), 3)
r["madi_linea"] = tasa(T.MADI_LINEA, 0)
r["madi_datos"] = tasa(T.MADI_LINEA * 4 / 5, 0)
r["madi_uso"] = pc(T.madi(48_000, 64) / (T.MADI_LINEA * 4 / 5), 1)

# --- SDI -------------------------------------------------------------------
s = E.SDI
r["sdi_hd"] = tasa(s["HD-SDI"], 3)
r["sdi_3g"] = tasa(s["3G-SDI"], 2)
r["sdi_6g"] = tasa(s["6G-SDI"], 2)
r["sdi_12g"] = tasa(s["12G-SDI"], 2)
r["sdi_hd_1001"] = tasa(s["HD-SDI"] / 1.001, 4)
r["sdi_3g_1001"] = tasa(s["3G-SDI"] / 1.001, 3)
r["sdi_sd"] = tasa(270e6, 0)
r["sdi_24p"] = tasa(T.sdi_trama(2750, 1125, 24), 3)
r["uhd60"] = tasa(4 * T.sdi_trama(2200, 1125, 60), 2)
emb = T.pcm(48_000, 24, 16)
r["emb_16"] = tasa(emb, 1)
r["emb_frac_hd"] = pc(emb / s["HD-SDI"], 1)
r["borrado_h_hd"] = es(2640 - 1920, 0)
r["borrado_h_us"] = con((2640 - 1920) / 74.25e6 * 1e6, "µs", 2)
r["linea_hz_p50"] = con(1125 * 50 / 1000, "kHz", 2)
r["linea_us_p50"] = con(1e6 / (1125 * 50), "µs", 2)

# --- HDMI --------------------------------------------------------------------
r["hdmi_4k60"] = tasa(T.video_activo(3840, 2160, 60, 10, "4:4:4"), 1)
r["hdmi_8k60"] = tasa(T.video_activo(7680, 4320, 60, 10, "4:4:4"), 1)

# --- código de tiempo --------------------------------------------------------
r["ltc_25_bps"] = con(80 * 25, "b/s", 0)
r["ltc_30_bps"] = con(80 * 30, "b/s", 0)
r["ltc_muestras_bit"] = es(48_000 / (80 * 25), 0)
r["ltc_medio_us"] = con(1e6 / (80 * 25) / 2, "µs", 0)
r["ltc_f1"] = con(80 * 25 / 2, "Hz", 0)
r["ltc_f2"] = con(80 * 25, "Hz", 0)
r["df_hora"] = es(2 * (60 - 6), 0)
r["df_dia_ndf"] = con(C.deriva(24), "s", 1)
real10 = 600 * Fraction(30000, 1001)
r["df_residuo_dia"] = con(float((real10 - 17982) * 144 / Fraction(30000, 1001)), "s", 3)
r["df_10min"] = es(17982, 0)
r["muestras_linea_s"] = es(2640 * 25, 0)
r["apc_decimal"] = es(48_000 / 29.97, 4)
r["ej2_minutos"] = es(83, 0)
r["ej2_con_salto"] = es(83 - 83 // 10, 0)
r["ej2_omitidos"] = es(2 * (83 - 83 // 10), 0)

# --- sincronismo -------------------------------------------------------------
r["wc_periodo"] = con(1e6 / 48_000, "µs", 2)
r["dars_hora"] = con(1e-6 * 3600 * 1000, "ms", 1)
r["dars_muestras"] = es(1e-6 * 3600 * 48_000, 0)
r["dars_2ppm_s"] = con(2e-6 * 1e6, "µs", 0)
for fps, k in (("25", "25"), ("29,97", "2997"), ("59,94", "5994"), ("23,976", "23976")):
    q = Fraction(48_000) / E.FPS[fps]
    r[f"apc_{k}"] = es(float(q), 1 if q.denominator > 1 else 0)
    r[f"apc_{k}_seq"] = es(q.denominator, 0)
    r[f"apc_{k}_n"] = es(q.numerator, 0)
# cable coaxial de 100 m con velocidad 0,8c (supuesto del ejemplo)
retardo = 100 / (0.8 * 3e8)
r["coax_ns"] = con(retardo * 1e9, "ns", 0)
r["coax_muestras"] = es(retardo * 148.5e6, 0)
r["coax_linea"] = pc(retardo / (1 / (1125 * 50)), 1)

# --- ejemplos y ejercicios paramétricos --------------------------------------
for eid, ej in (("p1", "ej2"), ("p2", "ej1"), ("p3", "ej3")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
for eid, ej in (("p1", "e5"), ("p2", "e6"), ("p3", "e7")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v

# --- laboratorio ------------------------------------------------------------
L = json.loads((REPO / "resultados" / "14_ltc.json").read_text())
r["lab_numpy"] = L["numpy"]
r["lab_palabras"] = es(L["palabras"], 0)
r["lab_seg"] = con(L["palabras"] / 25, "s", 0)
r["lab_suav"] = es(L["suavizado_muestras"], 0)
for k in ("ruido", "ruido_filtrado"):
    for snr, d in L[k].items():
        kk = snr.replace("-", "m")
        r[f"lab_{k}_{kk}"] = pc(d["fraccion"], 0)
        r[f"lab_{k}_{kk}_falsas"] = es(d["falsas"], 0)
r["lab_vel_ok"] = "todas" if all(d["fraccion"] == 1 for d in L["velocidad"].values()) else "no todas"
r["lab_df_antes"] = L["drop_frame"]["leidas"][9]
r["lab_df_despues"] = L["drop_frame"]["leidas"][10]
r["lab_df_bien"] = es(L["drop_frame"]["bien"], 0)
r["lab_ganancia_db"] = con(10 * __import__("math").log10(L["suavizado_muestras"]), "dB", 1)

# 14.8: longitud del filtro (3, 6, 12 y 24 muestras) a 6 y 3 dB
for k, res in list(L["suavizados"].items()) + [(str(L["suavizado_muestras"]), L["ruido_filtrado"]), ("0", L["ruido"])]:
    for snr in ("6", "3"):
        r[f"e8_{k}_{snr}"] = pc(res[snr]["fraccion"], 0)
        r[f"e8_{k}_{snr}_f"] = es(res[snr]["falsas"], 0)

# --- ejercicios con datos fijos ----------------------------------------------
r["e1_aes3_441"] = tasa(T.aes3(44_100), 4)
r["e1_aes3_192"] = tasa(T.aes3(192_000), 3)
r["e1_simb_192"] = con(2 * T.aes3(192_000) / 1e6, "Mbaudios", 3)
r["e3_ltc_2997_bps"] = con(80 * 30 / 1.001, "b/s", 1)
r["e3_muestras_bit_2997"] = es(48_000 / (80 * 30 / 1.001), 2)
r["e4_linea_74"] = es(2640, 0)
r["e8_sd"] = tasa(270e6, 0)
r["e10_uhd_3g"] = es(4, 0)
r["e11_p_dia"] = con(5e-6 * 86400, "s", 2)
r["e11_cuadros_dia"] = es(5e-6 * 86400 * 25, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
