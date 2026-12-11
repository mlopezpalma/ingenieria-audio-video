"""Figura 15.3 — distribución del error de un esclavo PTP simulado
(libro_av.ptp, mismas redes que el laboratorio 15) tras 60 s.
Salida: png/15-ptp.png (300 ppp, 4,7 in, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import ptp  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "laboratorios"))
REDES = __import__("15_ptp_aoip").REDES  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(4.7, 3.1))
nombres = {"A1": "A1: 1 conmutador, carga 5 %",
           "A2": "A2: 4 conmutadores, carga 60 %",
           "A3": "A3: como A2, con reloj transparente",
           "A4": "A4: como A3, asimetría de 2 µs"}
estilo = {"A1": ("0.45", "-"), "A2": ("0", "-"), "A3": ("0", "--"),
          "A4": ("0.45", ":")}
for k, red in REDES.items():
    t, th, _ = ptp.simular(**red)
    a = np.sort(np.abs(th[t >= 60])) * 1e6
    p = 1 - np.arange(len(a)) / len(a)
    c, ls = estilo[k]
    ax.step(a, p, where="post", color=c, ls=ls, lw=1.1, label=nombres[k])
ax.axvline(1e6 / 48_000, color="0.6", lw=0.8)
ax.text(1e6 / 48_000 * 1.1, 0.5, "1 muestra\na 48 kHz", fontsize=7,
        color="0.3")
ax.axvline(1, color="0.6", lw=0.8)
ax.text(1.1, 0.5, "1 µs", fontsize=7, color="0.3")
ax.set_xscale("log")
ax.set_xlim(1e-3, 3000)
ax.set_xlabel("|Desfase del esclavo| (µs, escala logarítmica)")
ax.set_ylabel("Fracción del tiempo que se supera")
ax.legend(fontsize=7, frameon=False, loc="lower center", ncol=2,
          bbox_to_anchor=(0.5, 1.0))
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.xaxis.set_major_formatter(lambda v, _: {1e-3: "0,001", 1e-2: "0,01", 1e-1: "0,1", 1: "1", 10: "10", 100: "100"}.get(v, ""))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "15-ptp.png"
fig.savefig(salida, dpi=300)
print(salida)
