"""Figura 4.1 — diagrama de cromaticidad CIE 1931 (x, y) con el lugar
espectral y las gamas de BT.709, P3-D65 y BT.2020, más el blanco D65.

Lugar espectral: datos/CIE_xyz_1931_2deg.csv (CIE, CC BY-SA 4.0).
Primarios: libro_av.color. Salida: png/04-cie.png (300 ppp, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import color as C  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
lam, x, y = C.lugar_espectral(380, 700)
fig, ax = plt.subplots(figsize=(4.0, 4.0))
ax.fill(np.r_[x, x[0]], np.r_[y, y[0]], color="0.93", lw=0)
ax.plot(np.r_[x, x[0]], np.r_[y, y[0]], color="black", lw=0.9)
for l in (460, 480, 500, 520, 540, 560, 580, 600, 620):
    i = int(np.argmin(abs(lam - l)))
    dx, dy = x[i] - 0.3127, y[i] - 0.329
    n = np.hypot(dx, dy)
    ax.text(x[i] + 0.035 * dx / n, y[i] + 0.035 * dy / n, f"{l}", fontsize=6.5,
            ha="center", va="center")
estilos = {"bt709": ("BT.709", "-", 1.2, "black"), "p3d65": ("P3-D65", ":", 1.1, "black"),
           "bt2020": ("BT.2020", "--", 1.0, "0.35")}
for e, (et, ls, lw, col) in estilos.items():
    p = C.PRIMARIOS[e]
    xs, ys = [q[0] for q in p] + [p[0][0]], [q[1] for q in p] + [p[0][1]]
    ax.plot(xs, ys, ls=ls, lw=lw, color=col, label=et)
ax.plot(*C.D65, "o", ms=3.5, color="black")
ax.text(C.D65[0] + 0.015, C.D65[1] - 0.02, "D65", fontsize=7)
ax.set_xlim(0, 0.8)
ax.set_ylim(0, 0.9)
ax.set_aspect("equal")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.legend(fontsize=7, frameon=False, loc="upper right")
ax.text(0.40, 0.02, "λ del lugar espectral en nm", fontsize=6.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "04-cie.png"
fig.savefig(salida, dpi=300)
print(salida)
