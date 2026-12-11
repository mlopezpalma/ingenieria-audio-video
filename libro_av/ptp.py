"""PTP (IEEE 1588-2019, perfil SMPTE ST 2059-2:2021): el intercambio
Sync / Follow_Up / Delay_Req / Delay_Resp y un esclavo simulado.

Perfil ST 2059-2:2021 (texto público en pub.smpte.org): dominio por
defecto 127 (0-127); logSyncInterval por defecto -3 (1/8 s), de -7 a
-1; logAnnounceInterval por defecto 0, de -3 a +1;
announceReceiptTimeout 3. El perfil de medios de AES67 usa por
defecto el dominio 0 (documentación de Juniper y de Audinate).
"""
from __future__ import annotations

import numpy as np


def offset_retardo(t1: float, t2: float, t3: float, t4: float):
    """Desfase del esclavo respecto al maestro y retardo medio del
    camino, con la hipótesis de camino simétrico.

    t1: el maestro envía Sync (su reloj); t2: el esclavo lo recibe
    (reloj del esclavo); t3: el esclavo envía Delay_Req (su reloj);
    t4: el maestro lo recibe (reloj del maestro).
    """
    ida, vuelta = t2 - t1, t4 - t3
    return (ida - vuelta) / 2, (ida + vuelta) / 2


def error_asimetria(d_ms: float, d_sm: float) -> float:
    """Error de desfase de un camino asimétrico: (d_ms - d_sm)/2."""
    return (d_ms - d_sm) / 2


def intervalo(log2: int) -> float:
    """Intervalo de mensajes PTP a partir de su logaritmo en base 2."""
    return 2.0 ** log2


def tiempo_trama(bytes_trama: int, enlace_bps: float) -> float:
    """Tiempo de serialización de una trama (con preámbulo e IFG)."""
    return (bytes_trama + 20) * 8 / enlace_bps


def cola(rng, saltos: int, carga: float, n: int,
         enlace_bps: float = 1e9, trama_max: int = 1518) -> np.ndarray:
    """Retardo de cola aleatorio de n mensajes que cruzan `saltos`
    conmutadores con tráfico de fondo de tramas grandes.

    Modelo sencillo (no de ninguna norma): en cada salto el mensaje
    encuentra delante K tramas, K geométrica con probabilidad `carga`
    de que haya una más, y espera la que se está enviando a medias
    (uniforme) más las K-1 restantes enteras.
    """
    t = tiempo_trama(trama_max, enlace_bps)
    total = np.zeros(n)
    for _ in range(saltos):
        k = rng.geometric(1 - carga, n) - 1          # tramas delante
        espera = np.where(k > 0, (k - 1 + rng.random(n)) * t, 0.0)
        total += espera
    return total


def simular(segundos=300.0, log_sync=-3, saltos=4, carga=0.5,
            reloj_transparente=False, asimetria=0.0,
            ppm=20.0, offset0=100e-6, kp=0.1, ki=0.01,
            residuo_tc=20e-9, enlace_bps=1e9, semilla=1588):
    """Simula un esclavo PTP con un servo PI y devuelve su desfase.

    - Retardo fijo de 5 us por salto (propagación y conmutación) más
      la cola aleatoria de `cola`, independiente en cada sentido.
    - Con reloj transparente, el campo de corrección descuenta el
      tiempo de residencia: queda un residuo gaussiano por salto.
    - `asimetria`: diferencia fija d_ms - d_sm, en s.
    - Servo PI con ganancias kp y ki por intervalo de Sync.
    - Oscilador del esclavo con un error de `ppm` y una deriva
      aleatoria lenta.
    Devuelve (t, desfase_real, desfase_medido) en s.
    """
    rng = np.random.default_rng(semilla)
    T = intervalo(log_sync)
    n = int(segundos / T)
    fijo = 5e-6 * saltos

    def camino():
        if reloj_transparente:
            return fijo + rng.normal(0, residuo_tc * np.sqrt(saltos), n)
        return fijo + cola(rng, saltos, carga, n, enlace_bps)

    d_ms = camino() + asimetria / 2
    d_sm = camino() - asimetria / 2
    y = ppm * 1e-6 + np.cumsum(rng.normal(0, 2e-10, n))   # frecuencia
    theta = np.empty(n)
    medido = np.empty(n)
    th, integ, corr = offset0, 0.0, 0.0
    for i in range(n):
        # medida: th + (d_ms - d_sm)/2, pues t2 = t1 + d_ms + th y
        # t4 = t3 - th + d_sm
        o = th + (d_ms[i] - d_sm[i]) / 2
        medido[i] = o
        theta[i] = th
        if i == 0:                       # primer paso: salto de fase
            th -= o
            continue
        integ += ki * o / T
        corr = kp * o / T + integ
        th += (y[i] - corr) * T
    t = np.arange(n) * T
    return t, theta, medido


def resumen(theta: np.ndarray, t: np.ndarray, desde: float = 60.0):
    """RMS, percentil 99 y máximo del |desfase| tras el arranque."""
    a = np.abs(theta[t >= desde])
    return {"rms_s": float(np.sqrt(np.mean(a ** 2))),
            "p99_s": float(np.percentile(a, 99)),
            "max_s": float(a.max()),
            "media_s": float(np.mean(theta[t >= desde]))}
