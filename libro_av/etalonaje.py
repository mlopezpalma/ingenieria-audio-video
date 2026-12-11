"""Corrección de color: CDL, lift/gamma/gain, monitores de forma de
onda y vectorscopio, LUT 3D y archivos .cube (capítulo 20). Usa
libro_av.color (colorimetría, Y'CbCr y funciones de transferencia).

Fuentes (investigacion/fuentes-verificadas.md):
- ASC CDL v1.2 (2009): por canal, (x · pendiente + desplazamiento)
  elevado a la potencia; luego saturación respecto a una luma con los
  pesos de BT.709 (0,2126, 0,7152, 0,0722).
- Formato .cube: Adobe, Cube LUT Specification 1.0 (2013): cabecera
  LUT_3D_SIZE N y N³ líneas «R G B», con el índice del rojo variando
  más deprisa (lo comprueba el laboratorio 20 con FFmpeg lut3d).
- Rango estrecho de 10 bits: Y' de 64 a 940 y Cb, Cr de 64 a 960
  (UIT-R BT.709-6).
Solo NumPy.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from libro_av import color as C

LUMA_709 = np.array([0.2126, 0.7152, 0.0722])


# --- correcciones primarias -------------------------------------------
def cdl(rgb, pendiente=(1, 1, 1), desplazamiento=(0, 0, 0),
        potencia=(1, 1, 1), saturacion: float = 1.0) -> np.ndarray:
    """ASC CDL v1.2 sobre R'G'B' (0..1), con recorte a [0, 1]."""
    x = np.asarray(rgb, float)
    y = np.clip(x * pendiente + desplazamiento, 0, 1) ** np.asarray(
        potencia, float)
    luma = y @ LUMA_709
    y = luma[..., None] + saturacion * (y - luma[..., None])
    return np.clip(y, 0, 1)


def lift_gamma_gain(rgb, lift=0.0, gamma=1.0, gain=1.0) -> np.ndarray:
    """Una formulación habitual: (gain · (x + lift · (1 − x)))^(1/γ).
    lift mueve el negro, gain el blanco y gamma los medios tonos."""
    x = np.asarray(rgb, float)
    y = np.clip(gain * (x + lift * (1 - x)), 0, None)
    return y ** (1 / np.asarray(gamma, float))


# --- monitores --------------------------------------------------
def forma_de_onda(y_img: np.ndarray, niveles: int = 256,
                  rango=(0.0, 1.0)) -> np.ndarray:
    """Matriz niveles × columnas: cuántos píxeles de cada columna tienen
    cada valor de Y' (lo que dibuja un monitor de forma de onda)."""
    alto, ancho = y_img.shape
    k = np.clip(((y_img - rango[0]) / (rango[1] - rango[0])
                 * (niveles - 1)).round().astype(int), 0, niveles - 1)
    m = np.zeros((niveles, ancho), int)
    np.add.at(m, (k, np.broadcast_to(np.arange(ancho), k.shape)), 1)
    return m


def vectorscopio(rgb) -> tuple[np.ndarray, np.ndarray]:
    """Cb y Cr (BT.709) de cada píxel: el vectorscopio dibuja Cr frente
    a Cb; ángulo = tono y distancia al centro = saturación."""
    ycc = C.rgb_a_ycbcr(np.asarray(rgb, float).reshape(-1, 3))
    return ycc[:, 1], ycc[:, 2]


def fuera_de_rango(rgb, bits: int = 10) -> float:
    """Fracción de muestras Y'CbCr fuera del rango estrecho legal."""
    cod = C.a_codigos(C.rgb_a_ycbcr(rgb), bits)
    e = 2 ** (bits - 8)
    y, c = cod[..., 0], cod[..., 1:]
    malo = (y < 16 * e) | (y > 235 * e)
    malo = malo[..., None] | (c < 16 * e) | (c > 240 * e)
    return float(np.mean(malo))


# --- LUT 3D ------------------------------------------------------
def generar_lut(funcion, n: int = 33) -> np.ndarray:
    """Tabla n × n × n × 3 indexada [r, g, b] con la salida de funcion
    en una rejilla uniforme de [0, 1]³."""
    v = np.linspace(0, 1, n)
    r, g, b = np.meshgrid(v, v, v, indexing="ij")
    return funcion(np.stack([r, g, b], axis=-1))


def aplicar_trilineal(rgb, lut: np.ndarray) -> np.ndarray:
    """Interpolación trilineal: media ponderada de los 8 vértices."""
    n = lut.shape[0]
    x = np.clip(np.asarray(rgb, float), 0, 1) * (n - 1)
    i = np.minimum(np.floor(x).astype(int), n - 2)
    f = x - i
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = ((f[..., 0] if dr else 1 - f[..., 0])
                     * (f[..., 1] if dg else 1 - f[..., 1])
                     * (f[..., 2] if db else 1 - f[..., 2]))
                out = out + w[..., None] * lut[i[..., 0] + dr,
                                               i[..., 1] + dg,
                                               i[..., 2] + db]
    return out


def aplicar_tetraedrica(rgb, lut: np.ndarray) -> np.ndarray:
    """Interpolación tetraédrica: el cubo se parte en 6 tetraedros según
    el orden de fr, fg y fb, y se interpola entre 4 vértices."""
    n = lut.shape[0]
    x = np.clip(np.asarray(rgb, float), 0, 1) * (n - 1)
    i = np.minimum(np.floor(x).astype(int), n - 2)
    f = x - i
    orden = np.argsort(-f, axis=-1)            # ejes de mayor a menor
    fs = np.take_along_axis(f, orden, axis=-1)
    paso = np.eye(3, dtype=int)[orden]         # (…, 3, 3)
    v0 = i
    v1 = v0 + paso[..., 0, :]
    v2 = v1 + paso[..., 1, :]
    v3 = v2 + paso[..., 2, :]

    def at(v):
        return lut[v[..., 0], v[..., 1], v[..., 2]]
    w = [1 - fs[..., 0], fs[..., 0] - fs[..., 1],
         fs[..., 1] - fs[..., 2], fs[..., 2]]
    vs = (v0, v1, v2, v3)
    return sum(wk[..., None] * at(v) for wk, v in zip(w, vs))


def escribir_cube(ruta, lut: np.ndarray, titulo: str = "libro022"):
    """Archivo .cube (Adobe 1.0): el rojo varía más deprisa."""
    n = lut.shape[0]
    lineas = [f'TITLE "{titulo}"', f"LUT_3D_SIZE {n}",
              "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    for b in range(n):
        for g in range(n):
            for r in range(n):
                lineas.append("%.6f %.6f %.6f" % tuple(lut[r, g, b]))
    Path(ruta).write_text("\n".join(lineas) + "\n")


def leer_cube(ruta) -> np.ndarray:
    n, datos = 0, []
    for ln in Path(ruta).read_text().splitlines():
        p = ln.split()
        if not p or p[0].startswith("#"):
            continue
        if p[0] == "LUT_3D_SIZE":
            n = int(p[1])
        elif p[0][0] in "-.0123456789":
            datos.append([float(v) for v in p])
    a = np.array(datos).reshape(n, n, n, 3)     # [b, g, r]
    return a.transpose(2, 1, 0, 3)


# --- diferencia de color ----------------------------------------------
def delta_e_pantalla(rgb1, rgb2) -> np.ndarray:
    """ΔE*ab entre dos R'G'B' BT.709 vistos en una pantalla BT.1886
    ideal (potencia 2,4, negro 0): se linealiza y se pasa a CIELAB."""
    a = np.clip(np.asarray(rgb1, float), 0, 1) ** 2.4
    b = np.clip(np.asarray(rgb2, float), 0, 1) ** 2.4
    l1, l2 = C.rgb_lineal_a_lab(a), C.rgb_lineal_a_lab(b)
    return C.delta_e76(l1, l2)
