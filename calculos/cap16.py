"""Capítulo 16 — cifras de «Vídeo sobre IP».

Cuentas con libro_av.videoip y libro_av.arq (parámetros de ST 2110-10, -20 y -21:2022 y ST 2022-6:2012,
en investigacion/fuentes-verificadas.md), resultados del laboratorio (resultados/16_arq.json y, si existe,
16_srt_real.json) y soluciones de ejercicios/cap16.py. Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap16 as E  # noqa: E402
from libro_av import arq as Q  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av import videoip as V  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- ST 2110-20 ---------------------------------------------------------------
n, srd = V.paquetes_cuadro(1920, 1080)
r["linea_1080"] = con(V.octetos_linea(1920), "B", 0)
r["pix_paquete"] = es(V.BPM // 5 * 2, 0)
r["paq_1080"] = es(n, 0)
r["srd_1080"] = es(srd, 0)
r["cab_paq"] = con(V.RTP + V.EXT_SEQ + V.SRD + V.UDP + V.IPV4 + V.ETH + V.CABLE, "B", 0)
act = T.video_activo(1920, 1080, 50, 10)
ip = V.tasa(1920, 1080, 50)
r["act_1080p50"] = tasa(act, 3)
r["ip_1080p50"] = tasa(ip, 3)
r["sobre_1080p50"] = pc(ip / act - 1, 1)
r["sdi_3g"] = tasa(T.sdi_trama(2640, 1125, 50), 2)
r["ahorro_sdi"] = pc(1 - ip / T.sdi_trama(2640, 1125, 50), 0)
r["ip_1080i50"] = tasa(V.tasa(1920, 1080, 25), 3)
uhd = V.tasa(3840, 2160, 50)
r["ip_2160p50"] = tasa(uhd, 2)
r["f_10g"] = es(V.flujos(10e9, ip), 0)
r["f_25g"] = es(V.flujos(25e9, ip), 0)
r["f_100g"] = es(V.flujos(100e9, ip), 0)
r["f_uhd_25g"] = es(V.flujos(25e9, uhd), 0)
r["f_uhd_100g"] = es(V.flujos(100e9, uhd), 0)
r["s2022_6"] = tasa(V.tasa_2022_6(T.sdi_trama(2640, 1125, 50)), 3)
r["s2022_6_extra"] = pc(V.tasa_2022_6(T.sdi_trama(2640, 1125, 50)) / ip - 1, 0)
r["rtp_90k_cuadro"] = es(90_000 / 50, 0)
r["paq_s"] = es(n * 50, 0)
r["vuelta_seq_s"] = con(65536 / (n * 50), "s", 2)
r["fibra_us_km"] = con(1e3 / 2e8 * 1e6, "µs/km", 0)
r["e4_3rtt"] = con(3 * 150, "ms", 0)
r["e4_4rtt"] = con(4 * 150, "ms", 0)
r["e8_40"] = con(4 * 40, "ms", 0)
r["e8_100"] = con(4 * 100, "ms", 0)

# --- ST 2110-21 ---------------------------------------------------------------
r["trs"] = con(V.trs(50, n) * 1e6, "µs", 3)
r["tdrain"] = con(V.tdrain(50, n) * 1e6, "µs", 3)
r["tro"] = con(V.tro_defecto(50) * 1e6, "µs", 0)
r["tro_lineas"] = es(43, 0)
r["cmax_n"] = es(V.cmax("N", 50, n), 0)
r["cmax_nl"] = es(V.cmax("NL", 50, n), 0)
r["cmax_w"] = es(V.cmax("W", 50, n), 0)
r["vrx_n"] = es(V.vrx_full("N", 50, n), 0)
r["vrx_w"] = es(V.vrx_full("W", 50, n), 0)
r["vrx_w_frac"] = pc(V.vrx_full("W", 50, n) / n, 0)
r["pico_n"] = tasa(V.tasa_pico(ip), 3)
r["ractive"] = pc(V.RACTIVE, 1)
r["paq_ser_10g"] = con((1260 + 66 + 20) * 8 / 10e9 * 1e9, "ns", 0)
r["rafaga_w_us"] = con(V.cmax("W", 50, n) * (1260 + 66 + 20) * 8 / 10e9 * 1e6, "µs", 1)

# --- ST 2110-22 (JPEG XS, supuesto de 10:1) ---------------------------------------
r["xs_10"] = tasa(act / 10, 0)
r["xs_flujos_10g"] = es(int(0.9 * 10e9 // (act / 10 * 1.05)), 0)

# --- ARQ y SRT ---------------------------------------------------------------
r["srt_defecto"] = con(120, "ms", 0)
for p, m in ((0.05, 1), (0.05, 2), (0.05, 4), (0.1, 4), (0.2, 4)):
    r[f"aprox_{int(p * 100)}_{m}"] = pc(Q.perdida_residual(p, m * 0.04, 0.04), 3)
r["k_4"] = es(Q.oportunidades(0.16, 0.04), 0)
r["k_1"] = es(Q.oportunidades(0.04, 0.04), 0)
A = json.loads((REPO / "resultados" / "16_arq.json").read_text())
r["lab_numpy"] = A["numpy"]
r["lab_rtt"] = con(A["rtt_s"] * 1000, "ms", 0)
for k, v in A["arq"].items():
    p, m = k.split("_")
    kk = f"{int(round(float(p) * 100))}_{m}"
    r[f"sim_{kk}"] = pc(v["residual"], 2 if v["residual"] >= 1e-3 else 3)
    r[f"sim_{kk}_reenv"] = pc(v["reenvios_por_paquete"], 1)
    r[f"sim_{kk}_max"] = con(v["retardo_max_s"] * 1000, "ms", 0)
real = REPO / "resultados" / "16_srt_real.json"
if real.exists():
    B = json.loads(real.read_text())
    r["real_ffmpeg"] = B["ffmpeg"].split()[2].split("-")[0]
    r["real_libsrt"] = B["libsrt"].replace("libsrt-gnutls.so.", "")
    r["real_seg"] = con(B["segundos"], "s", 0)
    r["real_resolucion"] = pc(1 / B["pruebas"]["0.05_4"]["originales"], 2)
    for k, v in B["pruebas"].items():
        p, m = k.split("_")
        kk = f"{int(round(float(p) * 100))}_{m}"
        r[f"real_{kk}"] = pc(v["residual"], 2)
        r[f"real_{kk}_reenv"] = pc(v["reenvios_por_paquete"], 1)
        r[f"real_{kk}_nak"] = es(v["nak"], 0)
        r[f"real_{kk}_n"] = es(v["originales"], 0)
        r[f"real_{kk}_p99"] = con(v["retardo_p99_s"] * 1000, "ms", 0)

# --- ejemplos y ejercicios ----------------------------------------------------------
for eid, ej in (("p1", "e5"), ("p2", "e6"), ("p3", "e7")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"ej3_{k}"] = v
# 16.1: 1080p50 en 4:2:2 de 8 y de 12 bits
r["e1_l8"] = con(V.octetos_linea(1920, "4:2:2", 8), "B", 0)
r["e1_l12"] = con(V.octetos_linea(1920, "4:2:2", 12), "B", 0)
r["e1_t8"] = tasa(V.tasa(1920, 1080, 50, "4:2:2", 8), 3)
r["e1_t12"] = tasa(V.tasa(1920, 1080, 50, "4:2:2", 12), 3)
# 16.2: ST 2022-6 frente a ST 2110-20 para 1080i50
r["e2_2022"] = tasa(V.tasa_2022_6(T.sdi_trama(2640, 1125, 25)), 3)
r["e2_2110"] = tasa(V.tasa(1920, 1080, 25), 3)
# 16.4: oportunidades con RTT de 150 ms y latencia de 120 ms (por defecto)
r["e4_k"] = es(Q.oportunidades(0.12, 0.15), 0)
r["e4_k2"] = es(Q.oportunidades(0.12, 0.02), 0)
# 16.9: estudio UHD con 8 cámaras + 4 salidas; dos redes
fl = 12
r["e9_total"] = tasa(fl * uhd, 1)
r["e9_100g"] = es(-(-fl // V.flujos(100e9, uhd)), 0)
r["e9_25g_por"] = es(V.flujos(25e9, uhd), 0)
# 16.11: contribución: 1080p50 JPEG XS 10:1 frente a H.264 a 20 Mb/s por internet (supuestos)
r["e11_xs"] = tasa(act / 10, 0)
r["e11_veces"] = es(act / 10 / 20e6, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
