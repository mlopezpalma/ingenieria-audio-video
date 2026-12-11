"""Laboratorio 12 — medir la sonoridad de unas piezas y corregirlas.

Genera cuatro piezas sintéticas en estéreo a 48 kHz (deterministas):
una locución, una música muy comprimida, un documental con pasajes
tranquilos y un anuncio. Mide de cada una la sonoridad integrada,
el rango de sonoridad (LRA), el pico verdadero y el máximo a corto
plazo con libro_av.sonoridad (BS.1770-5 y EBU Tech 3341/3342), y
contrasta las tres primeras medidas con el filtro ebur128 de FFmpeg.
Después las normaliza a −23 LUFS con pico verdadero ≤ −1 dBTP
(EBU R 128) y a −14 LUFS con el mismo techo (normalización típica de
una plataforma de música), y vuelve a medirlas. Comprueba también
las señales de prueba 1 y 4 de EBU Tech 3341.

Uso: python laboratorios/12_sonoridad.py
     python laboratorios/12_sonoridad.py --wav pieza.wav   # tu pieza
Los WAV temporales van a ~/.cache/libro022/lab12/ y se borran.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from libro_av import sonoridad as S  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
CACHE = Path.home() / ".cache" / "libro022" / "lab12"
FS = S.FS


def _banda(x, f1, f2):
    sos = butter(2, [f1, f2], "bandpass", fs=FS, output="sos")
    return sosfilt(sos, x)


def _envolvente(rng, n, ritmo, hueco=0.0):
    """Envolvente de sílabas o golpes: ráfagas suaves a ritmo Hz."""
    env = np.zeros(n)
    t = 0
    while t < n:
        d = int(FS / ritmo * rng.uniform(0.6, 1.4))
        if rng.random() > hueco:
            v = np.hanning(d) * rng.uniform(0.5, 1.0)
            env[t: t + d] = v[: n - t]
        t += d
    return env


def piezas(semilla=12, segundos=40):
    """Las cuatro piezas, con niveles supuestos y señal sintética."""
    rng = np.random.default_rng(semilla)
    n = segundos * FS
    t = np.arange(n) / FS
    # locución: ruido con formantes y ritmo silábico, pausas
    v = sum(_banda(rng.standard_normal(n), a, b) * g
            for a, b, g in ((150, 400, 1.0), (500, 1200, 0.7),
                            (1800, 3500, 0.35)))
    v *= _envolvente(rng, n, 4.0, hueco=0.25)
    loc = np.stack([v, v], 1) * 0.6
    # música muy comprimida: acordes, bajo y golpes, recortada
    m = sum(np.sin(2 * np.pi * f * t) * a for f, a in
            ((110, 0.5), (220, 0.3), (277.2, 0.25), (329.6, 0.25),
             (440, 0.15), (55, 0.6)))
    golpes = _banda(rng.standard_normal(n), 60, 8000)
    m = m + 3 * golpes * _envolvente(rng, n, 2.0)
    m = np.clip(1.6 * m / np.max(np.abs(m)), -0.99, 0.99)
    mus = np.stack([m, np.roll(m, 37)], 1)
    # documental: ambiente bajo, voz y un tramo fuerte de música
    amb = _banda(rng.standard_normal(n), 80, 2000) * 0.01
    doc = np.stack([amb, np.roll(amb, 911)], 1)
    doc[: n // 2] += loc[: n // 2] * 0.12
    tramo = slice(int(0.7 * n), int(0.85 * n))
    doc[tramo] += mus[tramo] * 0.12
    for k in (0.55, 0.6, 0.62):          # tres portazos
        i = int(k * n)
        golpe = _banda(rng.standard_normal(2400), 100, 4000)
        golpe *= 0.4 * np.exp(-np.arange(2400) / 300)
        doc[i: i + 2400] += golpe[:, None]
    # anuncio: locución comprimida a mano sobre música
    a = np.tanh(3 * loc[:, 0] / np.max(np.abs(loc))) * 0.5
    anu = np.stack([a, a], 1) + 0.25 * mus
    return {"locucion": loc, "musica": mus, "documental": doc,
            "anuncio": anu}


def medir(x) -> dict:
    s = S.corto_plazo(x)
    return {"i": S.integrada(x), "lra": S.lra(x),
            "tp": S.pico_verdadero(x), "pico": S.pico_muestra(x),
            "max_s": float(np.max(s)), "max_m":
            float(np.max(S.momentanea(x))),
            "s_1hz": [round(float(v), 1) for v in s[::10]]}


def ffmpeg_ebur128(x) -> dict | None:
    """I, LRA y pico verdadero medidos por el filtro ebur128."""
    if shutil.which("ffmpeg") is None:
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    ruta = CACHE / "pieza.wav"
    wavfile.write(ruta, FS, np.asarray(x, np.float32))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i",
                        str(ruta), "-af", "ebur128=peak=true", "-f",
                        "null", "-"], capture_output=True, text=True)
    res = r.stderr[r.stderr.rfind("Summary"):]
    num = r"(-?[\d.]+|-inf)"
    return {"i": float(re.search(r"I:\s+" + num, res).group(1)),
            "lra": float(re.search(r"LRA:\s+" + num, res).group(1)),
            "tp": float(re.search(r"Peak:\s+" + num, res).group(1))}


def ejecutar(segundos=40) -> dict:
    out = {"numpy": np.__version__, "scipy": scipy.__version__,
           "ffmpeg": (subprocess.run(["ffmpeg", "-version"],
                                     capture_output=True, text=True)
                      .stdout.split("\n")[0]
                      if shutil.which("ffmpeg") else None),
           "segundos": segundos, "piezas": {}}
    t1 = S.tono(-23, 20)
    t4 = np.concatenate([S.tono(l, d) for l, d in
                         ((-72, 10), (-36, 10), (-23, 60), (-36, 10),
                          (-72, 10))])
    out["tech3341"] = {"caso1": S.integrada(t1),
                       "caso4": S.integrada(t4),
                       "caso1_ffmpeg":
                       (ffmpeg_ebur128(t1) or {}).get("i"),
                       "caso4_ffmpeg":
                       (ffmpeg_ebur128(t4) or {}).get("i")}
    for nombre, x in piezas(segundos=segundos).items():
        d = {"original": medir(x), "ffmpeg": ffmpeg_ebur128(x)}
        for clave, obj in (("r128", -23.0), ("m14", -14.0)):
            y, inf = S.normalizar(x, obj, -1.0)
            d[clave] = {**medir(y), "ganancia_db": inf["ganancia_db"],
                        "limitado": bool(inf["limitado"]),
                        "ffmpeg": ffmpeg_ebur128(y)}
        out["piezas"][nombre] = d
    if CACHE.exists():
        shutil.rmtree(CACHE)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav")
    a = ap.parse_args()
    if a.wav:
        fs, x = wavfile.read(a.wav)
        x = x / (2.0 ** (8 * x.dtype.itemsize - 1)) \
            if x.dtype.kind == "i" else x.astype(float)
        x = S.a_48k(x, fs)
        print({k: v for k, v in medir(x).items() if k != "s_1hz"})
    else:
        r = ejecutar()
        (REPO / "resultados" / "12_sonoridad.json").write_text(
            json.dumps(r, indent=1, ensure_ascii=False))
        for k, d in r["piezas"].items():
            o = d["original"]
            print(k, round(o["i"], 1), round(o["lra"], 1),
                  round(o["tp"], 1), d["ffmpeg"],
                  round(d["r128"]["i"], 1), round(d["r128"]["tp"], 1),
                  round(d["m14"]["i"], 1), round(d["m14"]["tp"], 1),
                  round(d["m14"]["lra"], 1))
        print(r["tech3341"])
