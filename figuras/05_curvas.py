"""Figura 5.1 — señal PQ (absoluta) y HLG (en una pantalla de 1000 cd/m²)
frente a la luminancia de un gris, con el blanco de referencia de 203 cd/m²
de UIT-R BT.2408 y la curva de potencia 2,4 de SDR hasta 100 cd/m².

Curvas: libro_av.color. Salida: png/05-curvas.png (300 ppp, grises).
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
L = np.geomspace(0.01, 10_000, 600)
fig, ax = plt.subplots(figsize=(4.7, 2.8))
ax.semilogx(L, C.pq_inversa(L), color="black", lw=1.2, label="PQ (ST 2084, BT.2100)")
Lh = L[L <= 1000]
ax.semilogx(Lh, C.hlg_inversa_gris(Lh, 1000), color="black", ls="--", lw=1.1,
            label="HLG en pantalla de 1000 cd/m²")
Ls = L[L <= 100]
ax.semilogx(Ls, (Ls / 100) ** (1 / 2.4), color="0.55", lw=1.0, label="SDR, potencia 2,4 (100 cd/m²)")
ax.axvline(203, color="0.6", lw=0.6, ls=":")
for e, et in ((float(C.pq_inversa(203)), "58 %"), (float(C.hlg_inversa_gris(203, 1000)), "75 %")):
    ax.plot(203, e, "o", ms=3.5, mfc="white", mec="black")
    ax.text(260, e - 0.035, et, fontsize=7)
ax.text(203, 0.02, "203 cd/m²", fontsize=7, rotation=90, ha="right", va="bottom")
ax.set_xlim(0.01, 10_000)
ax.set_ylim(0, 1.02)
ax.set_xlabel("Luminancia en pantalla (cd/m², escala logarítmica)")
ax.set_ylabel("Señal E′")
ax.legend(fontsize=6.5, frameon=False, loc="upper left")
ax.grid(True, color="0.88", lw=0.4)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "05-curvas.png"
fig.savefig(salida, dpi=300)
print(salida)
