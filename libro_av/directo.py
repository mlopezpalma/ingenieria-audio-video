"""Producción en directo: claves lineales y de croma, transiciones del
mezclador, repetición a cámara lenta y presupuesto de latencia de la
producción remota (capítulo 22).

Las imágenes son matrices de NumPy en coma flotante entre 0 y 1 con
forma (alto, ancho, 3), o (alto, ancho) para una clave. Las fórmulas
de composición son las de Porter y Duff (1984), «Compositing digital
images», SIGGRAPH 84, con relleno «recto» (straight) o premultiplicado.
"""
from __future__ import annotations

import numpy as np

# índice de grupo de una fibra monomodo a 1550 nm: 1,4682 (Corning
# SMF-28 Ultra, hoja PI-1424, 2024); otras fibras difieren poco
V_FIBRA = 299_792_458.0 / 1.4682   # m/s


# --- transiciones ---------------------------------------------------------------
def fundido(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    """Mezcla (dissolve) lineal: t = 0 → a, t = 1 → b."""
    return (1 - t) * a + t * b


def cortinilla(a: np.ndarray, b: np.ndarray, t: float, borde_px: float = 0.0) -> np.ndarray:
    """Cortinilla horizontal de izquierda a derecha, con borde suave de borde_px píxeles."""
    alto, ancho = a.shape[:2]
    x = np.arange(ancho) + 0.5
    frente = t * (ancho + borde_px)
    k = np.clip((frente - x) / max(borde_px, 1e-9), 0, 1) if borde_px else (x < frente).astype(float)
    return componer_recto(b, np.broadcast_to(k, (alto, ancho)), a)


# --- claves -------------------------------------------------------
def _col(clave):
    return clave[..., None] if clave.ndim == 2 else clave


def componer_recto(relleno, clave, fondo):
    """Clave lineal con relleno recto: S = F·α + B·(1 − α)."""
    a = _col(clave)
    return relleno * a + fondo * (1 - a)


def componer_premultiplicado(relleno_p, clave, fondo):
    """Relleno premultiplicado (Fp = F·α): S = Fp + B·(1 − α)."""
    return relleno_p + fondo * (1 - _col(clave))


def premultiplicar(relleno, clave):
    return relleno * _col(clave)


def clave_croma(ycc, cb0: float, cr0: float, r_dentro: float,
                r_fuera: float):
    """Clave de croma por distancia en el plano Cb-Cr.

    Devuelve α (1 = primer plano). Dentro del radio r_dentro alrededor
    del color del fondo (cb0, cr0), α = 0; fuera de r_fuera, α = 1;
    entre medias, una rampa lineal que da bordes suaves.
    """
    d = np.hypot(ycc[..., 1] - cb0, ycc[..., 2] - cr0)
    return np.clip((d - r_dentro) / (r_fuera - r_dentro), 0, 1)


def rgb_a_ycbcr709(rgb: np.ndarray) -> np.ndarray:
    """R'G'B' (0–1) → Y' (0–1), Cb y Cr (−0,5 a 0,5), coeficientes de UIT-R BT.709."""
    kr, kb = 0.2126, 0.0722
    y = kr * rgb[..., 0] + (1 - kr - kb) * rgb[..., 1] + kb * rgb[..., 2]
    cb = (rgb[..., 2] - y) / (2 * (1 - kb))
    cr = (rgb[..., 0] - y) / (2 * (1 - kr))
    return np.stack([y, cb, cr], axis=-1)


def a_codigos_10bit(x: np.ndarray) -> np.ndarray:
    """Valor normalizado de luminancia → código de 10 bits de rango estrecho (64–940)."""
    return 64 + 876 * x


# --- repetición -------------------------------------------------------------------
def factor_lento(fps_captura: float, fps_emision: float) -> float:
    """Cuántas veces más lenta se ve una captura de alta cadencia reproducida a la cadencia de emisión."""
    return fps_captura / fps_emision


def duracion_repeticion(segundos_reales: float, fps_captura: float, fps_emision: float) -> float:
    return segundos_reales * factor_lento(fps_captura, fps_emision)


def almacenamiento_repeticion(tasa_bps: float, canales: int, horas: float) -> float:
    """Bytes que graba un servidor de repeticiones de varios canales."""
    return tasa_bps * canales * horas * 3600 / 8


# --- latencia ---------------------------------------------------------------------
def retardo_fibra(km: float) -> float:
    """Retardo de propagación en fibra, en s."""
    return km * 1e3 / V_FIBRA


def presupuesto(tramos: dict[str, float]) -> dict:
    """Suma un presupuesto de latencia {tramo: s} y da la fracción de cada tramo."""
    total = sum(tramos.values())
    return {"total": total, "fraccion": {k: v / total for k, v in tramos.items()}}


def cuadros(segundos: float, fps: float) -> float:
    return segundos * fps
