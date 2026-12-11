"""Figura 25.2 — la escalera del laboratorio: calidad frente a tasa.

Datos: resultados/25_escalera_hls.json (laboratorio 25, FFmpeg).
Salida: png/25-escalera.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av.formato import es  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
C = json.loads((REPO / "resultados" / "25_escalera_hls.json")
               .read_text())["calidades"]
x = [c["tasa_media_bps"] / 1e6 for c in C]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.7, 2.2))
a1.plot(x, [c["psnr_y"] for c in C], "-o", color="0.2", ms=4)
a2.plot(x, [c["ssim_y"] for c in C], "-s", color="0.2", ms=4)
for i, (c, xi) in enumerate(zip(C, x)):
    off = (5, 2) if i == 0 else (3, -9)
    a1.annotate(f"{c['alto']}p", (xi, c["psnr_y"]), fontsize=7,
                xytext=off, textcoords="offset points")
    a2.annotate(f"{c['alto']}p", (xi, c["ssim_y"]), fontsize=7,
                xytext=off, textcoords="offset points")
for a, t in ((a1, "PSNR de Y (dB)"), (a2, "SSIM de Y")):
    a.set_xscale("log")
    a.set_xticks([0.5, 1, 2, 4, 8])
    a.set_xticklabels([es(v, 1 if v < 1 else 0) for v in
                       (0.5, 1, 2, 4, 8)])
    a.set_xlim(0.5, 9)
    a.set_xlabel("Tasa media medida (Mb/s)")
    a.set_ylabel(t)
    a.grid(True, color="0.85", lw=0.5)
    a.spines[["top", "right"]].set_visible(False)
a2.yaxis.set_major_formatter(lambda v, _: es(v, 2))
fig.tight_layout()
salida = Path(__file__).parent / "png" / "25-escalera.png"
fig.savefig(salida, dpi=300)
print(salida)
