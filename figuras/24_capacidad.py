"""Figura 24.1 — tasa útil frente a C/N: límite de Shannon y modos reales.

Curva: C = B·log2(1 + C/N) con B = 7,61 MHz (ancho ocupado de DVB-T en
8 MHz). Puntos: DVB-T (EN 300 744, tabla A.1: tasas y C/N en canal
gaussiano, guarda 1/4) y DVB-T2 32k, 1/128, PP7 (EBU Tech 3348 v4.1.2,
tablas 2.8 y 3.3). Salida: png/24-capacidad.png.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import transmision as T  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
# (modulación, código, C/N gaussiano en dB) de la tabla A.1 de EN 300 744
DVBT = [("QPSK", 1 / 2, 3.5), ("QPSK", 3 / 4, 6.3), ("16-QAM", 1 / 2, 9.3), ("16-QAM", 3 / 4, 12.6),
        ("64-QAM", 1 / 2, 13.8), ("64-QAM", 2 / 3, 16.7), ("64-QAM", 3 / 4, 18.2), ("64-QAM", 7 / 8, 20.2)]
cn = np.linspace(0, 26, 200)
fig, ax = plt.subplots(figsize=(4.7, 2.6))
ax.plot(cn, [T.shannon(T.DVBT_ANCHO_OCUPADO, c) / 1e6 for c in cn], color="0.2", lw=1.2,
        label="límite de Shannon (7,61 MHz)")
ax.plot([c for *_, c in DVBT], [T.dvbt_tasa(m, cr, 1 / 4) / 1e6 for m, cr, _ in DVBT], "o", ms=3.5,
        mfc="white", mec="black", label="DVB-T, guarda 1/4")
ax.plot([T.DVBT2_CN_256QAM_23], [T.DVBT2_32K_PP7[("256-QAM", "2/3")] / 1e6], "s", ms=4.5, color="0.3",
        label="DVB-T2 32k, 256-QAM 2/3")
ax.annotate("64-QAM 2/3", (16.7, 19.91), (17.5, 13), fontsize=7, arrowprops={"arrowstyle": "-", "lw": 0.5})
ax.set_xlabel("C/N en canal gaussiano (dB)")
ax.set_ylabel("Tasa útil (Mb/s)")
ax.set_xlim(0, 26)
ax.set_ylim(0, 70)
ax.grid(lw=0.3, color="0.85")
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "24-capacidad.png"
fig.savefig(salida, dpi=300)
print(salida)
