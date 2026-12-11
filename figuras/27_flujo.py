"""Figura 27.1 — flujo de señal del estudio del proyecto integrador.

Diagrama de bloques dibujado con Matplotlib (sin datos medidos).
Salida: png/27-flujo.png (300 ppp, 4,7 in, grises).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(4.7, 3.3))
ax.set_xlim(0, 100)
ax.set_ylim(0, 70)
ax.axis("off")


def caja(x, y, w, h, t, gris="white", lw=0.7):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4",
                                fc=gris, ec="black", lw=lw))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center",
            fontsize=7)


def flecha(x1, y1, x2, y2, t="", dy=1.2):
    ax.annotate("", (x2, y2), (x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black"))
    if t:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, t, ha="center",
                fontsize=7, color="0.25")


# estudio
ax.add_patch(FancyBboxPatch((1, 18), 56, 50, boxstyle="round,pad=0.4",
                            fc="0.95", ec="0.5", lw=0.6, ls="--"))
ax.text(3, 65, "Estudio (sala tratada)", fontsize=7, style="italic")
caja(3, 52, 15, 7, "2 micrófonos\ndinámicos")
caja(3, 38, 15, 7, "2 cámaras\n(USB o HDMI)")
caja(3, 24, 15, 7, "3 paneles LED")
caja(25, 52, 15, 7, "Interfaz de\naudio USB")
caja(25, 34, 28, 14, "Ordenador con OBS:\nmezcla de vídeo y audio,\n"
     "rótulos, medidor de\nsonoridad, codificador", gris="0.85")
caja(24, 21, 15, 7, "Grabación\nProRes y PCM")
caja(42, 21, 13, 7, "Auriculares\n(retorno)")
flecha(18, 55.5, 25, 55.5, "XLR")
ax.text(21.5, 43.2, "USB", ha="center", fontsize=7, color="0.25")
ax.text(33, 49.6, "USB", fontsize=7, color="0.25")
flecha(18, 41.5, 25, 41.5)
flecha(32, 52, 32, 48)
flecha(32, 34, 31.5, 28)
flecha(46, 34, 47.5, 28)
# nube y distribución
caja(63, 52, 18, 9, "Transcodificador\nen la nube\n(escalera)")
caja(63, 36, 18, 9, "Empaquetador\nCMAF: HLS\ny DASH")
caja(84, 36, 14, 9, "CDN")
caja(84, 52, 15, 9, "Reproductores\n(hls.js,\nSafari)")
flecha(53, 44, 63, 55, "SRT", dy=2.5)
flecha(72, 52, 72, 45)
flecha(81.5, 40.5, 84, 40.5)
flecha(91, 45, 91, 52)
# entrega a la cadena
caja(63, 6, 18, 10, "Edición y\nmáster v2\n(−23 LUFS)")
caja(84, 6, 14, 10, "Control de\ncalidad\n(laboratorio)", gris="0.85")
flecha(36, 21, 63, 11, "archivos", dy=-4)
flecha(81.5, 11, 84, 11)
ax.text(91, 2, "a la cadena", ha="center", fontsize=7, color="0.25")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "27-flujo.png"
fig.savefig(salida, dpi=300)
print(salida)
