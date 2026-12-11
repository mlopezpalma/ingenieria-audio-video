"""Figura 7.1 — código de 10 bits frente a la exposición, en pasos respecto al gris del 18 %: BT.709 y S-Log3.

Curvas de libro_av.camaras (UIT-R BT.709-6 y el resumen técnico de Sony para S-Log3).
Salida: png/07-curvas.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import camaras as K  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
p = np.linspace(-8, 8.5, 600)
x = 0.18 * 2.0 ** p
fig, ax = plt.subplots(figsize=(4.7, 2.7))
ax.plot(p, np.minimum(K.bt709_10bits(x), 1019), color="black", lw=1.1, label="BT.709 (recorta en el código 1019)")
ax.plot(p, np.minimum(1023 * K.slog3(x), 1023), color="0.45", lw=1.1, ls="--", label="S-Log3")
ax.axhline(940, color="0.7", lw=0.6, ls=":")
ax.text(-7.8, 948, "blanco nominal BT.709 (940)", fontsize=7, color="0.3")
ax.axvline(0, color="0.7", lw=0.6, ls=":")
ax.text(0.15, 60, "gris del 18 %", fontsize=7, color="0.3")
ax.set_xlim(-8, 8.5)
ax.set_ylim(0, 1060)
ax.set_xlabel("Exposición respecto al gris del 18 % (pasos)")
ax.set_ylabel("Código de 10 bits")
ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(0, 0.9))
ax.grid(color="0.88", lw=0.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "07-curvas.png"
fig.savefig(salida, dpi=300)
print(salida)
