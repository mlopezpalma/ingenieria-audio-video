"""Figura 17.2 — curvas de PSNR frente a tasa del laboratorio 17.

Datos: resultados/17_tasa_calidad.json (FFmpeg, señal 720p25 con
ruido suave). Salida: png/17-curvas.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "17_tasa_calidad.json").read_text())
fig, ax = plt.subplots(figsize=(4.7, 2.7))
estilos = {"h264": ("H.264 (libx264)", "o-", "0.0"),
           "hevc": ("HEVC (libx265)", "s--", "0.35"),
           "av1": ("AV1 (libaom, cpu-used 8)", "^:", "0.55")}
for cod, (et, m, g) in estilos.items():
    pts = list(L["curvas"][cod].values())
    ax.plot([p["bit_rate"] / 1e6 for p in pts], [p["psnr_y"] for p in pts],
            m, color=g, mfc="white", ms=4, lw=1.1, label=et)
for k, et, mk in (("h264_intra_crf23", "H.264 solo intra, CRF 23", "x"),
                  ("prores_hq", "ProRes 422 HQ", "D"),
                  ("dnxhr_hq", "DNxHR HQ", "P")):
    p = L[k]
    ax.plot(p["bit_rate"] / 1e6, p["psnr_y"], mk, color="black", ms=5,
            mfc="0.8", label=et)
ax.set_xscale("log")
ax.set_xlabel("Tasa de vídeo (Mb/s, escala logarítmica)")
ax.set_ylabel("PSNR de Y (dB)")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
ax.grid(True, which="major", color="0.85", lw=0.5)
ax.legend(frameon=False, fontsize=6.5, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "17-curvas.png"
fig.savefig(salida, dpi=300)
print(salida)
