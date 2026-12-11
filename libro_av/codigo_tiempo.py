"""Código de tiempo SMPTE ST 12-1:2014: cuenta de cuadros, cuadro
perdido (drop frame) y código lineal LTC con modulación bifase.

Datos de la norma (texto público en pub.smpte.org):
- Cuadro perdido: en cuenta de 30 cuadros (29,97 Hz) se omiten los
  números de cuadro 00 y 01 al empezar cada minuto, salvo los minutos
  00, 10, 20, 30, 40 y 50 (5.2.2).
- LTC: palabras de 80 bits (0 a 79). Bits 0-3 unidades de cuadro,
  8-9 decenas de cuadro, 16-19 y 24-26 segundos, 32-35 y 40-42
  minutos, 48-51 y 56-57 horas; bit 10 indicador de cuadro perdido;
  grupos binarios (bits de usuario) en 4-7, 12-15... 60-63; palabra
  de sincronismo en 64-79: 0011111111111101 (tablas 2 a 5).
- Modulación bifase de marca: transición en cada frontera de bit y
  otra a mitad del bit si el bit vale 1 (9.3). Tiempo de subida
  40 us ± 10 us (9.6.1).

Es la única implementación del código de tiempo del libro: la usan
el capítulo de interfaces clásicas (LTC), el de edición (EDL) y el
de continuidad (listas de emisión), a través de libro_av.medios y
libro_av.continuidad.
"""
from __future__ import annotations

import re

import numpy as np

SINC = [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1]   # bits 64-79


# --- cuenta de cuadros ----------------------------------------------
def a_cuadros(h: int, m: int, s: int, f: int, base: int = 25,
              drop: bool = False) -> int:
    """Código de tiempo -> número de cuadro desde 00:00:00:00."""
    n = ((h * 60 + m) * 60 + s) * base + f
    if drop:
        if base != 30:
            raise ValueError("el cuadro perdido solo existe en base 30")
        minutos = h * 60 + m
        n -= 2 * (minutos - minutos // 10)
    return n


def de_cuadros(n: int, base: int = 25, drop: bool = False,
               envolver: bool = True):
    """Número de cuadro -> (h, m, s, f). Con envolver=False, las
    horas pasan de 23 (para duraciones)."""
    if drop:
        if base != 30:
            raise ValueError("el cuadro perdido solo existe en base 30")
        por_10min = 10 * 60 * 30 - 9 * 2          # 17 982 cuadros
        d, r = divmod(n, por_10min)
        if r > 1:
            n += 18 * d + 2 * ((r - 2) // (60 * 30 - 2))
        else:
            n += 18 * d
    f = n % base
    s = n // base % 60
    m = n // (base * 60) % 60
    h = n // (base * 3600)
    return (h % 24 if envolver else h), m, s, f


def texto(h, m, s, f, drop=False) -> str:
    """HH:MM:SS:FF, con ';' antes de los cuadros si es drop frame."""
    return f"{h:02d}:{m:02d}:{s:02d}{';' if drop else ':'}{f:02d}"


def tc_a_cuadros(tc: str, fps: int = 25, drop: bool = False) -> int:
    """«hh:mm:ss:ff» (o «hh:mm:ss;ff» con cuadro perdido) -> número
    de cuadro. fps es la base entera (25, 30…)."""
    h, m, s, f = (int(x) for x in re.split("[:;.]", tc))
    if f >= fps or m > 59 or s > 59:
        raise ValueError(f"código de tiempo no válido: {tc}")
    return a_cuadros(h, m, s, f, fps, drop)


def cuadros_a_tc(n: int, fps: int = 25, drop: bool = False) -> str:
    """Número de cuadro -> texto; pasa de 24 h (para duraciones)."""
    return texto(*de_cuadros(n, fps, drop, envolver=False), drop=drop)


def deriva(horas: float, base: int = 30) -> float:
    """Segundos que se adelanta un código sin cuadro perdido a
    29,97 Hz (base 30 contando a 30/1,001) tras unas horas."""
    real = horas * 3600
    return real * (1 - 1 / 1.001) if base == 30 else 0.0


# --- LTC -----------------------------------------------------------
def _bcd(valor: int, bits: int):
    return [(valor >> i) & 1 for i in range(bits)]


def palabra_ltc(h, m, s, f, drop=False, usuario=0,
                corregir_polaridad=True) -> list[int]:
    """Palabra LTC de 80 bits (bit 0 primero), cuenta de 25 o 30."""
    b = [0] * 80
    b[0:4] = _bcd(f % 10, 4)
    b[8:10] = _bcd(f // 10, 2)
    b[10] = int(drop)
    b[16:20] = _bcd(s % 10, 4)
    b[24:27] = _bcd(s // 10, 3)
    b[32:36] = _bcd(m % 10, 4)
    b[40:43] = _bcd(m // 10, 3)
    b[48:52] = _bcd(h % 10, 4)
    b[56:58] = _bcd(h // 10, 2)
    for g, ini in enumerate((4, 12, 20, 28, 36, 44, 52, 60)):
        b[ini:ini + 4] = _bcd((usuario >> (4 * g)) & 0xF, 4)
    b[64:80] = SINC
    if corregir_polaridad:   # bit 27 (base 30) o 59 (base 25)
        pos = 27 if drop or f >= 25 else 59
        b[pos] = 0
        if b.count(0) % 2:
            b[pos] = 1
    return b


def leer_palabra(b: list[int]) -> dict:
    """Bits 0-79 de una palabra LTC -> campos."""
    def v(ini, n):
        return sum(b[ini + i] << i for i in range(n))
    return {"h": v(56, 2) * 10 + v(48, 4),
            "m": v(40, 3) * 10 + v(32, 4),
            "s": v(24, 3) * 10 + v(16, 4),
            "f": v(8, 2) * 10 + v(0, 4),
            "drop": bool(b[10])}


def bifase(bits, muestras_bit: float, nivel0: int = 1) -> np.ndarray:
    """Modulación bifase de marca: ±1 por muestra.

    `muestras_bit` puede no ser entero (por ejemplo 48 000/2000 = 24 a
    25 cuadros/s, pero 20,02 a 29,97): se usa un acumulador de fase.
    """
    total = int(round(len(bits) * muestras_bit))
    x = np.empty(total)
    nivel = nivel0
    k = 0
    for i, bit in enumerate(bits):
        fin = int(round((i + 1) * muestras_bit))
        mitad = int(round((i + 0.5) * muestras_bit))
        nivel = -nivel                      # frontera de bit
        x[k:mitad] = nivel
        if bit:
            nivel = -nivel                  # transición a mitad de bit
        x[mitad:fin] = nivel
        k = fin
    return x


def generar_ltc(inicio_cuadro: int, cuadros: int, fps: float = 25.0,
                fs: int = 48_000, base: int = 25, drop=False,
                usuario: int = 0) -> np.ndarray:
    """Señal LTC de `cuadros` palabras consecutivas, a fs muestras/s."""
    bits = []
    for n in range(inicio_cuadro, inicio_cuadro + cuadros):
        bits += palabra_ltc(*de_cuadros(n, base, drop), drop=drop,
                            usuario=usuario)
    return bifase(bits, fs / (80 * fps))


def subida(x: np.ndarray, fs: int, t_subida: float = 40e-6):
    """Limita el tiempo de subida (10-90 %) con un filtro RC de primer
    orden: t_subida = 2,2 RC."""
    a = np.exp(-1 / (fs * t_subida / 2.2))
    y = np.empty_like(x)
    acc = x[0]
    for i, v in enumerate(x):
        acc = a * acc + (1 - a) * v
        y[i] = acc
    return y


def decodificar(x: np.ndarray, suavizado: int = 0) -> list[dict]:
    """Lee las palabras LTC de una señal (cualquier polaridad y una
    velocidad que puede variar despacio).

    1) Cruces por cero. 2) Cada intervalo entre cruces es medio bit
    (corto) o un bit entero (largo); el umbral sigue a la duración
    media de bit. 3) Un intervalo largo es un 0; dos cortos, un 1.
    4) Se busca la palabra de sincronismo y se leen los 64 bits
    anteriores.
    Con `suavizado` > 0, antes se pasa una media móvil de esa
    longitud (un filtro paso bajo) que quita ruido fuera de banda.
    """
    if suavizado > 1:
        x = np.convolve(x, np.ones(suavizado) / suavizado, "same")
    s = np.signbit(x)
    cruces = np.flatnonzero(s[1:] != s[:-1])
    dur = np.diff(cruces).astype(float)
    if len(dur) < 10:
        return []
    bit = float(np.median(dur)) * 1.5       # primera estimación
    bits, medio = [], False
    for d in dur:
        if d > 0.75 * bit:                  # intervalo largo: un 0
            bits.append(0)
            medio = False
            bit = 0.9 * bit + 0.1 * d
        else:                               # medio bit
            if medio:
                bits.append(1)
                medio = False
            else:
                medio = True
            bit = 0.9 * bit + 0.1 * 2 * d
    out = []
    for i in range(64, len(bits) - 15):
        if bits[i:i + 16] == SINC:
            out.append(leer_palabra(bits[i - 64:i]))
    return out
