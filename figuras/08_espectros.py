"""Figura 8.1 — espectros de las cinco fuentes del laboratorio 8 y la eficiencia luminosa V(λ).

Espectros de laboratorios/08_luz.py (cuerpo negro con la ley de Planck; LED con modelos sintéticos) y V(λ) del
ajuste de Wyman et al. (2013) en libro_av.fotometria. Salida: png/08-espectros.png (300 ppp, 4,7 in, grises).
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

from libro_av import fotometria as F  # noqa: E402

lab = import_module("08_luz")
plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fu = lab.fuentes()
fig, axs = plt.subplots(1, 2, figsize=(4.7, 2.9), sharey=True)
_, v, _ = F.cmf_1931()
grupos = ((axs[0], (("tungsteno_3200", "cuerpo negro 3200 K", "black", "-"),
                    ("led_calido", "LED cálido (modelo)", "0.45", "--"))),
          (axs[1], (("luz_dia_5600", "cuerpo negro 5600 K", "black", "-"),
                    ("led_frio", "LED frío (modelo)", "0.45", "--"),
                    ("led_rgb", "LED RGB (modelo)", "0.3", ":"))))
for ax, lista in grupos:
    ax.fill_between(F.LAMBDA, v, color="0.9", lw=0, label="V(λ)")
    for clave, etiqueta, col, ls in lista:
        s = fu[clave]
        ax.plot(F.LAMBDA, s / s.max(), color=col, ls=ls, lw=1.0, label=etiqueta)
    ax.set_xlim(380, 780)
    ax.set_ylim(0, 1.6)
    ax.set_yticks([0, 0.5, 1.0])
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:.1f}".replace(".", ","))
    ax.set_xlabel("Longitud de onda (nm)")
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("Potencia relativa")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "08-espectros.png"
fig.savefig(salida, dpi=300)
print(salida)
