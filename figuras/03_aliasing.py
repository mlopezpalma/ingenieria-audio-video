"""Figura 3.2 — frecuencia aparente de un tono muestreado a 48 kHz sin
filtro antialiasing (libro_av.audio_digital.alias), con el tono de 30 kHz
del laboratorio (resultados/03_dither.json).

Salida: png/03-aliasing.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import audio_digital as D  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "03_dither.json").read_text())
fs = 48.0
f = np.linspace(0, 100, 2001)
a = [D.alias(x * 1000, fs * 1000) / 1000 for x in f]
fig, ax = plt.subplots(figsize=(4.7, 2.5))
ax.axhspan(20, 24, color="0.9")
ax.text(48, 21.2, "fuera de la banda audible", ha="center", fontsize=7)
ax.plot(f, a, color="black", lw=1)
for k in range(1, 5):
    ax.axvline(k * fs / 2, color="0.6", lw=0.5, ls=":")
x0 = L["aliasing"]["f_hz"] / 1000
ax.plot([x0], [L["aliasing"]["pico_hz"] / 1000], "o", mfc="white", mec="black", ms=5)
ax.annotate("30 kHz aparece en 18 kHz\n(medido en el laboratorio)", xy=(x0, 18),
            xytext=(52, 12), fontsize=7,
            bbox={"fc": "white", "ec": "none", "pad": 1}, arrowprops={"arrowstyle": "->", "lw": 0.6})
ax.set_xlim(0, 100)
ax.set_ylim(0, 25)
ax.set_xticks([0, 24, 48, 72, 96])
ax.set_xlabel("Frecuencia del tono a la entrada (kHz)")
ax.set_ylabel("Frecuencia aparente (kHz)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "03-aliasing.png"
fig.savefig(salida, dpi=300)
print(salida)
