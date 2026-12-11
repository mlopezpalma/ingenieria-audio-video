"""Figura 17.1 — la DCT concentra la energía de un bloque suave.

Bloques de calculos/cap17.py (bloques()): uno suave y el mismo con
ruido de σ = 10 códigos. Izquierda y centro: módulo de los 64
coeficientes. Derecha: energía acumulada en orden zigzag.
Salida: png/17-dct.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import compresion as K  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
i, j = np.mgrid[0:8, 0:8]
suave = 100 + 4 * i + 3 * j + 6 * np.cos(np.pi * j / 8)
ruidoso = suave + np.random.default_rng(17).normal(0, 10, (8, 8))
cs, cr = K.dct2(suave - 128), K.dct2(ruidoso - 128)
fig = plt.figure(figsize=(4.7, 1.9))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.5], wspace=0.7)
for n, (c, t) in enumerate(((cs, "bloque suave"), (cr, "con ruido"))):
    ax = fig.add_subplot(gs[n])
    ax.imshow(np.log10(1 + np.abs(c)), cmap="gray_r", vmin=0, vmax=2.5)
    ax.set_title(f"|DCT|, {t}", fontsize=7)
    ax.set_xticks([0, 7])
    ax.set_yticks([0, 7])
    ax.set_xlabel("frec. horizontal", fontsize=7)
    if n == 0:
        ax.set_ylabel("frec. vertical", fontsize=7)
ax = fig.add_subplot(gs[2])
k = np.arange(1, 65)
ax.plot(k, 100 * K.energia_acumulada(cs), "k-", lw=1.2, label="suave")
ax.plot(k, 100 * K.energia_acumulada(cr), "k--", lw=1.2, label="con ruido")
ax.set_xlabel("n.º de coeficientes (zigzag)")
ax.set_ylabel("energía de alterna (%)")
ax.set_xlim(0, 64)
ax.set_ylim(0, 102)
ax.legend(frameon=False, fontsize=7, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.subplots_adjust(left=0.08, right=0.96, bottom=0.24, top=0.88)
salida = Path(__file__).parent / "png" / "17-dct.png"
fig.savefig(salida, dpi=300)
print(salida)
