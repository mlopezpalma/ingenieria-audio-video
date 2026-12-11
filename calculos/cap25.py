"""Capítulo 25 — cifras de «Streaming».

Cuentas con libro_av.streaming; medidas del laboratorio
(resultados/25_escalera_hls.json, de laboratorios/25_escalera_hls.py);
simulación ABR sobre los segmentos medidos y una traza de red
SINTÉTICA con semilla fija; soluciones de ejercicios/cap25.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap25 as E  # noqa: E402
from libro_av import streaming as S  # noqa: E402
from libro_av.formato import bytes_, con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}


def tz(bps: float) -> str:
    """Tasa con 0 decimales en kb/s y 2 en Mb/s."""
    return tasa(bps, 0 if bps < 1e6 else 2)

# --- teoría: escalera de Apple ---------------------------------------------
apple = [k * 1000 for _, _, k in S.ESCALERA_APPLE]
r["apple_suma"] = tasa(sum(apple), 1)
r["apple_min"] = tasa(apple[0], 0)
r["apple_max"] = tasa(apple[-1], 1)
r["apple_razon"] = es(apple[-1] / apple[0], 0)

# --- ejemplo 25.1: latencia con segmentos de 6 s y con partes -------------
l6 = S.latencia_segmentos(6, 3, 1.0, 0.3)
l2 = S.latencia_segmentos(2, 3, 1.0, 0.3)
ll = S.latencia_partes(1 / 3, 3, 1.0, 0.3)
r["ej1_6s"] = con(l6, "s", 1)
r["ej1_seg_6s"] = con(6 * 4, "s", 0)
r["ej1_frac_6s"] = pc(24 / l6, 0)
r["ej1_2s"] = con(l2, "s", 1)
r["ej1_ll"] = con(ll, "s", 2)
r["ej1_veces"] = es(l6 / ll, 0)

# --- ejemplo 25.2: una CDN para un millón de espectadores ----------------
tot, org = S.trafico_cdn(1_000_000, 4.5e6, 0.98)
r["ej2_salida"] = con(tot / 1e12, "Tb/s", 1)
r["ej2_origen"] = tasa(org, 0)
r["ej2_peticiones"] = es(S.peticiones_por_s(1_000_000, 6), 0)
r["ej2_pet_ll"] = es(S.peticiones_por_s(1_000_000, 1 / 3), 0)
r["ej2_hora"] = con(tot * 3600 / 8 / 1e15, "PB", 2)

# --- ejemplo 25.3: el búfer como un depósito -------------------------------
r["ej3_ritmo"] = con(1 - 2e6 / 3e6, "s/s", 2)
r["ej3_paron"] = con(12 / (1 - 2e6 / 3e6), "s", 0)
r["arm_5_1"] = tasa(2 / (1 / 5e6 + 1 / 1e6), 2)
r["ari_5_1"] = tasa((5e6 + 1e6) / 2, 0)

# --- ejemplo 25.4: almacenamiento de la escalera completa -----------------
r["ej4_titulo"] = bytes_(sum(apple) * 7200 / 8, 1)
r["ej4_doble"] = bytes_(2 * sum(apple) * 7200 / 8, 1)

# --- laboratorio -----------------------------------------------------------
L = json.loads((REPO / "resultados" / "25_escalera_hls.json").read_text())
C = L["calidades"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
r["lab_seg"] = con(L["segundos"], "s", 0)
r["lab_nseg"] = es(len(C[0]["duraciones_s"]), 0)
durs = [d for c in C for d in c["duraciones_s"]]
r["lab_dur_min"] = con(min(durs), "s", 2)
r["lab_dur_max"] = con(max(durs), "s", 2)
for c in C:
    k = str(c["alto"])
    r[f"lab_{k}_obj"] = tasa(c["objetivo_bps"], 0)
    r[f"lab_{k}_media"] = tz(c["tasa_media_bps"])
    r[f"lab_{k}_pico"] = tz(c["tasa_pico_bps"])
    r[f"lab_{k}_bw"] = tz(c["bandwidth_maestra"])
    r[f"lab_{k}_psnr"] = con(c["psnr_y"], "dB", 1)
    r[f"lab_{k}_ssim"] = es(c["ssim_y"], 3)
    r[f"lab_{k}_pm"] = es(c["tasa_pico_bps"] / c["tasa_media_bps"], 2)
r["lab_psnr_1080_720"] = con(C[3]["psnr_y"] - C[2]["psnr_y"], "dB", 1)
r["lab_psnr_720_360"] = con(C[2]["psnr_y"] - C[0]["psnr_y"], "dB", 1)
r["ej3_llena"] = con(2e6 / C[0]["tasa_media_bps"] - 1, "s/s", 2)
r["lab_tasa_1080_720"] = es(C[3]["tasa_media_bps"]
                           / C[2]["tasa_media_bps"], 1)

# --- simulación ABR sobre los segmentos medidos ---------------------------
REPS, SEMILLA, MEDIA, CAIDA = 10, 25, 3e6, (60, 100, 0.1)
tam = [[8 * b for b in c["bytes_segmentos"]] * REPS for c in C]
seg = L["segmento_s"]
traza = S.traza_red(400, MEDIA, SEMILLA, CAIDA)
dur = len(tam[0]) * seg
r["sim_dur"] = con(dur, "s", 0)
r["sim_media"] = tasa(traza[:int(dur)].mean(), 2)
r["sim_caida"] = tz(traza[CAIDA[0]:CAIDA[1]].mean())
r["sim_caida_ini"] = con(CAIDA[0], "s", 0)
r["sim_caida_fin"] = con(CAIDA[1], "s", 0)
ALG = {"ingenuo": S.abr_tasa(1.0, 1), "tasa": S.abr_tasa(0.8, 3),
       "bufer": S.abr_bufer(6.0, 14.0)}
SIM = {}
for nom, alg in ALG.items():
    s = S.simular(tam, seg, traza, alg)
    SIM[nom] = s
    r[f"sim_{nom}_tasa"] = tasa(s.tasa_media, 2)
    r[f"sim_{nom}_arranque"] = con(s.arranque_s, "s", 1)
    r[f"sim_{nom}_parones"] = con(s.parones_s, "s", 1)
    r[f"sim_{nom}_n"] = es(s.n_parones, 0)
    r[f"sim_{nom}_cambios"] = es(s.cambios, 0)
    r[f"sim_{nom}_razon"] = pc(s.razon_parones, 1)

# --- ejercicios paramétricos --------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e8")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
r["e8_cr"] = es(E.LIBRO["p3"]["capacidad"] / E.LIBRO["p3"]["baja"], 1)
# 25.2: almacenamiento de la escalera del laboratorio, 90 min
med = [c["tasa_media_bps"] for c in C]
r["e2_suma"] = tasa(sum(med), 2)
r["e2_titulo"] = bytes_(sum(med) * 5400 / 8, 2)
r["e2_solo1080"] = pc(med[3] / sum(med), 0)
# 25.3: segmentos y peticiones (película de 2 h, segmentos de 6 s)
r["e3_segmentos"] = es(7200 / 6, 0)
r["e3_archivos"] = es(7200 / 6 * 9, 0)
r["e3_pet"] = es(S.peticiones_por_s(50_000, 6), 0)
r["e3_pet_2"] = es(S.peticiones_por_s(50_000, 2), 0)
# 25.6: agrupar los segmentos de 2 s en segmentos de 6 s
for c in C:
    b, d = c["bytes_segmentos"], c["duraciones_s"]
    t6 = [8 * sum(b[i:i + 3]) / sum(d[i:i + 3])
          for i in range(0, len(b) - 2, 3)]
    r[f"e6_{c['alto']}_pm6"] = es(max(t6) / c["tasa_media_bps"], 2)
# 25.7: decisión por tasa con tres medidas
m = [5.0e6, 1.8e6, 5.0e6]
harm = len(m) / sum(1 / x for x in m)
ari = sum(m) / len(m)
r["e7_harm"] = tasa(harm, 2)
r["e7_ari"] = tasa(ari, 2)
r["e7_lim_h"] = tasa(0.8 * harm, 2)
r["e7_lim_a"] = tasa(0.8 * ari, 2)
alts = [c["alto"] for c in C]
pick = (lambda lim: max([c["alto"] for c in C
                         if c["tasa_media_bps"] <= lim], default=alts[0]))
r["e7_elige_h"] = f"{pick(0.8 * harm)}p"
r["e7_elige_a"] = f"{pick(0.8 * ari)}p"
# 25.9: (en el texto, tabla de la simulación); fracciones
r["e9_ganancia"] = pc(SIM["bufer"].tasa_media
                      / SIM["tasa"].tasa_media - 1, 0)
# 25.10: dB por cada duplicación de tasa entre 360p y 1080p
dup = math.log2(C[3]["tasa_media_bps"] / C[0]["tasa_media_bps"])
r["e10_dup"] = es(dup, 2)
r["e10_db_dup"] = con((C[3]["psnr_y"] - C[0]["psnr_y"]) / dup, "dB", 1)
# 25.11: evento en directo de 200 000 espectadores (supuestos)
reparto = [0.10, 0.20, 0.30, 0.40]
media11 = sum(p * x for p, x in zip(reparto, med))
tot11, org11 = S.trafico_cdn(200_000, media11, 0.98)
r["e11_media"] = tasa(media11, 2)
r["e11_salida"] = tasa(tot11, 0)
r["e11_origen"] = tasa(org11, 2)
presup = 5.0 - 1.5 - 0.5
npart = math.floor(presup / 0.5) - 1
r["e11_partes"] = es(npart, 0)
r["e11_presup"] = con(presup, "s", 1)
r["e11_huecos"] = es(presup / 0.5, 0)
r["e11_lat"] = con(S.latencia_partes(0.5, npart, 1.5, 0.5), "s", 1)
r["e11_pet"] = es(S.peticiones_por_s(200_000, 0.5), 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
