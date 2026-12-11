"""Audio inmersivo: disposiciones de UIT-R BS.2051-3, panoramización
VBAP, ambisonics en el plano y en 3D, vectores de Gerzon y la
diferencia interaural de tiempo de una cabeza esférica.

Fuentes (investigacion/fuentes-verificadas.md):
- UIT-R BS.2051-3 (2022), tablas de los sistemas B (0+5+0, de
  BS.775) y J (4+7+0): acimut y elevación nominales en grados,
  positivos a la izquierda.
- VBAP: Pulkki, JAES 45(6), 1997.
- Vectores de velocidad y energía: Gerzon, AES 92.ª Convención,
  preprint 3306, 1992.
- Ambisonics ambiX: orden de canales ACN y normalización SN3D
  (Nachbar et al., Ambisonics Symposium 2011).
"""
from __future__ import annotations

import math

import numpy as np

# (etiqueta, acimut, elevación) nominales; LFE aparte
DISPOSICIONES = {
    "0+2+0": [("M+030", 30, 0), ("M-030", -30, 0)],
    "0+5+0": [("M+030", 30, 0), ("M-030", -30, 0), ("M+000", 0, 0),
              ("M+110", 110, 0), ("M-110", -110, 0)],
    "4+7+0": [("M+030", 30, 0), ("M-030", -30, 0), ("M+000", 0, 0),
              ("M+090", 90, 0), ("M-090", -90, 0), ("M+135", 135, 0),
              ("M-135", -135, 0), ("U+045", 45, 30), ("U-045", -45, 30),
              ("U+135", 135, 30), ("U-135", -135, 30)],
}


def anillo(n: int) -> list:
    """Anillo regular de n altavoces en el plano, desde 0°."""
    return [(f"A{k}", 360 * k / n, 0) for k in range(n)]


def plano(disp) -> np.ndarray:
    """Acimuts (rad) de los altavoces de la capa media."""
    return np.radians([a for _, a, e in disp if e == 0])


def unitario(az, el=0.0) -> np.ndarray:
    a, e = np.radians(az), np.radians(el)
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a),
                     np.sin(e)])


# --- VBAP en el plano -----------------------------------------------
def vbap_2d(az: float, altavoces: np.ndarray) -> np.ndarray:
    """Ganancias VBAP de una fuente en az (grados) con altavoces en el
    plano (rad): se elige la pareja vecina que la rodea y se resuelve
    p = g1 l1 + g2 l2; potencia normalizada a 1."""
    phi = math.radians(az) % (2 * math.pi)
    orden = np.argsort(altavoces % (2 * math.pi))
    angs = altavoces[orden] % (2 * math.pi)
    g = np.zeros(len(altavoces))
    for k in range(len(angs)):
        a1, a2 = angs[k], angs[(k + 1) % len(angs)]
        ancho = (a2 - a1) % (2 * math.pi)
        if (phi - a1) % (2 * math.pi) <= ancho + 1e-12:
            L = np.array([[math.cos(a1), math.cos(a2)],
                          [math.sin(a1), math.sin(a2)]])
            gg = np.linalg.solve(L, [math.cos(phi), math.sin(phi)])
            gg = np.clip(gg, 0, None)
            g[orden[k]], g[orden[(k + 1) % len(angs)]] = gg
            break
    return g / np.linalg.norm(g)


# --- ambisonics en el plano (armónicos circulares) -------------------
def pesos_maxre(orden: int) -> np.ndarray:
    """Pesos por orden que maximizan |rE| en 2D: cos(m·pi/(2N+2))."""
    return np.array([math.cos(m * math.pi / (2 * orden + 2))
                     for m in range(orden + 1)])


def ambi_2d(az: float, altavoces: np.ndarray, orden: int,
            max_re: bool = True) -> np.ndarray:
    """Codifica una fuente en armónicos circulares de orden N y la
    decodifica por muestreo en un anillo regular."""
    w = pesos_maxre(orden) if max_re else np.ones(orden + 1)
    phi = math.radians(az)
    g = np.full(len(altavoces), w[0])
    for m in range(1, orden + 1):
        g += 2 * w[m] * np.cos(m * (altavoces - phi))
    return g / len(altavoces)


def canales_ambisonics(orden: int, tres_d: bool = True) -> int:
    return (orden + 1) ** 2 if tres_d else 2 * orden + 1


def foa_sn3d(az: float, el: float = 0.0) -> np.ndarray:
    """Primer orden en ambiX (ACN: W, Y, Z, X; SN3D)."""
    a, e = math.radians(az), math.radians(el)
    return np.array([1.0, math.sin(a) * math.cos(e), math.sin(e),
                     math.cos(a) * math.cos(e)])


# --- vectores de Gerzon ----------------------------------------------
def vectores(g: np.ndarray, altavoces: np.ndarray):
    """Vector de velocidad rV (sum g u / sum g) y de energía rE
    (sum g² u / sum g²) en el plano. Devuelve (|rV|, dir rV, |rE|,
    dir rE), con las direcciones en grados."""
    u = np.stack([np.cos(altavoces), np.sin(altavoces)], axis=1)
    rv = (g[:, None] * u).sum(0) / g.sum()
    re = ((g ** 2)[:, None] * u).sum(0) / (g ** 2).sum()
    d = lambda v: math.degrees(math.atan2(v[1], v[0]))  # noqa: E731
    return (float(np.hypot(*rv)), d(rv), float(np.hypot(*re)), d(re))


def error_angular(a: float, b: float) -> float:
    """Diferencia entre dos acimuts, en grados, entre 0 y 180."""
    return abs((a - b + 180) % 360 - 180)


# --- binaural ------------------
def itd_woodworth(az: float, radio: float = 0.0875,
                  c: float = 343.0) -> float:
    """ITD de una cabeza esférica rígida para una fuente lejana en el
    plano horizontal: (a/c)(theta + sen theta), con theta el ángulo
    lateral (0 delante, 90° al lado)."""
    th = math.radians(az) % (2 * math.pi)
    if th > math.pi:
        th -= 2 * math.pi
    lat = abs(math.asin(math.sin(th)))       # cono de confusión
    return radio / c * (lat + math.sin(lat))
