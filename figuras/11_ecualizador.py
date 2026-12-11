"""Figura 11.1 — respuestas de los filtros bicuadráticos del Audio EQ Cookbook.

Calculadas con libro_av.dinamica.biquad a 48 kHz.
Salida: png/11-ecualizador.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import dinamica as D  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fs = 48_000
f = np.logspace(np.log10(20), np.log10(20_000), 500)
fig, ax = plt.subplots(figsize=(4.7, 2.6))
curvas = [(("pasoalto", 80, 0.7071, 0), "0.0", "-", "paso alto 80 Hz"),
          (("grave", 150, 1.0, 6), "0.5", "-", "estantería +6 dB, 150 Hz"),
          (("campana", 2500, 4.0, -8), "0.0", "--",
           "campana −8 dB, 2,5 kHz, Q 4"),
          (("campana", 2500, 0.7, 4), "0.5", "--",
           "campana +4 dB, 2,5 kHz, Q 0,7"),
          (("agudo", 8000, 1.0, 3), "0.3", ":", "estantería +3 dB, 8 kHz")]
for (t, f0, q, g), gris, ls, et in curvas:
    b, a = D.biquad(t, f0, fs, q, g)
    ax.semilogx(f, D.respuesta(b, a, f, fs), color=gris, ls=ls, lw=1.1,
                label=et)
ax.axhline(0, color="0.8", lw=0.5)
ax.set_xlim(20, 20_000)
ax.set_ylim(-18, 9)
ax.set_xticks([20, 100, 1000, 10_000])
ax.set_xticklabels(["20", "100", "1000", "10 000"])
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
ax.set_xlabel("Frecuencia (Hz)")
ax.set_ylabel("Ganancia (dB)")
ax.legend(fontsize=6.2, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "11-ecualizador.png"
fig.savefig(salida, dpi=300)
print(salida)
