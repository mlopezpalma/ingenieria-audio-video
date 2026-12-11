"""Figura 9.1 — modos propios por debajo de 150 Hz de dos salas de control.

Calculados con libro_av.acustica.modos (paredes rígidas, c = 343 m/s).
Salida: png/09-modos.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av import acustica as A  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
ALTO = {"axial": 1.0, "tangencial": 0.6, "oblicuo": 0.35}
GRIS = {"axial": "0.0", "tangencial": "0.45", "oblicuo": "0.7"}
fig, axs = plt.subplots(2, 1, figsize=(4.7, 2.9), sharex=True)
for ax, (l, w, h) in zip(axs, ((6.0, 4.5, 3.0), (5.9, 4.6, 2.8))):
    ax_f = []
    for f, n, tipo in A.modos(l, w, h, 150):
        doble = tipo == "axial" and any(abs(f - g) < 0.5 for g in ax_f)
        if tipo == "axial":
            ax_f.append(f)
        ax.vlines(f, 0, ALTO[tipo] * (1.35 if doble else 1),
                  color=GRIS[tipo], lw=1.2)
        if doble:
            ax.annotate("dos modos axiales", (f, 1.35),
                        xytext=(f + 4, 1.5), fontsize=6.5,
                        arrowprops={"arrowstyle": "-", "lw": 0.5})
    ax.set_ylim(0, 1.8)
    ax.set_yticks([])
    txt = (f"{l:.1f} × {w:.1f} × {h:.1f} m").replace(".", ",")
    ax.set_title(txt, fontsize=7.5, loc="left")
    ax.spines[["top", "right", "left"]].set_visible(False)
for tipo in ALTO:
    axs[0].plot([], [], color=GRIS[tipo], lw=1.2, label=tipo)
axs[0].legend(fontsize=6.5, frameon=False, ncol=3, loc="upper right",
              bbox_to_anchor=(1.0, 1.25))
axs[1].set_xlabel("Frecuencia (Hz)")
axs[1].set_xlim(20, 150)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "09-modos.png"
fig.savefig(salida, dpi=300)
print(salida)
