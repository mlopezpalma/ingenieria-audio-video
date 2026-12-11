"""Acústica de salas: reverberación, modos, aislamiento y medida.

Fórmulas de acústica física (hipótesis en el capítulo 9) y criterios
de UIT-R BS.1116-3 (2015) para salas de escucha, en
investigacion/fuentes-verificadas.md:
- tiempo de reverberación medio Tm = 0,25 (V / 100 m³)^(1/3) s entre
  200 Hz y 4 kHz;
- superficie de 20 a 60 m² (estéreo) y de 30 a 70 m² (multicanal);
- proporciones 1,1 w/h ≤ l/h ≤ 4,5 w/h − 4, con l/h < 3 y w/h < 3;
- ruido de fondo no mayor que NR 10, y nunca que NR 15.
La medida sigue el método del barrido exponencial (Farina, 2000) y la
integración inversa de Schroeder (1965), como ISO 3382-2.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt
from libro_av.psicoacustica import suma_incoherente, velocidad_sonido

RHO = 1.21          # densidad del aire a 20 °C, kg/m³


def c_sonido(t_c: float = 20.0) -> float:
    """Velocidad del sonido en el aire seco (m/s): la del capítulo 2."""
    return float(velocidad_sonido(t_c))


C = round(c_sonido(20.0))          # 343 m/s


def k_sabine(c: float = C) -> float:
    """Constante de Sabine 24 ln 10 / c (≈ 0,161 s/m)."""
    return 24 * math.log(10) / c


def area_absorcion(superficies, m_aire: float = 0.0,
                   volumen: float = 0.0) -> float:
    """A = Σ Sᵢ αᵢ + 4 m V, en m² (sabinios métricos)."""
    return sum(s * a for s, a in superficies) + 4 * m_aire * volumen


def sabine(volumen: float, a: float) -> float:
    """T = 0,161 V / A (s). Campo difuso y absorción pequeña."""
    return k_sabine() * volumen / a


def eyring(volumen: float, s_total: float, alfa: float) -> float:
    """T = 0,161 V / (−S ln(1 − ᾱ)) (s). Válida con ᾱ grande."""
    return k_sabine() * volumen / (-s_total * math.log(1 - alfa))


def caja(l: float, w: float, h: float):
    """Superficies (suelo, techo, paredes) de una sala rectangular."""
    return {"suelo": l * w, "techo": l * w,
            "paredes_l": 2 * l * h, "paredes_w": 2 * w * h}


def modos(l, w, h, fmax, c=C):
    """Modos propios de una sala rectangular de paredes rígidas.

    f = (c/2) √((nx/l)² + (ny/w)² + (nz/h)²). Devuelve una lista de
    (f, (nx, ny, nz), tipo) ordenada, con tipo axial, tangencial u
    oblicuo según cuántos índices no son nulos.
    """
    out = []
    nmax = [int(2 * fmax * d / c) + 1 for d in (l, w, h)]
    for nx in range(nmax[0] + 1):
        for ny in range(nmax[1] + 1):
            for nz in range(nmax[2] + 1):
                if nx == ny == nz == 0:
                    continue
                f = c / 2 * math.sqrt((nx / l) ** 2 + (ny / w) ** 2
                                      + (nz / h) ** 2)
                if f <= fmax:
                    k = sum(n > 0 for n in (nx, ny, nz))
                    tipo = ("axial", "tangencial", "oblicuo")[k - 1]
                    out.append((f, (nx, ny, nz), tipo))
    return sorted(out)


def f_schroeder(t60: float, volumen: float) -> float:
    """Frecuencia de Schroeder ≈ 2000 √(T/V) (Hz)."""
    return 2000 * math.sqrt(t60 / volumen)


def distancia_critica(volumen: float, t60: float, q: float = 1.0):
    """Distancia a la que el campo directo iguala al reverberante (m).

    r = √(Q A / (16 π)) con A = 0,161 V / T: ≈ 0,057 √(Q V / T).
    """
    a = k_sabine() * volumen / t60
    return math.sqrt(q * a / (16 * math.pi))


def ley_de_masa(m: float, f: float, c: float = C) -> float:
    """Aislamiento de una pared simple en incidencia normal (dB).

    R₀ = 20 log₁₀(π f m / (ρ c)): masa por unidad de superficie m en
    kg/m², por encima de la resonancia y por debajo de la coincidencia.
    """
    return 20 * math.log10(math.pi * f * m / (RHO * c))


def tm_bs1116(volumen: float) -> float:
    """Tiempo de reverberación medio de BS.1116-3 (s)."""
    return 0.25 * (volumen / 100) ** (1 / 3)


def proporciones_bs1116(l, w, h) -> bool:
    """¿Cumple la sala las proporciones de BS.1116-3?"""
    return (1.1 * w / h <= l / h <= 4.5 * w / h - 4
            and l / h < 3 and w / h < 3)


def suma_niveles(niveles_db) -> float:
    """Suma de energías: 10 log₁₀ Σ 10^(Lᵢ/10) (la del capítulo 2)."""
    return float(suma_incoherente(*niveles_db))


# --- medida con barrido exponencial ---------------------------------

def barrido(f1, f2, segundos, fs):
    """Barrido senoidal exponencial y su filtro inverso (Farina).

    x(t) = sen(2π f₁ L (e^(t/L) − 1)), con L = T / ln(f₂/f₁). El
    inverso es x invertido en el tiempo con una envolvente e^(−t/L)
    que compensa los −3 dB/octava de energía del barrido.
    """
    t = np.arange(int(segundos * fs)) / fs
    lr = segundos / math.log(f2 / f1)
    x = np.sin(2 * np.pi * f1 * lr * (np.exp(t / lr) - 1))
    ramp = int(0.01 * fs)                  # rampas de 10 ms
    v = np.ones_like(x)
    v[:ramp] = np.linspace(0, 1, ramp)
    v[-ramp:] = np.linspace(1, 0, ramp)
    x = x * v
    inv = x[::-1] * np.exp(-t / lr)
    return x, inv


def deconvolucion(y, inv):
    """Respuesta al impulso: grabación convolucionada con el inverso."""
    h = fftconvolve(y, inv)
    h = h[len(inv) - 1:]                   # el instante 0 del impulso
    return h / np.max(np.abs(h))


def octava(h, fc, fs, orden=4):
    """Filtro de octava (Butterworth, fase cero) centrado en fc."""
    sos = butter(orden, [fc / 2 ** 0.5, fc * 2 ** 0.5], "bandpass",
                 fs=fs, output="sos")
    return sosfiltfilt(sos, h)


def curva_schroeder(h, fs, compensar=True):
    """Curva de caída de energía (dB) por integración inversa.

    Con compensar, estima la potencia del ruido en el último 10 % de
    la respuesta, corta donde la energía cae a ese nivel y resta el
    ruido antes de integrar (para que la cola no se aplane).
    """
    e = np.asarray(h, float) ** 2
    if compensar:
        ruido = e[int(0.9 * len(e)):].mean()
        k = int(0.01 * fs)                 # envolvente en 10 ms
        env = np.convolve(e, np.ones(k) / k, mode="same")
        cruce = np.argmax(env < 2 * ruido) or len(e)
        e = np.clip(e[:cruce] - ruido, 0, None)
    edc = np.cumsum(e[::-1])[::-1]
    with np.errstate(divide="ignore"):
        return 10 * np.log10(edc / edc[0])


def t_reverb(edc, fs, desde=-5.0, hasta=-25.0) -> float:
    """Tiempo de reverberación por ajuste lineal de la curva (s).

    T20: de −5 a −25 dB; T30: de −5 a −35 dB; EDT: de 0 a −10 dB.
    La pendiente se extrapola a 60 dB de caída.
    """
    i = np.nonzero((edc <= desde) & (edc >= hasta))[0]
    if i.size < 10:
        return float("nan")
    t = i / fs
    pend, _ = np.polyfit(t, edc[i], 1)
    return -60.0 / pend


def ri_sintetica(t60_bandas: dict, fs, segundos, semilla=0,
                 retardo=0.005):
    """Respuesta al impulso sintética de una sala (modelo estadístico).

    Ruido blanco filtrado por octavas, cada banda con su caída
    exponencial e^(−6,91 t / T): la energía cae 60 dB en T segundos.
    Añade el sonido directo tras un retardo. Es el modelo de campo
    difuso de la teoría de Sabine, no una simulación geométrica.
    """
    rng = np.random.default_rng(semilla)
    n = int(segundos * fs)
    t = np.arange(n) / fs
    h = np.zeros(n)
    for fc, t60 in t60_bandas.items():
        b = octava(rng.standard_normal(n), fc, fs, orden=2)
        h += b * np.exp(-6.91 * t / t60)
    d = int(retardo * fs)
    h = np.concatenate([np.zeros(d), h])[:n]
    h /= np.max(np.abs(h))
    h[d] += 1.0                             # sonido directo
    return h / np.max(np.abs(h))
