"""Figura 9.2 — curvas de caída de energía del laboratorio 9.

Lee resultados/09_reverberacion.json (curvas de Schroeder cada 10 ms).
Salida: png/09-caida.png (300 ppp, 4,7 in de ancho, grises).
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
L = json.loads((REPO / "resultados" / "09_reverberacion.json").read_text())
fig, ax = plt.subplots(figsize=(4.7, 2.7))
curvas = [("barrido", "125", "0.55", "-", "barrido, 125 Hz"),
          ("barrido", "1000", "0.0", "-", "barrido, 1 kHz"),
          ("globo", "1000", "0.0", "--", "globo, 1 kHz, ruido compensado"),
          ("globo_sin_compensar", "1000", "0.35", ":",
           "globo, 1 kHz, sin compensar")]
for clave, b, gris, ls, et in curvas:
    e = np.array(L[clave][b]["edc"])
    t = np.arange(len(e)) * 0.01
    ax.plot(t, e, color=gris, ls=ls, lw=1.1, label=et)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
ax.axhspan(-35, -5, color="0.92", zorder=0)
ax.text(0.62, -8, "tramo de T30\n(−5 a −35 dB)", fontsize=7, va="top")
ax.set_xlim(0, 0.8)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.set_ylim(-70, 2)
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Energía restante (dB)")
ax.legend(fontsize=6.5, frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "09-caida.png"
fig.savefig(salida, dpi=300)
print(salida)
