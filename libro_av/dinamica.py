"""Procesado de audio: ecualización, dinámica, retardos y reverb.

Fuentes (investigacion/fuentes-verificadas.md):
- Filtros bicuadráticos del «Audio EQ Cookbook» de R. Bristow-Johnson,
  publicado por el W3C como Working Group Note (8 de junio de 2021).
- Compresor de alimentación directa con detector en el dominio
  logarítmico, según D. Giannoulis, M. Massberg y J. D. Reiss,
  «Digital Dynamic Range Compressor Design — A Tutorial and Analysis»,
  JAES 60(6), 399–408 (2012).
- Reverberador de peines en paralelo y pasatodos en serie, según
  M. R. Schroeder, «Natural sounding artificial reverberation»,
  JAES 10(3), 219–223 (1962).
Las señales son arrays de NumPy en coma flotante, con fondo de escala 1.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.signal import lfilter

EPS = 1e-12


def db(x):
    """Amplitud → dB (20 log₁₀), sin fallar con ceros."""
    return 20 * np.log10(np.maximum(np.abs(x), EPS))


def lin(x_db):
    """dB → amplitud."""
    return 10 ** (np.asarray(x_db) / 20)


# --- ecualización -----------------------------------------------------

def biquad(tipo: str, f0: float, fs: float, q: float = 0.7071,
           ganancia_db: float = 0.0):
    """Coeficientes (b, a) normalizados de un filtro del Cookbook.

    tipo: «pasobajo», «pasoalto», «campana», «grave» (estantería
    baja) o «agudo» (estantería alta). En las estanterías, q hace de
    pendiente S (1 = la más empinada sin rizado).
    """
    A = 10 ** (ganancia_db / 40)
    w0 = 2 * math.pi * f0 / fs
    cw, sw = math.cos(w0), math.sin(w0)
    if tipo in ("grave", "agudo"):
        al = sw / 2 * math.sqrt((A + 1 / A) * (1 / q - 1) + 2)
    else:
        al = sw / (2 * q)
    if tipo == "pasobajo":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif tipo == "pasoalto":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif tipo == "campana":
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    elif tipo in ("grave", "agudo"):
        s = 1 if tipo == "grave" else -1
        r = 2 * math.sqrt(A) * al
        b = [A * ((A + 1) - s * (A - 1) * cw + r),
             s * 2 * A * ((A - 1) - s * (A + 1) * cw),
             A * ((A + 1) - s * (A - 1) * cw - r)]
        a = [(A + 1) + s * (A - 1) * cw + r,
             -s * 2 * ((A - 1) + s * (A + 1) * cw),
             (A + 1) + s * (A - 1) * cw - r]
    else:
        raise ValueError(tipo)
    return np.array(b) / a[0], np.array(a) / a[0]


def respuesta(b, a, f, fs):
    """Ganancia en dB del filtro (b, a) a las frecuencias f."""
    z = np.exp(-2j * np.pi * np.asarray(f) / fs)
    return db(np.polyval(b[::-1], z) / np.polyval(a[::-1], z))


def filtrar(x, b, a):
    return lfilter(b, a, x, axis=0)


# --- dinámica ---------------------------------------------------------

def curva_estatica(x_db, umbral, ratio, rodilla=0.0):
    """Nivel de salida (dB) del compresor para un nivel de entrada.

    Rodilla dura si rodilla = 0; si no, transición cuadrática de
    anchura «rodilla» dB centrada en el umbral (Giannoulis et al.).
    """
    x = np.asarray(x_db, float)
    y = np.where(x <= umbral, x, umbral + (x - umbral) / ratio)
    if rodilla > 0:
        d = x - umbral
        en = np.abs(2 * d) <= rodilla
        y = np.where(en, x + (1 / ratio - 1) * (d + rodilla / 2) ** 2
                     / (2 * rodilla), y)
    return y


def coef(tau: float, fs: float) -> float:
    """Coeficiente de un filtro de un polo: e^(−1/(τ fₛ))."""
    return math.exp(-1 / (tau * fs)) if tau > 0 else 0.0


def detector(c_db, fs, ataque, suelta):
    """Detector de pico suave con ramas de ataque y suelta.

    Trabaja sobre la reducción de ganancia en dB: sube con la
    constante de ataque y vuelve a cero con la de suelta.
    """
    aa, ar = coef(ataque, fs), coef(suelta, fs)
    out = np.empty_like(c_db)
    y = 0.0
    for i, c in enumerate(c_db):
        k = aa if c > y else ar
        y = k * y + (1 - k) * c
        out[i] = y
    return out


def compresor(x, fs, umbral=-20.0, ratio=4.0, ataque=0.005,
              suelta=0.1, rodilla=0.0, compensacion=0.0):
    """Compresor de alimentación directa (feed-forward).

    1) nivel de la entrada en dB (máximo de los canales: enlace
       estéreo); 2) reducción deseada c = nivel − curva estática;
    3) suavizado con ataque y suelta; 4) ganancia = −c + compensación.
    Devuelve (salida, ganancia en dB por muestra).
    """
    x = np.asarray(x, float)
    nivel = db(np.max(np.abs(x), axis=1) if x.ndim > 1 else x)
    c = nivel - curva_estatica(nivel, umbral, ratio, rodilla)
    g_db = -detector(c, fs, ataque, suelta) + compensacion
    g = lin(g_db)
    return (x * g[:, None] if x.ndim > 1 else x * g), g_db


def puerta(x, fs, umbral=-50.0, rango=-80.0, ataque=0.001,
           suelta=0.1):
    """Puerta de ruido: atenúa «rango» dB lo que está bajo el umbral."""
    nivel = db(x)
    c = np.where(nivel < umbral, -rango, 0.0)
    g_db = -detector(c, fs, ataque, suelta)
    return x * lin(g_db), g_db


# --- retardos y reverberación -----------------------------------------

def retardo(x, fs, t, realim=0.0, mezcla=0.5):
    """Eco con realimentación: y = x + realim · y[n − D], mezclado."""
    d = int(round(t * fs))
    a = np.zeros(d + 1)
    a[0], a[d] = 1.0, -realim
    b = np.zeros(d + 1)
    b[d] = 1.0
    eco = lfilter(b, a, x)
    return (1 - mezcla) * x + mezcla * eco


def g_peine(d_s: float, t60: float) -> float:
    """Ganancia de un peine de retardo d_s para un T60: 10^(−3 d/T)."""
    return 10 ** (-3 * d_s / t60)


# retardos de los peines (s), sin relación sencilla entre ellos
PEINES = (0.0297, 0.0371, 0.0411, 0.0437)
PASATODOS = ((0.0050, 0.7), (0.0017, 0.7))   # (retardo s, ganancia)


def reverb_schroeder(x, fs, t60=1.5, mezcla=0.3):
    """Reverberador de Schroeder: 4 peines en paralelo y 2 pasatodos."""
    hum = np.zeros_like(x, dtype=float)
    for d_s in PEINES:
        d = int(round(d_s * fs))
        a = np.zeros(d + 1)
        a[0], a[d] = 1.0, -g_peine(d / fs, t60)
        hum += lfilter([0] * d + [1], a, x) / len(PEINES)
    for d_s, g in PASATODOS:
        d = int(round(d_s * fs))
        b = np.zeros(d + 1)
        b[0], b[d] = -g, 1.0
        a = np.zeros(d + 1)
        a[0], a[d] = 1.0, -g
        hum = lfilter(b, a, hum)
    return (1 - mezcla) * x + mezcla * hum
