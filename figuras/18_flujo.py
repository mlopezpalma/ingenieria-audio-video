"""Figura 18.1 — flujo de trabajo de la edición con proxies.

Diagrama de bloques: de la ingesta al archivo, con el camino de los
proxies (edición) y el del original (conformado y acabado).
Salida: png/18-flujo.png (300 ppp, 4,7 in de ancho, grises).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(4.7, 2.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.axis("off")


def caja(x, y, w, h, texto, gris="0.92"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                fc=gris, ec="black", lw=0.7))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=6.8)


def flecha(x1, y1, x2, y2, txt=""):
    ax.annotate("", (x2, y2), (x1, y1),
                arrowprops=dict(arrowstyle="->", lw=0.8, color="black"))
    if txt:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, txt, ha="center", fontsize=6)


caja(0.1, 3.6, 1.7, 1.1, "Tarjetas de\ncámara y sonido", "0.8")
caja(2.3, 3.6, 1.7, 1.1, "Ingesta:\ncopia verificada\n(suma de control)")
caja(4.5, 3.6, 1.9, 1.1, "Almacenamiento\ncompartido:\noriginales")
caja(4.5, 1.7, 1.9, 1.1, "Proxies\n(ProRes Proxy\no H.264)")
caja(7.0, 1.7, 2.8, 1.1, "Edición en línea\nde tiempo (proxies,\nmulticámara, metadatos)")
caja(7.0, 3.6, 2.8, 1.1, "Conformado y acabado:\ncolor, sonido, rótulos\n(sobre los originales)")
caja(2.3, 0.1, 1.7, 1.0, "Archivo:\nLTO y nube", "0.8")
caja(7.0, 0.1, 2.8, 1.0, "Entregables\n(MXF, IMF, MP4)", "0.8")
flecha(1.8, 4.15, 2.3, 4.15)
flecha(4.0, 4.15, 4.5, 4.15)
flecha(5.45, 3.6, 5.45, 2.8)
ax.text(5.55, 3.2, "transcodificar", fontsize=6, va="center")
flecha(6.4, 2.25, 7.0, 2.25)
flecha(8.4, 2.8, 8.4, 3.6)
ax.text(8.5, 3.2, "EDL, AAF, XML", fontsize=6, va="center")
flecha(6.4, 4.15, 7.0, 4.15)
flecha(8.4, 1.7, 8.4, 1.1)
flecha(3.15, 3.6, 3.15, 1.1)
ax.text(3.25, 2.3, "segunda copia", fontsize=6, va="center")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "18-flujo.png"
fig.savefig(salida, dpi=300)
print(salida)
