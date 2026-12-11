"""Figura 21.1 — zonas seguras de EBU R 95 en una imagen de 1920 × 1080.

Acción al 3,5 % y gráficos al 5 % de cada borde (libro_av.accesibilidad).
Dentro, un rótulo de tercio inferior, la región de los subtítulos y una
ventana de lengua de signos de 480 × 540 píxeles (supuesto).
Salida: png/21-zonas.png.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from libro_av import accesibilidad as A  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
W, H = 1920, 1080
fig, ax = plt.subplots(figsize=(4.7, 2.75))
ax.add_patch(Rectangle((0, 0), W, H, fc="0.93", ec="black", lw=0.8))
for margen, ls, nombre, dy in ((0.035, "--", "acción (3,5 %)", 4), (0.05, "-", "gráficos (5 %)", 22)):
    x, y, w, h = A.zona_segura(W, H, margen)
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec="black", lw=0.7, ls=ls, label=f"zona segura de {nombre}"))
x, y, w, h = A.zona_segura(W, H, 0.05)
sub_y = y + h - 180                       # región de subtítulos, abajo
ax.add_patch(Rectangle((W * 0.1, sub_y), W * 0.8, 170, fc="white", ec="black", lw=0.5, ls=":"))
ax.text(W / 2, sub_y + 85, "región de subtítulos (2 líneas)", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((x, sub_y - 140), 900, 110, fc="0.35", ec="none"))
ax.text(x + 20, sub_y - 85, "Rótulo de tercio inferior", color="white", fontsize=7, va="center")
ax.add_patch(Rectangle((x + w - 480, y + 60), 480, 540, fc="0.75", ec="black", lw=0.5))
ax.text(x + w - 240, y + 330, "ventana de\nlengua de signos\n480 × 540", ha="center", va="center", fontsize=6.5)
ax.legend(loc="upper left", bbox_to_anchor=(0.08, 0.88), fontsize=6.5, frameon=False)
ax.set_xlim(-10, W + 10)
ax.set_ylim(H + 10, -10)
ax.set_aspect("equal")
ax.set_xticks([0, 96, 960, 1824])
ax.set_yticks([0, 54, 540, 1026])
ax.tick_params(labelsize=6)
fig.tight_layout(pad=0.3)
salida = Path(__file__).parent / "png" / "21-zonas.png"
fig.savefig(salida, dpi=300)
print(salida)
