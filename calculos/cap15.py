"""Capítulo 15 — cifras de «Audio sobre IP».

Cuentas con libro_av.aoip y libro_av.ptp (parámetros de AES67-2023, ST 2110-10:2022, ST 2110-30:2025 y
ST 2059-2:2021, en investigacion/fuentes-verificadas.md), resultados del laboratorio
(resultados/15_ptp_aoip.json y, si existe, 15_rtp_local.json) y soluciones de ejercicios/cap15.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap15 as E  # noqa: E402
from libro_av import aoip as A  # noqa: E402
from libro_av import ptp as P  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}
MS = 1e-3

# --- el paquete ------------------------------------------------------------
r["muestras_1ms"] = es(A.muestras_paquete(48_000, MS), 0)
r["muestras_125"] = es(A.muestras_paquete(48_000, 125e-6), 0)
r["carga_2"] = con(A.carga(48_000, MS, 2), "B", 0)
r["carga_8"] = con(A.carga(48_000, MS, 8), "B", 0)
r["udp_2"] = con(A.udp(48_000, MS, 2), "B", 0)
r["udp_8"] = con(A.udp(48_000, MS, 8), "B", 0)
r["trama_2"] = con(A.trama(48_000, MS, 2), "B", 0)
r["cable_2"] = con(A.trama(48_000, MS, 2, cable=True), "B", 0)
r["cab_total"] = con(A.RTP + A.UDP + A.IPV4 + A.ETH + A.CABLE, "B", 0)
r["tasa_2"] = tasa(A.tasa_flujo(48_000, MS, 2), 3)
r["tasa_8"] = tasa(A.tasa_flujo(48_000, MS, 8), 3)
r["tasa_1"] = tasa(A.tasa_flujo(48_000, MS, 1), 3)
r["pcm_2"] = tasa(T.pcm(48_000, 24, 2), 3)
r["ef_1"] = pc(A.eficiencia(48_000, MS, 1), 0)
r["ef_2"] = pc(A.eficiencia(48_000, MS, 2), 0)
r["ef_8"] = pc(A.eficiencia(48_000, MS, 8), 0)
r["ef_8_125"] = pc(A.eficiencia(48_000, 125e-6, 8), 0)
r["ef_64_125"] = pc(A.eficiencia(48_000, 125e-6, 64), 0)
r["tasa_8_125"] = tasa(A.tasa_flujo(48_000, 125e-6, 8), 2)
r["tasa_64_125"] = tasa(A.tasa_flujo(48_000, 125e-6, 64), 2)
r["udp_64_125"] = con(A.udp(48_000, 125e-6, 64), "B", 0)
r["max_1ms"] = es(A.max_canales(48_000, MS), 0)
r["max_125"] = es(A.max_canales(48_000, 125e-6), 0)
r["pps_125"] = es(A.paquetes_s(125e-6), 0)
r["ts_vuelta_h"] = con(2 ** 32 / 48_000 / 3600, "h", 1)
r["mac_ej"] = A.multicast_mac("239.69.1.15")
r["mac_grupos"] = es(2 ** 5, 0)

# --- canales en un enlace de 1 Gb/s (ejemplo 15.1) ---------------------------
f8 = A.flujos_en_enlace(1e9, 48_000, MS, 8)
f64 = A.flujos_en_enlace(1e9, 48_000, 125e-6, 64)
r["ej1_flujos_8"] = es(f8, 0)
r["ej1_canales_8"] = es(8 * f8, 0)
r["ej1_flujos_64"] = es(f64, 0)
r["ej1_canales_64"] = es(64 * f64, 0)
r["ej1_canales_sin"] = es(math.floor(0.75 * 1e9 / T.pcm(48_000, 24, 1)), 0)
f1 = A.flujos_en_enlace(1e9, 48_000, 125e-6, 1)
r["ej1_canales_1_125"] = es(f1, 0)

# --- PTP ---------------------------------------------------------------
r["sync_s"] = con(P.intervalo(-3), "s", 3)
r["sync_hz"] = con(1 / P.intervalo(-3), "mensajes/s", 0)
r["muestra_us"] = con(1e6 / 48_000, "µs", 2)
r["muestra_96_us"] = con(1e6 / 96_000, "µs", 2)
r["deriva_sync"] = con(20e-6 * P.intervalo(-3) * 1e6, "µs", 1)
r["deriva_5ppm_s"] = con(5e-6 * 1e6, "µs", 0)
r["trama_1g_us"] = con(P.tiempo_trama(1518, 1e9) * 1e6, "µs", 1)
r["trama_10g_us"] = con(P.tiempo_trama(1518, 10e9) * 1e6, "µs", 2)
r["asim_fibra_us"] = con(P.error_asimetria(100 / 2e8, 0) * 1e6, "µs", 2)
r["luz_fibra"] = con(1e9 / 2e8, "ns/m", 0)
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"ej2_{k}"] = v

# --- latencia --------------------------------------------------------------
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"ej3_{k}"] = v
r["guia_3ms"] = es(0.003 * 48_000, 0)
r["cm_por_ms"] = con(343 * 1e-3 * 100, "cm", 1)
r["dos_tramas_us"] = con(2 * P.tiempo_trama(1518, 1e9) * 1e6, "µs", 1)
d2 = E.LIBRO["p2"]
r["ej2_ida"] = con((d2["t2"] - d2["t1"]) * 1e6, "µs", 1)
r["ej2_vuelta"] = con((d2["t4"] - d2["t3"]) * 1e6, "µs", 1)

# --- laboratorio -------------------------------------------------------------
L = json.loads((REPO / "resultados" / "15_ptp_aoip.json").read_text())
r["lab_numpy"] = L["numpy"]
r["lab_seg"] = con(L["segundos"], "s", 0)
for k in ("A1", "A2", "A3", "A4"):
    d = L["ptp"][k]
    for m in ("rms", "p99", "max"):
        v = d[f"{m}_s"]
        r[f"lab_{k}_{m}"] = con(v * 1e9, "ns", 0) if v < 1e-6 else con(v * 1e6, "µs", 1)
    r[f"lab_{k}_muestras"] = es(d["p99_s"] * 48_000, 3)
r["lab_A4_media"] = con(L["ptp"]["A4"]["media_s"] * 1e6, "µs", 2)
r["lab_mejora_tc"] = es(L["ptp"]["A2"]["rms_s"] / L["ptp"]["A3"]["rms_s"], 0)
for k in ("rapido", "lento"):
    d = L["ptp"]["servo_" + k]
    r[f"lab_servo_{k}_rms"] = con(d["rms_s"] * 1e6, "µs", 1)
    r[f"lab_servo_{k}_p99"] = con(d["p99_s"] * 1e6, "µs", 1)
B = L["rtp"]
r["lab_rtp_bytes"] = con(B["bytes_rtp"], "B", 0)
r["lab_rtp_ok"] = "sí" if B["muestras_ok"] else "no"
loc = REPO / "resultados" / "15_rtp_local.json"
if loc.exists():
    C = json.loads(loc.read_text())
    r["loc_jitter"] = con(C["jitter_rfc3550_us"], "µs", 1)
    r["loc_p99"] = con(C["desvio_p99_us"] / 1000, "ms", 2)
    r["loc_max"] = con(C["desvio_max_us"] / 1000, "ms", 1)
    r["loc_tarde"] = es(C["llegan_tarde_3ms"], 0)
    r["loc_perdidos"] = es(C["perdidos"], 0)
    r["loc_n"] = es(C["paquetes_enviados"], 0)
    r["loc_carga"] = es(C["carga_media_1min"], 1)

# --- ejercicios ---------------------------------------------------------------
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"e5_{k}"] = v
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"e6_{k}"] = v
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"e7_{k}"] = v
# 15.1: tamaño de paquete L16 frente a L24, 2 canales, 1 ms
r["e1_l16"] = con(A.carga(48_000, MS, 2, 16), "B", 0)
r["e1_l24"] = con(A.carga(48_000, MS, 2, 24), "B", 0)
r["e1_tasa_l16"] = tasa(A.tasa_flujo(48_000, MS, 2, 16), 3)
# 15.2: muestras y paquetes por segundo a 96 kHz y 125 us
r["e2_muestras"] = es(A.muestras_paquete(96_000, 125e-6), 0)
r["e2_carga"] = con(A.carga(96_000, 125e-6, 8), "B", 0)
r["e2_udp"] = con(A.udp(96_000, 125e-6, 8), "B", 0)
r["e2_tasa"] = tasa(A.tasa_flujo(96_000, 125e-6, 8), 2)
# 15.3: MAC de 239.1.2.3 y de 224.129.2.3 (misma MAC)
r["e3_mac_a"] = A.multicast_mac("239.1.2.3")
r["e3_mac_b"] = A.multicast_mac("224.129.2.3")
# 15.4: deriva de un oscilador de 50 ppm sin corrección
r["e4_por_sync"] = con(50e-6 * 0.125 * 1e6, "µs", 2)
r["e4_hora"] = con(50e-6 * 3600, "s", 2)
r["e4_muestras_hora"] = es(50e-6 * 3600 * 48_000, 0)
# 15.9: estudio de radio: 40 micros + 16 retornos; 8 canales por flujo; enlaces
ch = 40 + 16
fl = math.ceil(ch / 8)
r["e9_flujos"] = es(fl, 0)
r["e9_tasa"] = tasa(fl * A.tasa_flujo(48_000, MS, 8), 1)
r["e9_red2"] = tasa(2 * fl * A.tasa_flujo(48_000, MS, 8), 1)
r["e9_uso"] = pc(fl * A.tasa_flujo(48_000, MS, 8) / 1e9, 1)
# 15.11: MADI frente a AES67 para 64 canales
r["e11_madi"] = tasa(T.MADI_LINEA, 0)
r["e11_aes67"] = tasa(8 * A.tasa_flujo(48_000, MS, 8), 1)
r["e11_c"] = tasa(A.tasa_flujo(48_000, 125e-6, 64), 1)
# 15.12: asimetría de 40 m de fibra de más en un sentido
r["e12_asim"] = con(P.error_asimetria(40 / 2e8, 0) * 1e9, "ns", 0)
r["e12_metros_1us"] = con(2 * 1e-6 * 2e8, "m", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
