"""Capítulo 18 — cifras de «Edición no lineal y gestión de medios».

Cuentas con libro_av.medios y libro_av.tasas, la EDL de ejemplo
(datos/18_programa.edl), resultados del laboratorio
(resultados/18_proxies_sincro.json y 18_e7_filtro.json) y soluciones de
la versión impresa de ejercicios/cap18.py.
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap18 as E  # noqa: E402
from libro_av import medios as M  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- código de tiempo ----------------------------------------------------
r["df_hora"] = es(M.tc_a_cuadros("01:00:00;00", 30, True), 0)
r["ndf_hora"] = es(M.tc_a_cuadros("01:00:00:00", 30), 0)
r["real_hora"] = es(3600 * 30 / 1.001, 1)
r["deriva_hora"] = con(M.deriva_ndf(1), "s", 1)
r["deriva_dia"] = con(M.deriva_ndf(24), "s", 0)
r["df_saltados"] = es(2 * (60 - 6), 0)
r["ms_por_metro"] = con(1000 / 343, "ms", 1)
r["cuadro_25"] = con(1000 / 25, "ms", 0)
r["df_10min"] = es(M.tc_a_cuadros("00:10:00;00", 30, True), 0)

# --- ProRes (libro blanco de Apple) ---------------------------------------
P = E.PRORES
r["prores_uhd25_hq"] = tasa(P[("UHD", 25)]["hq"], 0)
r["prores_1080_25_proxy"] = tasa(P[("1080", 25)]["proxy"], 0)
r["prores_uhd_hora"] = bytes_(T.almacenamiento(P[("UHD", 25)]["hq"], 3600), 0)
r["prores_proxy_hora"] = bytes_(T.almacenamiento(P[("1080", 25)]["proxy"], 3600), 1)
r["prores_relacion"] = es(P[("UHD", 25)]["hq"] / P[("1080", 25)]["proxy"], 0)

# --- ejemplo 18.1: el material de un documental ----------------------------
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"ej1_{k}"] = v
total_uhd = T.almacenamiento(P[("UHD", 25)]["hq"], 60 * 3600)
n9, h9 = M.cintas(total_uhd, "LTO-9", 2)
r["ej1_cintas"] = es(n9, 0)
r["ej1_horas_cinta"] = con(h9, "h", 1)

# --- ejemplo 18.2: almacenamiento compartido ------------------------------
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"ej2_{k}"] = v

# --- ejemplo 18.3: la EDL de ejemplo ---------------------------------------
ev = M.leer_edl((REPO / "datos" / "18_programa.edl").read_text())
dur = M.duracion_edl(ev, 25)
conf = M.conformado(ev, 25, 25)
r["edl_eventos"] = es(len(ev), 0)
r["edl_cuadros"] = es(dur, 0)
r["edl_duracion"] = M.cuadros_a_tc(dur, 25)
r["edl_huecos"] = es(len(M.huecos_edl(ev, 25)), 0)
for fu, n in conf.items():
    r[f"edl_conf_{fu.lower()}"] = es(n, 0)
tot_conf = sum(conf.values())
r["edl_conf_total"] = es(tot_conf, 0)
r["edl_conf_s"] = con(tot_conf / 25, "s", 2)
r["edl_conf_bytes"] = bytes_(T.almacenamiento(P[("UHD", 25)]["hq"], tot_conf / 25), 1)
r["edl_conf_fraccion"] = pc(tot_conf / dur - 1, 0)

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados" / "18_proxies_sincro.json").read_text())
Pr, S = L["proxies"], L["sincro"]
r["lab_ffmpeg"] = L["ffmpeg"].split()[2].split("-")[0]
r["lab_seg"] = con(L["segundos"], "s", 0)
r["lab_master_tasa"] = tasa(Pr["master_hq"]["bit_rate"], 1)
r["lab_master_vs_apple"] = pc(Pr["master_hq"]["bit_rate"] / P[("1080", 25)]["hq"] - 1, 0)
for k in ("prores_proxy_1080", "prores_proxy_540", "h264_intra_540"):
    r[f"lab_{k}_tasa"] = tasa(Pr[k]["bit_rate"], 1)
    r[f"lab_{k}_psnr"] = con(Pr[k]["psnr_y"], "dB", 1)
    r[f"lab_{k}_frac"] = pc(Pr[k]["bit_rate"] / Pr["master_hq"]["bit_rate"], 1)
r["lab_proxy1080_vs_apple"] = pc(Pr["prores_proxy_1080"]["bit_rate"] / P[("1080", 25)]["proxy"] - 1, 0)
r["lab_sincro_real"] = con(S["desfase_real_s"], "s", 2)
r["lab_sincro_medido"] = con(S["desfase_medido_s"], "s", 5)
r["lab_sincro_error"] = es(S["error_muestras"], 0)
r["lab_sincro_error_ms"] = con(1000 * S["error_muestras"] / S["fs"], "ms", 2)
r["lab_sincro_cuadros"] = es(S["cuadros_25"], 2)
r["lab_sincro_cuadro_frac"] = pc(S["error_muestras"] / S["fs"] * 25, 1)

# --- ejercicios ----------------------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e2"), ("p3", "e5"), ("p4", "e8")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
# 18.3 deriva del código sin cuadro perdido
r["e3_hora"] = con(M.deriva_ndf(1), "s", 2)
r["e3_cuadros"] = es(M.deriva_ndf(1) * 30 / 1.001, 0)
r["e3_programa"] = con(M.deriva_ndf(0.5), "s", 2)
# 18.7 filtros del micrófono B
F = json.loads((REPO / "resultados" / "18_e7_filtro.json").read_text())
for k, v in F.items():
    r[f"e7_{k}_err"] = es(v["error_muestras"], 0)
    r[f"e7_{k}_gd"] = es(v["retardo_grupo_500hz_muestras"], 1)
r["e7_o8_1000_ms"] = con(1000 * F["o8_1000"]["error_muestras"] / 48000, "ms", 2)
# 18.9 deriva entre dos cámaras sin genlock (±20 ppm de supuesto, 2 h)
dif_ppm = 40e-6
r["e9_deriva_s"] = con(2 * 3600 * dif_ppm * 1000, "ms", 0)
r["e9_cuadros"] = es(2 * 3600 * dif_ppm * 25, 1)
r["e9_minutos_1cuadro"] = con(1 / 25 / dif_ppm / 60, "min", 1)
# 18.10 diseño: serie de 8 capítulos (supuestos del enunciado)
seg = 8 * 30 * 3600            # 8 capítulos × 30 h de material
hq_s = T.almacenamiento(P[("UHD", 25)]["hq"], seg)
px_s = T.almacenamiento(P[("1080", 25)]["proxy"], seg)
r["e10_hq"] = bytes_(hq_s, 1)
r["e10_proxy"] = bytes_(px_s, 2)
r["e10_red_hq"] = con(M.flujos_simultaneos(6, 2, P[("UHD", 25)]["hq"], 0.3) / 1e9, "GB/s", 2)
r["e10_red_proxy"] = con(M.flujos_simultaneos(6, 2, P[("1080", 25)]["proxy"], 0.3) / 1e6, "MB/s", 0)
n10, h10 = M.cintas(hq_s, "LTO-10", 2)
r["e10_cintas"] = es(n10, 0)
r["e10_horas"] = con(h10, "h", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
