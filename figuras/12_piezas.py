"""Figura 12.3 — sonoridad a corto plazo de las cuatro piezas del laboratorio 12.

Lee resultados/12_sonoridad.json: antes (izquierda) y después de
normalizar a −23 LUFS con EBU R 128 (derecha).
Salida: png/12-piezas.png (300 ppp, 4,7 in de ancho, grises).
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
L = json.loads((REPO / "resultados" / "12_sonoridad.json").read_text())
ESTILO = {"locucion": ("0.0", "-", "locución"),
          "musica": ("0.0", ":", "música comprimida"),
          "documental": ("0.55", "-", "documental"),
          "anuncio": ("0.55", "--", "anuncio")}
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.6), sharey=True)
for ax, clave, tit in ((axs[0], "original", "antes"),
                       (axs[1], "r128", "después (EBU R 128)")):
    for nombre, (gris, ls, et) in ESTILO.items():
        s = np.array(L["piezas"][nombre][clave]["s_1hz"])
        ax.plot(np.arange(len(s)) + 3, s, color=gris, ls=ls, lw=1.0,
                label=et)
    ax.axhline(-23, color="0.7", lw=0.6)
    ax.set_title(tit, fontsize=7.5)
    ax.set_xlabel("Tiempo (s)")
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("Sonoridad a corto plazo (LUFS)")
axs[0].set_ylim(-60, 0)
axs[0].yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
axs[1].legend(fontsize=6.5, frameon=False, loc="lower left")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "12-piezas.png"
fig.savefig(salida, dpi=300)
print(salida)
