"""Tasas binarias de la cadena audiovisual.

Parámetros de las normas (investigacion/fuentes-verificadas.md):
- AES3: por periodo de muestreo, una trama de dos subtramas de
  32 intervalos de tiempo.
- AES10 (MADI): hasta 64 canales a 48 kHz en subtramas de 32 bits;
  125 Mb/s en línea con codificación 4B5B.
- SMPTE ST 274: trama 1080 de 1125 líneas totales, con 2200 muestras
  de luminancia por línea (30p, 60i, 60p) o 2640 (25p, 50i, 50p).
- ST 292-1, ST 424 y ST 2082-1: HD-SDI a 1,485 Gb/s, 3G-SDI a
  2,97 Gb/s y 12G-SDI a 11,88 Gb/s.
"""
from __future__ import annotations

import math

# muestras por píxel: (Y + Cb + Cr) / Y
MUESTREO = {"4:4:4": 3.0, "4:2:2": 2.0, "4:2:0": 1.5, "4:0:0": 1.0}


def pcm(fs: float, bits: int, canales: int) -> float:
    """Audio PCM sin comprimir, en b/s."""
    return fs * bits * canales


def aes3(fs: float) -> float:
    """Línea AES3 (2 canales): 2 subtramas × 32 bits por muestra."""
    return 2 * 32 * fs


def madi(fs: float = 48_000, canales: int = 64) -> float:
    """Tasa útil de MADI: una subtrama de 32 bits por canal."""
    return canales * 32 * fs


MADI_LINEA = 125e6   # b/s en línea, con codificación 4B5B


def video_activo(ancho: int, alto: int, fps: float, bits: int,
                 muestreo: str = "4:2:2") -> float:
    """Imagen activa sin comprimir, sin borrado, en b/s."""
    return ancho * alto * fps * bits * MUESTREO[muestreo]


def sdi_trama(muestras_linea: int, lineas: int, cuadros_s: float,
              bits: int = 10) -> float:
    """SDI 4:2:2 con la trama completa (activa más borrado), en b/s.

    Y y C van multiplexadas: dos palabras de 10 bits por muestra de
    luminancia. En 1080i se pasan cuadros/s (25 para 50 campos/s).
    """
    return muestras_linea * lineas * cuadros_s * bits * 2


def almacenamiento(bps: float, segundos: float) -> float:
    """Bytes que ocupa una señal de bps durante unos segundos."""
    return bps * segundos / 8


def v210_bytes_cuadro(ancho: int, alto: int) -> int:
    """Bytes de un cuadro v210 (4:2:2, 10 bits, sin comprimir).

    Tres muestras de 10 bits van en cada palabra de 32 bits, y cada
    línea, en bloques de 48 píxeles que ocupan 128 bytes.
    """
    return math.ceil(ancho / 48) * 128 * alto


def periodo_cuadro(fps: float) -> float:
    """Duración de un cuadro, en s."""
    return 1 / fps


def latencia_bufer(muestras: int, fs: float) -> float:
    """Latencia de un búfer de audio de N muestras, en s."""
    return muestras / fs


def compresion(tasa_original: float, tasa_comprimida: float) -> float:
    """Relación de compresión, n:1."""
    return tasa_original / tasa_comprimida
