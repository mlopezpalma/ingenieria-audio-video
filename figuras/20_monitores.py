"""Figura 20.1 — forma de onda y vectorscopio de la carta del lab. 20.

Arriba: forma de onda de Y' (BT.709, códigos de 10 bits) de la carta
sintética antes y después del CDL del laboratorio. Abajo: vectorscopio
(Cr frente a Cb) con las posiciones de las barras al 75 %.
Salida: png/20-monitores.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "laboratorios"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import color as C  # noqa: E402
from libro_av import etalonaje as G  # noqa: E402

lab = import_module("20_lut_cdl")
plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
img = lab.carta()
fig, ax = plt.subplots(2, 2, figsize=(4.7, 4.0))
for col, (x, titulo) in enumerate(((img, "original"), (lab.grado(img), "tras el CDL"))):
    y = C.a_codigos(C.rgb_a_ycbcr(x), 10)[..., 0]
    m = G.forma_de_onda(y.astype(float), 1024, (0, 1023))
    a = ax[0, col]
    a.imshow(np.log1p(m), cmap="gray_r", aspect="auto", origin="lower",
             extent=(0, x.shape[1], 0, 1023))
    for nivel in (64, 940):
        a.axhline(nivel, color="0.4", lw=0.5, ls="--")
    a.set_title(f"forma de onda, {titulo}", fontsize=7)
    a.set_xticks([])
    a.set_ylabel("Y' (código de 10 bits)" if col == 0 else "")
    v = ax[1, col]
    cb, cr = G.vectorscopio(x)
    v.scatter(cb, cr, s=4, c="black", marker="s", linewidths=0)
    for nombre, rgb in C.barras(0.75).items():
        if nombre == "blanco":
            continue
        _, b, rr = C.rgb_a_ycbcr(np.array(rgb, float))
        v.plot(b, rr, marker="o", mfc="none", mec="0.45", ms=7, mew=0.6)
        v.text(b * 1.22, rr * 1.22, nombre[:3], ha="center", va="center", fontsize=5.5, color="0.3")
    v.add_patch(plt.Circle((0, 0), 0.5, fill=False, lw=0.5, color="0.6"))
    v.axhline(0, color="0.8", lw=0.4)
    v.axvline(0, color="0.8", lw=0.4)
    v.set_xlim(-0.6, 0.6)
    v.set_ylim(-0.6, 0.6)
    v.set_aspect("equal")
    v.set_xlabel("Cb")
    v.set_ylabel("Cr" if col == 0 else "")
    v.xaxis.set_major_formatter(lambda t, _: f"{t:g}".replace(".", ",").replace("-", "−"))
    v.yaxis.set_major_formatter(lambda t, _: f"{t:g}".replace(".", ",").replace("-", "−"))
fig.tight_layout()
salida = Path(__file__).parent / "png" / "20-monitores.png"
fig.savefig(salida, dpi=300)
print(salida)
