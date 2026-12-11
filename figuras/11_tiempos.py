"""Figura 11.3 — ganancia del compresor ante un salto de −40 a −10 dBFS.

Lee resultados/11_compresor.json (envolvente de la ganancia en
ventanas de 1 ms, cada 5 ms).
Salida: png/11-tiempos.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "11_compresor.json").read_text())
fig, ax = plt.subplots(figsize=(4.7, 2.4))
for k, gris, ls, et in (("libro", "0.0", "-", "compresor del libro"),
                        ("ffmpeg", "0.5", "--", "acompressor de FFmpeg")):
    g = np.array(L[f"tiempos_{k}"]["g_1ms"])
    t = 0.45 + np.arange(len(g)) * 0.005
    ax.plot(t, g, color=gris, ls=ls, lw=1.1, label=et)
ax.axvline(0.5, color="0.7", lw=0.6)
ax.axvline(1.0, color="0.7", lw=0.6)
ax.text(0.51, -1.0, "sube a −10 dBFS", fontsize=6.5)
ax.text(1.01, -1.0, "baja a −40 dBFS", fontsize=6.5)
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Ganancia (dB)")
ax.set_ylim(-9, 1)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
ax.legend(fontsize=6.5, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "11-tiempos.png"
fig.savefig(salida, dpi=300)
print(salida)
