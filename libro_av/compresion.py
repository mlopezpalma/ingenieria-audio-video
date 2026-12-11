"""Compresión de vídeo: transformada, cuantificación, métricas y
comparación de curvas tasa-calidad (capítulo 17).

Fuentes (investigacion/fuentes-verificadas.md):
- PSNR: definición clásica, 10·log10(MAX²/ECM).
- SSIM: Wang et al. (2004), IEEE TIP 13(4), con K1 = 0,01, K2 = 0,03
  y ventana gaussiana de 11 × 11 y σ = 1,5.
- Paso de cuantificación de H.264 y HEVC: se duplica cada 6 QP;
  Qstep = 1 con QP = 4 (UIT-T H.264 y H.265).
- Diferencia de Bjøntegaard (BD-rate): VCEG-M33 (2001).
Solo NumPy.
"""
from __future__ import annotations

import math

import numpy as np


# --- transformada ----------------------------------------------------
def matriz_dct(n: int = 8) -> np.ndarray:
    """Matriz de la DCT-II ortonormal de n puntos (filas = bases)."""
    k = np.arange(n)[:, None]
    i = np.arange(n)[None, :]
    c = np.cos(np.pi * (2 * i + 1) * k / (2 * n))
    c[0] *= 1 / math.sqrt(2)
    return c * math.sqrt(2 / n)


def dct2(bloque: np.ndarray) -> np.ndarray:
    """DCT bidimensional de un bloque cuadrado: C · X · Cᵀ."""
    c = matriz_dct(bloque.shape[0])
    return c @ bloque @ c.T


def idct2(coef: np.ndarray) -> np.ndarray:
    c = matriz_dct(coef.shape[0])
    return c.T @ coef @ c


def zigzag(n: int = 8) -> list[tuple[int, int]]:
    """Orden en zigzag de las posiciones de un bloque n × n."""
    return sorted(((i, j) for i in range(n) for j in range(n)),
                  key=lambda p: (p[0] + p[1],
                                 p[0] if (p[0] + p[1]) % 2 else p[1]))


def energia_acumulada(coef: np.ndarray) -> np.ndarray:
    """Fracción de la energía (sin la media) en los k primeros
    coeficientes del zigzag, k = 1…n²."""
    e = np.array([coef[i, j] ** 2 for i, j in zigzag(coef.shape[0])])
    e[0] = 0.0                       # la componente continua aparte
    return np.cumsum(e) / e.sum()


# --- cuantificación --------------------------------------------------
def qstep(qp: float) -> float:
    """Paso de cuantificación de H.264/HEVC: 1 en QP 4, ×2 cada 6."""
    return 2 ** ((qp - 4) / 6)


def cuantificar(coef: np.ndarray, paso: float) -> np.ndarray:
    """Cuantificador uniforme con redondeo al entero más próximo."""
    return np.round(coef / paso)


# --- métricas --------------------------------------------------------
def ecm(a: np.ndarray, b: np.ndarray) -> float:
    d = np.asarray(a, float) - np.asarray(b, float)
    return float(np.mean(d * d))


def psnr(a: np.ndarray, b: np.ndarray, maximo: float = 255) -> float:
    """PSNR en dB; infinita si las imágenes son iguales."""
    e = ecm(a, b)
    return math.inf if e == 0 else 10 * math.log10(maximo ** 2 / e)


def psnr_de_ecm(e: float, bits: int = 8) -> float:
    return 10 * math.log10((2 ** bits - 1) ** 2 / e)


def _gauss(n: int = 11, sigma: float = 1.5) -> np.ndarray:
    x = np.arange(n) - (n - 1) / 2
    g = np.exp(-x ** 2 / (2 * sigma ** 2))
    return g / g.sum()


def _filtro(img: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Filtro separable, solo la parte válida (sin bordes)."""
    f = np.apply_along_axis(np.convolve, 1, img, g, "valid")
    return np.apply_along_axis(np.convolve, 0, f, g, "valid")


def ssim(a: np.ndarray, b: np.ndarray, maximo: float = 255) -> float:
    """SSIM medio de Wang et al. (2004) en luminancia."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    c1 = (0.01 * maximo) ** 2
    c2 = (0.03 * maximo) ** 2
    g = _gauss()
    ma, mb = _filtro(a, g), _filtro(b, g)
    saa = _filtro(a * a, g) - ma * ma
    sbb = _filtro(b * b, g) - mb * mb
    sab = _filtro(a * b, g) - ma * mb
    m = ((2 * ma * mb + c1) * (2 * sab + c2)
         / ((ma * ma + mb * mb + c1) * (saa + sbb + c2)))
    return float(m.mean())


# --- tasa ------------------------------------------------------------
def bpp(tasa_bps: float, ancho: int, alto: int, fps: float) -> float:
    """Bits por píxel y cuadro de un flujo comprimido."""
    return tasa_bps / (ancho * alto * fps)


def retardo_reordenacion(b_consecutivas: int, fps: float) -> float:
    """Retardo mínimo, en s, que añaden n cuadros B seguidos: el
    codificador espera al cuadro de referencia futuro."""
    return b_consecutivas / fps


# --- comparación de curvas -------------------------------------------
def bd_rate(tasa_a, calidad_a, tasa_b, calidad_b) -> float:
    """Diferencia media de tasa de B frente a A a igual calidad
    (Bjøntegaard): ajuste cúbico de log10(tasa) frente a la calidad e
    integral en el intervalo común. Negativo = B ahorra tasa."""
    la, lb = np.log10(tasa_a), np.log10(tasa_b)
    pa = np.polyfit(calidad_a, la, 3)
    pb = np.polyfit(calidad_b, lb, 3)
    lo = max(min(calidad_a), min(calidad_b))
    hi = min(max(calidad_a), max(calidad_b))
    ia, ib = np.polyint(pa), np.polyint(pb)
    ma = (np.polyval(ia, hi) - np.polyval(ia, lo)) / (hi - lo)
    mb = (np.polyval(ib, hi) - np.polyval(ib, lo)) / (hi - lo)
    return float(10 ** (mb - ma) - 1)
