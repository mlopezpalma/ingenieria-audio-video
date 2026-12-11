"""Figura 4.2 — vectorscopio con las barras al 75 % de BT.601 bien
convertidas a BT.709 (cuadrados) y mal etiquetadas como BT.709 (círculos).

Datos: resultados/04_color.json (laboratorio 4).
Salida: png/04-vectorscopio.png (300 ppp, grises).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "04_color.json").read_text())
fig, ax = plt.subplots(figsize=(3.8, 4.2))
for rad in (0.1, 0.2, 0.3, 0.4):
    ax.add_patch(plt.Circle((0, 0), rad, fill=False, color="0.8", lw=0.5))
ax.axhline(0, color="0.8", lw=0.5)
ax.axvline(0, color="0.8", lw=0.5)
etiq = {"amarillo": "Am", "cian": "Ci", "verde": "V", "magenta": "Mg", "rojo": "R", "azul": "Az"}
for k, b in L["barras"].items():
    if b["angulo_bien"] is None:
        continue
    pts = []
    for a, m, mk, fc in ((b["angulo_bien"], b["modulo_bien"], "s", "white"),
                         (b["angulo_mal"], b["modulo_mal"], "o", "black")):
        cb, cr = m * math.cos(math.radians(a)), m * math.sin(math.radians(a))
        pts.append((cb, cr))
        ax.plot(cb, cr, mk, ms=5 if mk == "s" else 3.5, mfc=fc, mec="black")
    (x0, y0), (x1, y1) = pts
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops={"arrowstyle": "->", "lw": 0.6})
    ax.text(1.16 * x0, 1.16 * y0, etiq[k], ha="center", va="center", fontsize=7.5)
ax.plot([], [], "s", mfc="white", mec="black", ms=5, label="BT.601 bien convertido a BT.709")
ax.plot([], [], "o", color="black", ms=3.5, label="BT.601 leído como BT.709")
ax.set_xlim(-0.56, 0.56)
ax.set_ylim(-0.56, 0.56)
ax.set_aspect("equal")
ax.set_xlabel("Cb")
ax.set_ylabel("Cr")
ax.legend(fontsize=6.5, frameon=False, loc="upper center",
          bbox_to_anchor=(0.5, -0.13), ncol=1)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "04-vectorscopio.png"
fig.savefig(salida, dpi=300)
print(salida)
