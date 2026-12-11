"""Postproducción de sonido: restauración, fundidos, stems y mezcla
por canales (capítulo 19). La sonoridad y el pico verdadero están en
libro_av.sonoridad (BS.1770-5 y EBU R 128), que este módulo usa.

Fuentes (investigacion/fuentes-verificadas.md):
- Mezcla descendente 5.1 → 2.0: coeficientes de UIT-R BS.775 (−3 dB
  para el central y los envolventes; el canal LFE no se suma).
- Restauración: filtros de muesca IIR (scipy.signal.iirnotch) y
  sustracción espectral clásica (Boll, 1979) con suelo espectral.
Solo NumPy y SciPy.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

from libro_av.psicoacustica import suma_incoherente

FS = 48_000


# --- medida ----------------------------------------------------------
def db(x: float) -> float:
    return float(10 * np.log10(x))


def rms_dbfs(x: np.ndarray) -> float:
    """Nivel eficaz en dBFS (seno de pico 1 = −3,01 dBFS)."""
    return db(np.mean(np.asarray(x, float) ** 2))


def snr_db(limpia: np.ndarray, procesada: np.ndarray) -> float:
    """Relación entre la señal limpia y el error de la procesada."""
    e = np.asarray(procesada) - np.asarray(limpia)
    return db(np.mean(limpia ** 2) / np.mean(e ** 2))


def suma_niveles(niveles_db, coherentes: bool = False) -> float:
    """Nivel de la suma de señales de niveles dados: incoherentes
    suman potencias; coherentes y en fase suman amplitudes."""
    n = np.asarray(niveles_db, float)
    if coherentes:
        return float(20 * np.log10(np.sum(10 ** (n / 20))))
    return float(suma_incoherente(*n))   # la del capítulo 2


# --- restauración ----------------------------------------------------
def quitar_zumbido(x: np.ndarray, f0: float = 50.0, armonicos: int = 6,
                   q: float = 30.0, fs: int = FS) -> np.ndarray:
    """Cascada de muescas en f0 y sus armónicos (ancho de banda f/q),
    con filtrado de ida y vuelta (sin desfase)."""
    y = np.asarray(x, float)
    for k in range(1, armonicos + 1):
        b, a = signal.iirnotch(k * f0, q, fs)
        y = signal.filtfilt(b, a, y)
    return y


def detectar_clics(x: np.ndarray, k: float = 8.0) -> np.ndarray:
    """Índices de muestras impulsivas: la segunda diferencia supera k
    veces su desviación robusta (1,4826 · mediana de |d2|)."""
    d2 = np.abs(np.diff(x, 2, prepend=x[0], append=x[-1]))
    umbral = k * 1.4826 * np.median(d2)
    return np.flatnonzero(d2 > umbral)


def reparar_clics(x: np.ndarray, indices: np.ndarray,
                  ancho: int = 3) -> np.ndarray:
    """Sustituye cada clic (± ancho muestras) por una interpolación
    cúbica de las muestras buenas de alrededor."""
    y = np.asarray(x, float).copy()
    malo = np.zeros(len(y), bool)
    for i in indices:
        malo[max(0, i - ancho):i + ancho + 1] = True
    buenas = np.flatnonzero(~malo)
    from scipy.interpolate import CubicSpline
    cs = CubicSpline(buenas, y[buenas])
    y[malo] = cs(np.flatnonzero(malo))
    return y


def sustraccion_espectral(x: np.ndarray, ruido: np.ndarray,
                          alfa: float = 2.0, suelo: float = 0.05,
                          nfft: int = 1024, fs: int = FS) -> np.ndarray:
    """Resta alfa veces el espectro de potencia medio del ruido (medido
    en un tramo de «room tone») y deja un suelo para no crear huecos."""
    _, _, r = signal.stft(ruido, fs, nperseg=nfft)
    pr = np.mean(np.abs(r) ** 2, axis=1, keepdims=True)
    _, _, X = signal.stft(x, fs, nperseg=nfft)
    px = np.abs(X) ** 2
    g = np.sqrt(np.maximum(1 - alfa * pr / np.maximum(px, 1e-20),
                           suelo ** 2))
    _, y = signal.istft(g * X, fs, nperseg=nfft)
    return y[:len(x)]


# --- fundidos --------------------------------------------------------
def fundido(t: np.ndarray, ley: str = "potencia"):
    """Ganancias de salida y entrada de un fundido cruzado, t de 0 a 1.
    «amplitud»: lineal (suma 1); «potencia»: seno y coseno (suma de
    cuadrados 1)."""
    t = np.asarray(t, float)
    if ley == "amplitud":
        return 1 - t, t
    return np.cos(np.pi * t / 2), np.sin(np.pi * t / 2)


def nivel_fundido(t: float, ley: str, coherentes: bool) -> float:
    """Nivel (dB) de la suma en el instante t si las dos señales tienen
    el mismo nivel: coherentes suman amplitud; si no, potencia."""
    gs, ge = fundido(np.array([t]), ley)
    if coherentes:
        return float(20 * np.log10(gs[0] + ge[0]))
    return float(10 * np.log10(gs[0] ** 2 + ge[0] ** 2))


# --- canales ---------------------------------------------------------
def downmix_51(l, r, c, lfe, ls, rs, k: float = 10 ** (-3 / 20)):
    """Mezcla descendente 5.1 → 2.0 (Lo/Ro) de BS.775: el central y
    los envolventes a −3 dB; el LFE no se suma."""
    return l + k * c + k * ls, r + k * c + k * rs


def residuo_nulo_db(mezcla: np.ndarray, stems: list) -> float:
    """Prueba de nulo: nivel del residuo mezcla − Σ stems frente a la
    mezcla, en dB (−∞ si es exacta)."""
    res = mezcla - np.sum(stems, axis=0)
    p = np.mean(res ** 2)
    return float("-inf") if p == 0 else db(p / np.mean(mezcla ** 2))
