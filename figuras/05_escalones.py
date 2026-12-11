"""Figura 5.2 — diferencia de color ΔE ITP (UIT-R BT.2124) entre dos códigos
consecutivos de un gris, para PQ de 10 y 12 bits y para una curva de
potencia 2,4 de 10 bits estirada hasta 1000 cd/m². Puntos: los del
laboratorio 5 (resultados/05_hdr.json); curvas: libro_av.color.

Salida: png/05-escalones.png (300 ppp, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import color as C  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
J = json.loads((REPO / "resultados" / "05_hdr.json").read_text())


def ditp(a, b):
    return float(C.delta_e_itp(C.rgb2020_a_ictcp(np.full(3, a)), C.rgb2020_a_ictcp(np.full(3, b))))


L = np.geomspace(0.05, 1000, 60)
g = []
for x in L:
    c = max(1, round((x / 1000) ** (1 / 2.4) * 1023))
    g.append(ditp(1000 * (c / 1023) ** 2.4, 1000 * ((c + 1) / 1023) ** 2.4))
fig, ax = plt.subplots(figsize=(4.7, 2.6))
ax.loglog(L, g, color="0.5", lw=1.1, label="potencia 2,4, 10 bits, hasta 1000 cd/m²")
ax.loglog(L, np.full_like(L, 720 / 1023), color="black", lw=1.2, label="PQ, 10 bits")
ax.loglog(L, np.full_like(L, 720 / 4095), color="black", ls="--", lw=1.0, label="PQ, 12 bits")
for f in J["escalones"]:
    ax.plot(f["cdm2"], f["gamma10_1000"], "o", ms=3.5, mfc="white", mec="black")
    ax.plot(f["cdm2"], f["pq10"], "o", ms=3.5, mfc="white", mec="black")
ax.axhline(1, color="0.7", lw=0.6, ls=":")
ax.text(0.06, 1.08, "ΔE ITP = 1 (diferencia apenas perceptible)", fontsize=6.5)
ax.set_xlabel("Luminancia del gris (cd/m²)")
ax.set_ylabel("ΔE ITP entre códigos")
ax.set_ylim(0.1, 5)
ax.legend(fontsize=6.5, frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "05-escalones.png"
fig.savefig(salida, dpi=300)
print(salida)
