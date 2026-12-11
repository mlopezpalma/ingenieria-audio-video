"""Figura 23.1 — sonoridad a corto plazo de la pausa del laboratorio 23.

Lee resultados/23_sonoridad_pausa.json (ventana de 3 s, un valor cada
100 ms) antes y después de normalizar los anuncios a −23 LUFS.
Salida: png/23-sonoridad.png (300 ppp, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "23_sonoridad_pausa.json").read_text())
st = L["corto_plazo"]
paso = st["paso_s"]
antes, despues = np.array(st["antes"]), np.array(st["despues"])
t = 3.0 + paso * np.arange(len(antes))          # el valor se asigna al final de la ventana de 3 s
fig, ax = plt.subplots(figsize=(4.7, 2.5))
lim = 0.0
nombres = {"programa": "programa", "cortinilla": "cort.", "anuncio_A": "A", "anuncio_B": "B", "anuncio_C": "C"}
for i, k in enumerate(L["orden"]):
    dur = L["antes"][k]["duracion_s"]
    if i % 2:
        ax.axvspan(lim, lim + dur, color="0.92", lw=0)
    ax.text(lim + dur / 2, -13.2, nombres[k], ha="center", fontsize=7)
    lim += dur
ax.plot(t, antes, color="0.55", lw=0.9, label="antes")
ax.plot(t, despues, color="0.05", lw=1.0, label="anuncios normalizados a −23 LUFS")
ax.axhline(-23, color="black", lw=0.6, ls="--")
ax.axhline(-18, color="black", lw=0.6, ls=":")
ax.text(1, -22.6, "−23 LUFS", fontsize=7)
ax.text(1, -17.6, "−18 LUFS (R 128 s1)", fontsize=7)
ax.set_xlim(0, lim)
ax.set_ylim(-40, -12)
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Sonoridad a corto plazo (LUFS)")
ax.legend(fontsize=7, frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "23-sonoridad.png"
fig.savefig(salida, dpi=300)
print(salida)
