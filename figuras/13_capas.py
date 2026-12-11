"""Figura 13.1 — disposiciones de altavoces 0+5+0 y 4+7+0 de UIT-R
BS.2051-3, vistas desde arriba (libro_av.inmersivo).
Salida: png/13-capas.png (300 ppp, 4,7 in, grises).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av import inmersivo as I  # noqa: E402

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.6))
for ax, clave in zip(axs, ("0+5+0", "4+7+0")):
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="0.75", lw=0.6))
    ax.add_patch(plt.Circle((0, 0), 0.08, color="0.3"))
    ax.plot([0, 0], [0.08, 0.2], color="0.3", lw=1)      # nariz
    for et, az, el in I.DISPOSICIONES[clave]:
        r = 1 if el == 0 else math.cos(math.radians(el))
        x, y = -r * math.sin(math.radians(az)), r * math.cos(math.radians(az))
        m = "s" if el == 0 else "^"
        ax.plot(x, y, m, color="0" if el == 0 else "0.55", ms=6)
        k = 1.18 if el == 0 else 0.5
        ha = "center" if abs(x) < 0.2 else ("left" if x > 0 else "right")
        if el:
            ha = "right" if x < 0 else "left"
            k = 0.62
        ax.text(x * k + (0.06 if ha == "left" else -0.06 if ha == "right"
                         else 0), y * k + (0.1 if el == 0 and abs(x) < 0.2
                                          else -0.05),
                et, ha=ha, fontsize=7, color="0" if el == 0 else "0.35")
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{clave} (sistema {'B' if clave == '0+5+0' else 'J'})",
                 fontsize=7.5)
axs[1].plot([], [], "s", color="0", ms=5, label="capa media (0°)")
axs[1].plot([], [], "^", color="0.55", ms=5, label="capa alta (30°)")
axs[1].legend(fontsize=6, frameon=False, loc="lower center",
              bbox_to_anchor=(-0.1, -0.12), ncol=2)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "13-capas.png"
fig.savefig(salida, dpi=300)
print(salida)
