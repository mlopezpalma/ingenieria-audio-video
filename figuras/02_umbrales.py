"""Figura 2.1 — umbral en silencio y umbral enmascarado por un tono de
1 kHz a 60 dB SPL, con los umbrales medidos por el oyente virtual.

Modelo: libro_av.psicoacustica; puntos: resultados/02_enmascaramiento.json.
Salida: png/02-umbrales.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import psicoacustica as A  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "02_enmascaramiento.json").read_text())
f = np.geomspace(40, 16000, 600)
fig, ax = plt.subplots(figsize=(4.7, 2.9))
ax.plot(f, A.umbral_absoluto(f), color="0.55", lw=1.2, label="umbral en silencio")
ax.plot(f, A.umbral_enmascarado(f, 1000, 60), color="black", lw=1.2,
        label="umbral enmascarado (modelo)")
fs_ = [s["f_hz"] for s in L["sondas"]]
ax.plot(fs_, [s["medido_db"] for s in L["sondas"]], "o", mfc="white", mec="black",
        ms=4, label="medido (oyente virtual, 2AFC)")
ax.annotate("enmascarador\n1 kHz, 60 dB SPL", xy=(1000, 60), xytext=(2600, 62),
            fontsize=7, arrowprops={"arrowstyle": "->", "lw": 0.6})
ax.plot([1000], [60], "v", color="black", ms=5)
ax.set_xscale("log")
ax.set_xlim(40, 16000)
ax.set_ylim(-10, 75)
ax.set_xticks([50, 100, 200, 500, 1000, 2000, 5000, 10000])
ax.set_xticklabels(["50", "100", "200", "500", "1 k", "2 k", "5 k", "10 k"])
ax.set_xlabel("Frecuencia (Hz, escala logarítmica)")
ax.set_ylabel("Nivel (dB SPL)")
ax.grid(True, color="0.85", lw=0.4)
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "02-umbrales.png"
fig.savefig(salida, dpi=300)
print(salida)
