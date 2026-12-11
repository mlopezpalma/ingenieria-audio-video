"""Figura 1.2 — tasas binarias a lo largo de la cadena, en escala logarítmica.

Las cifras salen de libro_av.tasas (normas) y de resultados/01_cadena.json (laboratorio 1, medido con ffprobe).
Salida: png/01-tasas.png (300 ppp, 4,7 in de ancho, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av import tasas as T  # noqa: E402
from libro_av.formato import tasa  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "01_cadena.json").read_text())
filas = [  # (etiqueta, b/s, tipo): 0 interfaz, 1 señal sin comprimir, 2 medido en el laboratorio
    ("12G-SDI (UHD 2160p50)", 4 * T.sdi_trama(2640, 1125, 50), 0),
    ("3G-SDI (1080p50, trama completa)", T.sdi_trama(2640, 1125, 50), 0),
    ("1080p50 4:2:2 10 bits, imagen activa", T.video_activo(1920, 1080, 50, 10), 1),
    ("ProRes 422 HQ (laboratorio)", L["prores_hq"]["video"]["bit_rate"], 2),
    ("MADI, 64 canales (tasa útil)", T.madi(48_000, 64), 0),
    ("H.264, CRF 23 (laboratorio)", L["h264"]["video"]["bit_rate"], 2),
    ("AES3 a 48 kHz (2 canales)", T.aes3(48_000), 0),
    ("PCM estéreo 48 kHz, 24 bits", T.pcm(48_000, 24, 2), 1),
]
GRIS = {0: "0.25", 1: "0.6", 2: "white"}
fig, ax = plt.subplots(figsize=(4.7, 2.9))
for i, (et, v, t) in enumerate(filas):
    y = len(filas) - 1 - i
    ax.barh(y, v, color=GRIS[t], edgecolor="black", lw=0.6, height=0.62, hatch="////" if t == 2 else None)
    dec = 3 if f"{v:.3e}"[0] != "0" and v / 10 ** (3 * int(__import__('math').log10(v) // 3)) < 10 else 1
    ax.text(v * 1.25, y, tasa(v, dec), va="center", fontsize=7)
ax.set_yticks(range(len(filas)))
ax.set_yticklabels([f[0] for f in filas][::-1], fontsize=7)
ax.set_xscale("log")
ax.set_xlim(1e6, 2e11)
ax.set_xlabel("Tasa binaria (b/s, escala logarítmica)")
ax.xaxis.set_major_formatter(lambda v, _: {1e6: "1 M", 1e7: "10 M", 1e8: "100 M", 1e9: "1 G", 1e10: "10 G",
                                           1e11: "100 G"}.get(v, ""))
from matplotlib.patches import Patch  # noqa: E402
ax.legend(handles=[Patch(fc="0.25", ec="black", lw=0.6, label="interfaz"),
                   Patch(fc="0.6", ec="black", lw=0.6, label="sin comprimir"),
                   Patch(fc="white", ec="black", lw=0.6, hatch="////", label="medido (ffprobe)")],
          fontsize=7, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "01-tasas.png"
fig.savefig(salida, dpi=300)
print(salida)
