"""Fotometría, colorimetría de fuentes de luz y control de iluminación.

Fuentes (investigacion/fuentes-verificadas.md):
- Funciones de igualación CIE 1931 (2°): ajuste analítico de varios
  lóbulos de Wyman, Sloan y Shirley, JCGT 2(2), 2013, ecuación 4.
  Su error es menor que la dispersión entre observadores de la CIE.
  ȳ(λ) es la eficiencia luminosa fotópica V(λ).
- K_cd = 683 lm/W a 540 THz (≈ 555 nm): definición de la candela
  (BIPM, folleto del SI, 9.ª ed., 2019).
- Temperatura de color correlacionada: McCamy (1992), polinomio
  cúbico en n = (x − 0,3320)/(0,1858 − y).
- DMX512-A (ANSI E1.11-2024, tablas 6 y 7): 250 kb/s, 11 bits por
  ranura (inicio, 8 de datos, 2 de parada), BREAK ≥ 92 µs (típico
  176 µs) y MAB ≥ 12 µs al transmitir; hasta 513 ranuras.
- sACN (ANSI E1.31): 125 bytes de cabeceras ACN más el código de
  inicio y las ranuras (638 bytes con 512); UDP 5568; multidifusión
  239.255.alto.bajo del universo.
"""
from __future__ import annotations

import math

import numpy as np

K_M = 683.0                      # lm/W
H, C, KB = 6.62607015e-34, 299_792_458.0, 1.380649e-23   # SI exactos
LAMBDA = np.arange(380.0, 781.0, 1.0)                    # nm


def _lobulo(l, mu, s1, s2):
    t = (l - mu) * np.where(l < mu, s1, s2)
    return np.exp(-0.5 * t * t)


def cmf_1931(l=LAMBDA):
    """x̄, ȳ, z̄ (CIE 1931, 2°) con el ajuste de Wyman et al. (2013)."""
    l = np.asarray(l, float)
    x = (0.362 * _lobulo(l, 442.0, 0.0624, 0.0374)
         + 1.056 * _lobulo(l, 599.8, 0.0264, 0.0323)
         - 0.065 * _lobulo(l, 501.1, 0.0490, 0.0382))
    y = (0.821 * _lobulo(l, 568.8, 0.0213, 0.0247)
         + 0.286 * _lobulo(l, 530.9, 0.0613, 0.0322))
    z = (1.217 * _lobulo(l, 437.0, 0.0845, 0.0278)
         + 0.681 * _lobulo(l, 459.0, 0.0385, 0.0725))
    return x, y, z


def planck(l_nm, t_k: float):
    """Radiancia espectral del cuerpo negro (W·sr⁻¹·m⁻³)."""
    l = np.asarray(l_nm, float) * 1e-9
    return 2 * H * C ** 2 / l ** 5 / np.expm1(H * C / (l * KB * t_k))


def gaussiana(l_nm, pico: float, anchura: float):
    """Banda gaussiana de anchura a media altura dada (nm)."""
    s = anchura / (2 * math.sqrt(2 * math.log(2)))
    return np.exp(-0.5 * ((np.asarray(l_nm, float) - pico) / s) ** 2)


def xyz(espectro, l=LAMBDA):
    """Valores triestímulo (sin normalizar) de un espectro."""
    x, y, z = cmf_1931(l)
    s = np.asarray(espectro, float)
    return tuple(float(np.trapezoid(s * c, l)) for c in (x, y, z))


def cromaticidad(espectro, l=LAMBDA) -> tuple[float, float]:
    """Coordenadas (x, y) del CIE 1931."""
    X, Y, Z = xyz(espectro, l)
    return X / (X + Y + Z), Y / (X + Y + Z)


def uv_1960(x: float, y: float) -> tuple[float, float]:
    """(u, v) del diagrama uniforme CIE 1960, el de la CCT y Duv."""
    d = -2 * x + 12 * y + 3
    return 4 * x / d, 6 * y / d


def cct_mccamy(x: float, y: float) -> float:
    """CCT (K) aproximada de McCamy (1992); útil de unos 2000 a
    12 500 K y cerca del locus de Planck."""
    n = (x - 0.3320) / (0.1858 - y)
    return 449 * n ** 3 + 3525 * n ** 2 + 6823.3 * n + 5520.33


_T_LOCUS = np.geomspace(1000, 25000, 2000)


def _locus_uv():
    pts = [uv_1960(*cromaticidad(planck(LAMBDA, t))) for t in _T_LOCUS]
    return np.array(pts)


_UV_LOCUS = None


def cct_duv(x: float, y: float) -> tuple[float, float]:
    """CCT (K) por búsqueda del punto más cercano del locus de Planck
    en (u, v) de 1960, y Duv (positivo por encima del locus)."""
    global _UV_LOCUS
    if _UV_LOCUS is None:
        _UV_LOCUS = _locus_uv()
    u, v = uv_1960(x, y)
    d = np.hypot(_UV_LOCUS[:, 0] - u, _UV_LOCUS[:, 1] - v)
    i = int(np.argmin(d))
    j = min(max(i, 1), len(d) - 2)
    tang = _UV_LOCUS[j + 1] - _UV_LOCUS[j - 1]
    signo = -np.sign(tang[0] * (v - _UV_LOCUS[i, 1])
                    - tang[1] * (u - _UV_LOCUS[i, 0]))
    return float(_T_LOCUS[i]), float(signo * d[i])


def eficacia_radiacion(espectro, l=LAMBDA) -> float:
    """Eficacia luminosa de la radiación (lm/W): 683·∫S·V / ∫S."""
    s = np.asarray(espectro, float)
    _, v, _ = cmf_1931(l)
    return K_M * float(np.trapezoid(s * v, l) / np.trapezoid(s, l))


# --- fotometría geométrica --------------------------------------
def iluminancia(intensidad_cd: float, d_m: float,
                angulo_grados: float = 0.0) -> float:
    """Iluminancia (lx) de una fuente puntual: I·cos θ / d²."""
    coseno = math.cos(math.radians(angulo_grados))
    return intensidad_cd * coseno / d_m ** 2


def luminancia_lambert(reflectancia: float, lux: float) -> float:
    """Luminancia (cd/m²) de una superficie mate: ρ·E/π."""
    return reflectancia * lux / math.pi


def angulo_solido_cono(apertura_grados: float) -> float:
    """Ángulo sólido (sr) de un cono de apertura total dada."""
    mitad = math.radians(apertura_grados) / 2
    return 2 * math.pi * (1 - math.cos(mitad))


def intensidad_haz(flujo_lm: float, apertura_grados: float) -> float:
    """Intensidad media (cd) de un haz uniforme de flujo dado."""
    return flujo_lm / angulo_solido_cono(apertura_grados)


def relacion_contraste(lux_principal: float, lux_relleno: float):
    """(principal + relleno)/relleno, y en pasos (log2)."""
    r = (lux_principal + lux_relleno) / lux_relleno
    return r, math.log2(r)


def variacion_exposicion(f_hz: float, ciclo: float, t_exp: float,
                         n: int = 2000) -> float:
    """Variación pico a pico relativa de la exposición de una fila
    con una luz que se enciende y apaga a f_hz con un ciclo de
    trabajo dado, según la fase a la que empieza a exponerse."""
    fases = np.linspace(0, 1 / f_hz, n, endpoint=False)
    t = np.linspace(0, t_exp, 4000, endpoint=False)
    dt = t_exp / len(t)
    expo = [np.sum(((ph + t) * f_hz) % 1 < ciclo) * dt for ph in fases]
    expo = np.array(expo)
    return float((expo.max() - expo.min()) / expo.mean())


# --- DMX512-A y sACN ---------------------------------------------
DMX_BIT_US = 4.0            # 250 kb/s
DMX_RANURA_BITS = 11


def dmx_trama_us(ranuras: int = 512, break_us: float = 176.0,
                 mab_us: float = 12.0) -> float:
    """Duración (µs) de un paquete DMX: BREAK, MAB, código de inicio
    y las ranuras, sin pausas entre ranuras."""
    return break_us + mab_us + (ranuras + 1) * DMX_RANURA_BITS \
        * DMX_BIT_US


def dmx_refresco(ranuras: int = 512, break_us: float = 176.0,
                 mab_us: float = 12.0) -> float:
    """Paquetes por segundo como máximo."""
    return 1e6 / dmx_trama_us(ranuras, break_us, mab_us)


def dmx_bits(valores: list[int], break_bits: int = 44,
             mab_bits: int = 3) -> list[int]:
    """Nivel de la línea (1 = MARK) bit a bit de un paquete DMX con
    código de inicio 0: BREAK (bajo), MAB (alto) y cada ranura con
    un bit de inicio, 8 de datos (el menos significativo primero) y
    dos de parada."""
    out = [0] * break_bits + [1] * mab_bits
    for v in [0] + list(valores):
        out += [0] + [(v >> k) & 1 for k in range(8)] + [1, 1]
    return out


SACN_CABECERA = 125         # bytes antes del código de inicio
SACN_PUERTO = 5568


def sacn_bytes(ranuras: int = 512) -> int:
    """Carga útil UDP de un paquete sACN de datos."""
    return SACN_CABECERA + 1 + ranuras


def sacn_multidifusion(universo: int) -> str:
    """Dirección de multidifusión IPv4 de un universo sACN."""
    return f"239.255.{universo >> 8}.{universo & 0xFF}"


def ethernet_bytes(carga_udp: int) -> int:
    """Bytes en el cable por datagrama: UDP 8, IPv4 20, Ethernet 14
    + FCS 4, preámbulo 8 e intervalo entre tramas 12."""
    return carga_udp + 8 + 20 + 14 + 4 + 8 + 12
