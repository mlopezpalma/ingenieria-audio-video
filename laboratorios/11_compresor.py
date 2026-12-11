"""Laboratorio 11 — programar un compresor y compararlo con otro.

Compara el compresor del libro (libro_av.dinamica.compresor) con el
filtro acompressor de FFmpeg, que hace de «compresor de referencia»
que no hemos escrito nosotros, con los mismos ajustes nominales:
umbral −20 dBFS, relación 4:1, rodilla dura, ataque 5 ms, suelta
100 ms, detección de pico y sin ganancia de compensación. Mide:
  1. la curva estática: tonos de 1 kHz de −50 a 0 dBFS;
  2. los tiempos: un tono que salta de −40 a −10 dBFS y vuelve;
  3. la distorsión: un tono de 50 Hz a −6 dBFS con suelta de 5 ms.
Escribe resultados/11_compresor.json. Los WAV temporales van a
~/.cache/libro022/lab11/ y se borran.

Uso: python laboratorios/11_compresor.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from libro_av import dinamica as D  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
CACHE = Path.home() / ".cache" / "libro022" / "lab11"
FS = 48_000
AJUSTES = {"umbral": -20.0, "ratio": 4.0, "ataque": 0.005,
           "suelta": 0.1}


def tono(nivel_db, segundos, f=1000.0):
    t = np.arange(int(segundos * FS)) / FS
    return D.lin(nivel_db) * np.sin(2 * np.pi * f * t)


def libro(x, suelta=AJUSTES["suelta"]):
    y, _ = D.compresor(x, FS, AJUSTES["umbral"], AJUSTES["ratio"],
                       AJUSTES["ataque"], suelta)
    return y


def ffmpeg(x, suelta=AJUSTES["suelta"]):
    """El mismo ajuste nominal con el filtro acompressor de FFmpeg."""
    CACHE.mkdir(parents=True, exist_ok=True)
    ent, sal = CACHE / "ent.wav", CACHE / "sal.wav"
    wavfile.write(ent, FS, x.astype(np.float32))
    af = (f"acompressor=threshold={D.lin(AJUSTES['umbral']):.6f}"
          f":ratio={AJUSTES['ratio']}"
          f":attack={1000 * AJUSTES['ataque']}"
          f":release={1000 * suelta}"
          ":knee=1:detection=peak:makeup=1")
    subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", str(ent),
                    "-af", af, "-c:a", "pcm_f32le", str(sal)],
                   check=True, capture_output=True)
    return wavfile.read(sal)[1].astype(float)


def pico_final(y, segundos=0.1):
    """Nivel de pico (dBFS) en el último tramo de la señal."""
    return float(D.db(np.max(np.abs(y[-int(segundos * FS):]))))


def envolvente_db(y, ms=1.0):
    """Pico por ventanas de ms milisegundos, en dB."""
    n = int(ms * FS / 1000)
    y = y[: len(y) // n * n].reshape(-1, n)
    return D.db(np.max(np.abs(y), axis=1))


def constante(t, g, desde, hasta):
    """Tiempo hasta recorrer el 63 % del cambio de ganancia (s)."""
    obj = desde + (1 - np.exp(-1)) * (hasta - desde)
    i = np.nonzero((g - obj) * np.sign(hasta - desde) >= 0)[0]
    return float(t[i[0]]) if i.size else float("nan")


def ejecutar() -> dict:
    proc = {"libro": libro, "ffmpeg": ffmpeg}
    niveles = list(range(-50, 1, 2))
    res = {"numpy": np.__version__, "ajustes": AJUSTES,
           "ffmpeg": subprocess.run(["ffmpeg", "-version"],
                                    capture_output=True, text=True)
           .stdout.split("\n")[0], "niveles": niveles}
    # 1) curva estática
    for k, f in proc.items():
        res[f"curva_{k}"] = [pico_final(f(tono(l, 0.6)))
                             for l in niveles]
    # 2) tiempos: −40 → −10 dBFS (0,5 s) → −40 dBFS (1 s)
    x = np.concatenate([tono(-40, 0.5), tono(-10, 0.5),
                        tono(-40, 1.0)])
    env_x = envolvente_db(x)
    for k, f in proc.items():
        g = envolvente_db(f(x)) - env_x            # ganancia, dB
        t = np.arange(len(g)) / 1000
        ga, gs = g[490], g[990]                    # antes de cada salto
        res[f"tiempos_{k}"] = {
            "gr_final": float(gs),
            "ataque_63": constante(t[500:] - 0.5, g[500:], ga, gs),
            "suelta_63": constante(t[1000:] - 1.0, g[1000:], gs,
                                   float(g[-1])),
            "g_1ms": [round(float(v), 2) for v in g[450:1450:5]]}
    # 3) distorsión con suelta corta: tono de 50 Hz a −6 dBFS
    x = tono(-6, 1.0, f=50.0)
    for k, f in proc.items():
        for s in (0.005, 0.1):
            y = f(x, suelta=s)[FS // 2:]
            esp = np.abs(np.fft.rfft(y * np.hanning(len(y))))
            fund = esp[25]                         # 50 Hz con Δf = 2 Hz
            arm = np.sqrt(sum(esp[25 * k2] ** 2 for k2 in range(2, 11)))
            res[f"thd_{k}_{int(1000 * s)}ms"] = float(100 * arm / fund)
    if CACHE.exists():
        shutil.rmtree(CACHE)
    return res


if __name__ == "__main__":
    r = ejecutar()
    (REPO / "resultados" / "11_compresor.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    for k in ("libro", "ffmpeg"):
        print(k, [round(v, 1) for v in r[f"curva_{k}"]])
        print(k, {a: b for a, b in r[f"tiempos_{k}"].items()
                  if a != "g_1ms"})
    print({k: round(v, 2) for k, v in r.items() if k.startswith("thd")})
