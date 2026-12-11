"""Figura 16.1 — instantes de emisión de los paquetes de un flujo
ST 2110-20 de 1080p50 (4:2:2, 10 bits, BPM) durante dos cuadros:
emisor estrecho con huecos (tipo N) y emisor lineal (tipo NL o W),
según el modelo de ST 2110-21 (libro_av.videoip).
Salida: png/16-emision.png (300 ppp, 4,7 in, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import videoip as V  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fps = 50
n, _ = V.paquetes_cuadro(1920, 1080)
tf = 1 / fps
tro = V.tro_defecto(fps)
t_n, t_l = [], []
for c in range(2):
    j = np.arange(n)
    t_n.append(c * tf + tro + j * V.trs(fps, n))
    t_l.append(c * tf + tro + j * tf / n)
t_n, t_l = np.concatenate(t_n) * 1e3, np.concatenate(t_l) * 1e3
k = np.arange(1, len(t_n) + 1)
fig, ax = plt.subplots(figsize=(4.7, 2.4))
ax.plot(t_n, k, color="0", lw=1.2, label="tipo N: con huecos (gapped)")
ax.plot(t_l, k, color="0.55", lw=1.2, ls="--", label="tipo NL o W: lineal")
for c in range(3):
    ax.axvline(c * tf * 1e3, color="0.8", lw=0.6, zorder=0)
ax.axvspan(tf * 1e3 + tro * 1e3 - (1 - V.RACTIVE) * tf * 1e3,
           tf * 1e3 + tro * 1e3, color="0.92", zorder=0)
ax.text(tf * 1e3 + 0.2, 300, "hueco del\nborrado vertical", fontsize=7)
ax.set_xlabel("Tiempo desde el comienzo del cuadro (ms)")
ax.set_ylabel("Paquetes enviados")
ax.yaxis.set_major_formatter(lambda v, _: f"{int(v):,}".replace(",", " ")
                             if v >= 10000 else f"{int(v)}")
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "16-emision.png"
fig.savefig(salida, dpi=300)
print(salida)
