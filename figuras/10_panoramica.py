"""Figura 10.1 — leyes panorámicas de −3, −4,5 y −6 dB en el centro.

Calculadas con libro_av.mesa.ley_panoramica.
Salida: png/10-panoramica.png (300 ppp, 4,7 in de ancho, grises).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import mesa as M  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
p = np.linspace(-1, 1, 201)
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.3), sharex=True)
for ley, ls, et in (("-3", "-", "−3 dB"), ("-4.5", "--", "−4,5 dB"),
                    ("-6", ":", "−6 dB")):
    lr = np.array([M.ley_panoramica(v, ley) for v in p])
    with np.errstate(divide="ignore"):
        axs[0].plot(p, 20 * np.log10(lr[:, 0]), color="0.0", ls=ls,
                    lw=1.0, label=et)
        pot = 10 * np.log10(lr[:, 0] ** 2 + lr[:, 1] ** 2)
        mono = 20 * np.log10(lr[:, 0] + lr[:, 1])
    axs[1].plot(p, pot, color="0.0", ls=ls, lw=1.0)
    axs[1].plot(p, mono, color="0.6", ls=ls, lw=1.0)
axs[0].set_ylim(-20, 1)
axs[0].set_title("canal izquierdo", fontsize=7.5)
axs[1].set_title("suma: estéreo (negro) y mono (gris)", fontsize=7.5)
axs[1].set_ylim(-7, 7)
for ax in axs:
    ax.set_xlabel("Posición (−1 izquierda, +1 derecha)")
    ax.set_xticks([-1, -0.5, 0, 0.5, 1])
    ax.xaxis.set_major_formatter(
        lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("Ganancia (dB)")
axs[0].legend(fontsize=6.5, frameon=False, loc="lower left")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "10-panoramica.png"
fig.savefig(salida, dpi=300)
print(salida)
