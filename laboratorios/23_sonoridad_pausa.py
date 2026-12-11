"""Laboratorio 23 — la sonoridad de una pausa publicitaria.

Genera una pausa sintética a 48 kHz en estéreo (todo inventado, con
semilla fija): un programa de habla simulada, una cortinilla, tres
anuncios distintos y la vuelta al programa. Los anuncios imitan tres
casos típicos:
  A. muy comprimido y alto;
  B. dinámico: casi todo flojo y un final muy fuerte;
  C. con transitorios cortos (golpes) que suben el pico verdadero.
Mide cada pieza con libro_av.continuidad (BS.1770-5: integrada, corto
plazo máximo y pico verdadero) y la compara con el filtro ebur128 de
FFmpeg. Después normaliza cada anuncio a −23 LUFS con una ganancia fija
y vuelve a medir: así se ve qué arregla la normalización y qué no.
Escribe resultados/23_sonoridad_pausa.json. Los WAV van a
~/.cache/libro022/lab23/ y se borran al final.

Uso: python laboratorios/23_sonoridad_pausa.py
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import continuidad as C  # noqa: E402

FS = 48_000
CACHE = Path.home() / ".cache" / "libro022" / "lab23"


def _banda(x, f1, f2):
    return sosfilt(butter(4, [f1, f2], "bandpass", fs=FS, output="sos"), x)


def habla(rng, seg):
    """Ruido en la banda de la voz modulado a ritmo silábico (≈ 4 Hz), con pausas."""
    n = int(seg * FS)
    t = np.arange(n) / FS
    env = np.clip(np.sin(2 * np.pi * 4.1 * t) ** 2 + 0.15 * rng.standard_normal(n).cumsum() / np.sqrt(n), 0, 1)
    env *= (np.sin(2 * np.pi * 0.23 * t) > -0.6)          # pausas entre frases
    x = _banda(rng.standard_normal(n), 150, 5000) * env
    return np.stack([x, 0.9 * x + 0.1 * _banda(rng.standard_normal(n), 150, 5000) * env], 1)


def musica(rng, seg, acordes=(220, 277.2, 329.6)):
    n = int(seg * FS)
    t = np.arange(n) / FS
    x = sum(np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 2 * t + i)) for i, f in enumerate(acordes))
    x = x + 0.3 * _banda(rng.standard_normal(n), 2000, 12000)
    return np.stack([x, np.roll(x, 240)], 1)


def a_nivel(x, lufs):
    """Escala una señal para que mida lufs de sonoridad integrada."""
    return x * 10 ** ((lufs - C.integrada(x, FS)) / 20)


def pausa(rng) -> dict:
    piezas = {}
    piezas["programa"] = a_nivel(habla(rng, 40), -23.4)
    piezas["cortinilla"] = a_nivel(musica(rng, 4, (392, 493.9, 587.3)), -24.0)
    a = np.tanh(4 * musica(rng, 20))                        # A: saturado, casi sin dinámica
    piezas["anuncio_A"] = a_nivel(a, -16.5)
    b = np.concatenate([a_nivel(habla(rng, 16), -27.0), a_nivel(np.tanh(3 * musica(rng, 4)), -15.0)])
    piezas["anuncio_B"] = a_nivel(b, -21.5)
    c = musica(rng, 20, (196, 246.9, 293.7))
    golpes = np.zeros(len(c))
    for k in range(0, len(c), FS // 2):                      # un golpe seco cada 0,5 s
        golpes[k:k + 96] = np.hanning(96) * np.sign(np.sin(np.arange(96)))
    piezas["anuncio_C"] = a_nivel(c + 14 * golpes[:, None], -22.0)
    return piezas


def medir(x) -> dict:
    """Las tres medidas de R 128 s1 y el pico de muestra."""
    return {"integrada": round(C.integrada(x, FS), 2),
            "corto_max": round(float(C.corto_plazo(x, FS).max()), 2),
            "pico_tp": round(C.pico_verdadero(x), 2),
            "pico_muestra": round(C.pico_muestra(x), 2),
            "duracion_s": round(len(x) / FS, 2)}


def ffmpeg_ebur128(x, nombre) -> dict | None:
    if shutil.which("ffmpeg") is None:
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    ruta = CACHE / f"{nombre}.wav"
    wavfile.write(ruta, FS, x.astype(np.float32))
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(ruta), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    resumen = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", resumen)
    p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen)
    return {"integrada": float(i.group(1)), "pico_tp": float(p.group(1)) if p else None}


def version_ffmpeg() -> str | None:
    if shutil.which("ffmpeg") is None:
        return None
    return subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split()[2]


def ejecutar(conservar: bool = False) -> dict:
    rng = np.random.default_rng(23)
    piezas = pausa(rng)
    antes, ffm, despues, ganancia = {}, {}, {}, {}
    for k, x in piezas.items():
        antes[k] = medir(x)
        ffm[k] = ffmpeg_ebur128(x, k)
        if k.startswith("anuncio"):
            g = C.ganancia_a_objetivo(antes[k]["integrada"])
            ganancia[k] = round(g, 2)
            m = medir(x * 10 ** (g / 20))     # ganancia fija
            m["cumple_s1"] = C.cumple_r128_s1(
                m["integrada"], m["corto_max"], m["pico_tp"])
            despues[k] = m
    orden = ["programa", "cortinilla", "anuncio_A", "anuncio_B", "anuncio_C"]
    continua = np.concatenate([piezas[k] for k in orden])
    st = C.corto_plazo(continua, FS, paso_s=0.1)
    norm = np.concatenate([piezas[k] * (10 ** (ganancia[k] / 20) if k in ganancia else 1) for k in orden])
    st_norm = C.corto_plazo(norm, FS, paso_s=0.1)
    pausa_i = {"antes": round(C.integrada(continua, FS), 2), "despues": round(C.integrada(norm, FS), 2)}
    if not conservar:
        shutil.rmtree(CACHE, ignore_errors=True)
    return {"ffmpeg": version_ffmpeg(), "numpy": np.__version__, "fs": FS, "orden": orden,
            "antes": antes, "ffmpeg_ebur128": ffm, "ganancia_db": ganancia, "despues": despues,
            "pausa_integrada": pausa_i,
            "corto_plazo": {"paso_s": 0.1, "antes": [round(float(v), 2) for v in st],
                            "despues": [round(float(v), 2) for v in st_norm]}}


if __name__ == "__main__":
    r = ejecutar()
    salida = REPO / "resultados" / "23_sonoridad_pausa.json"
    salida.write_text(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({k: r[k] for k in ("antes", "ffmpeg_ebur128", "ganancia_db", "despues")},
                     ensure_ascii=False, indent=1))
    print(salida)
