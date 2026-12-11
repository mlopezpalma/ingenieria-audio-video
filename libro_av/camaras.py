"""Cámaras y ópticas: sensor, exposición, óptica y curvas de captura.

Física y parámetros del capítulo «Cámaras y ópticas»:
- Sensor: señal S en electrones, ruido de disparo √S (Poisson),
  ruido de lectura σr; rango dinámico = pozo lleno / σr.
- Curva de transferencia de fotones: en números digitales (DN),
  var = media/g + (σr/g)², con g en e⁻/DN.
- Óptica de capa fina: campo de visión 2·atan(w/2f); profundidad de
  campo con la distancia hiperfocal H = f²/(N·c) + f.
- B4 (2/3 de pulgada): diagonal de imagen de 11 mm (fuentes del
  libro). Formato completo de 35 mm: 36 × 24 mm.
- UIT-R BT.709-6, punto 1.2: V = 1,099·L^0,45 − 0,099 si L ≥ 0,018;
  V = 4,5·L por debajo. 10 bits: negro 64, blanco nominal 940.
- Sony S-Log3 (Technical Summary S-Gamut3/S-Log3): código/1023 =
  (420 + log10((x + 0,01)/0,19)·261,5)/1023 si x ≥ 0,01125; por
  debajo, (x·(171,2102946929 − 95)/0,01125 + 95)/1023; x es la
  reflectancia de la escena (gris del 18 % = 0,18).
"""
from __future__ import annotations

import math

import numpy as np

DIAG_B4_MM = 11.0                       # 2/3 de pulgada (montura B4)
FF_MM = (36.0, 24.0)                    # formato completo de 35 mm


def formato_169(diagonal_mm: float) -> tuple[float, float]:
    """Ancho y alto (mm) de una imagen 16:9 con esa diagonal."""
    k = diagonal_mm / math.hypot(16, 9)
    return 16 * k, 9 * k


def campo_vision(ancho_mm: float, focal_mm: float) -> float:
    """Ángulo de visión (grados) en una dimensión, enfocado a ∞."""
    return math.degrees(2 * math.atan(ancho_mm / (2 * focal_mm)))


def focal_para_objeto(objeto_m: float, distancia_m: float,
                      alto_sensor_mm: float,
                      fraccion: float = 1.0) -> float:
    """Focal (mm) para que un objeto ocupe una fracción del alto del
    cuadro a una distancia dada (capa fina, objeto lejano)."""
    return alto_sensor_mm * distancia_m / (objeto_m / fraccion)


def factor_recorte(diag_mm: float) -> float:
    """Factor de multiplicación respecto al formato completo."""
    return math.hypot(*FF_MM) / diag_mm


def pasos(factor: float) -> float:
    """Pasos de exposición (stops) de un factor de luz: log2."""
    return math.log2(factor)


def pasos_entre_f(n1: float, n2: float) -> float:
    """Pasos entre dos números f: la luz va como 1/N²."""
    return 2 * math.log2(n2 / n1)


def ganancia_db_a_pasos(db: float) -> float:
    """Ganancia de vídeo en dB a pasos: 6,02 dB por paso."""
    return db / (20 * math.log10(2))


def tiempo_obturador(angulo: float, fps: float) -> float:
    """Tiempo de exposición (s) de un obturador de ángulo dado."""
    return angulo / 360 / fps


def desenfoque_movimiento(vel_px_s: float, t_exp: float) -> float:
    """Estela (píxeles) de un objeto que se mueve vel_px_s."""
    return vel_px_s * t_exp


def sesgo_cortinilla(vel_px_s: float, t_lectura: float) -> float:
    """Desplazamiento horizontal (píxeles) entre la primera y la
    última fila de un obturador de cortinilla (rolling shutter)."""
    return vel_px_s * t_lectura


def hiperfocal(f_mm: float, n: float, coc_mm: float) -> float:
    """Distancia hiperfocal (m)."""
    return (f_mm ** 2 / (n * coc_mm) + f_mm) / 1000


def profundidad_campo(f_mm: float, n: float, s_m: float,
                      coc_mm: float) -> tuple[float, float]:
    """Límites cercano y lejano (m) de la zona nítida enfocando a s.
    El lejano es infinito si s ≥ H."""
    h = hiperfocal(f_mm, n, coc_mm)
    f = f_mm / 1000
    cerca = s_m * (h - f) / (h + s_m - 2 * f)
    lejos = math.inf if s_m >= h else s_m * (h - f) / (h - s_m)
    return cerca, lejos


def airy_um(n: float, lam_nm: float = 550) -> float:
    """Diámetro (µm) del disco de Airy hasta el primer cero."""
    return 2.44 * lam_nm * 1e-3 * n


# --- sensor ---------------------------------------------------
def snr(senal_e, ruido_lectura_e: float, oscuridad_e: float = 0.0):
    """Relación señal/ruido de un píxel (veces): disparo, lectura y
    corriente de oscuridad, independientes, se suman en potencia."""
    s = np.asarray(senal_e, float)
    return s / np.sqrt(s + oscuridad_e + ruido_lectura_e ** 2)


def rango_dinamico(pozo_e: float, ruido_lectura_e: float) -> float:
    """Rango dinámico de ingeniería, en pasos: log2(pozo/σr)."""
    return math.log2(pozo_e / ruido_lectura_e)


def ptc_ajuste(medias_dn, varianzas_dn) -> tuple[float, float]:
    """Ganancia de conversión g (e⁻/DN) y ruido de lectura (e⁻) a
    partir de la curva de transferencia de fotones, por mínimos
    cuadrados en la zona lineal: var = media/g + (σr/g)²."""
    m = np.asarray(medias_dn, float)
    v = np.asarray(varianzas_dn, float)
    pend, corte = np.polyfit(m, v, 1)
    g = 1 / pend
    return g, math.sqrt(max(corte, 0.0)) * g


# --- curvas de transferencia ------------------------------------------
def bt709_oetf(lin):
    """OETF de UIT-R BT.709-6 (señal V de 0 a 1)."""
    x = np.asarray(lin, float)
    pot = 1.099 * np.power(np.maximum(x, 0.018), 0.45) - 0.099
    return np.where(x >= 0.018, pot, 4.5 * x)


def bt709_10bits(lin):
    """Código de 10 bits en rango de estudio (64 a 940), sin recorte
    superior: los valores por encima de 940 son superblancos."""
    return 64 + 876 * bt709_oetf(lin)


def slog3(refl):
    """S-Log3 de Sony: código de 10 bits (0 a 1023) normalizado."""
    x = np.asarray(refl, float)
    log = (420 + np.log10((np.maximum(x, 0.01125) + 0.01) / 0.19)
           * 261.5) / 1023
    lin = (x * (171.2102946929 - 95) / 0.01125 + 95) / 1023
    return np.where(x >= 0.01125, log, lin)


def slog3_inversa(codigo_norm):
    """Reflectancia de escena de un código S-Log3 normalizado."""
    y = np.asarray(codigo_norm, float) * 1023
    log = 0.19 * np.power(10.0, (y - 420) / 261.5) - 0.01
    lin = (y - 95) * 0.01125 / (171.2102946929 - 95)
    return np.where(y >= 171.2102946929, log, lin)


def ganancias_balance(rgb_gris) -> tuple[float, float, float]:
    """Ganancias (R, G, B) que igualan un gris al canal verde:
    balance de blancos diagonal (von Kries)."""
    r, g, b = (float(c) for c in rgb_gris)
    return g / r, 1.0, g / b
