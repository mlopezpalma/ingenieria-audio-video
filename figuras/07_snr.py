"""Figura 7.3 — relación señal a ruido de un píxel frente a la señal, con los dos sensores del laboratorio 7.

SNR = S/√(S + σr²), de libro_av.camaras, con los parámetros medidos en resultados/07_sensor_ptc.json.
Salida: png/07-snr.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import camaras as K  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "07_sensor_ptc.json").read_text())
fig, ax = plt.subplots(figsize=(4.7, 2.6))
for d, nombre, col, ls in ((L, "sensor A", "black", "-"), (L["sensor_b"], "sensor B", "0.45", "--")):
    s = np.geomspace(0.5, d["pozo_e"], 300)
    ax.loglog(s, K.snr(s, d["lectura_e"]), color=col, ls=ls, lw=1.0,
              label=f"{nombre}: pozo {d['pozo_e']:.0f} e⁻, lectura {d['lectura_e']:.1f} e⁻".replace(".", ","))
s = np.geomspace(0.5, 15000, 50)
ax.loglog(s, np.sqrt(s), color="0.7", lw=0.7, ls=":", label="solo disparo: √S")
ax.axhline(1, color="0.7", lw=0.6)
ax.set_xlabel("Señal (electrones)")
ax.set_ylabel("SNR (veces)")
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.grid(color="0.88", lw=0.5, which="both")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "07-snr.png"
fig.savefig(salida, dpi=300)
print(salida)
