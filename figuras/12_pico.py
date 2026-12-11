"""Figura 12.2 — un pico entre muestras: seno de 12 kHz muestreado a 48 kHz.

Con fase de 45°, las muestras valen ±0,707 (−3 dBFS) y la onda
reconstruida llega a 1 (0 dBTP). Calculado con NumPy.
Salida: png/12-pico.png (300 ppp, 4,7 in de ancho, grises).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fs, f = 48_000, 12_000
t = np.linspace(0, 8 / fs, 800)
n = np.arange(9)
fig, ax = plt.subplots(figsize=(4.7, 2.2))
ax.plot(t * 1e6, np.sin(2 * np.pi * f * t + np.pi / 4), color="0.55",
        lw=1.0, label="señal reconstruida")
ax.stem(n / fs * 1e6, np.sin(2 * np.pi * f * n / fs + np.pi / 4),
        linefmt="k-", markerfmt="ko", basefmt=" ", label="muestras")
ax.axhline(1, color="0.3", lw=0.6, ls=":",
           label="pico verdadero: 0 dBTP")
ax.axhline(2 ** -0.5, color="0.3", lw=0.6, ls="--",
           label="pico de las muestras: −3 dBFS")
ax.set_ylim(-1.2, 2.0)
ax.legend(fontsize=6.5, frameon=False, loc="upper left", ncol=2)
ax.set_xlabel("Tiempo (µs)")
ax.set_ylabel("Amplitud")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "−"))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "12-pico.png"
fig.savefig(salida, dpi=300)
print(salida)
