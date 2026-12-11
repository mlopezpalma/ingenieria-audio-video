"""Laboratorio 22 — un mezclador de vídeo virtual: claves y croma.

Genera con NumPy (sin cámara, todo sintético y con semilla fija):
  - un fondo: degradado con una cuadrícula, como una carta de ajuste;
  - un rótulo con relleno y clave (alfa) suavizados en los bordes, como
    los que entrega un generador de gráficos por dos salidas SDI;
  - un plató de croma: una figura gris claro con borde suave delante de
    un fondo verde, con algo de ruido de sensor y reflejo verde (spill).
Mide en códigos de luminancia de 10 bits (rango estrecho, 64–940):
  1. el error de la clave lineal cuando el mezclador trata el relleno
     premultiplicado como si fuera recto (halo oscuro) y al revés
     (halo claro), frente a la composición correcta;
  2. el error de una clave de croma frente a la clave verdadera, con
     dos ajustes de la rampa, en el borde y en el interior.
Escribe resultados/22_mezclador_virtual.json; tarda menos de 2 s.

Uso: python laboratorios/22_mezclador_virtual.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import directo as D  # noqa: E402

ALTO, ANCHO = 270, 480         # un cuarto de 1080 por lado: basta para medir bordes


def fondo() -> np.ndarray:
    y, x = np.mgrid[0:ALTO, 0:ANCHO]
    base = 0.15 + 0.7 * x / ANCHO
    rejilla = ((x % 40) < 2) | ((y % 40) < 2)
    img = np.stack([base, 0.9 * base, 0.6 + 0.3 * y / ALTO], -1)
    img[rejilla] = 0.95
    return img


def rotulo(suave_px: float = 3.0):
    """Relleno recto (blanco con texto simulado en negro, que desborda un poco
    la clave, como el de un generador de gráficos) y clave con bordes suaves."""
    y, x = np.mgrid[0:ALTO, 0:ANCHO] + 0.5
    caja = np.minimum.reduce([x - 60, 420 - x, y - 190, 240 - y]) / suave_px
    clave = np.clip(0.5 + caja, 0, 1) * 0.9               # caja semitransparente al 90 %
    relleno = np.zeros((ALTO, ANCHO, 3))       # negro fuera del rótulo
    dentro = (caja * suave_px > -2 * suave_px)  # el relleno recto desborda
    relleno[dentro] = np.array([0.92, 0.92, 0.95])
    relleno[(y > 205) & (y < 225) & (x > 80) & (x < 300) & ((x // 6) % 2 == 0)] = 0.1
    return relleno, clave


def plato_croma(rng, spill: float = 0.08):
    """Figura (disco gris claro) con borde suave sobre verde; devuelve imagen y alfa verdadero."""
    y, x = np.mgrid[0:ALTO, 0:ANCHO] + 0.5
    r = np.hypot(x - 240, y - 135)
    alfa = np.clip((90 - r) / 4 + 0.5, 0, 1)
    verde = np.array([0.10, 0.65, 0.20])
    figura = np.array([0.75, 0.72, 0.70]) + spill * np.array([-0.5, 1.0, -0.5])
    img = D.componer_recto(np.broadcast_to(figura, (ALTO, ANCHO, 3)), alfa,
                           np.broadcast_to(verde, (ALTO, ANCHO, 3)))
    img = np.clip(img + 0.01 * rng.standard_normal(img.shape), 0, 1)
    return img, alfa, verde


def y10(rgb):
    return D.a_codigos_10bit(D.rgb_a_ycbcr709(rgb)[..., 0])


def ejecutar() -> dict:
    rng = np.random.default_rng(22)
    bg = fondo()
    relleno, clave = rotulo()
    fp = D.premultiplicar(relleno, clave)   # lo que da el generador
    bueno = D.componer_premultiplicado(fp, clave, bg)
    # error 1: el mezclador cree que el relleno es recto
    halo_oscuro = D.componer_recto(fp, clave, bg)
    # error 2: relleno recto tratado como premultiplicado (recortado
    # a 1, como haría un mezclador real con los superblancos)
    halo_claro = np.clip(
        D.componer_premultiplicado(relleno, clave, bg), 0, 1)
    borde = (clave > 0.02) & (clave < 0.88)
    interior = clave >= 0.89
    yb = y10(bueno)

    def err(img, zona):
        d = y10(img)[zona] - yb[zona]
        return {"medio": round(float(d.mean()), 2), "max_abs": round(float(np.abs(d).max()), 2)}

    claves = {"pixeles_borde": int(borde.sum()), "pixeles_interior": int(interior.sum()),
              "premult_como_recto": {"borde": err(halo_oscuro, borde), "interior": err(halo_oscuro, interior)},
              "recto_como_premult": {"borde": err(halo_claro, borde), "interior": err(halo_claro, interior)}}

    img, alfa, verde = plato_croma(rng)
    ycc = D.rgb_a_ycbcr709(img)
    g = D.rgb_a_ycbcr709(verde)
    fig = ycc[alfa >= 0.999].mean(axis=0)                    # color medio de la figura
    dist = float(np.hypot(fig[1] - g[1], fig[2] - g[2]))      # su distancia al verde en Cb-Cr
    croma = {"verde_cb": round(float(g[1]), 4), "verde_cr": round(float(g[2]), 4),
             "distancia_figura": round(dist, 4)}
    zona_b = (alfa > 0.02) & (alfa < 0.98)
    ajustes = {"estrecha": (0.05, 0.10), "ancha": (0.05, 0.40), "a_medida": (0.03, round(dist, 3))}
    for nombre, (r1, r2) in ajustes.items():
        a = D.clave_croma(ycc, g[1], g[2], r1, r2)
        croma[nombre] = {"r_dentro": r1, "r_fuera": r2,
                         "err_borde": round(float(np.abs(a - alfa)[zona_b].mean()), 4),
                         "err_interior": round(float(np.abs(a - alfa)[alfa >= 0.98].mean()), 4),
                         "err_fondo": round(float(np.abs(a - alfa)[alfa <= 0.02].mean()), 4)}
    return {"numpy": np.__version__, "imagen": [ANCHO, ALTO], "claves": claves, "croma": croma}


if __name__ == "__main__":
    r = ejecutar()
    salida = REPO / "resultados" / "22_mezclador_virtual.json"
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    print(salida)
