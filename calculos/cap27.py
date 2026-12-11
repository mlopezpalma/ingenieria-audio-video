"""Capítulo 27 — cifras del «Proyecto integrador».

Reúne cuentas de otros capítulos sobre un caso: acústica (libro_av.
acustica), tasas y almacenamiento (libro_av.tasas), streaming
(libro_av.streaming y resultados/25_escalera_hls.json) y el control de
calidad del laboratorio (resultados/27_control_calidad.json).
Imprime un único JSON {clave: texto ya formateado}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios import cap27 as E  # noqa: E402
from libro_av import acustica as AC  # noqa: E402
from libro_av import qc  # noqa: E402
from libro_av import streaming as S  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, pc, tasa  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
r = {}

# --- la sala (datos del ejercicio p1, que es el caso del capítulo) ----------
for k, v in E.resolver("p1", E.LIBRO["p1"]).items():
    r[f"sala_{k}"] = v
d = E.LIBRO["p1"]
vol = d["l"] * d["w"] * d["h"]
r["sala_tm_bs1116"] = con(AC.tm_bs1116(vol), "s", 2)
n_pan = int(E.resolver("p1", d)["paneles"])
r["sala_m2_paneles"] = con(n_pan * d["s_panel"], "m²", 1)
r["sala_frac_paneles"] = pc(n_pan * d["s_panel"]
                            / float(2 * (d["l"] * d["w"] + d["l"] * d["h"]
                                         + d["w"] * d["h"])), 0)

# --- presupuesto: precios verificados (tabla F) y supuestos ----------------
VERIFICADOS = [  # (partida, unidades, € unidad): fuentes-verificadas, F
    ("Interfaz de audio Behringer UMC202HD", 1, 61),
    ("Cámara web Logitech C920 HD Pro", 2, 80),
    ("Micrófono de medida Behringer ECM8000", 1, 21),
    ("Sonómetro Voltcraft SL-451, clase 2", 1, 135)]
SUPUESTOS = [    # precios SUPUESTOS para el ejercicio, no consultados
    ("Micrófono dinámico de voz", 2, 100),
    ("Auriculares cerrados", 2, 90),
    ("Panel LED bicolor", 3, 110),
    ("Panel absorbente 1,2 × 0,6 m", n_pan, 35),
    ("Ordenador para OBS y grabación", 1, 1200),
    ("Soportes, cables y regleta", 1, 250)]
tv = sum(u * p for _, u, p in VERIFICADOS)
ts = sum(u * p for _, u, p in SUPUESTOS)
r["pres_verificado"] = con(tv, "€", 0)
r["pres_supuesto"] = con(ts, "€", 0)
r["pres_total"] = con(tv + ts, "€", 0)
r["pres_frac_ver"] = pc(tv / (tv + ts), 0)
r["pres_paneles"] = con(n_pan * 35, "€", 0)
r["pres_frac_paneles"] = pc(n_pan * 35 / (tv + ts), 0)
r["pres_frac_pc"] = pc(1200 / (tv + ts), 0)

# --- cadencia: cámara de 30 cuadros/s y entrega a 25 ----------------------
r["cad_quita"] = pc(1 - 25 / 30, 1)
r["cad_c30"] = con(1000 / 30, "ms", 1)
r["cad_c25"] = con(1000 / 25, "ms", 0)

# --- subida al transcodificador y escalera ---------------------------------
for k, v in E.resolver("p2", E.LIBRO["p2"]).items():
    r[f"sub_{k}"] = v
r["escalera_lab"] = tasa(E.ESCALERA_LAB, 2)

# --- grabación ----------------------------------------------------------------
for k, v in E.resolver("p3", E.LIBRO["p3"]).items():
    r[f"grab_{k}"] = v
_g = E.LIBRO["p3"]
_vb = _g["camaras"] * E.PRORES_HQ_1080[_g["fps"]]
_ab = _g["pistas"] * _g["fs"] * _g["bits"]
r["grab_frac_audio"] = pc(_ab / (_vb + _ab), 1)
r["grab_hora_cam"] = bytes_(T.almacenamiento(184e6, 3600), 1)

# --- presupuesto de latencia (supuestos del texto) -------------------------
COD, SRT_S, NUBE = 1.0, 0.5, 1.0
r["lat_clasica"] = con(S.latencia_segmentos(6, 3, COD + NUBE, SRT_S), "s", 1)
r["lat_ll"] = con(S.latencia_partes(0.5, 3, COD + NUBE, SRT_S), "s", 1)
r["lat_fijos"] = con(COD + NUBE + SRT_S, "s", 1)

# --- laboratorio de control de calidad ---------------------------------------
Q = json.loads((REPO / "resultados" / "27_control_calidad.json").read_text())
v1, v2 = Q["v1"]["medidas"], Q["v2"]["medidas"]
r["lab_ffmpeg"] = Q["ffmpeg"].split()[2].split("-")[0]
r["lab_seg"] = con(Q["segundos"], "s", 0)
r["lab_npruebas"] = es(len(Q["v1"]["pruebas"]), 0)
r["lab_v1_nfallos"] = es(len(Q["v1"]["fallos"]), 0)
r["lab_v2_nfallos"] = es(len(Q["v2"]["fallos"]), 0)
for n, m in (("v1", v1), ("v2", v2)):
    s = m["sonoridad"]
    r[f"lab_{n}_I"] = con(s["I"], "LUFS", 1)
    r[f"lab_{n}_TP"] = con(s["TP"], "dBTP", 1)
    r[f"lab_{n}_LRA"] = con(s["LRA"], "LU", 1)
    r[f"lab_{n}_Ipy"] = con(s["I_python"], "LUFS", 2)
    r[f"lab_{n}_dif"] = con(abs(s["I"] - s["I_python"]), "LU", 2)
    r[f"lab_{n}_negro"] = con(m["negro_inicial_s"], "s", 2)
r["lab_v1_fps"] = con(qc.cadencia(v1["video"]["fps"]), "cuadros/s", 0)
r["lab_v1_fs"] = con(v1["audio"]["fs"] / 1000, "kHz", 1)
r["lab_v2_fps"] = con(qc.cadencia(v2["video"]["fps"]), "cuadros/s", 0)
r["lab_v2_fs"] = con(v2["audio"]["fs"] / 1000, "kHz", 0)
r["lab_ganancia"] = con(v2["sonoridad"]["I"] - v1["sonoridad"]["I"], "dB", 1)
r["lab_tp_lineal"] = con(v1["sonoridad"]["TP"] + v2["sonoridad"]["I"]
                         - v1["sonoridad"]["I"], "dBTP", 1)
r["lab_lra_baja"] = con(v1["sonoridad"]["LRA"] - v2["sonoridad"]["LRA"],
                        "LU", 1)
# máster para streaming a −18 LUFS (AES TD1008, habla) desde la v2
g = -18.0 - v2["sonoridad"]["I"]
r["str_ganancia"] = con(g, "dB", 1)
r["str_tp"] = con(v2["sonoridad"]["TP"] + g, "dBTP", 1)

# --- ejercicios con datos fijos ------------------------------------------------
r["e2_cuadros30"] = es(30 * 10, 0)
r["e2_cuadros25"] = es(25 * 10, 0)
r["e2_sobran"] = es(50, 0)
r["e3_gan"] = r["lab_ganancia"]
r["e8_ida_vuelta"] = con(2 * 0.4 + 2 * 0.04, "s", 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
