"""Gestión de medios: código de tiempo, listas de edición (EDL),
almacenamiento compartido, archivo y sincronización (capítulo 18).

Fuentes (investigacion/fuentes-verificadas.md):
- Código de tiempo: SMPTE ST 12-1:2014, implementado en
  libro_av.codigo_tiempo (cuadro perdido, drop frame, a 29,97).
- EDL: formato CMX 3600 (sin norma formal).
- Tasas de Apple ProRes: libro blanco de Apple (abril de 2022).
- LTO-9: 18 TB y 400 MB/s nativos; LTO-10: 30 o 40 TB y 400 MB/s
  (lto.org, consultado el 2026-12-10).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

import numpy as np

# Tasa objetivo de ProRes a 1920 × 1080 y 25p (libro blanco de Apple):
PRORES_1080P25 = {"proxy": 38e6, "lt": 85e6, "422": 122e6,
                  "hq": 184e6}
LTO = {"LTO-9": (18e12, 400e6), "LTO-10": (30e12, 400e6),
       "LTO-10 40 TB": (40e12, 400e6)}   # (bytes nativos, B/s)


# --- código de tiempo ------------------------------------------------
# Una sola implementación, la de libro_av.codigo_tiempo (capítulo de
# interfaces clásicas); aquí solo se reexporta con los nombres de este
# capítulo.
from libro_av.codigo_tiempo import (  # noqa: E402,F401
    cuadros_a_tc, tc_a_cuadros, deriva as deriva_ndf)


# --- EDL CMX 3600 ----------------------------------------------------
@dataclass
class Evento:
    num: int
    fuente: str
    pista: str
    entrada_f: str
    salida_f: str
    entrada_g: str
    salida_g: str


_EV = re.compile(r"^(\d{3,})\s+(\S+)\s+(\S+)\s+C\s+"
                 r"(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")


def leer_edl(texto: str) -> list[Evento]:
    """Eventos de corte (C) de una EDL CMX 3600; ignora comentarios."""
    ev = []
    for linea in texto.splitlines():
        m = _EV.match(linea.strip())
        if m:
            n, fu, pi, a, b, c, d = m.groups()
            ev.append(Evento(int(n), fu, pi, a, b, c, d))
    return ev


def duracion_edl(ev: list[Evento], fps: int) -> int:
    """Cuadros del programa: de la primera entrada a la última salida
    de grabación."""
    ini = min(tc_a_cuadros(e.entrada_g, fps) for e in ev)
    fin = max(tc_a_cuadros(e.salida_g, fps) for e in ev)
    return fin - ini


def huecos_edl(ev: list[Evento], fps: int) -> list[tuple[int, int]]:
    """Huecos (en cuadros de grabación) entre eventos consecutivos."""
    tramos = sorted((tc_a_cuadros(e.entrada_g, fps),
                     tc_a_cuadros(e.salida_g, fps)) for e in ev)
    return [(a[1], b[0]) for a, b in zip(tramos, tramos[1:])
            if b[0] > a[1]]


def conformado(ev: list[Evento], fps: int, margen: int) -> dict:
    """Cuadros de cada fuente que hay que recuperar a máxima calidad,
    con un margen (handles) a cada lado y fusionando solapes."""
    por_fuente: dict[str, list[list[int]]] = {}
    for e in ev:
        a = max(0, tc_a_cuadros(e.entrada_f, fps) - margen)
        b = tc_a_cuadros(e.salida_f, fps) + margen
        por_fuente.setdefault(e.fuente, []).append([a, b])
    out = {}
    for fu, tr in por_fuente.items():
        tr.sort()
        fus = [tr[0]]
        for a, b in tr[1:]:
            if a <= fus[-1][1]:
                fus[-1][1] = max(fus[-1][1], b)
            else:
                fus.append([a, b])
        out[fu] = sum(b - a for a, b in fus)
    return out


# --- almacenamiento y archivo ----------------------------------------
def flujos_simultaneos(puestos: int, flujos_por_puesto: int,
                       tasa_bps: float, margen: float = 0.3) -> float:
    """Ancho de banda de lectura que necesita un almacenamiento
    compartido, en B/s, con un margen para picos y copias."""
    return puestos * flujos_por_puesto * tasa_bps / 8 * (1 + margen)


def cintas(bytes_: float, generacion: str = "LTO-9",
           copias: int = 2) -> tuple[int, float]:
    """Cintas necesarias (sin compresión) y horas de escritura de una
    copia a la tasa nativa."""
    cap, vel = LTO[generacion]
    return copias * math.ceil(bytes_ / cap), bytes_ / vel / 3600


# --- sincronización por correlación ----------------------------------
def desfase_correlacion(a: np.ndarray, b: np.ndarray,
                        fs: float) -> float:
    """Retardo, en s, de b respecto a a (positivo si b va detrás), por
    el máximo de la correlación cruzada calculada con FFT."""
    n = len(a) + len(b) - 1
    nfft = 1 << (n - 1).bit_length()
    xa = np.fft.rfft(a, nfft)
    xb = np.fft.rfft(b, nfft)
    c = np.fft.irfft(np.conj(xa) * xb, nfft)
    c = np.concatenate((c[-(len(a) - 1):], c[:len(b)]))
    return (int(np.argmax(c)) - (len(a) - 1)) / fs
