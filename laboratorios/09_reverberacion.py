"""Laboratorio 9 — tiempo de reverberación con un barrido senoidal.

Versión virtual (por defecto): una sala de control de 6,0 × 4,5 ×
3,0 m con absorciones supuestas. Su tiempo de reverberación por
octavas sale de la fórmula de Sabine; con él se sintetiza una
respuesta al impulso (modelo de campo difuso), se «reproduce» un
barrido exponencial de 40 Hz a 16 kHz, se añade ruido de fondo, se
deconvoluciona y se miden T20, T30 y EDT con la integración inversa
de Schroeder. Se repite la medida con un impulso (un globo) con
mucho menos margen sobre el ruido, con y sin compensar el ruido.

Versión real: --generar escribe barrido.wav (48 kHz, 24 bits) para
reproducirlo por un altavoz y grabarlo con un micrófono de medida;
--wav grabacion.wav analiza la grabación (mono, 48 kHz).

Uso: python laboratorios/09_reverberacion.py
     python laboratorios/09_reverberacion.py --generar
     python laboratorios/09_reverberacion.py --wav grabacion.wav
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.io import wavfile
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from libro_av import acustica as A  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FS = 48_000
BANDAS = (125, 250, 500, 1000, 2000, 4000)
SALA = (6.0, 4.5, 3.0)                  # l, w, h en m
# Coeficientes de absorción SUPUESTOS por octava (125 Hz a 4 kHz),
# del orden de los de catálogo; un proyecto usa los del ensayo
# ISO 354 de cada fabricante.
ALFA = {
    "suelo (tarima sobre rastreles)": [0.15, 0.11, 0.10, 0.07,
                                       0.06, 0.07],
    "techo (absorbente de 50 mm)": [0.30, 0.65, 0.85, 0.90,
                                    0.85, 0.80],
    "paredes (yeso)": [0.29, 0.10, 0.05, 0.04, 0.07, 0.09],
    "paredes (paneles)": [0.25, 0.55, 0.80, 0.90, 0.85,
                                0.80],
}


def sabine_por_bandas(paneles=0.4):
    l, w, h = SALA
    v = l * w * h
    sup = A.caja(l, w, h)
    paredes = sup["paredes_l"] + sup["paredes_w"]
    areas = {"suelo (tarima sobre rastreles)": sup["suelo"],
             "techo (absorbente de 50 mm)": sup["techo"],
             "paredes (yeso)": (1 - paneles) * paredes,
             "paredes (paneles)": paneles * paredes}
    out = {}
    for i, fc in enumerate(BANDAS):
        a = A.area_absorcion([(areas[k], ALFA[k][i]) for k in ALFA])
        out[fc] = A.sabine(v, a)
    return v, areas, out


def medir(h, compensar=True):
    """T20, T30 y EDT por octavas de una respuesta al impulso."""
    res = {}
    for fc in BANDAS:
        e = A.curva_schroeder(A.octava(h, fc, FS), FS, compensar)
        res[fc] = {"t20": A.t_reverb(e, FS, -5, -25),
                   "t30": A.t_reverb(e, FS, -5, -35),
                   "edt": A.t_reverb(e, FS, 0, -10),
                   "edc": [round(float(x), 2) for x in
                           e[: int(0.8 * FS): FS // 100]]}
    return res


def ejecutar(snr_barrido=60.0, inr_globo=60.0, semilla=9,
             paneles=0.4):
    v, areas, t_sab = sabine_por_bandas(paneles)
    h = A.ri_sintetica(t_sab, FS, 1.5, semilla=semilla)
    rng = np.random.default_rng(semilla + 1)
    # 1) barrido: el ruido se suma a la grabación
    x, inv = A.barrido(40, 16_000, 4.0, FS)
    y = fftconvolve(x, h)
    y += rng.standard_normal(len(y)) * np.std(y) * 10 ** (
        -snr_barrido / 20)
    hb = A.deconvolucion(y, inv)[: int(1.5 * FS)]
    # 2) globo: el ruido se suma a la respuesta al impulso misma
    hg = h + rng.standard_normal(len(h)) * 10 ** (-inr_globo / 20)
    return {"numpy": np.__version__, "scipy": scipy.__version__,
            "sala_m": SALA, "volumen_m3": v,
            "areas_m2": areas, "alfa_supuestos": ALFA,
            "snr_barrido_db": snr_barrido, "inr_globo_db": inr_globo,
            "sabine": {str(k): t for k, t in t_sab.items()},
            "barrido": {str(k): r for k, r in medir(hb).items()},
            "globo": {str(k): r for k, r in medir(hg).items()},
            "globo_sin_compensar": {
                str(k): r for k, r in medir(hg, False).items()}}


def analizar_wav(ruta):
    fs, y = wavfile.read(ruta)
    if fs != FS:
        raise SystemExit("La grabación debe estar a 48 kHz.")
    y = y.astype(float)
    y = y if y.ndim == 1 else y[:, 0]
    _, inv = A.barrido(40, 16_000, 4.0, FS)
    h = A.deconvolucion(y, inv)
    i0 = int(np.argmax(np.abs(h)))
    return medir(h[i0: i0 + int(1.5 * FS)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--generar", action="store_true")
    ap.add_argument("--wav")
    a = ap.parse_args()
    if a.generar:
        x, _ = A.barrido(40, 16_000, 4.0, FS)
        x = np.concatenate([x, np.zeros(2 * FS)]) * 0.5
        wavfile.write("barrido.wav", FS,
                      (x * (2 ** 23 - 1)).astype(np.int32) << 8)
        print("barrido.wav: 4 s de barrido y 2 s de silencio")
    elif a.wav:
        r = analizar_wav(a.wav)
        for fc, d in r.items():
            print(f"{fc:5d} Hz  T20 {d['t20']:.2f} s  "
                  f"T30 {d['t30']:.2f} s  EDT {d['edt']:.2f} s")
    else:
        r = ejecutar()
        (REPO / "resultados" / "09_reverberacion.json").write_text(
            json.dumps(r, indent=1, ensure_ascii=False))
        for fc in BANDAS:
            k = str(fc)
            print(fc, round(r["sabine"][k], 3),
                  round(r["barrido"][k]["t30"], 3),
                  round(r["globo"][k]["t30"], 3),
                  round(r["globo_sin_compensar"][k]["t30"], 3))
