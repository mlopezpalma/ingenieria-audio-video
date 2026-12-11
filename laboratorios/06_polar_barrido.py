"""Laboratorio 6 — diagrama polar de un micrófono con un barrido.

Mide el diagrama polar de un micrófono girándolo de 10 en 10 grados
frente a un altavoz que reproduce un barrido senoidal exponencial
(método de Farina, AES 108.ª convención, 2000). En cada ángulo:
  1. graba la respuesta al barrido;
  2. la convoluciona con el filtro inverso y obtiene la respuesta
     al impulso;
  3. la recorta con una ventana que deja fuera la primera reflexión
     de la sala;
  4. calcula el nivel en bandas de tercio de octava.
Con los niveles de 0° a 180° calcula el índice de directividad.

Sin micrófono ni sala, el script simula un micrófono virtual:
un cardioide de primer orden con una cápsula de 12 mm de radio que
se comporta como un pistón (pierde agudos fuera del eje), una
reflexión en una pared lateral (llega a 4 ms, con ganancia 0,3,
desde 60° a un lado del altavoz) y ruido de fondo a −50 dB.
Todo es sintético y la semilla es fija.
Con grabaciones reales: --wav CARPETA con archivos «ang_NNN.wav»
(mono, 48 kHz, grabados con barrido.wav, que escribe --exportar).

Uso: python laboratorios/06_polar_barrido.py [--exportar CARPETA]
     python laboratorios/06_polar_barrido.py --wav CARPETA
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve
from scipy.special import j1

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import microfonos as M  # noqa: E402

FS = 48_000
F1, F2, T = 20.0, 20_000.0, 2.0      # barrido: 20 Hz–20 kHz en 2 s
ANGULOS = np.arange(0, 181, 10)      # simetría axial: 0–180°
BANDAS = [500, 1000, 2000, 4000, 8000, 16000]
RADIO = 0.012                        # m, radio de la cápsula virtual
REFLEXION = (0.004, 0.3, 60.0)       # retardo (s), ganancia, grados
SEMILLA = 6


def barrido() -> tuple[np.ndarray, np.ndarray]:
    """Barrido exponencial y su filtro inverso (Farina, 2000)."""
    t = np.arange(int(T * FS)) / FS
    R = np.log(F2 / F1)
    x = np.sin(2 * np.pi * F1 * T / R * (np.exp(t * R / T) - 1))
    # inverso: barrido invertido en el tiempo, con una envolvente
    # que baja 6 dB por octava para compensar su espectro rosa
    inv = x[::-1] * np.exp(-t * R / T)
    return x, inv


def h_virtual(theta: float, n: int) -> np.ndarray:
    """Respuesta en frecuencia del micrófono virtual a theta grados.

    Cardioide (a = 0,5) por la directividad de un pistón de radio
    RADIO: 2·J1(ka·sen θ)/(ka·sen θ).
    """
    f = np.fft.rfftfreq(n, 1 / FS)
    ka = 2 * np.pi * f / M.C_AIRE * RADIO * np.sin(np.radians(theta))
    piston = np.ones_like(ka)
    nz = ka > 1e-9
    piston[nz] = 2 * j1(ka[nz]) / ka[nz]
    return float(M.polar(theta, 0.5)) * piston


def grabar_virtual(x: np.ndarray, theta: float, rng,
                   tau: float = REFLEXION[0]) -> np.ndarray:
    """Lo que «graba» el micrófono virtual a theta grados."""
    n = len(x) + FS // 2
    X = np.fft.rfft(x, n)
    f = np.fft.rfftfreq(n, 1 / FS)
    retardo = 0.001                          # 1 ms de vuelo directo
    _, g, lado = REFLEXION
    directo = h_virtual(theta, n) * np.exp(-2j * np.pi * f * retardo)
    # la reflexión llega desde otra dirección: otro punto del polar
    refl = g * h_virtual(abs(theta - lado), n) \
        * np.exp(-2j * np.pi * f * (retardo + tau))
    y = np.fft.irfft(X * (directo + refl), n)
    return y + 3e-3 * rng.standard_normal(n)


def respuesta_impulso(y: np.ndarray, inv: np.ndarray) -> np.ndarray:
    h = fftconvolve(y, inv)
    return h[len(inv) - 1:]          # el instante 0 queda al principio


def niveles_bandas(h: np.ndarray, pico: int,
                   ventana_s: float | None) -> dict[int, float]:
    """Nivel (dB) en tercios de octava de la respuesta recortada.

    ventana_s: duración tras el pico (None: sin recortar, 0,5 s).
    La ventana empieza 0,5 ms antes del pico y acaba con medio
    Hann de 0,5 ms para no crear un escalón.
    """
    ini = pico - int(0.0005 * FS)
    largo = int((ventana_s or 0.5) * FS)
    seg = h[ini:ini + largo].copy()
    caida = int(0.0005 * FS)
    seg[-caida:] *= np.hanning(2 * caida)[caida:]
    n = 1 << 16                       # 1,4 Hz de resolución
    H = np.abs(np.fft.rfft(seg, n)) ** 2
    f = np.fft.rfftfreq(n, 1 / FS)
    out = {}
    for fc in BANDAS:
        sel = (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
        out[fc] = 10 * np.log10(H[sel].mean())
    return out


def medir(grabaciones: dict[int, np.ndarray], inv: np.ndarray,
          ventana_s: float | None) -> dict:
    hs = {a: respuesta_impulso(y, inv) for a, y in grabaciones.items()}
    pico = int(np.argmax(np.abs(hs[0])))     # el del eje manda
    crudo = {a: niveles_bandas(h, pico, ventana_s)
             for a, h in hs.items()}
    polar = {fc: [round(crudo[a][fc] - crudo[0][fc], 2)
                  for a in ANGULOS] for fc in BANDAS}
    di = {fc: round(M.di_numerico(ANGULOS, polar[fc]), 2)
          for fc in BANDAS}
    return {"ventana_ms": None if ventana_s is None
            else 1000 * ventana_s, "polar_db": polar, "di_db": di}


def ejecutar(wav: Path | None = None) -> dict:
    x, inv = barrido()
    rng = np.random.default_rng(SEMILLA)
    if wav is None:
        grab = {int(a): grabar_virtual(x, a, rng) for a in ANGULOS}
        fuente = "virtual"
    else:
        from scipy.io import wavfile
        grab = {}
        for a in ANGULOS:
            fs, y = wavfile.read(wav / f"ang_{a:03d}.wav")
            assert fs == FS, "graba a 48 kHz"
            grab[int(a)] = y.astype(float) / np.abs(y).max()
        fuente = str(wav)
    r = {"fuente": fuente, "fs": FS, "barrido": [F1, F2, T],
         "angulos": [int(a) for a in ANGULOS], "bandas": BANDAS,
         "modelo_di_cardioide": round(M.indice_directividad(0.5), 2),
         "radio_capsula_m": RADIO, "reflexion": list(REFLEXION),
         "numpy": np.__version__}
    r["con_ventana"] = medir(grab, inv, 0.003)
    r["sin_ventana"] = medir(grab, inv, None)
    r["ventana_1ms"] = medir(grab, inv, 0.001)
    if wav is None:   # ejercicio 7: la pared más cerca (2 ms)
        cerca = {int(a): grabar_virtual(x, a, rng, 0.002)
                 for a in ANGULOS}
        r["pared_2ms"] = medir(cerca, inv, 0.003)
    return r


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", type=Path)
    ap.add_argument("--exportar", type=Path)
    a = ap.parse_args(argv)
    if a.exportar:
        from scipy.io import wavfile
        a.exportar.mkdir(parents=True, exist_ok=True)
        x, _ = barrido()
        wavfile.write(a.exportar / "barrido.wav", FS,
                      (0.5 * x).astype(np.float32))
        print(a.exportar / "barrido.wav")
        return
    r = ejecutar(a.wav)
    nombre = "06_polar_barrido.json" if a.wav is None \
        else "06_polar_real.json"
    salida = REPO / "resultados" / nombre
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(salida)


if __name__ == "__main__":
    main()
