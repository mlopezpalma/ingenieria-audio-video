"""Figura 6.2 — efecto de proximidad de un cardioide y de una figura de ocho, en el eje.

Realce = |a + (1 − a)·(1 + 1/(jkr))|, de libro_av.microfonos.proximidad_db (fuente puntual, campo libre).
Salida: png/06-proximidad.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import microfonos as M  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
f = np.logspace(np.log10(20), np.log10(20000), 400)
fig, ax = plt.subplots(figsize=(4.7, 2.4))
for r, col, ls in ((0.02, "black", "-"), (0.05, "black", "--"), (0.15, "0.4", "-"), (0.5, "0.4", ":")):
    ax.semilogx(f, [M.proximidad_db(x, r, 0.5) for x in f], color=col, ls=ls, lw=1.0,
                label=f"cardioide a {100 * r:g} cm")
ax.semilogx(f, [M.proximidad_db(x, 0.05, 0.0) for x in f], color="0.6", ls="-.", lw=1.0,
            label="figura de ocho a 5 cm")
ax.set_xlim(20, 20000)
ax.set_ylim(-1, 32)
ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000])
ax.set_xticklabels(["20", "50", "100", "200", "500", "1k", "2k", "5k", "10k", "20k"])
ax.set_xlabel("Frecuencia (Hz)")
ax.set_ylabel("Realce frente a onda plana (dB)")
ax.grid(color="0.85", lw=0.5, which="both")
ax.legend(fontsize=7, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "06-proximidad.png"
fig.savefig(salida, dpi=300)
print(salida)
