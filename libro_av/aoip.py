"""Audio sobre IP: paquetes RTP de AES67 y SMPTE ST 2110-30.

Parámetros (investigacion/fuentes-verificadas.md):
- ST 2110-30:2025, tablas 2 y 3: niveles A (48 kHz, 1 ms, 1-8 canales),
  B (48 kHz, 125 us, 1-8), C (48 kHz, 125 us, hasta 64), y AX, BX, CX
  a 96 kHz. AES67-2023: 48 kHz, L16 o L24, 1 ms, 1-8 canales.
- ST 2110-10:2022, 6.3: límite estándar de UDP de 1460 octetos,
  contando la cabecera UDP (8) y las de RTP.
- Cabeceras: RTP 12 B (RFC 3550), UDP 8 B, IPv4 20 B sin opciones,
  Ethernet 14 B + FCS 4 B. En el cable, además, preámbulo y SFD
  (8 B) y separación entre tramas (12 B).
"""
from __future__ import annotations

import math

RTP, UDP, IPV4, ETH = 12, 8, 20, 18      # bytes; ETH incluye la FCS
CABLE = 8 + 12                           # preámbulo + SFD + IFG
LIMITE_UDP = 1460                        # ST 2110-10, 6.3
ETH_MIN = 64                             # trama mínima con FCS

# ST 2110-30:2025, tabla 2 (emisores): nivel -> (fs, tiempo, canales)
NIVELES = {
    "A": (48_000, 1e-3, 8), "AX": (96_000, 1e-3, 4),
    "B": (48_000, 125e-6, 8), "BX": (96_000, 125e-6, 8),
    "C": (48_000, 125e-6, 64), "CX": (96_000, 125e-6, 32),
}


def muestras_paquete(fs: float, t_paquete: float) -> int:
    """Muestras por canal en un paquete: 48 a 48 kHz y 1 ms."""
    n = fs * t_paquete
    if abs(n - round(n)) > 1e-9:
        raise ValueError("el tiempo de paquete no da muestras enteras")
    return round(n)


def carga(fs: float, t_paquete: float, canales: int,
          bits: int = 24) -> int:
    """Bytes de audio de un paquete (L16 o L24, entrelazado)."""
    return muestras_paquete(fs, t_paquete) * canales * bits // 8


def udp(fs, t_paquete, canales, bits=24) -> int:
    """Tamaño UDP (cabecera UDP + RTP + audio), el que limita la -10."""
    return UDP + RTP + carga(fs, t_paquete, canales, bits)


def trama(fs, t_paquete, canales, bits=24, cable=False) -> int:
    """Bytes de la trama Ethernet (con FCS); con cable=True, más
    preámbulo, SFD y separación entre tramas."""
    b = max(ETH_MIN, ETH + IPV4 + udp(fs, t_paquete, canales, bits))
    return b + (CABLE if cable else 0)


def paquetes_s(t_paquete: float) -> float:
    return 1 / t_paquete


def tasa_flujo(fs, t_paquete, canales, bits=24, cable=True) -> float:
    """Tasa de un flujo en la red, en b/s."""
    return trama(fs, t_paquete, canales, bits, cable) * 8 / t_paquete


def eficiencia(fs, t_paquete, canales, bits=24) -> float:
    """Fracción de los bits del cable que son audio."""
    return (carga(fs, t_paquete, canales, bits) * 8 / t_paquete
            / tasa_flujo(fs, t_paquete, canales, bits))


def max_canales(fs, t_paquete, bits=24) -> int:
    """Canales que caben en un paquete sin pasar de 1460 B de UDP."""
    por_canal = muestras_paquete(fs, t_paquete) * bits // 8
    return (LIMITE_UDP - UDP - RTP) // por_canal


def flujos_en_enlace(enlace_bps, fs, t_paquete, canales, bits=24,
                     carga_max=0.75) -> int:
    """Flujos que caben en un enlace sin pasar de una carga máxima."""
    return math.floor(carga_max * enlace_bps
                      / tasa_flujo(fs, t_paquete, canales, bits))


def latencia(t_paquete: float, desfase_enlace: float) -> float:
    """Latencia de un salto de AoIP entre el instante de muestreo y la
    salida del receptor: el desfase de enlace (link offset, ST 2110-10
    7.8). Debe ser mayor que t_paquete más la variación de la red."""
    if desfase_enlace < t_paquete:
        raise ValueError("el desfase de enlace no cubre ni un paquete")
    return desfase_enlace


def margen_red(t_paquete: float, desfase_enlace: float,
               t_emision: float = 0.0) -> float:
    """Variación de retardo de red que admite el receptor: lo que
    queda del desfase de enlace tras llenar el paquete y emitirlo."""
    return desfase_enlace - t_paquete - t_emision


def multicast_mac(ip: str) -> str:
    """MAC de grupo IPv4: 01:00:5e y los 23 bits bajos de la IP."""
    a = [int(x) for x in ip.split(".")]
    if not 224 <= a[0] <= 239:
        raise ValueError("no es una dirección de multidifusión IPv4")
    return "01:00:5e:%02x:%02x:%02x" % (a[1] & 0x7F, a[2], a[3])


def sdp(nombre: str, grupo: str, puerto: int, canales: int,
        fs: int = 48_000, t_paquete_ms: float = 1, bits: int = 24,
        gm: str = "00-00-00-FF-FE-00-00-01", dominio: int = 0) -> str:
    """Descripción de sesión SDP de un flujo AES67 (RFC 8866,
    RFC 7273 para la referencia de reloj)."""
    pt = 97
    lineas = [
        "v=0",
        "o=- 1 1 IN IP4 192.168.1.10",
        f"s={nombre}",
        f"c=IN IP4 {grupo}/32",
        "t=0 0",
        f"m=audio {puerto} RTP/AVP {pt}",
        f"a=rtpmap:{pt} L{bits}/{fs}/{canales}",
        f"a=ptime:{t_paquete_ms:g}",
        f"a=ts-refclk:ptp=IEEE1588-2008:{gm}:{dominio}",
        "a=mediaclk:direct=0",
    ]
    return "\r\n".join(lineas) + "\r\n"


def paquete_rtp(seq: int, ts: int, ssrc: int, audio: bytes,
                pt: int = 97) -> bytes:
    """Paquete RTP (RFC 3550): versión 2, sin relleno ni extensiones."""
    cab = bytes([0x80, pt & 0x7F, (seq >> 8) & 0xFF, seq & 0xFF])
    cab += ts.to_bytes(4, "big") + ssrc.to_bytes(4, "big")
    return cab + audio


def l24(muestras) -> bytes:
    """Muestras de 24 bits con signo -> bytes en orden de red."""
    return b"".join((int(m) & 0xFFFFFF).to_bytes(3, "big")
                    for m in muestras)
