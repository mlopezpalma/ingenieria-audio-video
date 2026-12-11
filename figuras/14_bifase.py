"""Figura 14.1 — modulación bifase de marca del LTC: los 16 bits de la
palabra de sincronismo y los 4 anteriores, con y sin el tiempo de
subida de 40 us, a 25 cuadros/s y 48 kHz (libro_av.codigo_tiempo).
Salida: png/14-bifase.png (300 ppp, 4,7 in, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import codigo_tiempo as C  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
FS = 48_000
mb = FS / (80 * 25)                       # 24 muestras por bit
bits = C.palabra_ltc(10, 0, 0, 0)
x = C.bifase(bits, mb)
y = C.subida(x, FS)
i0, i1 = 60, 80
t = np.arange(len(x)) / FS * 1e3
sl = slice(int(i0 * mb), int(i1 * mb))
fig, ax = plt.subplots(figsize=(4.7, 1.9))
ax.plot(t[sl], x[sl], color="0.65", lw=0.9, drawstyle="steps-post",
        label="bifase ideal")
ax.plot(t[sl], y[sl], color="0", lw=0.9, label="con subida de 40 µs")
for k in range(i0, i1):
    ax.axvline(k * mb / FS * 1e3, color="0.85", lw=0.4, zorder=0)
    ax.text((k + 0.5) * mb / FS * 1e3, 1.25, str(bits[k]),
            ha="center", fontsize=7)
ax.annotate("", xy=(i1 * mb / FS * 1e3, 1.55),
            xytext=(64 * mb / FS * 1e3, 1.55),
            arrowprops=dict(arrowstyle="<->", lw=0.6))
ax.text(72 * mb / FS * 1e3, 1.65, "palabra de sincronismo (bits 64-79)",
        ha="center", fontsize=7)
ax.set_ylim(-2.1, 1.95)
ax.set_yticks([-1, 0, 1])
ax.set_yticklabels(["−1", "0", "1"])
ax.set_xlabel("Tiempo (ms)")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
ax.legend(fontsize=7, frameon=False, loc="lower left", ncol=2)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "14-bifase.png"
fig.savefig(salida, dpi=300)
print(salida)
