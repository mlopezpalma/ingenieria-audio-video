"""Figura 1.1 — la cadena audiovisual: eslabones, señales típicas entre ellos y dónde se decide la calidad.

Esquema en grises dibujado con matplotlib. Salida: png/01-cadena.png (300 ppp, 4,7 in de ancho).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
ESLABONES = [
    ("Captura", "cámaras, ópticas,\nmicrófonos, luz"),
    ("Producción", "plató, mesas de\naudio y de vídeo"),
    ("Postproducción", "edición, sonido,\ncolor, grafismo"),
    ("Continuidad\ny emisión", "playout, control\ncentral, registro"),
    ("Distribución", "TDT, satélite, cable,\nstreaming y CDN"),
]
ENLACES = ["SDI, ST 2110,\nanalógico, AES3", "archivos: MXF,\nProRes, DNxHR, BWF",
           "máster de\nentrega (MXF)", "H.264, HEVC,\nAAC, HLS, DASH"]

fig, ax = plt.subplots(figsize=(4.7, 3.3))
ax.set_xlim(0, 10)
ax.set_ylim(0, 7.2)
ax.axis("off")
ys = [6.3, 4.95, 3.6, 2.25, 0.9]
for i, ((tit, sub), y) in enumerate(zip(ESLABONES, ys)):
    ax.add_patch(FancyBboxPatch((0.2, y - 0.5), 4.9, 1.0, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="0.92" if i % 2 == 0 else "0.82", ec="black", lw=0.7))
    ax.text(0.45, y, tit, ha="left", va="center", fontsize=8, fontweight="bold")
    ax.text(2.85, y, sub, ha="left", va="center", fontsize=7)
for i, txt in enumerate(ENLACES):
    y0, y1 = ys[i] - 0.5, ys[i + 1] + 0.5
    ax.add_patch(FancyArrowPatch((2.4, y0), (2.4, y1), arrowstyle="-|>", mutation_scale=8, lw=0.8, color="black"))
    ax.text(5.35, (y0 + y1) / 2, txt, ha="left", va="center", fontsize=7, color="0.15")
# lateral: sincronismo y monitorización recorren toda la cadena
ax.add_patch(FancyArrowPatch((9.0, 6.6), (9.0, 0.6), arrowstyle="<|-|>", mutation_scale=8, lw=0.6, color="0.4"))
ax.text(9.3, 3.6, "sincronismo (PTP, genlock), código de tiempo,\nmedida de sonoridad y color, intercomunicación",
        rotation=90, ha="center", va="center", fontsize=7, color="0.25")
ax.text(5.35, 0.9, "→ espectador: televisor,\n   móvil, radio", ha="left", va="center", fontsize=7, color="0.15")
fig.tight_layout(pad=0.2)
salida = Path(__file__).parent / "png" / "01-cadena.png"
fig.savefig(salida, dpi=300)
print(salida)
