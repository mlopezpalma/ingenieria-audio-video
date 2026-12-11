"""Colorimetría y señales de vídeo: primarios, matrices, Y'CbCr,
funciones de transferencia (SDR y HDR) y diferencias de color.

Fuentes (investigacion/fuentes-verificadas.md):
- Primarios y blanco D65: UIT-R BT.601-7 (625 y 525 líneas),
  BT.709-6, BT.2020-2; P3-D65 de SMPTE EG 432-1:2010.
- Coeficientes de luminancia: BT.601-7 (0,299/0,114), BT.709-6
  (0,2126/0,0722), BT.2020-2 (0,2627/0,0593).
- OETF de BT.709-6; EOTF de BT.1886-0 (potencia 2,4).
- PQ (SMPTE ST 2084 y BT.2100-3) y HLG (BT.2100-3; ARIB STD-B67).
- ICtCp (BT.2100-3) y ΔE ITP (UIT-R BT.2124-0, 2019).
- CIELAB y ΔE*ab: CIE 015:2018.
"""
from __future__ import annotations

import numpy as np

D65 = (0.3127, 0.3290)
PRIMARIOS = {   # (x, y) de R, G y B; blanco D65 en todos
    "bt601_625": ((0.640, 0.330), (0.290, 0.600), (0.150, 0.060)),
    "bt601_525": ((0.630, 0.340), (0.310, 0.595), (0.155, 0.070)),
    "bt709": ((0.640, 0.330), (0.300, 0.600), (0.150, 0.060)),
    "p3d65": ((0.680, 0.320), (0.265, 0.690), (0.150, 0.060)),
    "bt2020": ((0.708, 0.292), (0.170, 0.797), (0.131, 0.046)),
}
KRKB = {        # (K_R, K_B) de cada recomendación
    "bt601": (0.299, 0.114),
    "bt709": (0.2126, 0.0722),
    "bt2020": (0.2627, 0.0593),
}


# --- primarios y matrices ---------------------------------------------
def xy_a_xyz(x: float, y: float, Y: float = 1.0) -> np.ndarray:
    return np.array([x * Y / y, Y, (1 - x - y) * Y / y])


def matriz_rgb_a_xyz(espacio: str, blanco=D65) -> np.ndarray:
    """Matriz 3×3 que lleva RGB lineal (blanco = 1,1,1) a XYZ."""
    p = np.column_stack([xy_a_xyz(*c) for c in PRIMARIOS[espacio]])
    s = np.linalg.solve(p, xy_a_xyz(*blanco))
    return p * s


def matriz_entre(origen: str, destino: str) -> np.ndarray:
    """RGB lineal de un espacio a otro (BT.2087 para 709 → 2020)."""
    return (np.linalg.inv(matriz_rgb_a_xyz(destino))
            @ matriz_rgb_a_xyz(origen))


def coef_luminancia(espacio: str) -> np.ndarray:
    """Fila Y de la matriz: luminancia relativa de cada primario."""
    return matriz_rgb_a_xyz(espacio)[1]


def area_gama(espacio: str, uv: bool = False) -> float:
    """Área del triángulo de primarios en xy o en u'v'."""
    pts = [xy_a_uv(*c) if uv else c for c in PRIMARIOS[espacio]]
    (x1, y1), (x2, y2), (x3, y3) = pts
    return abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2


def xy_a_uv(x: float, y: float):
    """Cromaticidad CIE 1976 u'v', más uniforme que xy."""
    d = -2 * x + 12 * y + 3
    return 4 * x / d, 9 * y / d


# --- Y'CbCr -----------------------------------------------------------
def rgb_a_ycbcr(rgb, krkb=KRKB["bt709"]) -> np.ndarray:
    """R'G'B' no lineal (0..1) → Y' (0..1), Cb y Cr (−0,5..0,5)."""
    kr, kb = krkb
    r, g, b = np.moveaxis(np.asarray(rgb, dtype=float), -1, 0)
    y = kr * r + (1 - kr - kb) * g + kb * b
    cb = (b - y) / (2 * (1 - kb))
    cr = (r - y) / (2 * (1 - kr))
    return np.stack([y, cb, cr], axis=-1)


def ycbcr_a_rgb(ycc, krkb=KRKB["bt709"]) -> np.ndarray:
    kr, kb = krkb
    y, cb, cr = np.moveaxis(np.asarray(ycc, dtype=float), -1, 0)
    r = y + 2 * (1 - kr) * cr
    b = y + 2 * (1 - kb) * cb
    g = (y - kr * r - kb * b) / (1 - kr - kb)
    return np.stack([r, g, b], axis=-1)


def a_codigos(ycc, bits: int = 10) -> np.ndarray:
    """Rango estrecho: Y' de 16 a 235 y Cb, Cr de 16 a 240, por
    2^(n−8) con n bits."""
    e = 2 ** (bits - 8)
    ycc = np.asarray(ycc, dtype=float)
    y = np.round((219 * ycc[..., 0] + 16) * e)
    c = np.round((224 * ycc[..., 1:] + 128) * e)
    return np.concatenate([y[..., None], c], axis=-1).astype(int)


def de_codigos(cod, bits: int = 10) -> np.ndarray:
    e = 2 ** (bits - 8)
    cod = np.asarray(cod, dtype=float)
    y = (cod[..., 0] / e - 16) / 219
    c = (cod[..., 1:] / e - 128) / 224
    return np.concatenate([y[..., None], c], axis=-1)


def barras(nivel: float = 0.75) -> dict:
    """Barras de color: R'G'B' de blanco, amarillo, cian, verde,
    magenta, rojo y azul al nivel dado (75 % en las de estudio)."""
    n = nivel
    return {"blanco": (n, n, n), "amarillo": (n, n, 0),
            "cian": (0, n, n), "verde": (0, n, 0),
            "magenta": (n, 0, n), "rojo": (n, 0, 0),
            "azul": (0, 0, n)}


# --- funciones de transferencia SDR -----------------------------------
def oetf_709(L):
    """Luz de escena L (0..1) → señal E' (BT.709-6)."""
    L = np.asarray(L, dtype=float)
    return np.where(L < 0.018, 4.5 * L,
                    1.099 * np.power(np.maximum(L, 0.018), 0.45)
                    - 0.099)


def oetf_709_inv(E):
    E = np.asarray(E, dtype=float)
    return np.where(E < 0.081, E / 4.5,
                    np.power((np.maximum(E, 0.081) + 0.099) / 1.099,
                             1 / 0.45))


def eotf_1886(V, lw: float = 100.0, lb: float = 0.0):
    """Señal V (0..1) → luminancia de pantalla en cd/m² (BT.1886)."""
    g = 2.4
    a = (lw ** (1 / g) - lb ** (1 / g)) ** g
    b = lb ** (1 / g) / (lw ** (1 / g) - lb ** (1 / g))
    return a * np.power(np.maximum(np.asarray(V, float) + b, 0), g)


# --- PQ (SMPTE ST 2084, BT.2100-3) ------------------------------------
M1 = 2610 / 16384
M2 = 2523 / 4096 * 128
C1 = 3424 / 4096
C2 = 2413 / 4096 * 32
C3 = 2392 / 4096 * 32
PQ_PICO = 10_000.0   # cd/m²


def pq_eotf(E):
    """Señal PQ E' (0..1) → luminancia absoluta en cd/m²."""
    e = np.power(np.clip(np.asarray(E, float), 0, 1), 1 / M2)
    return PQ_PICO * np.power(np.maximum(e - C1, 0) / (C2 - C3 * e),
                              1 / M1)


def pq_inversa(L):
    """Luminancia en cd/m² → señal PQ E' (0..1)."""
    y = np.power(np.clip(np.asarray(L, float), 0, PQ_PICO) / PQ_PICO,
                 M1)
    return np.power((C1 + C2 * y) / (1 + C3 * y), M2)


# --- HLG (BT.2100-3, ARIB STD-B67) ------------------------------------
HLG_A = 0.17883277
HLG_B = 1 - 4 * HLG_A
HLG_C = 0.5 - HLG_A * np.log(4 * HLG_A)


def hlg_oetf(E):
    """Luz de escena normalizada E (0..1) → señal E' (0..1)."""
    E = np.asarray(E, dtype=float)
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)),
                    HLG_A * np.log(np.maximum(12 * E - HLG_B, 1e-12))
                    + HLG_C)


def hlg_oetf_inv(Ep):
    Ep = np.asarray(Ep, dtype=float)
    return np.where(Ep <= 0.5, Ep ** 2 / 3,
                    (np.exp((Ep - HLG_C) / HLG_A) + HLG_B) / 12)


def hlg_gamma(lw: float) -> float:
    """Exponente del OOTF de HLG para una pantalla de pico lw cd/m²."""
    return 1.2 + 0.42 * np.log10(lw / 1000)


def hlg_eotf_gris(Ep, lw: float = 1000.0):
    """Señal HLG de un gris (R = G = B) → cd/m² en una pantalla de
    pico lw y negro 0: Fd = lw · Ys^γ."""
    return lw * np.power(hlg_oetf_inv(Ep), hlg_gamma(lw))


def hlg_inversa_gris(L, lw: float = 1000.0):
    """cd/m² de un gris en pantalla de pico lw → señal HLG."""
    ys = np.power(np.asarray(L, float) / lw, 1 / hlg_gamma(lw))
    return hlg_oetf(ys)


# --- espacios uniformes y diferencias ---------------------------------
def xyz_a_lab(xyz, blanco_xyz) -> np.ndarray:
    """CIE 1976 L*a*b* (CIE 015:2018)."""
    t = np.asarray(xyz, float) / np.asarray(blanco_xyz, float)
    d = 6 / 29
    f = np.where(t > d ** 3, np.cbrt(t), t / (3 * d ** 2) + 4 / 29)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def delta_e76(lab1, lab2):
    return np.linalg.norm(np.asarray(lab1) - np.asarray(lab2), axis=-1)


def rgb_lineal_a_lab(rgb, espacio: str = "bt709") -> np.ndarray:
    m = matriz_rgb_a_xyz(espacio)
    xyz = np.asarray(rgb, float) @ m.T
    return xyz_a_lab(xyz, m @ np.ones(3))


def rgb2020_a_ictcp(rgb_cdm2) -> np.ndarray:
    """RGB lineal BT.2020 en cd/m² → ICtCp con PQ (BT.2100-3)."""
    m = np.array([[1688, 2146, 262], [683, 2951, 462],
                  [99, 309, 3688]]) / 4096
    lms = np.asarray(rgb_cdm2, float) @ m.T
    lmsp = pq_inversa(lms)
    n = np.array([[2048, 2048, 0], [6610, -13613, 7003],
                  [17933, -17390, -543]]) / 4096
    return lmsp @ n.T


def delta_e_itp(ictcp1, ictcp2):
    """ΔE ITP (BT.2124-0): 720·√(ΔI² + ΔT² + ΔP²), T = Ct/2."""
    d = np.asarray(ictcp1, float) - np.asarray(ictcp2, float)
    return 720 * np.sqrt(d[..., 0] ** 2 + (0.5 * d[..., 1]) ** 2
                         + d[..., 2] ** 2)


# --- metadatos estáticos (CTA-861.3-A) --------------------------------
def maxcll_maxfall(cuadros_rgb_cdm2) -> tuple[float, float]:
    """MaxCLL: máximo de max(R,G,B) de todos los píxeles; MaxFALL:
    máximo de la media por cuadro de max(R,G,B). En cd/m²."""
    cll, fall = 0.0, 0.0
    for c in cuadros_rgb_cdm2:
        m = np.max(np.asarray(c, float), axis=-1)
        cll = max(cll, float(m.max()))
        fall = max(fall, float(m.mean()))
    return cll, fall


# --- lugar espectral (CIE 1931, 2°) -------------------------------------
def funciones_cie1931():
    """λ (nm) y funciones de igualación x̄, ȳ, z̄ del observador CIE 1931
    de 2°, de 360 a 830 nm cada 1 nm. Archivo de la CIE (CIE 018:2019,
    tabla 6; doi:10.25039/CIE.DS.xvudnb9b), licencia CC BY-SA 4.0,
    en datos/CIE_xyz_1931_2deg.csv sin modificar."""
    from pathlib import Path
    ruta = (Path(__file__).resolve().parents[1] / "datos"
            / "CIE_xyz_1931_2deg.csv")
    d = np.loadtxt(ruta, delimiter=",")
    return d[:, 0], d[:, 1:]


def lugar_espectral(desde=380, hasta=700):
    """Cromaticidades xy del lugar espectral entre dos longitudes de
    onda (las colas tienen tan poca energía que xy se vuelve ruidoso)."""
    lam, cmf = funciones_cie1931()
    m = (lam >= desde) & (lam <= hasta)
    s = cmf[m].sum(axis=1)
    return lam[m], cmf[m, 0] / s, cmf[m, 1] / s


def area_poligono(x, y) -> float:
    """Área de un polígono cerrado (fórmula del zapato)."""
    x, y = np.asarray(x), np.asarray(y)
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def area_lugar_espectral(uv: bool = True) -> float:
    """Área encerrada por el lugar espectral y la línea de púrpuras."""
    _, x, y = lugar_espectral()
    if uv:
        x, y = xy_a_uv(x, y)
    return area_poligono(x, y)
