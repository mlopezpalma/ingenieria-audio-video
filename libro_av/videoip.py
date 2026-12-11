"""Vídeo sobre IP: SMPTE ST 2110-20 y -21, y ST 2022-6.

Parámetros (textos públicos en pub.smpte.org, versiones en
investigacion/fuentes-verificadas.md):
- ST 2110-20:2022: pgroups de 4:2:2 de 10 bits de 5 octetos por
  2 píxeles (tabla 2); modo de empaquetado por bloques (BPM): 7
  bloques de 180 octetos, 1260 octetos de vídeo por paquete.
  Cabecera de carga útil (RFC 4175): 2 octetos de número de
  secuencia extendido y 6 por cada segmento de línea (SRD).
- ST 2110-10:2022: límite estándar de UDP de 1460 octetos.
- ST 2110-21:2022: modelo de compatibilidad de red con
  TDRAIN = TFRAME / NPACKETS / beta, beta = 1,1, y CMAX por tipo de
  emisor (N, NL, W); RACTIVE = 1080/1125; TRODEFAULT = 43/1125 de
  TFRAME para imágenes de 1080 líneas o más.
- ST 2022-6:2012: 1376 octetos de SDI por datagrama, cabecera de
  carga útil de 8 octetos.
"""
from __future__ import annotations

import math

RTP, UDP, IPV4, ETH, CABLE = 12, 8, 20, 18, 20
EXT_SEQ, SRD = 2, 6
BPM = 7 * 180                  # octetos de vídeo por paquete (BPM)
LIMITE_UDP = 1460
BETA = 1.1
RACTIVE = 1080 / 1125

# (muestreo, bits) -> (octetos, píxeles) de un pgroup (ST 2110-20)
PGROUP = {("4:2:2", 8): (4, 2), ("4:2:2", 10): (5, 2),
          ("4:2:2", 12): (6, 2), ("4:4:4", 8): (3, 1),
          ("4:4:4", 10): (15, 4)}


def octetos_linea(ancho: int, muestreo="4:2:2", bits=10) -> int:
    o, p = PGROUP[(muestreo, bits)]
    return math.ceil(ancho / p) * o


def paquetes_cuadro(ancho, alto, muestreo="4:2:2", bits=10,
                    carga=BPM):
    """(paquetes, segmentos SRD) de un cuadro con paquetes de `carga`
    octetos de vídeo que pueden seguir en la línea siguiente."""
    L = octetos_linea(ancho, muestreo, bits)
    total = L * alto
    n = math.ceil(total / carga)
    # cada frontera de línea que cae dentro de un paquete añade un SRD
    dentro = sum(1 for k in range(1, alto) if (k * L) % carga)
    return n, n + dentro


def tasa(ancho, alto, fps, muestreo="4:2:2", bits=10, cable=True):
    """Tasa de un flujo ST 2110-20 (BPM) con todas las cabeceras, b/s.
    fps: cuadros por segundo (en entrelazado, campos/2)."""
    n, srd = paquetes_cuadro(ancho, alto, muestreo, bits)
    fijo = RTP + EXT_SEQ + UDP + IPV4 + ETH + (CABLE if cable else 0)
    cab = n * fijo
    cab += srd * SRD
    video = octetos_linea(ancho, muestreo, bits) * alto
    return (video + cab) * 8 * fps


def tasa_2022_6(sdi_bps: float, cable=True) -> float:
    """SDI completo en RTP según ST 2022-6: 1376 octetos por paquete."""
    paquetes = sdi_bps / 8 / 1376
    cab = RTP + 8 + UDP + IPV4 + ETH + (CABLE if cable else 0)
    return paquetes * (1376 + cab) * 8


# --- ST 2110-21 -----------------------------------------------------
def trs(fps: float, npaquetes: int) -> float:
    """Separación entre paquetes del emisor estrecho (gapped), s."""
    return (1 / fps) * RACTIVE / npaquetes


def tro_defecto(fps: float, alto: int = 1080) -> float:
    """Desfase por defecto del primer paquete respecto del cuadro, s."""
    return (43 / 1125 if alto >= 1080 else 28 / 750) / fps


def tdrain(fps: float, npaquetes: int) -> float:
    return (1 / fps) / npaquetes / BETA


def cmax(tipo: str, fps: float, npaquetes: int) -> int:
    """Ráfaga máxima (paquetes en el cubo) del modelo de red."""
    tf = 1 / fps
    if tipo == "N":
        return max(4, int(npaquetes / (43200 * RACTIVE * tf)))
    if tipo == "NL":
        return max(4, int(npaquetes / (43200 * tf)))
    if tipo == "W":
        return max(16, int(npaquetes / (21600 * tf)))
    raise ValueError(tipo)


def vrx_full(tipo: str, fps: float, npaquetes: int,
             maxudp: int = 1500) -> int:
    """Capacidad del búfer del receptor virtual, en paquetes."""
    tf = 1 / fps
    if tipo in ("N", "NL"):
        return max(int(1500 * 8 / maxudp),
                   int(npaquetes / (27000 * tf)))
    if tipo == "W":
        return max(int(1500 * 720 / maxudp),
                   int(npaquetes / (300 * tf)))
    raise ValueError(tipo)


def tasa_pico(tasa_media: float, tipo: str = "N") -> float:
    """Un emisor estrecho (gapped) envía todo el cuadro en la parte
    activa: su tasa durante la ráfaga es la media / RACTIVE."""
    return tasa_media / RACTIVE if tipo == "N" else tasa_media


def flujos(enlace_bps: float, tasa_flujo: float, carga_max=0.9) -> int:
    return math.floor(carga_max * enlace_bps / tasa_flujo)
