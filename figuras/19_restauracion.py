"""Figura 19.1 — espectro de la voz del laboratorio 19 antes y después.

Densidad espectral media (Welch) de la voz limpia, de la degradada
(zumbido de 50 Hz y armónicos, clics y ruido) y de la restaurada.
Salida: png/19-restauracion.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "laboratorios"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

lab = import_module("19_restauracion_mezcla")
P, FS = lab.P, lab.FS
plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
limpia = lab.voz()
sucia, _ = lab.degradar(limpia)
e1 = P.quitar_zumbido(sucia, 50, 6, 30)
e2 = P.reparar_clics(e1, P.detectar_clics(e1))
e3 = P.sustraccion_espectral(e2, e2[:FS])
fig, ax = plt.subplots(figsize=(4.7, 2.6))
for x, et, g, ls in ((sucia, "degradada", "0.65", "-"), (e3, "restaurada", "0.0", "-"),
                     (limpia, "limpia", "0.35", "--")):
    f, p = signal.welch(x, FS, nperseg=16384)
    ax.semilogx(f[1:], 10 * np.log10(p[1:]), color=g, ls=ls, lw=0.8, label=et)
ax.set_xlim(30, 8000)
ax.set_ylim(-140, -50)
ax.set_xlabel("frecuencia (Hz, escala logarítmica)")
ax.set_ylabel("densidad espectral (dB/Hz)")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}".replace("-", "−"))
ax.legend(frameon=False, fontsize=7, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "19-restauracion.png"
fig.savefig(salida, dpi=300)
print(salida)
