"""Retransmisión selectiva (ARQ) con un plazo fijo de entrega, como
SRT y RIST: modelo propio para el laboratorio 16, no de una norma.

El emisor envía paquetes a ritmo constante. El receptor detecta un
hueco cuando llega el paquete siguiente y pide el perdido con un NAK;
si el reenvío no llega, lo vuelve a pedir cada RTT. Un paquete que
no ha llegado cuando vence su plazo (`latencia` después de su envío)
se da por perdido: así funcionan SRT (TSBPD, con su opción de
descartar los paquetes tardíos) y RIST.
"""
from __future__ import annotations

import math

import numpy as np


def oportunidades(latencia: float, rtt: float) -> int:
    """Reintentos que caben en el plazo: el primero sale al detectar
    el hueco (más o menos medio RTT después del envío) y cada uno
    tarda un RTT en volver."""
    return max(0, math.floor((latencia - rtt / 2) / rtt))


def perdida_residual(p: float, latencia: float, rtt: float) -> float:
    """Aproximación: hace falta que se pierda el original y que fallen
    los k reintentos, cada uno con NAK y reenvío: (1-(1-p)^2)^k · p."""
    k = oportunidades(latencia, rtt)
    return p * (1 - (1 - p) ** 2) ** k


def simular(p: float, latencia: float, rtt: float, paquetes=200_000,
            ritmo=1000.0, semilla=16) -> dict:
    """Simulación por paquetes. Devuelve la pérdida residual, los
    reenvíos por paquete y la latencia media de los entregados."""
    rng = np.random.default_rng(semilla)
    d = rtt / 2
    perdidos = reenvios = 0
    retardos = np.empty(paquetes)
    for i in range(paquetes):
        t0 = i / ritmo
        if rng.random() >= p:
            retardos[i] = d
            continue
        # el hueco se ve al llegar el siguiente paquete que no se pierde
        hueco = (rng.geometric(1 - p)) / ritmo
        t = t0 + hueco + d                    # NAK sale del receptor
        entregado = False
        while t + rtt <= t0 + latencia:
            ok_nak = rng.random() >= p
            if ok_nak:
                reenvios += 1
                if rng.random() >= p:         # el reenvío llega
                    retardos[i] = t + rtt - t0
                    entregado = True
                    break
            t += rtt                          # siguiente NAK periódico
        if not entregado:
            perdidos += 1
            retardos[i] = np.nan
    return {"p": p, "latencia_s": latencia, "rtt_s": rtt,
            "residual": perdidos / paquetes,
            "reenvios_por_paquete": reenvios / paquetes,
            "retardo_medio_s": float(np.nanmean(retardos)),
            "retardo_max_s": float(np.nanmax(retardos)),
            "aprox": perdida_residual(p, latencia, rtt)}
