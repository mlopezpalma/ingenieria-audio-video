"""Capítulo 1 — cifras de «La cadena audiovisual».

Cuentas cerradas con libro_av.tasas (parámetros de las normas, en investigacion/fuentes-verificadas.md),
resultados del laboratorio (resultados/01_cadena.json y 01_e7_crf.json, que escriben laboratorios/01_*.py)
y soluciones de la versión impresa de los ejercicios paramétricos (ejercicios/cap01.py).
Imprime un único JSON {clave: texto ya formateado, con coma decimal y unidad}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap01 as E  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- audio ---------------------------------------------------------------
pcm2 = T.pcm(48_000, 24, 2)
r["pcm_estereo"] = tasa(pcm2, 3)
r["pcm_hora"] = bytes_(T.almacenamiento(pcm2, 3600), 2)
r["aes3_48"] = tasa(T.aes3(48_000), 3)
r["aes3_util"] = pc(24 / 32, 0)
r["madi_util"] = tasa(T.madi(48_000, 64), 3)
r["madi_linea"] = tasa(T.MADI_LINEA, 0)

# --- vídeo ---------------------------------------------------------------
act = T.video_activo(1920, 1080, 50, 10, "4:2:2")
sdi3g = T.sdi_trama(2640, 1125, 50)
sdi_hd = T.sdi_trama(2640, 1125, 25)          # 1080i a 50 campos/s
uhd = T.video_activo(3840, 2160, 50, 10, "4:2:2")
r["v_activo"] = tasa(act, 3)
r["sdi_3g"] = tasa(sdi3g, 2)
r["sdi_hd"] = tasa(sdi_hd, 3)
r["sdi_12g"] = tasa(4 * sdi3g, 2)
r["borrado"] = pc(1 - act / sdi3g, 0)
r["uhd_activo"] = tasa(uhd, 2)
r["reloj_p50"] = con(2640 * 1125 * 50 / 1e6, "MHz", 1)
r["reloj_i25"] = con(2640 * 1125 * 25 / 1e6, "MHz", 2)
r["hora_activo"] = bytes_(T.almacenamiento(act, 3600), 0)
r["video_audio"] = es(act / pcm2, 0)
r["cuadro_50"] = con(1000 * T.periodo_cuadro(50), "ms", 0)
r["cuadro_5994"] = con(1000 * T.periodo_cuadro(60 / 1.001), "ms", 2)

# --- ejemplo 1.1: 1080p50 frente a HD-SDI ------------------------------------
r["ej1_veces"] = es(sdi3g / sdi_hd, 0)
r["ej1_falta_activo"] = pc(act / sdi_hd - 1, 0)
r["gib_dif"] = pc(2 ** 30 / 1e9 - 1, 0)
r["tib_dif"] = pc(2 ** 40 / 1e12 - 1, 0)

# --- ejemplo 1.2: una hora de cada eslabón ---------------------------------
prores50 = E.PRORES_HQ_1080[50]
r["prores_50p"] = tasa(prores50, 0)
r["prores_25p"] = tasa(E.PRORES_HQ_1080[25], 0)
r["hora_prores"] = bytes_(T.almacenamiento(prores50, 3600), 0)

# --- ejemplo 1.3: búferes de audio y distancia equivalente ------------------
lat = 3 * T.latencia_bufer(128, 48_000)
r["bufer_128"] = con(1000 * T.latencia_bufer(128, 48_000), "ms", 2)
r["bufer_3"] = con(1000 * lat, "ms", 0)
r["bufer_metros"] = con(343 * lat, "m", 1)

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados" / "01_cadena.json").read_text())
m, p, h = L["master"], L["prores_hq"], L["h264"]
v210_teo = T.v210_bytes_cuadro(1920, 1080) * 8 * 50
r["lab_seg"] = con(L["segundos"], "s", 0)
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
r["lab_master_tasa"] = tasa(m["video"]["bit_rate"], 3)
r["lab_v210_teo"] = tasa(v210_teo, 3)
r["lab_v210_extra"] = pc(T.v210_bytes_cuadro(1920, 1080) / (1920 * 1080 * 2.5) - 1, 1)
r["lab_master_bytes"] = bytes_(m["bytes"], 2)
r["lab_prores_tasa"] = tasa(p["video"]["bit_rate"], 1)
r["lab_prores_vs_apple"] = pc(p["video"]["bit_rate"] / prores50 - 1, 0)
r["lab_prores_bytes"] = bytes_(p["bytes"], 0)
r["lab_h264_tasa"] = tasa(h["video"]["bit_rate"], 2)
r["lab_h264_bytes"] = bytes_(h["bytes"], 1)
r["lab_aac_tasa"] = tasa(h["audio"]["bit_rate"], 1)
r["lab_comp_prores"] = es(T.compresion(act, p["video"]["bit_rate"]), 1) + ":1"
r["lab_comp_h264"] = es(T.compresion(act, h["video"]["bit_rate"]), 0) + ":1"
r["lab_psnr_prores"] = con(L["psnr_prores"]["y"], "dB", 1)
r["lab_psnr_h264"] = con(L["psnr_h264"]["y"], "dB", 1)

# --- ejercicios con datos fijos (los paramétricos salen de ejercicios/cap01.py)
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e8"), ("p4", "e9")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 1.2: AES3 a 96 kHz y a 44,1 kHz
r["e2_aes3_96"] = tasa(T.aes3(96_000), 3)
r["e2_audio_96"] = tasa(T.pcm(96_000, 24, 2), 3)
r["e2_aes3_441"] = tasa(T.aes3(44_100), 4)
# 1.3: duración de una línea y de una muestra
r["e3_linea_i25"] = con(1e6 / (1125 * 25), "µs", 2)
r["e3_linea_p50"] = con(1e6 / (1125 * 50), "µs", 2)
r["e3_muestra_74"] = con(1e9 / 74.25e6, "ns", 2)
r["e3_muestra_148"] = con(1e9 / 148.5e6, "ns", 2)
r["e3_activa_p50"] = con(1e6 * 1920 / 148.5e6, "µs", 2)
# 1.6: 1080p25 en HD-SDI (misma trama que 1080i25) y 1080p50
r["e6_p25"] = tasa(T.sdi_trama(2640, 1125, 25), 3)
r["e6_activo_p25"] = tasa(T.video_activo(1920, 1080, 25, 10, "4:2:2"), 3)
r["e6_p30"] = tasa(T.sdi_trama(2200, 1125, 30), 3)
# 1.7: CRF 18, 23 y 28
C = json.loads((REPO / "resultados" / "01_e7_crf.json").read_text())
for crf, d in C.items():
    r[f"e7_tasa_{crf}"] = tasa(d["bit_rate"], 2)
    r[f"e7_psnr_{crf}"] = con(d["psnr"]["y"], "dB", 1)
r["e7_veces"] = es(C["18"]["bit_rate"] / C["28"]["bit_rate"], 0)
r["e7_db"] = con(C["18"]["psnr"]["y"] - C["28"]["psnr"]["y"], "dB", 1)
# 1.10: horas de cada eslabón en 1 TB
for k, b in (("activo", act), ("prores", p["video"]["bit_rate"]), ("h264", h["video"]["bit_rate"])):
    r[f"e10_{k}"] = con(1e12 * 8 / b / 3600, "h", 2 if b > 1e9 else 1)
# 1.11: estudio UHD con 6 cámaras sobre 12G-SDI o ST 2110-20 (supuestos del enunciado)
cab = 12 + 8 + 20 + 18 + 8          # RTP + UDP + IPv4 + Ethernet con FCS + cabecera de carga útil
ip = uhd * (1200 + cab) / 1200
r["e11_cabeceras"] = con(cab, "bytes", 0)
r["e11_sobrecarga"] = pc(cab / 1200, 1)
r["e11_flujo_ip"] = tasa(ip, 2)
r["e11_total"] = tasa(6 * ip, 1)
r["e11_por_25"] = es(math.floor(0.9 * 25e9 / ip), 0)
r["e11_enlaces_25"] = es(math.ceil(6 / math.floor(0.9 * 25e9 / ip)), 0)
r["e11_por_100"] = es(math.floor(0.9 * 100e9 / ip), 0)
# 1.12: audio y vídeo en 1 Gb/s
r["e12_estereo_1g"] = es(math.floor(1e9 / pcm2), 0)
r["e12_canales_1g"] = es(math.floor(1e9 / T.pcm(48_000, 24, 1)), 0)
r["e12_video_10g"] = es(math.floor(10e9 / act), 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
