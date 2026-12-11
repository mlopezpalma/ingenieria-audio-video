"""Figura 22.2 — presupuesto de latencia de una producción remota.

Datos del ejercicio paramétrico p1 de ejercicios/cap22.py (versión del
libro): 600 km de fibra, 50 cuadros/s, JPEG XS con 2 ms por
codificador o decodificador (supuesto). Salida: png/22-latencia.png.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from ejercicios import cap22 as E  # noqa: E402
from libro_av import directo as D  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
d = E.LIBRO["p1"]
cuadro = 1000 / d["fps"]
prop = D.retardo_fibra(d["km"]) * 1e3
tramos = [("cámara", d["cuadros_camara"] * cuadro, "0.75"), ("codif. + decodif.", 2 * d["cod_ms"], "0.45"),
          ("red", d["red_ms"], "0.9"), ("fibra", prop, "0.2"), ("mezclador", d["cuadros_mezclador"] * cuadro, "0.6"),
          ("codif. + decodif.", 2 * d["cod_ms"], "0.45"), ("red", d["red_ms"], "0.9"), ("fibra", prop, "0.2")]
fig, ax = plt.subplots(figsize=(4.7, 1.7))
x = 0.0
for i, (nombre, v, gris) in enumerate(tramos):
    ax.barh(0, v, left=x, color=gris, edgecolor="black", lw=0.5, height=0.5)
    if v > 6:
        ax.text(x + v / 2, 0, nombre, ha="center", va="center", fontsize=6.5,
                color="white" if float(gris) < 0.5 else "black")
    x += v
ax.axvline(x - tramos[-1][1] - tramos[-2][1] - tramos[-3][1], color="black", lw=0.6, ls="--")
ax.text(x, 0.42, f"{x:.1f} ms".replace(".", ","), ha="right", fontsize=7)
ax.text(1, -0.48, "ida: estadio → salida del mezclador", fontsize=6.5)
ax.text(x, -0.48, "vuelta al monitor", ha="right", fontsize=6.5)
for c in range(1, int(x // cuadro) + 1):
    ax.axvline(c * cuadro, color="0.6", lw=0.4, ls=":")
ax.set_xlim(0, x + 2)
ax.set_ylim(-0.6, 0.6)
ax.set_yticks([])
ax.set_xlabel("Tiempo (ms); líneas de puntos: cuadros de 20 ms")
ax.spines[["top", "right", "left"]].set_visible(False)
fig.tight_layout(pad=0.4)
salida = Path(__file__).parent / "png" / "22-latencia.png"
fig.savefig(salida, dpi=300)
print(salida)
