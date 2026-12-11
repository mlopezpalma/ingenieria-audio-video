"""Laboratorio 3 — oír y medir el ruido de cuantificación, con y sin
dither, y el efecto del jitter y del aliasing.

Un seno de unos 997 Hz (frecuencia coherente: número entero de
periodos en 65 536 muestras) a −80 dBFS se cuantifica a 16 bits sin
dither, con dither RPDF y con dither TPDF. Para cada caso se mide con
la FFT el tono, el error total, la SINAD, el mayor armónico y la
modulación del ruido (cuánto cambia la potencia del error con el
valor de la señal). Se añaden dos medidas más: un seno de 10 kHz
muestreado con jitter gaussiano de 1 ns, y un tono de 30 kHz muestreado
a 48 kHz sin filtro antialiasing. Escribe resultados/03_dither.json.

Uso: python laboratorios/03_dither.py [--bits 16] [--nivel -80] [--wav]
  --wav escribe en ~/.cache/libro022/lab03/ los tres casos, con 60 dB
  de ganancia para que se oiga la diferencia (¡baja el volumen antes!).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import audio_digital as D  # noqa: E402

FS, N = 48_000, 65_536
CACHE = Path.home() / ".cache" / "libro022" / "lab03"


def compacto(esp, bins=512):
    """Espectro reducido para la figura: máximo de cada grupo."""
    g = len(esp) // bins
    m = esp[:g * bins].reshape(-1, g).max(1)
    return [round(float(v), 2) for v in m]


def cuantificaciones(bits=16, nivel=-80.0, semilla=3):
    f0 = D.frecuencia_coherente(997, FS, N)
    t = np.arange(N) / FS
    x = 10 ** (nivel / 20) * np.sin(2 * np.pi * f0 * t)
    res = {}
    for k, dither in enumerate(("ninguno", "rpdf", "tpdf")):
        rng = np.random.default_rng(semilla + k)
        y = D.cuantificar(x, bits, dither, rng)
        m = D.analizar(y, x, FS, f0)
        m["espectro_db"] = compacto(m["espectro_db"])
        res[dither] = {k2: (round(v, 3) if isinstance(v, float) else v)
                       for k2, v in m.items()}
    return f0, x, res


def jitter(f=10_000.0, sigma=1e-9, semilla=5):
    """Seno de 10 kHz a fondo de escala muestreado en instantes con
    error gaussiano de σ segundos; SNR medida frente a la teórica."""
    f = D.frecuencia_coherente(f, FS, N)
    rng = np.random.default_rng(semilla)
    t = np.arange(N) / FS
    ideal = np.sin(2 * np.pi * f * t)
    real = np.sin(2 * np.pi * f * (t + rng.normal(0, sigma, N)))
    e = real - ideal
    snr = 10 * np.log10(np.mean(ideal ** 2) / np.mean(e ** 2))
    return {"f_hz": f, "sigma_s": sigma,
            "snr_medida_db": round(float(snr), 3),
            "snr_teorica_db": round(D.snr_jitter(f, sigma), 3)}


def aliasing(f=30_000.0):
    """Tono de 30 kHz muestreado a 48 kHz sin filtro: ¿dónde aparece?"""
    t = np.arange(N) / FS
    y = np.sin(2 * np.pi * f * t)
    esp = np.abs(np.fft.rfft(y * np.hanning(N)))
    pico = float(np.argmax(esp) * FS / N)
    return {"f_hz": f, "pico_hz": round(pico, 1),
            "teorico_hz": D.alias(f, FS)}


def escribir_wav(x, res_bits, nivel):
    from scipy.io import wavfile
    CACHE.mkdir(parents=True, exist_ok=True)
    g = 10 ** (60 / 20)
    for k, dither in enumerate(("ninguno", "rpdf", "tpdf")):
        rng = np.random.default_rng(3 + k)
        y = D.cuantificar(x, res_bits, dither, rng)
        nombre = f"seno_{nivel:.0f}dBFS_{res_bits}b_{dither}.wav"
        wavfile.write(CACHE / nombre, FS, (g * y).astype(np.float32))
    return CACHE


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bits", type=int, default=16)
    ap.add_argument("--nivel", type=float, default=-80.0)
    ap.add_argument("--wav", action="store_true")
    a = ap.parse_args(argv)
    f0, x, res = cuantificaciones(a.bits, a.nivel)
    if a.wav:
        print("archivos en", escribir_wav(x, a.bits, a.nivel))
    out = {"numpy": np.__version__, "fs": FS, "n": N, "f0_hz": f0,
           "bits": a.bits, "nivel_dbfs": a.nivel, "casos": res}
    if a.bits == 16 and a.nivel == -80.0:
        nombre = "03_dither.json"
        _, _, fondo = cuantificaciones(16, -1.0)
        out["fondo_escala"] = {k: v for k, v in fondo["ninguno"].items()
                               if k != "espectro_db"}
        out["jitter"] = jitter()
        out["aliasing"] = aliasing()
    else:
        nombre = f"03_dither_{a.bits}b_{-a.nivel:.0f}dBFS.json"
    (REPO / "resultados" / nombre).write_text(json.dumps(out, indent=1))
    for k, m in res.items():
        print(f"{k:8s} error {m['error_dbfs']:7.1f} dBFS  armónico "
              f"{m['armonico_max_dbc']:6.1f} dBc  modulación "
              f"{m['modulacion_db']:5.1f} dB")


if __name__ == "__main__":
    main()
