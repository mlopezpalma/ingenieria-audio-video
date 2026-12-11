"""Figura 4.3 — OETF de BT.709, EOTF de BT.1886 (100 cd/m²) y la curva de
extremo a extremo, de la luz de la escena a la luz de la pantalla.

Curvas: libro_av.color. Salida: png/04-transferencia.png (300 ppp, grises).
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
L = np.linspace(0, 1, 500)
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.4))
ax = axs[0]
ax.plot(L, C.oetf_709(L), color="black", lw=1.1, label="OETF (cámara)")
ax.plot(L, C.eotf_1886(L, 1.0), color="black", ls="--", lw=1.0, label="EOTF (pantalla)")
ax.plot(L, L, color="0.7", lw=0.6)
ax.set_xlabel("Entrada (relativa)")
ax.set_ylabel("Salida (relativa)")
ax.set_title("Cada curva", fontsize=7.5)
ax.legend(fontsize=6.5, frameon=False, loc="upper left")
ax = axs[1]
Ls = np.geomspace(0.002, 1, 400)
ax.loglog(Ls, C.eotf_1886(C.oetf_709(Ls), 100.0), color="black", lw=1.1, label="escena → pantalla")
ax.loglog(Ls, 100 * Ls, color="0.6", lw=0.8, ls=":", label="proporcional")
ax.set_xlabel("Luz de escena (relativa)")
ax.set_ylabel("Luminancia (cd/m²)")
ax.set_title("Extremo a extremo", fontsize=7.5)
ax.legend(fontsize=6.5, frameon=False, loc="upper left")
for a in axs:
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "04-transferencia.png"
fig.savefig(salida, dpi=300)
print(salida)
