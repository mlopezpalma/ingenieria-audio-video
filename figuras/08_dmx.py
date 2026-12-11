"""Figura 8.3 — comienzo de un paquete DMX512-A en la línea: BREAK, MAB, código de inicio y dos ranuras.

Niveles generados con libro_av.fotometria.dmx_bits (tiempos de ANSI E1.11-2024; BREAK y MAB acortados en el
dibujo para que se vean las ranuras). Salida: png/08-dmx.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import fotometria as F  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
bits = F.dmx_bits([255, 77], break_bits=8, mab_bits=3)[:8 + 3 + 33]
t = np.arange(len(bits) + 1) * F.DMX_BIT_US
fig, ax = plt.subplots(figsize=(4.7, 1.9))
ax.step(t, list(bits) + [bits[-1]], where="post", color="black", lw=1.0)
ax.set_ylim(-0.6, 1.9)
ax.set_yticks([0, 1])
ax.set_yticklabels(["SPACE (0)", "MARK (1)"], fontsize=7)
tramos = [(0, 8, "BREAK\n(≥ 92 µs)"), (8, 11, "MAB\n(≥ 12 µs)"), (11, 22, "código de inicio\n(0)"),
          (22, 33, "ranura 1\n(255)"), (33, 44, "ranura 2\n(77)")]
for a, b, et in tramos:
    ax.annotate("", xy=(a * 4, 1.35), xytext=(b * 4, 1.35), arrowprops={"arrowstyle": "<->", "lw": 0.6})
    ax.text((a + b) * 2, 1.45, et, ha="center", va="bottom", fontsize=6.5)
ax.set_xlabel("Tiempo (µs); cada bit dura 4 µs y cada ranura, 11 bits (44 µs)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "08-dmx.png"
fig.savefig(salida, dpi=300)
print(salida)
