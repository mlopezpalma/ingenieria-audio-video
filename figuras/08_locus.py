"""Figura 8.2 — locus de Planck en el diagrama (u, v) de 1960, con las fuentes del laboratorio 8.

Locus calculado con la ley de Planck y las funciones de igualación de libro_av.fotometria; puntos de
resultados/08_luz.json. Salida: png/08-locus.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import fotometria as F  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "08_luz.json").read_text())["parte_a"]
ts = np.geomspace(1800, 12000, 200)
uv = np.array([F.uv_1960(*F.cromaticidad(F.planck(F.LAMBDA, t))) for t in ts])
fig, ax = plt.subplots(figsize=(4.7, 2.9))
ax.plot(uv[:, 0], uv[:, 1], color="black", lw=1.0, label="locus de Planck")
for t in (2000, 2700, 3200, 4000, 5600, 6500, 10000):
    u, v = F.uv_1960(*F.cromaticidad(F.planck(F.LAMBDA, t)))
    ax.plot(u, v, "|", color="black", ms=5)
    ax.text(u + 0.002, v - 0.004, f"{t} K", fontsize=6.5, ha="left", va="top")
# franja de ±0,006 en Duv, como orientación
for signo in (1, -1):
    tang = np.gradient(uv, axis=0)
    nrm = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    lado = uv + signo * 0.006 * nrm
    ax.plot(lado[:, 0], lado[:, 1], color="0.6", lw=0.6, ls=":")
simb = {"tungsteno_3200": ("o", "cuerpo negro 3200 K"), "luz_dia_5600": ("s", "cuerpo negro 5600 K"),
        "led_calido": ("^", "LED cálido"), "led_frio": ("v", "LED frío"), "led_rgb": ("x", "LED RGB")}
for clave, d in L.items():
    u, v = F.uv_1960(d["x"], d["y"])
    m, et = simb[clave]
    ax.plot(u, v, m, ms=5, mfc="white" if m not in ("x",) else "black", mec="black", label=et)
ax.set_xlabel("u (CIE 1960)")
ax.set_ylabel("v (CIE 1960)")
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.2f}".replace(".", ","))
ax.yaxis.set_major_formatter(lambda x, _: f"{x:.2f}".replace(".", ","))
ax.set_xlim(0.17, 0.32)
ax.set_ylim(0.27, 0.37)
ax.legend(fontsize=6.5, frameon=False, loc="lower right", ncol=2)
ax.grid(color="0.9", lw=0.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "08-locus.png"
fig.savefig(salida, dpi=300)
print(salida)
