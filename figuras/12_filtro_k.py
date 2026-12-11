"""Figura 12.1 — respuesta del filtro K de UIT-R BS.1770-5 a 48 kHz.

Calculada con libro_av.sonoridad.respuesta_k (coeficientes de las
tablas 1 y 2 de la recomendación).
Salida: png/12-filtro-k.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import sonoridad as S  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
f = np.logspace(1, np.log10(20_000), 400)
fig, ax = plt.subplots(figsize=(4.7, 2.4))
ax.semilogx(f, S.respuesta_k(f), color="0.0", lw=1.3)
ax.axhline(0, color="0.6", lw=0.6)
ax.axvline(997, color="0.6", lw=0.6, ls=":")
ax.text(1050, -20, "997 Hz:\n+0,69 dB", fontsize=7)
ax.set_xlim(10, 20_000)
ax.set_ylim(-25, 6)
ax.set_xlabel("Frecuencia (Hz)")
ax.set_ylabel("Ganancia (dB)")
ax.set_xticks([10, 100, 1000, 10_000])
ax.set_xticklabels(["10", "100", "1000", "10 000"])
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "12-filtro-k.png"
fig.savefig(salida, dpi=300)
print(salida)
