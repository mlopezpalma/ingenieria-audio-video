"""Audio digital: muestreo, aliasing, cuantificación, dither, jitter
y medida de un conversor con la FFT.

Fuentes (investigacion/fuentes-verificadas.md):
- Teoría del dither: Lipshitz, Wannamaker y Vanderkooy (1992),
  JAES 40(5), 355-375.
- Escala: una muestra de N bits en complemento a dos va de −2^(N−1)
  a 2^(N−1) − 1; el fondo de escala es 1,0 en coma flotante.
- Límite de 4 GiB de WAV/BWF (campo de tamaño RIFF de 32 bits) y su
  solución, RF64 (EBU Tech 3306) y BW64 (UIT-R BS.2088).
"""
from __future__ import annotations

import math

import numpy as np


# --- muestreo ---------------------------------------------------------
def alias(f: float, fs: float) -> float:
    """Frecuencia aparente de un tono f muestreado a fs (0..fs/2)."""
    r = math.fmod(f, fs)
    return fs - r if r > fs / 2 else r


# --- cuantificación ---------------------------------------------------
def snr_ideal(bits: int) -> float:
    """SNR de un seno a fondo de escala con error uniforme, en dB:
    20·log10(2^N) + 10·log10(3/2) ≈ 6,02·N + 1,76."""
    return 20 * math.log10(2 ** bits) + 10 * math.log10(1.5)


def ruido_cuantificacion_dbfs(bits: int, dither: str = "ninguno"):
    """Potencia del error, en dB respecto a la de un seno a fondo de
    escala. RPDF suma Δ²/12 y TPDF, 2Δ²/12 al error de Δ²/12."""
    k = {"ninguno": 1, "rpdf": 2, "tpdf": 3}[dither]
    return -snr_ideal(bits) + 10 * math.log10(k)


def cuantificar(x, bits: int, dither: str = "ninguno", rng=None):
    """Cuantificador de paso Δ = 2/2^N (fondo de escala ±1), con
    dither no sustractivo RPDF (±Δ/2) o TPDF (±Δ). Recorta."""
    x = np.asarray(x, dtype=float)
    q = 2.0 / 2 ** bits
    if dither != "ninguno":
        rng = rng or np.random.default_rng(0)
        d = rng.uniform(-q / 2, q / 2, x.shape)
        if dither == "tpdf":
            d = d + rng.uniform(-q / 2, q / 2, x.shape)
        x = x + d
    n = np.clip(np.round(x / q), -2 ** (bits - 1), 2 ** (bits - 1) - 1)
    return n * q


def dbfs_seno(amplitud: float) -> float:
    """Nivel de un seno de amplitud dada (fondo de escala = 1)."""
    return 20 * math.log10(amplitud)


def caida_retencion(f: float, fs: float) -> float:
    """Respuesta de un conversor con retención de orden cero (escalón
    de duración 1/fs) a la frecuencia f: 20·log10|sinc(f/fs)| dB."""
    return 20 * math.log10(abs(np.sinc(f / fs)))


def ganancia_sobremuestreo(osr: float) -> float:
    """dB de SNR en la banda útil al sobremuestrear osr veces sin
    conformar el ruido: el mismo ruido se reparte en osr veces más
    banda y se filtra la que sobra."""
    return 10 * math.log10(osr)


def ruido_termico(r_ohm: float, banda_hz: float, t_k: float = 293.15):
    """Tensión eficaz de ruido térmico de una resistencia, en V:
    √(4·k·T·R·B) (Johnson-Nyquist)."""
    return math.sqrt(4 * 1.380649e-23 * t_k * r_ohm * banda_hz)


def dbu(v_rms: float) -> float:
    """Nivel en dBu (referencia 0,775 V eficaces)."""
    return 20 * math.log10(v_rms / 0.775)


# --- jitter -----------------------------------------------------------
def snr_jitter(f: float, sigma_s: float) -> float:
    """SNR que deja un jitter aleatorio de σ segundos a un seno de
    frecuencia f a fondo de escala: −20·log10(2π·f·σ)."""
    return -20 * math.log10(2 * math.pi * f * sigma_s)


def jitter_maximo(f: float, snr_db: float) -> float:
    """σ que deja una SNR dada para un seno de frecuencia f, en s."""
    return 10 ** (-snr_db / 20) / (2 * math.pi * f)


# --- archivos ---------------------------------------------------------
def duracion_max_wav(fs: float, bits: int, canales: int,
                     limite: float = 2 ** 32, cabecera: int = 0):
    """Segundos que caben en un WAV con tamaño de 32 bits (4 GiB)."""
    return (limite - cabecera) / (fs * bits / 8 * canales)


# --- medida con la FFT ------------------------------------------------
def frecuencia_coherente(f: float, fs: float, n: int) -> float:
    """Frecuencia más cercana a f con un número entero (impar) de
    periodos en n muestras: la FFT no necesita ventana."""
    k = int(round(f * n / fs))
    k += 1 - k % 2
    return k * fs / n


def analizar(y, x_ideal, fs: float, f0: float, armonicos: int = 9):
    """Mide la salida y de un cuantificador frente a la entrada ideal.

    Devuelve, en dB: nivel del tono (dBFS), error total (dBFS, como
    potencia respecto a un seno a fondo de escala), SINAD, armónico
    mayor (dBc) y la variación de la potencia del error según el valor
    de la señal (modulación del ruido).
    """
    y = np.asarray(y, float)
    n = len(y)
    Y = np.fft.rfft(y) / n
    p = 2 * np.abs(Y) ** 2               # potencia por bin (seno: A²/2)
    k0 = int(round(f0 * n / fs))
    ref = 0.5                            # seno a fondo de escala
    tono = p[k0]
    harm = []
    for h in range(2, armonicos + 1):
        k = int(round(alias(h * f0, fs) * n / fs))
        harm.append(p[k])
    err = y - x_ideal
    e2 = float(np.mean(err ** 2))
    # modulación del ruido: potencia del error en 8 franjas de x
    cortes = np.quantile(x_ideal, np.linspace(0, 1, 9)[1:-1])
    bandas = np.digitize(x_ideal, cortes)
    pot = [np.mean(err[bandas == b] ** 2) for b in range(8)]
    return {
        "tono_dbfs": 10 * math.log10(tono / ref),
        "error_dbfs": 10 * math.log10(e2 / ref),
        "sinad_db": 10 * math.log10(tono / (float(np.sum(p[1:]))
                                            - tono)),
        "armonico_max_dbc": 10 * math.log10(max(harm) / tono),
        "modulacion_db": 10 * math.log10(max(pot) / min(pot)),
        "espectro_db": (10 * np.log10(np.maximum(p, 1e-30) / ref)),
    }
