"""Streaming adaptativo: latencia de segmentos, escalera, CDN y un
reproductor ABR simulado (capítulo «Streaming»).

Datos de partida verificados (investigacion/fuentes-verificadas.md):
- Apple, HLS Authoring Specification (rev. 2025-06-26): segmentos
  nominales de 6 s e IDR cada 2 s; escalera H.264 de 145 a 7800 kb/s.
- RFC 8216 y draft-pantos-hls-rfc8216bis (LL-HLS, con partes).
Los algoritmos ABR son modelos docentes, no los de ningún reproductor
comercial: el de tasa imita la idea de hls.js y dash.js (media de la
tasa medida con un factor de seguridad) y el de búfer, la de BBA
(Huang et al., SIGCOMM 2014).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# Escalera H.264 16:9 sugerida por Apple (kb/s), HLS Authoring Spec.
ESCALERA_APPLE = [(416, 234, 145), (640, 360, 365), (768, 432, 730),
                  (768, 432, 1100), (960, 540, 2000),
                  (1280, 720, 3000), (1280, 720, 4500),
                  (1920, 1080, 6000), (1920, 1080, 7800)]


def latencia_segmentos(seg_s: float, n_bufer: int, codificador_s: float,
                       red_s: float = 0.0) -> float:
    """Latencia de extremo a extremo de HLS/DASH clásico, en s.

    El segmento entero tiene que existir antes de publicarse (1 seg),
    y el reproductor arranca con n_bufer segmentos en el búfer.
    """
    return codificador_s + red_s + seg_s * (n_bufer + 1)


def latencia_partes(parte_s: float, n_partes_bufer: int,
                    codificador_s: float, red_s: float = 0.0) -> float:
    """Latencia con partes de segmento (LL-HLS) o trozos CMAF, en s."""
    return codificador_s + red_s + parte_s * (n_partes_bufer + 1)


def peticiones_por_s(espectadores: int, seg_s: float,
                     listas: bool = True) -> float:
    """Peticiones HTTP por segundo: un segmento cada seg_s por
    espectador y, en directo, otra para refrescar la lista."""
    return espectadores / seg_s * (2 if listas else 1)


def trafico_cdn(espectadores: int, tasa_media: float,
                acierto: float) -> tuple[float, float]:
    """(salida de la CDN, tráfico al origen) en b/s.

    acierto: fracción de bytes servidos desde la caché del borde.
    """
    total = espectadores * tasa_media
    return total, total * (1 - acierto)


def traza_red(segundos: int, media: float, semilla: int = 25,
              caida: tuple | None = None) -> np.ndarray:
    """Capacidad de red por segundo, en b/s (traza SINTÉTICA).

    Proceso log-normal con memoria (AR(1)) alrededor de la media, y
    una caída opcional (inicio_s, fin_s, factor).
    """
    rng = np.random.default_rng(semilla)
    x, v = np.empty(segundos), 0.0
    for t in range(segundos):
        v = 0.8 * v + 0.6 * rng.standard_normal() * math.sqrt(1 - 0.64)
        x[t] = media * math.exp(v - 0.18 / 2)
    if caida:
        a, b, f = caida
        x[a:b] *= f
    return x


@dataclass
class Sesion:
    """Resultado de una sesión simulada."""
    elegidas: list[int] = field(default_factory=list)
    tasas: list[float] = field(default_factory=list)
    bufer: list[tuple[float, float]] = field(default_factory=list)
    arranque_s: float = 0.0
    parones_s: float = 0.0
    n_parones: int = 0
    duracion_s: float = 0.0

    @property
    def tasa_media(self) -> float:
        return float(np.mean(self.tasas))

    @property
    def cambios(self) -> int:
        e = self.elegidas
        return sum(a != b for a, b in zip(e, e[1:]))

    @property
    def razon_parones(self) -> float:
        """Tiempo parado / tiempo de reproducción."""
        return self.parones_s / self.duracion_s


def _descargar(bits: float, t: float, traza: np.ndarray) -> float:
    """Instante en que termina de bajar `bits` empezando en t."""
    while bits > 0:
        i = min(int(t), len(traza) - 1)
        cap = traza[i]
        resto = (i + 1) - t if int(t) < len(traza) else 1.0
        if cap * resto >= bits:
            return t + bits / cap
        bits -= cap * resto
        t += resto
    return t


def simular(tamanos: list[list[float]], seg_s: float, traza, algoritmo,
            arranque_seg: int = 2, bufer_max_s: float = 30.0) -> Sesion:
    """Reproductor ABR de un vídeo a la carta.

    tamanos[k][i]: bits del segmento i en la calidad k (de menor a
    mayor). algoritmo(medidas, bufer_s, tasas) -> índice de calidad.
    """
    tasas = [sum(c) / (len(c) * seg_s) for c in tamanos]
    s, t, buf, medidas = Sesion(), 0.0, 0.0, []
    reproduciendo = False
    for i in range(len(tamanos[0])):
        if buf > bufer_max_s - seg_s:           # búfer lleno: espera
            espera = buf - (bufer_max_s - seg_s)
            t, buf = t + espera, buf - espera
        k = algoritmo(medidas, buf, tasas) if reproduciendo else 0
        bits = tamanos[k][i]
        fin = _descargar(bits, t, traza)
        dt = fin - t
        medidas.append(bits / dt)
        if reproduciendo:
            if dt > buf:
                s.parones_s += dt - buf
                s.n_parones += 1
                buf = 0.0
            else:
                buf -= dt
        t = fin
        buf += seg_s
        s.elegidas.append(k)
        s.tasas.append(tasas[k])
        s.bufer.append((t, buf))
        if not reproduciendo and i + 1 >= arranque_seg:
            reproduciendo, s.arranque_s = True, t
    s.duracion_s = len(tamanos[0]) * seg_s
    return s


def abr_tasa(seguridad: float = 0.8, n: int = 3):
    """Elige la mayor calidad por debajo de seguridad × media armónica
    de las n últimas tasas medidas."""
    def elegir(medidas, bufer_s, tasas):
        if not medidas:
            return 0
        u = medidas[-n:]
        est = len(u) / sum(1 / x for x in u)
        ok = [k for k, r in enumerate(tasas) if r <= seguridad * est]
        return ok[-1] if ok else 0
    return elegir


def abr_bufer(reserva_s: float = 6.0, colchon_s: float = 14.0):
    """BBA: calidad función lineal del búfer entre reserva y
    reserva + colchón."""
    def elegir(medidas, bufer_s, tasas):
        f = (bufer_s - reserva_s) / colchon_s
        f = min(max(f, 0.0), 1.0)
        return int(math.floor(f * (len(tasas) - 1) + 1e-9))
    return elegir
