"""Acústica básica y psicoacústica: niveles, propagación, bandas
críticas, umbrales, enmascaramiento, sonoridad y localización.

Fuentes (investigacion/fuentes-verificadas.md):
- Presión de referencia de 20 µPa: la del nivel de presión sonora.
- Ponderación A: polos de IEC 61672-1:2013 (20,6; 107,7; 737,9 y
  12 194 Hz), con la normalización a 0 dB en 1 kHz.
- Escala Bark y ancho de banda crítico: Zwicker y Terhardt (1980),
  JASA 68, 1523-1525.
- ERB: Glasberg y Moore (1990), Hearing Research 47, 103-138.
- Umbral absoluto y función de dispersión: las aproximaciones que
  recoge Painter y Spanias (2000), Proc. IEEE 88(4), 451-515.
Son modelos ajustados a medidas medias de oyentes jóvenes y sanos;
no sustituyen a las curvas isofónicas de ISO 226:2023.
"""
from __future__ import annotations

import numpy as np

P0 = 20e-6          # Pa, presión de referencia del nivel sonoro
R_AIRE = 287.05     # J/(kg·K), constante del aire seco
P_ATM = 101_325.0   # Pa, presión atmosférica normal


# --- niveles y propagación --------------------------------------------
def nivel_spl(p_rms):
    """Nivel de presión sonora, en dB SPL, de una presión eficaz."""
    return 20 * np.log10(np.asarray(p_rms) / P0)


def presion(spl):
    """Presión eficaz, en Pa, de un nivel en dB SPL."""
    return P0 * 10 ** (np.asarray(spl) / 20)


def suma_incoherente(*niveles):
    """Nivel de varias fuentes incoherentes: se suman potencias."""
    return 10 * np.log10(np.sum(10 ** (np.asarray(niveles) / 10)))


def velocidad_sonido(t_c: float = 20.0) -> float:
    """c = 331,3 · √(1 + T/273,15) m/s, gas ideal (aire seco)."""
    return 331.3 * np.sqrt(1 + t_c / 273.15)


def densidad_aire(t_c: float = 20.0, p: float = P_ATM) -> float:
    """ρ = p / (R·T), en kg/m³."""
    return p / (R_AIRE * (t_c + 273.15))


def impedancia_aire(t_c: float = 20.0) -> float:
    """Impedancia característica ρ·c, en Pa·s/m (rayl)."""
    return densidad_aire(t_c) * velocidad_sonido(t_c)


def intensidad(spl, t_c: float = 20.0):
    """Intensidad de una onda plana, I = p²/(ρc), en W/m²."""
    return presion(spl) ** 2 / impedancia_aire(t_c)


def nivel_a_distancia(l1, r1, r2):
    """Campo libre, fuente puntual: −20·log10(r2/r1) dB."""
    return l1 - 20 * np.log10(r2 / r1)


def longitud_onda(f, t_c: float = 20.0):
    return velocidad_sonido(t_c) / np.asarray(f)


# --- ponderación A (IEC 61672-1:2013) ---------------------------------
def _ra(f):
    f2 = np.asarray(f, dtype=float) ** 2
    return (12194.0 ** 2 * f2 ** 2) / (
        (f2 + 20.6 ** 2)
        * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2))
        * (f2 + 12194.0 ** 2))


def ponderacion_a(f):
    """Ganancia de la ponderación A, en dB (0 dB en 1 kHz)."""
    return 20 * np.log10(_ra(f) / _ra(1000.0))


# --- bandas críticas --------------------------------------------------
def bark(f):
    """Tasa de banda crítica (Zwicker y Terhardt, 1980), en Bark."""
    f = np.asarray(f, dtype=float)
    return (13 * np.arctan(0.00076 * f)
            + 3.5 * np.arctan((f / 7500) ** 2))


def ancho_critico(f):
    """Ancho de banda crítico (Zwicker y Terhardt, 1980), en Hz."""
    f = np.asarray(f, dtype=float)
    return 25 + 75 * (1 + 1.4 * (f / 1000) ** 2) ** 0.69


def erb(f):
    """Ancho rectangular equivalente (Glasberg y Moore, 1990), Hz."""
    return 24.7 * (4.37 * np.asarray(f, dtype=float) / 1000 + 1)


def numero_erb(f):
    """Número de ERB por debajo de f (escala ERB-rate)."""
    return 21.4 * np.log10(1 + 0.00437 * np.asarray(f, dtype=float))


# --- umbrales y enmascaramiento ---------------------------------------
def umbral_absoluto(f):
    """Umbral de audición en silencio (aproximación de Terhardt que
    recogen Painter y Spanias, 2000), en dB SPL."""
    k = np.asarray(f, dtype=float) / 1000
    return (3.64 * k ** -0.8 - 6.5 * np.exp(-0.6 * (k - 3.3) ** 2)
            + 1e-3 * k ** 4)


def dispersion(dz):
    """Función de dispersión de Schroeder (en Painter y Spanias,
    2000), en dB, para dz = z_sonda − z_masc en Bark."""
    x = np.asarray(dz, dtype=float) + 0.474
    return 15.81 + 7.5 * x - 17.5 * np.sqrt(1 + x ** 2)


def umbral_enmascarado(f, f_masc: float, l_masc: float,
                       desfase: float = 10.0):
    """Umbral de una sonda de frecuencia f ante un tono enmascarador
    (f_masc, l_masc en dB SPL), en dB SPL.

    Modelo del libro: nivel del enmascarador, más la dispersión a la
    distancia en Bark, menos un desfase en dB que es un SUPUESTO del
    modelo (depende de si enmascarador y sonda son tonos o ruido).
    El umbral nunca baja del umbral en silencio.
    """
    dz = bark(f) - bark(f_masc)
    mas = l_masc + dispersion(dz) - desfase
    return np.maximum(mas, umbral_absoluto(f))


# --- sonoridad --------------------------------------------------------
def fonios_a_sonios(ln):
    """Sonoridad en sonios desde el nivel en fonios (por encima de
    unos 40 fonios): N = 2^((LN − 40)/10)."""
    return 2 ** ((np.asarray(ln, dtype=float) - 40) / 10)


def sonios_a_fonios(n):
    return 40 + 10 * np.log2(np.asarray(n, dtype=float))


# --- localización -----------------------------------------------------
def itd_esfera(azimut_rad, radio: float = 0.0875, t_c: float = 20.0):
    """Diferencia interaural de tiempo de una cabeza esférica, en s:
    (a/c)·(θ + sen θ), fuente lejana, 0 ≤ θ ≤ π/2."""
    th = np.asarray(azimut_rad, dtype=float)
    return radio / velocidad_sonido(t_c) * (th + np.sin(th))


def frecuencia_ambiguedad_itd(radio: float = 0.0875,
                              t_c: float = 20.0) -> float:
    """Frecuencia a la que media longitud de onda iguala la ITD
    máxima (θ = 90°): por encima, la fase interaural es ambigua."""
    return 1 / (2 * float(itd_esfera(np.pi / 2, radio, t_c)))


# --- señales de prueba ------------------------------------------------
def tono(f: float, dur: float, fs: int = 48_000, amplitud: float = 1.0,
         rampa: float = 0.01) -> np.ndarray:
    """Tono senoidal con rampas de coseno alzado, sin clics."""
    n = int(round(dur * fs))
    t = np.arange(n) / fs
    x = amplitud * np.sin(2 * np.pi * f * t)
    m = int(round(rampa * fs))
    if m:
        v = 0.5 - 0.5 * np.cos(np.pi * np.arange(m) / m)
        x[:m] *= v
        x[-m:] *= v[::-1]
    return x
