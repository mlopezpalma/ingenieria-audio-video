"""Micrófonos: diagramas polares, sensibilidad, estéreo e inalámbricos.

Física de los capítulos de captura (capítulo «Micrófonos»):
- Diagrama polar de primer orden: P(θ) = a + (1 − a)·cos θ, mezcla
  de un componente de presión (omni, a = 1) y uno de gradiente
  (figura de ocho, a = 0).
- Factor de directividad para un campo difuso, con simetría axial:
  DF = 1 / (a² + (1 − a)²/3); índice DI = 10·log10(DF).
- Efecto de proximidad: el gradiente de una onda esférica a la
  distancia r vale (1 + 1/(jkr)) veces el de una onda plana.
- Sensibilidad en dB respecto a 1 V/Pa; 0 dB SPL = 20 µPa.
- ORTF (DPA, glosario): dos cardioides a 17 cm y 110°.
Velocidad del sonido por defecto: 343 m/s (aire a 20 °C).
"""
from __future__ import annotations

import math

import numpy as np

C_AIRE = 343.0          # m/s, aire seco a 20 °C
P_REF = 20e-6           # Pa, 0 dB SPL
DBU_REF = math.sqrt(0.6)   # V eficaces: 0 dBu = 0,7746 V

# coeficiente a de los diagramas de primer orden habituales
PATRONES = {
    "omnidireccional": 1.0,
    "subcardioide": 0.7,
    "cardioide": 0.5,
    "supercardioide": 0.366,
    "hipercardioide": 0.25,
    "figura de ocho": 0.0,
}


def polar(theta_grados, a: float):
    """Respuesta relativa P(θ) = a + (1 − a)·cos θ (con signo)."""
    th = np.radians(theta_grados)
    return a + (1 - a) * np.cos(th)


def polar_db(theta_grados, a: float, suelo: float = -40.0):
    """|P(θ)| en dB respecto al eje, recortado en «suelo»."""
    p = np.abs(polar(theta_grados, a))
    return np.maximum(20 * np.log10(np.maximum(p, 1e-12)), suelo)


def factor_directividad(a: float) -> float:
    """DF de un diagrama de primer orden en campo difuso."""
    return 1 / (a ** 2 + (1 - a) ** 2 / 3)


def indice_directividad(a: float) -> float:
    """DI = 10·log10(DF), en dB."""
    return 10 * math.log10(factor_directividad(a))


def factor_distancia(a: float) -> float:
    """Cuántas veces más lejos capta igual relación directo/difuso."""
    return math.sqrt(factor_directividad(a))


def angulo_nulo(a: float) -> float | None:
    """Ángulo (grados) en el que P(θ) = 0; None si no hay nulo."""
    if a > 0.5 or a < 0:
        return None
    return math.degrees(math.acos(-a / (1 - a)))


def di_numerico(theta_grados, nivel_db) -> float:
    """DI de un diagrama medido con simetría axial (0–180°).

    Integra |P|² sobre la esfera con la regla del trapecio:
    DF = 2 / ∫ |P(θ)|² sen θ dθ, con P normalizado en el eje.
    """
    th = np.radians(np.asarray(theta_grados, float))
    p2 = 10 ** (np.asarray(nivel_db, float) / 10)
    p2 = p2 / p2[0]
    integral = np.trapezoid(p2 * np.sin(th), th)
    return 10 * math.log10(2 / integral)


def proximidad_db(f: float, r: float, a: float,
                  c: float = C_AIRE) -> float:
    """Realce en el eje por efecto de proximidad, en dB.

    Fuente puntual a r metros; el componente de gradiente (1 − a)
    se multiplica por (1 + 1/(jkr)); el de presión no cambia.
    """
    k = 2 * math.pi * f / c
    h = a + (1 - a) * (1 + 1 / (1j * k * r))
    return 20 * math.log10(abs(h))


def spl_a_pa(spl_db: float) -> float:
    """Presión eficaz (Pa) de un nivel de presión sonora (dB SPL)."""
    return P_REF * 10 ** (spl_db / 20)


def tension_salida(sens_mv_pa: float, spl_db: float) -> float:
    """Tensión eficaz (V) de un micrófono con sensibilidad en mV/Pa."""
    return sens_mv_pa * 1e-3 * spl_a_pa(spl_db)


def dbv(v: float) -> float:
    """Nivel en dBV (respecto a 1 V)."""
    return 20 * math.log10(v)


def dbu(v: float) -> float:
    """Nivel en dBu (respecto a 0,7746 V)."""
    return 20 * math.log10(v / DBU_REF)


def sensibilidad_db(sens_mv_pa: float) -> float:
    """Sensibilidad en dB respecto a 1 V/Pa."""
    return dbv(sens_mv_pa * 1e-3)


def xy_diferencia_nivel(theta_fuente: float, a: float = 0.5,
                        apertura: float = 90.0) -> float:
    """Diferencia de nivel L − R (dB) de un par coincidente.

    Los ejes apuntan a ±apertura/2; la fuente está a theta_fuente
    grados (positivo hacia la izquierda).
    """
    m = apertura / 2
    pl = abs(polar(theta_fuente - m, a))
    pr = abs(polar(theta_fuente + m, a))
    return 20 * math.log10(max(pl, 1e-12) / max(pr, 1e-12))


def diferencia_tiempo(theta_fuente: float, d: float,
                      c: float = C_AIRE) -> float:
    """Diferencia de llegada (s) entre dos cápsulas separadas d m,
    para una fuente lejana a theta_fuente grados del frente."""
    return d * math.sin(math.radians(theta_fuente)) / c


def ms_a_lr(theta_grados, a_m: float = 0.5, g_s: float = 1.0):
    """Diagramas L = M + g·S y R = M − g·S de un par MS.

    M: primer orden de coeficiente a_m hacia el frente; S: figura de
    ocho lateral (positiva hacia la izquierda, θ = 90°).
    """
    th = np.radians(theta_grados)
    m = a_m + (1 - a_m) * np.cos(th)
    s = np.sin(th)
    return m + g_s * s, m - g_s * s


def peine_notches(d1: float, d2: float, n: int = 3,
                  c: float = C_AIRE) -> list[float]:
    """Frecuencias (Hz) de los primeros n mínimos del filtro en peine
    al sumar dos micrófonos a d1 y d2 m de la misma fuente."""
    dt = abs(d2 - d1) / c
    return [(2 * k + 1) / (2 * dt) for k in range(n)]


def diferencia_nivel_distancias(d1: float, d2: float) -> float:
    """Diferencia de nivel (dB) por la ley del inverso de la
    distancia, campo libre: 20·log10(d2/d1)."""
    return 20 * math.log10(d2 / d1)


def peine_profundidad(dif_db: float) -> tuple[float, float]:
    """Máximo y mínimo (dB) de la suma de una señal y su copia
    retrasada y atenuada dif_db: 20·log10(1 ± g)."""
    g = 10 ** (-dif_db / 20)
    return 20 * math.log10(1 + g), 20 * math.log10(1 - g)


def nom_db(n: int) -> float:
    """Aumento del ruido y la reverberación captados con n
    micrófonos abiertos iguales (suma incoherente): 10·log10(n)."""
    return 10 * math.log10(n)


def _n(x: float) -> str:
    """606.5 → «606,5» (coma decimal, para los textos del libro)."""
    return f"{x:g}".replace(".", ",")


def intermodulacion(frecs_mhz) -> list[tuple[float, str]]:
    """Productos de tercer orden de un conjunto de portadoras (MHz).

    Dos portadoras: 2f1 − f2 y 2f2 − f1. Tres: f1 + f2 − f3 y sus
    permutaciones. Devuelve (frecuencia, origen) sin repetir.
    """
    f = sorted(float(x) for x in frecs_mhz)
    out = {}
    for i, fi in enumerate(f):
        for j, fj in enumerate(f):
            if i != j:
                out.setdefault(round(2 * fi - fj, 4),
                               f"2·{_n(fi)} − {_n(fj)}")
    for i in range(len(f)):
        for j in range(i + 1, len(f)):
            for k in range(len(f)):
                if k not in (i, j):
                    v = round(f[i] + f[j] - f[k], 4)
                    o = f"{_n(f[i])} + {_n(f[j])} − {_n(f[k])}"
                    out.setdefault(v, o)
    return sorted(out.items())


def conflictos(frecs_mhz, separacion_mhz: float):
    """(portadora, producto, origen) de cada producto de tercer orden
    que cae a menos de separacion_mhz de alguna portadora."""
    f = [float(x) for x in frecs_mhz]
    return [(x, v, o) for v, o in intermodulacion(f) for x in f
            if abs(v - x) < separacion_mhz]


def plan_compatible(inicio: float, fin: float, n: int,
                    paso: float = 0.025, sep_portadoras: float = 0.4,
                    sep_im: float = 0.1) -> list[float]:
    """Busca, de abajo arriba, n frecuencias (MHz) en [inicio, fin]
    separadas al menos sep_portadoras y sin productos de tercer orden
    a menos de sep_im de ninguna. Algoritmo voraz: no es óptimo."""
    elegidas: list[float] = []
    f = inicio
    while f <= fin + 1e-9 and len(elegidas) < n:
        cand = round(f, 4)
        prueba = elegidas + [cand]
        ok = all(abs(cand - e) >= sep_portadoras for e in elegidas)
        if ok:
            ims = [v for v, _ in intermodulacion(prueba)]
            ok = all(abs(v - x) >= sep_im for v in ims for x in prueba)
        if ok:
            elegidas.append(cand)
        f += paso
    return elegidas


def perdidas_espacio_libre(d_m: float, f_mhz: float) -> float:
    """Pérdida de propagación en espacio libre (dB): 20·log10(4πd/λ)."""
    lam = C_LUZ / (f_mhz * 1e6)
    return 20 * math.log10(4 * math.pi * d_m / lam)


C_LUZ = 299_792_458.0   # m/s
