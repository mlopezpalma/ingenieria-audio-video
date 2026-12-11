"""Figura 14.3 — palabras LTC leídas bien y falsas frente a la
relación señal a ruido, con y sin filtro paso bajo (resultados del
laboratorio 14, resultados/14_ltc.json).
Salida: png/14-ltc-ruido.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "14_ltc.json").read_text())
fig, ax = plt.subplots(figsize=(4.7, 2.3))
for clave, et, c, mk in (("ruido", "sin filtro", "0.55", "o"),
                         ("ruido_filtrado", "con media móvil de "
                          f"{L['suavizado_muestras']} muestras", "0", "s")):
    snr = [float(k) for k in L[clave]]
    bien = [100 * v["fraccion"] for v in L[clave].values()]
    fal = [v["falsas"] for v in L[clave].values()]
    ax.plot(snr, bien, marker=mk, color=c, lw=1, ms=3.5,
            label=f"leídas bien, {et}")
    ax.bar([s + (0.35 if c == "0" else -0.35) for s in snr], fal,
           width=0.6, color="white", edgecolor=c, hatch="////",
           lw=0.6)
ax.plot([], [], " ", label="barras: palabras falsas (número)")
ax.set_xlabel("Relación señal a ruido (dB, ruido blanco en 24 kHz)")
ax.set_ylabel("Palabras leídas bien (%)")
ax.set_ylim(0, 105)
ax.invert_xaxis()
ax.legend(fontsize=7, frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "14-ltc-ruido.png"
fig.savefig(salida, dpi=300)
print(salida)
