"""Figura 11.2 — curva estática del compresor del libro y de FFmpeg.

Lee resultados/11_compresor.json (laboratorio 11) y dibuja la curva
teórica con libro_av.dinamica.curva_estatica.
Salida: png/11-curva.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import dinamica as D  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "11_compresor.json").read_text())
x = np.array(L["niveles"], float)
a = L["ajustes"]
fig, ax = plt.subplots(figsize=(4.7, 2.8))
xx = np.linspace(-50, 0, 200)
ax.plot(xx, xx, color="0.75", lw=0.8, ls=":", label="sin compresión")
ax.plot(xx, D.curva_estatica(xx, a["umbral"], a["ratio"]), color="0.0",
        lw=1.0, label="teórica (4:1, umbral −20 dBFS)")
ax.plot(xx, D.curva_estatica(xx, a["umbral"], a["ratio"], 10.0),
        color="0.5", lw=1.0, ls="--", label="teórica con rodilla de 10 dB")
ax.plot(x, L["curva_libro"], "o", ms=3, mfc="white", mec="0.0",
        label="medida: compresor del libro")
ax.plot(x, L["curva_ffmpeg"], "s", ms=2.5, color="0.45",
        label="medida: acompressor de FFmpeg")
ax.set_xlim(-50, 0)
ax.set_ylim(-50, 0)
ax.set_xlabel("Nivel de entrada (dBFS de pico)")
ax.set_ylabel("Nivel de salida (dBFS de pico)")
fmt = lambda v, _: f"{v:.0f}".replace("-", "−")  # noqa: E731
ax.xaxis.set_major_formatter(fmt)
ax.yaxis.set_major_formatter(fmt)
ax.legend(fontsize=6.5, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "11-curva.png"
fig.savefig(salida, dpi=300)
print(salida)
