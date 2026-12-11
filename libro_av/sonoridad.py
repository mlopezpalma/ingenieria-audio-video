"""Sonoridad y pico verdadero según UIT-R BS.1770-5 y EBU R 128.

Fuentes (investigacion/fuentes-verificadas.md):
- UIT-R BS.1770-5 (11/2023), anexo 1: filtro K en dos etapas con los
  coeficientes de las tablas 1 y 2 (a 48 kHz), bloques de 400 ms con
  un 75 % de solape, umbral absoluto de −70 LKFS y relativo de −10 dB,
  constante −0,691 y pesos de canal 1,0 (L, R, C) y 1,41 (Ls, Rs).
  Anexo 2: pico verdadero con sobremuestreo ×4 (a 48 kHz).
- EBU Tech 3341 V4 (2023): ventanas de 0,4 s (momentánea) y 3 s
  (corto plazo), sin puerta.
- EBU Tech 3342 V4 (2023): LRA = percentil 95 − percentil 10 de la
  sonoridad a corto plazo, con umbral absoluto de −70 LUFS y relativo
  de −20 LU, y al menos 10 valores por segundo.
- EBU R 128 (2023): objetivo −23,0 LUFS; pico verdadero ≤ −1 dBTP.

Solo trabaja a 48 kHz: otra frecuencia se remuestrea antes. La señal
es un array (muestras,) o (muestras, canales) en coma flotante, con
el fondo de escala en ±1.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import lfilter, resample_poly

FS = 48_000
# BS.1770-5, tabla 1: etapa 1 (estantería que modela la cabeza)
B1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
A1 = [1.0, -1.69065929318241, 0.73248077421585]
# BS.1770-5, tabla 2: etapa 2 (paso alto, curva RLB)
B2 = [1.0, -2.0, 1.0]
A2 = [1.0, -1.99004745483398, 0.99007225036621]
PESOS = {5: (1.0, 1.0, 1.0, 1.41, 1.41)}   # L, R, C, Ls, Rs


def _canales(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return x[:, None] if x.ndim == 1 else x


def a_48k(x: np.ndarray, fs: int) -> np.ndarray:
    """Remuestrea a 48 kHz (filtro polifásico de SciPy)."""
    if fs == FS:
        return _canales(x)
    g = np.gcd(int(fs), FS)
    return resample_poly(_canales(x), FS // g, int(fs) // g, axis=0)


def filtro_k(x: np.ndarray) -> np.ndarray:
    """Las dos etapas del filtro K, canal a canal (a 48 kHz)."""
    y = lfilter(B1, A1, _canales(x), axis=0)
    return lfilter(B2, A2, y, axis=0)


def respuesta_k(f: np.ndarray) -> np.ndarray:
    """Ganancia del filtro K, en dB, a las frecuencias f (Hz)."""
    z = np.exp(-2j * np.pi * np.asarray(f) / FS)
    h = 1.0
    for b, a in ((B1, A1), (B2, A2)):
        h = h * np.polyval(b[::-1], z) / np.polyval(a[::-1], z)
    return 20 * np.log10(np.abs(h))


def _pesos(nc: int) -> np.ndarray:
    return np.array(PESOS[5][:nc] if nc <= 5 else PESOS[5])


def potencia_bloques(x, t_bloque=0.4, solape=0.75):
    """Potencia ponderada (suma de canales con sus pesos) por bloque.

    Devuelve un array con un valor por bloque de t_bloque segundos,
    que avanza (1 − solape) · t_bloque.
    """
    y = filtro_k(x)
    n = int(round(t_bloque * FS))
    paso = int(round(n * (1 - solape)))
    if len(y) < n:
        return np.zeros(0)
    c = np.cumsum(np.vstack([np.zeros((1, y.shape[1])), y ** 2]),
                  axis=0)
    ini = np.arange(0, len(y) - n + 1, paso)
    z = (c[ini + n] - c[ini]) / n          # media cuadrática
    return z @ _pesos(y.shape[1])


def lk(potencia):
    """Sonoridad en LKFS (o LUFS) de una potencia ponderada."""
    with np.errstate(divide="ignore"):
        return -0.691 + 10 * np.log10(potencia)


def integrada(x, fs=FS) -> float:
    """Sonoridad integrada con las dos puertas de BS.1770 (LUFS)."""
    p = potencia_bloques(a_48k(x, fs))
    p = p[lk(p) > -70.0]                      # puerta absoluta
    if p.size == 0:
        return float("-inf")
    rel = lk(p.mean()) - 10.0                 # puerta relativa
    return float(lk(p[lk(p) > rel].mean()))


def momentanea(x, fs=FS, paso=0.1) -> np.ndarray:
    """Sonoridad momentánea (ventana de 0,4 s), cada paso segundos."""
    return lk(potencia_bloques(a_48k(x, fs), 0.4, 1 - paso / 0.4))


def corto_plazo(x, fs=FS, paso=0.1) -> np.ndarray:
    """Sonoridad a corto plazo (ventana de 3 s), cada paso segundos."""
    return lk(potencia_bloques(a_48k(x, fs), 3.0, 1 - paso / 3.0))


def lra(x, fs=FS) -> float:
    """Rango de sonoridad (LRA) según EBU Tech 3342, en LU."""
    s = corto_plazo(x, fs)
    s = s[s > -70.0]
    if s.size == 0:
        return 0.0
    p = 10 ** ((s + 0.691) / 10)
    s = s[s > lk(p.mean()) - 20.0]
    return float(np.percentile(s, 95) - np.percentile(s, 10))


def pico_muestra(x) -> float:
    """Pico de las muestras, en dBFS."""
    return float(20 * np.log10(np.max(np.abs(x))))


def pico_verdadero(x, fs=FS, factor=4) -> float:
    """Pico verdadero (dBTP): máximo tras sobremuestrear ×4 a 48 kHz."""
    y = resample_poly(a_48k(x, fs), factor, 1, axis=0)
    return float(20 * np.log10(np.max(np.abs(y))))


def tono(nivel_dbfs, segundos, f=1000.0, canales=2, fase=0.0):
    """Seno de f Hz con pico nivel_dbfs en todos los canales."""
    t = np.arange(int(round(segundos * FS))) / FS
    s = 10 ** (nivel_dbfs / 20) * np.sin(2 * np.pi * f * t + fase)
    return np.repeat(s[:, None], canales, axis=1)


def limitador_tp(x, techo_dbtp=-1.0, anticipo=0.0015,
                 suelta=0.05):
    """Limitador de pico verdadero con anticipo (look-ahead).

    Calcula la ganancia sobre la envolvente sobremuestreada ×4, la
    suaviza (ataque = anticipo, suelta exponencial) y retrasa la
    señal el tiempo de anticipo para que la ganancia llegue a tiempo.
    """
    x = _canales(x)
    techo = 10 ** (techo_dbtp / 20)
    env = np.abs(resample_poly(x, 4, 1, axis=0)).max(axis=1)
    env = env.reshape(-1, 4).max(axis=1)[: len(x)]
    g = np.minimum(1.0, techo / np.maximum(env, 1e-12))
    n = max(1, int(anticipo * FS))
    # mínimo en la ventana de anticipo: la ganancia baja antes del pico
    pad = np.concatenate([g, np.ones(n)])
    gmin = np.min(np.lib.stride_tricks.sliding_window_view(
        pad, n + 1), axis=1)[: len(g)]
    a = np.exp(-1 / (suelta * FS))
    gs = np.empty_like(gmin)
    v = 1.0
    for i, gi in enumerate(gmin):          # sube despacio, baja ya
        v = gi if gi < v else a * v + (1 - a) * gi
        gs[i] = v
    # media móvil de n muestras: el descenso dura el anticipo
    gs = np.convolve(np.concatenate([np.full(n, gs[0]), gs]),
                     np.ones(n) / n, mode="valid")[: len(x)]
    return x * gs[:, None]


def normalizar(x, objetivo=-23.0, techo_dbtp=-1.0, fs=FS):
    """Lleva x a la sonoridad objetivo sin pasar del techo de pico.

    Aplica la ganancia objetivo − I. Si el pico verdadero resultante
    pasa del techo, limita y corrige la ganancia una vez más (el
    limitador baja un poco la sonoridad). Devuelve (y, informe).
    """
    x = a_48k(x, fs)
    i0 = integrada(x)
    y = x * 10 ** ((objetivo - i0) / 20)
    limitado = pico_verdadero(y) > techo_dbtp
    if limitado:
        for _ in range(4):
            y = limitador_tp(y, techo_dbtp - 0.3)
            y = y * 10 ** ((objetivo - integrada(y)) / 20)
            if pico_verdadero(y) <= techo_dbtp:
                break
    return y, {"ganancia_db": objetivo - i0, "limitado": limitado,
               "integrada": integrada(y), "tp": pico_verdadero(y)}
