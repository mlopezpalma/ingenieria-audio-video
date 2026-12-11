"""Continuidad y emisión: sonoridad según UIT-R BS.1770, código de tiempo,
lista de emisión y límites de publicidad (capítulo 23).

Fuentes (investigacion/fuentes-verificadas.md):
- UIT-R BS.1770-5 (11/2023): filtro de ponderación K en dos etapas
  (coeficientes de las tablas 1 y 2 para 48 kHz), constante −0,691,
  bloques de 400 ms con solape del 75 %, puerta absoluta de −70 LKFS
  y relativa de −10 LU; pico verdadero con sobremuestreo ×4.
- EBU R 128 (2023): −23,0 LUFS. R 128 s1 (2020), contenidos cortos:
  sonoridad a corto plazo (ventana de 3 s) ≤ −18,0 LUFS y pico
  verdadero ≤ −1 dBTP.
- Real Decreto 250/2025 (arts. 10 y 11, citado por la CNMC en
  INF/DTSA/083/25): TDT en HD y UHD a −23,0 LUFS ± 1,0 LU.
- Ley 13/2022, art. 137.1: como máximo 144 min de comunicaciones
  comerciales entre las 6:00 y las 18:00 y 72 min entre las 18:00 y
  las 24:00 (con las exclusiones del art. 137.2).
"""
from __future__ import annotations

import numpy as np
from scipy.signal import lfilter, resample_poly

# --- ponderación K a 48 kHz (BS.1770, tablas 1 y 2) ---------------
# etapa 1: estante de alta frecuencia (efecto de la cabeza)
_B1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
_A1 = [1.0, -1.69065929318241, 0.73248077421585]
# etapa 2: paso alto (curva RLB)
_B2 = [1.0, -2.0, 1.0]
_A2 = [1.0, -1.99004745483398, 0.99007225036621]
PESOS = {"L": 1.0, "R": 1.0, "C": 1.0, "Ls": 1.41, "Rs": 1.41}

OBJETIVO_LUFS = -23.0
TOLERANCIA_TDT_LU = 1.0          # RD 250/2025
CORTO_MAX_LUFS = -18.0           # R 128 s1
PICO_MAX_DBTP = -1.0             # R 128 y R 128 s1


def ponderar_k(x: np.ndarray, fs: int = 48_000) -> np.ndarray:
    """Aplica el filtro K a cada canal (columnas). Solo 48 kHz."""
    if fs != 48_000:
        raise ValueError("coeficientes de BS.1770 solo para 48 kHz")
    y = lfilter(_B1, _A1, x, axis=0)
    return lfilter(_B2, _A2, y, axis=0)


def _potencia_bloques(x, fs, ventana_s, paso_s, pesos):
    """Media cuadrática ponderada, sumada por canales, en ventanas
    de ventana_s que avanzan paso_s."""
    y = ponderar_k(np.atleast_2d(x.T).T, fs)
    n, h = int(round(ventana_s * fs)), int(round(paso_s * fs))
    ceros = np.zeros((1, y.shape[1]))
    acum = np.vstack([ceros, np.cumsum(y ** 2, axis=0)])
    ini = np.arange(0, y.shape[0] - n + 1, h)
    ms = (acum[ini + n] - acum[ini]) / n     # por canal
    return ms @ np.asarray(pesos, dtype=float)


def _lufs(p):
    return -0.691 + 10 * np.log10(np.maximum(p, 1e-20))


def integrada(x, fs: int = 48_000, pesos=(1.0, 1.0)) -> float:
    """Sonoridad integrada con puerta (BS.1770-5), en LUFS."""
    p = _potencia_bloques(x, fs, 0.4, 0.1, pesos)  # 75 % de solape
    p = p[_lufs(p) > -70.0]                      # puerta absoluta
    if p.size == 0:
        return float("-inf")
    umbral = _lufs(p.mean()) - 10.0              # puerta relativa
    return float(_lufs(p[_lufs(p) > umbral].mean()))


def corto_plazo(x: np.ndarray, fs: int = 48_000, pesos=(1.0, 1.0), paso_s: float = 0.1) -> np.ndarray:
    """Sonoridad a corto plazo (ventana de 3 s, sin puerta), cada paso_s, en LUFS."""
    return _lufs(_potencia_bloques(x, fs, 3.0, paso_s, pesos))


def momentanea(x: np.ndarray, fs: int = 48_000, pesos=(1.0, 1.0), paso_s: float = 0.1) -> np.ndarray:
    """Sonoridad momentánea (ventana de 400 ms, sin puerta), en LUFS."""
    return _lufs(_potencia_bloques(x, fs, 0.4, paso_s, pesos))


def pico_verdadero(x: np.ndarray, factor: int = 4) -> float:
    """Pico verdadero estimado con sobremuestreo ×factor, en dBTP."""
    y = resample_poly(np.atleast_2d(x.T).T, factor, 1, axis=0)
    return float(20 * np.log10(max(np.abs(y).max(), 1e-12)))


def pico_muestra(x: np.ndarray) -> float:
    """Pico de muestra, en dBFS."""
    return float(20 * np.log10(max(np.abs(x).max(), 1e-12)))


def ganancia_a_objetivo(medida_lufs: float, objetivo: float = OBJETIVO_LUFS) -> float:
    """Ganancia lineal en dB que lleva una pieza al objetivo (la sonoridad es aditiva en dB)."""
    return objetivo - medida_lufs


def cumple_r128_s1(integrada_lufs: float, corto_max: float, pico_dbtp: float,
                   tol_lu: float = 0.2) -> dict:
    """Comprueba una pieza corta frente a R 128 s1 (tolerancia de control de calidad)."""
    return {"integrada": abs(integrada_lufs - OBJETIVO_LUFS) <= tol_lu,
            "corto_plazo": corto_max <= CORTO_MAX_LUFS + tol_lu,
            "pico": pico_dbtp <= PICO_MAX_DBTP}


# --- código de tiempo (en Europa, 25 cuadros/s sin cuadro perdido) ---
# Una sola implementación, la de libro_av.codigo_tiempo.
from libro_av.codigo_tiempo import cuadros_a_tc, tc_a_cuadros  # noqa: E402,F401


def horario(inicio_tc: str, duraciones_tc: list[str], fps: int = 25) -> list[str]:
    """Hora de inicio de cada evento de una lista que se encadena sin huecos."""
    t = tc_a_cuadros(inicio_tc, fps)
    salida = []
    for d in duraciones_tc:
        salida.append(cuadros_a_tc(t, fps))
        t += tc_a_cuadros(d, fps)
    salida.append(cuadros_a_tc(t, fps))      # fin del último evento
    return salida


# --- límites de publicidad (Ley 13/2022, art. 137.1) ----------------------------
FRANJAS = {"6-18": (6 * 3600, 18 * 3600, 144 * 60), "18-24": (18 * 3600, 24 * 3600, 72 * 60)}


def minutos_publicidad(eventos: list[tuple[float, float, str]]) -> dict:
    """Minutos de publicidad computable por franja.

    eventos: (inicio_s desde las 0:00, duración_s, tipo). Solo cuenta el
    tipo «anuncio»: la autopromoción, el patrocinio, los marcos neutrales
    y la televenta quedan fuera del cómputo (art. 137.2). Un anuncio que
    cruza el límite de franja se reparte.
    """
    out = {}
    for k, (a, b, limite) in FRANJAS.items():
        s = sum(max(0.0, min(t + d, b) - max(t, a)) for t, d, tipo in eventos if tipo == "anuncio")
        out[k] = {"minutos": s / 60, "limite": limite / 60, "cumple": s <= limite}
    return out


def almacenamiento_registro(tasa_bps: float, dias: float, canales: int = 1) -> float:
    """Bytes de la grabación continua de canales durante unos días."""
    return tasa_bps * dias * 86_400 * canales / 8
