"""Figura 3.1 — espectro de un seno de 997 Hz a −80 dBFS cuantificado a
16 bits sin dither y con dither TPDF (resultados/03_dither.json).

Salida: png/03-espectros.png (300 ppp, 4,7 in, grises).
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
L = json.loads((REPO / "resultados" / "03_dither.json").read_text())
fig, axs = plt.subplots(2, 1, figsize=(4.7, 3.6), sharex=True)
for ax, (k, titulo) in zip(axs, (("ninguno", "sin dither"), ("tpdf", "con dither TPDF"))):
    esp = np.array(L["casos"][k]["espectro_db"])
    f = (np.arange(len(esp)) + 0.5) * (L["fs"] / 2) / len(esp) / 1000
    ax.plot(f, esp, color="black", lw=0.6)
    ax.set_ylim(-170, -70)
    ax.set_xlim(0, 24)
    ax.set_ylabel("dBFS por bin")
    ax.text(23.5, -78, titulo, ha="right", va="top", fontsize=7.5)
    ax.grid(True, color="0.85", lw=0.4)
    ax.spines[["top", "right"]].set_visible(False)
axs[0].annotate("armónicos impares", xy=(3.0, L["casos"]["ninguno"]["tono_dbfs"]
                                          + L["casos"]["ninguno"]["armonico_max_dbc"]),
                xytext=(7, -95), fontsize=7, arrowprops={"arrowstyle": "->", "lw": 0.6})
axs[1].set_xlabel("Frecuencia (kHz)")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "03-espectros.png"
fig.savefig(salida, dpi=300)
print(salida)
