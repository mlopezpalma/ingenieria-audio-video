"""Figura 6.1 — diagramas polares de primer orden, P(θ) = a + (1 − a)·cos θ, en dB.

Las curvas salen de libro_av.microfonos. Salida: png/06-polares.png (300 ppp, 4,7 in de ancho, grises).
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
th = np.arange(0, 360.5, 0.5)
ESTILOS = [("omnidireccional", "0.55", "-"), ("cardioide", "black", "-"),
           ("supercardioide", "0.3", "--"), ("hipercardioide", "black", ":"),
           ("figura de ocho", "0.45", "-.")]
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.55), subplot_kw={"projection": "polar"})
for ax, grupo in zip(axs, (ESTILOS[:3], ESTILOS[2:])):
    for nombre, col, ls in grupo:
        ax.plot(np.radians(th), M.polar_db(th, M.PATRONES[nombre], -30) + 30, color=col, ls=ls, lw=1.0,
                label=f"{nombre} (a = {M.PATRONES[nombre]:g})".replace(".", ","))
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rlabel_position(157.5)
    ax.set_ylim(0, 31)
    ax.set_yticks([0, 10, 20, 30])
    ax.set_yticklabels(["−30", "−20", "−10", "0 dB"], fontsize=7)
    ax.set_xticks(np.radians(np.arange(0, 360, 45)))
    ax.set_xticklabels([f"{a}°" for a in range(0, 360, 45)], fontsize=7)
    ax.grid(color="0.8", lw=0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), fontsize=7, frameon=False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "06-polares.png"
fig.savefig(salida, dpi=300)
print(salida)
