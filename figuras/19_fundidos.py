"""Figura 19.2 — fundidos cruzados de amplitud y de potencia constante.

Izquierda: ganancias de salida y de entrada. Derecha: nivel de la
suma de dos señales del mismo nivel, coherentes o incoherentes.
Salida: png/19-fundidos.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import postsonido as P  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
t = np.linspace(0, 1, 201)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.7, 2.4))
for ley, ls, et in (("amplitud", "--", "amplitud constante"), ("potencia", "-", "potencia constante")):
    gs, ge = P.fundido(t, ley)
    a1.plot(t, gs, "k" + ls, lw=0.9, label=et)
    a1.plot(t, ge, "k" + ls, lw=0.9)
    for coh, g in ((True, "0.0"), (False, "0.55")):
        a2.plot(t[1:-1], [P.nivel_fundido(x, ley, coh) for x in t[1:-1]], ls=ls, color=g, lw=1.0,
                label=f"{ley[:3]}., {'coherentes' if coh else 'incoherentes'}")
a1.set_xlabel("posición en el fundido")
a1.set_ylabel("ganancia")
a1.legend(frameon=False, fontsize=6, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
a2.set_xlabel("posición en el fundido")
a2.set_ylabel("nivel de la suma (dB)")
a2.set_ylim(-12, 4)
a2.legend(frameon=False, fontsize=5.8, loc="lower center", bbox_to_anchor=(0.6, 0), ncol=1)
for ax in (a1, a2):
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "19-fundidos.png"
fig.savefig(salida, dpi=300)
print(salida)
