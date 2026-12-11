"""Mesas y flujo de señal: niveles, estructura de ganancia y buses.

Referencias (investigacion/fuentes-verificadas.md):
- 0 dBu = √(0,001 W · 600 Ω) ≈ 0,7746 V eficaces (definición).
- EBU R 68-2000: el nivel de alineación digital está 18 dB por debajo
  del máximo que se puede codificar. La equivalencia con la escala
  analógica (0 dBu ↔ −18 dBFS) es un supuesto de la instalación, que
  se pasa como parámetro.
- Ruido térmico de una resistencia: √(4 k T R B) (Johnson-Nyquist).
"""
from __future__ import annotations

import math

K_B = 1.380649e-23          # J/K, constante de Boltzmann (SI exacta)
V_DBU = math.sqrt(0.6)      # 0 dBu en V eficaces
P_REF = 20e-6               # Pa, referencia del nivel de presión


def dbu(v: float) -> float:
    """Tensión eficaz (V) → dBu."""
    return 20 * math.log10(v / V_DBU)


def v_dbu(n_dbu: float) -> float:
    """dBu → tensión eficaz (V)."""
    return V_DBU * 10 ** (n_dbu / 20)


def dbfs_de_dbu(n_dbu: float, dbu_0dbfs: float = 18.0) -> float:
    """dBu → dBFS con la alineación de la instalación."""
    return n_dbu - dbu_0dbfs


def v_micro(sens_v_pa: float, spl_db: float) -> float:
    """Tensión eficaz de un micrófono de sensibilidad S (V/Pa)."""
    return sens_v_pa * P_REF * 10 ** (spl_db / 20)


def ruido_termico_dbu(r_ohm=150.0, ancho_hz=20_000.0, t_k=290.0):
    """Ruido de una resistencia, √(4 k T R B), en dBu."""
    return dbu(math.sqrt(4 * K_B * t_k * r_ohm * ancho_hz))


def suma_potencias_db(niveles):
    """Suma incoherente: 10 log₁₀ Σ 10^(Lᵢ/10)."""
    return 10 * math.log10(sum(10 ** (x / 10) for x in niveles))


def suma_bus(n: int, coherente: bool) -> float:
    """dB que sube un bus al sumar n señales iguales."""
    return (20 if coherente else 10) * math.log10(n)


def cadena(etapas, nivel_dbu: float):
    """Diagrama de niveles de una cadena de etapas en serie.

    Cada etapa es un dict con nombre, ganancia (dB), ruido (dBu,
    referido a su entrada) y recorte (dBu, a su salida). Devuelve,
    para cada salida, el nivel de la señal, el del ruido acumulado
    (suma de potencias), el margen hasta el recorte y la relación
    señal a ruido. Todo en dB de la misma escala (dBu).
    """
    s, ruido, out = nivel_dbu, -math.inf, []
    for e in etapas:
        ruido = suma_potencias_db([ruido, e["ruido"]]) \
            if ruido > -math.inf else e["ruido"]
        s, ruido = s + e["ganancia"], ruido + e["ganancia"]
        out.append({"etapa": e["nombre"], "senal": s, "ruido": ruido,
                    "margen": e["recorte"] - s, "snr": s - ruido})
    return out


def ley_panoramica(p: float, ley: str = "-3"):
    """Ganancias (izquierda, derecha) para una posición p de −1 a 1.

    «-3»: potencia constante (seno y coseno), −3 dB en el centro.
    «-6»: amplitud constante (lineal), −6 dB en el centro.
    «-4.5»: media geométrica de las dos, −4,5 dB en el centro.
    """
    th = (p + 1) * math.pi / 4
    pot = (math.cos(th), math.sin(th))
    am = ((1 - p) / 2, (1 + p) / 2)
    if ley == "-3":
        return pot
    if ley == "-6":
        return am
    if ley == "-4.5":
        return tuple(math.sqrt(a * b) for a, b in zip(pot, am))
    raise ValueError(ley)


GM = 3.986004418e14         # m³/s², parámetro gravitatorio terrestre
DIA_SIDEREO = 86_164.0905   # s
R_TIERRA = 6_378_137.0      # m, radio ecuatorial


def altura_geo() -> float:
    """Altura de la órbita geoestacionaria (m): 3.ª ley de Kepler."""
    r = (GM * DIA_SIDEREO ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
    return r - R_TIERRA


def retardo_satelite(saltos: int = 1) -> float:
    """Retardo de subida y bajada a un geoestacionario (s), vertical."""
    return saltos * 2 * altura_geo() / 299_792_458
