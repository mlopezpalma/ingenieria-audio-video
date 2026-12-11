"""Figura 6.3 — diagrama polar medido en el laboratorio 6 (micrófono virtual), con y sin ventana.

Datos de resultados/06_polar_barrido.json (laboratorios/06_polar_barrido.py). Se dibuja 0–360° por simetría.
Salida: png/06-lab-polar.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "06_polar_barrido.json").read_text())
ang = np.array(L["angulos"], float)
todo = np.concatenate([ang, 360 - ang[-2::-1]])


def cerrar(v):
    v = np.maximum(np.array(v, float), -40)
    return np.concatenate([v, v[-2::-1]]) + 40


fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.9), subplot_kw={"projection": "polar"})
pares = ((axs[0], "con_ventana", "con ventana de 3 ms"), (axs[1], "sin_ventana", "sin ventana"))
for ax, clave, titulo in pares:
    for fc, col, ls in (("1000", "black", "-"), ("8000", "0.35", "--"), ("16000", "0.55", ":")):
        ax.plot(np.radians(todo), cerrar(L[clave]["polar_db"][fc]), color=col, ls=ls, lw=1.0,
                label=f"{int(fc) // 1000} kHz")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rlabel_position(157.5)
    ax.set_ylim(0, 41)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.set_yticklabels(["−40", "−30", "−20", "−10", "0 dB"], fontsize=7)
    ax.set_xticks(np.radians(np.arange(0, 360, 45)))
    ax.set_xticklabels([f"{a}°" for a in range(0, 360, 45)], fontsize=7)
    ax.set_title(titulo, fontsize=7.5, pad=12)
    ax.grid(color="0.8", lw=0.5)
fig.tight_layout(rect=(0, 0.08, 1, 1))
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, fontsize=7, frameon=False)
salida = Path(__file__).parent / "png" / "06-lab-polar.png"
fig.savefig(salida, dpi=300)
print(salida)
