"""Capítulo 23 — cifras de «Continuidad y emisión».

Cuentas con libro_av.continuidad (BS.1770-5, EBU R 128 y R 128 s1, Ley 13/2022), resultados del laboratorio
(resultados/23_sonoridad_pausa.json) y soluciones de la versión impresa de los ejercicios paramétricos
(ejercicios/cap23.py). Imprime un único JSON. No ejecuta FFmpeg.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from scipy.signal import freqz  # noqa: E402

from ejercicios import cap23 as E  # noqa: E402
from libro_av import continuidad as C  # noqa: E402
from libro_av.formato import bytes_, con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FS = 48_000
r = {}


def k_db(f):
    _, h1 = freqz(C._B1, C._A1, [f], fs=FS)
    _, h2 = freqz(C._B2, C._A2, [f], fs=FS)
    return float(20 * np.log10(abs(h1[0] * h2[0])))


# --- ponderación K y ejemplos de medida ------------------------------------------
for f, k in ((30, "k_30"), (100, "k_100"), (1000, "k_1k"), (10_000, "k_10k")):
    r[k] = con(k_db(f), "dB", 1 if k != "k_1k" else 2)
t = np.arange(10 * FS) / FS
seno = 10 ** (-20 / 20) * np.sin(2 * np.pi * 1000 * t)
r["seno_estereo"] = con(C.integrada(np.stack([seno, seno], 1)), "LUFS", 1)
r["seno_mono"] = con(C.integrada(np.stack([seno, 0 * seno], 1)), "LUFS", 1)
r["seno_eficaz"] = con(20 * np.log10(10 ** (-20 / 20) / np.sqrt(2)), "dBFS", 1)
# puerta: 30 s de ruido y 30 s de silencio de fondo (−80 dBFS)
rng = np.random.default_rng(230)
ruido = 0.05 * rng.standard_normal(30 * FS)
fondo = 1e-4 * rng.standard_normal(30 * FS)
x = np.concatenate([ruido, fondo])
xs = np.stack([x, x], 1)
r["puerta_ruido"] = con(C.integrada(np.stack([ruido, ruido], 1)), "LUFS", 1)
r["puerta_con"] = con(C.integrada(xs), "LUFS", 1)
sin_puerta = -0.691 + 10 * np.log10(np.mean(C.ponderar_k(xs) ** 2, axis=0).sum())
r["puerta_sin"] = con(sin_puerta, "LUFS", 1)

# --- laboratorio ------------------------------------------------------------------
L = json.loads((REPO / "resultados" / "23_sonoridad_pausa.json").read_text())
a, d, f = L["antes"], L["despues"], L["ffmpeg_ebur128"]
r["lab_ffmpeg"] = L["ffmpeg"].split("-")[0] if L["ffmpeg"] else "no disponible"
r["lab_prog"] = con(a["programa"]["integrada"], "LUFS", 1)
r["lab_cort"] = con(a["cortinilla"]["integrada"], "LUFS", 1)
for k in ("A", "B", "C"):
    p, q = a[f"anuncio_{k}"], d[f"anuncio_{k}"]
    r[f"lab_{k}_i"] = con(p["integrada"], "LUFS", 1)
    r[f"lab_{k}_st"] = con(p["corto_max"], "LUFS", 1)
    r[f"lab_{k}_tp"] = con(p["pico_tp"], "dBTP", 1)
    r[f"lab_{k}_sp"] = con(p["pico_muestra"], "dBFS", 1)
    r[f"lab_{k}_g"] = con(L["ganancia_db"][f"anuncio_{k}"], "dB", 1)
    r[f"lab_{k}_st2"] = con(q["corto_max"], "LUFS", 1)
    r[f"lab_{k}_tp2"] = con(q["pico_tp"], "dBTP", 1)
    r[f"lab_{k}_sobre_prog"] = con(p["integrada"] - a["programa"]["integrada"], "LU", 1)
r["lab_B_st_sobre"] = con(d["anuncio_B"]["corto_max"] - C.CORTO_MAX_LUFS, "LU", 1)
r["lab_C_dif"] = con(a["anuncio_C"]["pico_tp"] - a["anuncio_C"]["pico_muestra"], "dB", 1)
r["lab_C_tp_sobre"] = con(d["anuncio_C"]["pico_tp"] - C.PICO_MAX_DBTP, "dB", 1)
dif_i = max(abs(a[k]["integrada"] - f[k]["integrada"]) for k in a if f.get(k))
dif_tp = max(abs(a[k]["pico_tp"] - f[k]["pico_tp"]) for k in a if f.get(k))
r["lab_dif_i"] = con(dif_i, "LU", 1)
r["lab_dif_tp"] = con(dif_tp, "dB", 1)
r["lab_art121"] = con(-23.0 - a["programa"]["integrada"], "LU", 1)
r["lab_pausa_antes"] = con(L["pausa_integrada"]["antes"], "LUFS", 1)
r["lab_pausa_despues"] = con(L["pausa_integrada"]["despues"], "LUFS", 1)

# --- ejercicios paramétricos (versión impresa) ------------------------------------------
for eid, ej in (("p1", "e1"), ("p2", "e5"), ("p3", "e6"), ("p4", "e4")):
    for k, v in E.resolver(eid, E.LIBRO[eid]).items():
        r[f"{ej}_{k}"] = v
ini = E.LIBRO["p1"]["inicio"]
h = C.horario(ini, [t for _, t in E.LIBRO["p1"]["eventos"]])
for i, hh in enumerate(h):
    r[f"e1_h{i}"] = hh
r["e1_retraso_cuadros"] = es(72 * 25, 0)
r["e1_cuadros"] = es(C.tc_a_cuadros("00:28:40:12"), 0)
r["e5_ultimo_dentro"] = con(2, "min", 0)
# 23.2: un seno de 1 kHz a −20 dBFS en estéreo y en un solo canal
r["e2_estereo"] = r["seno_estereo"]
r["e2_mono"] = r["seno_mono"]
r["e2_k1k"] = r["k_1k"]
# 23.9: puerta
r["e9_con"] = r["puerta_con"]
r["e9_sin"] = r["puerta_sin"]
r["e9_ruido"] = r["puerta_ruido"]
# 23.10: disponibilidad de dos cadenas en paralelo (supuestos del enunciado)
A1 = 0.999
A2 = 1 - (1 - A1) ** 2
r["e10_a2"] = es(100 * A2, 4) + " %"
r["e10_parada1"] = con((1 - A1) * 8760, "h", 2)
r["e10_parada2"] = con((1 - A2) * 8760 * 3600, "s", 1)
# 23.11: registro de sonoridad: un valor de corto plazo cada 100 ms
n_dia = 86_400 * 10
r["e11_valores"] = es(n_dia, 0)
r["e11_bytes_dia"] = bytes_(n_dia * 8 * 6, 1)
r["e11_bytes_anio"] = bytes_(n_dia * 8 * 6 * 365, 2)
r["e11_video_dia"] = bytes_(C.almacenamiento_registro(2.5e6, 1, 6), 0)
r["e11_fraccion"] = pc(n_dia * 8 * 6 / C.almacenamiento_registro(2.5e6, 1, 6), 3)

print(json.dumps(r, ensure_ascii=False, indent=1))
