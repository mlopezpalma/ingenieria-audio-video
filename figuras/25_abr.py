"""Figura 25.3 — dos reproductores ABR ante la misma caída de red.

Segmentos medidos en el laboratorio 25 y traza de red SINTÉTICA
(libro_av.streaming.traza_red, semilla 25), como en calculos/cap25.py.
Salida: png/25-abr.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av import streaming as S  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "25_escalera_hls.json").read_text())
C = L["calidades"]
tam = [[8 * b for b in c["bytes_segmentos"]] * 10 for c in C]
seg = L["segmento_s"]
traza = S.traza_red(400, 3e6, 25, (60, 100, 0.1))
dur = len(tam[0]) * seg
fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.7, 3.6), sharex=True)
a1.step(range(dur), traza[:dur] / 1e6, where="post", color="0.7",
        lw=0.8, label="capacidad de la red")
estilos = {"tasa": ("0.0", "-", "por tasa (0,8 × media armónica)"),
           "bufer": ("0.35", "--", "por búfer (BBA)")}
for nom, alg in (("tasa", S.abr_tasa()), ("bufer", S.abr_bufer())):
    s = S.simular(tam, seg, traza, alg)
    col, ls, et = estilos[nom]
    t = [b[0] for b in s.bufer]
    a1.step(t, [x / 1e6 for x in s.tasas], where="pre", color=col,
            ls=ls, lw=1.0, label=et)
    a2.plot(t, [b[1] for b in s.bufer], color=col, ls=ls, lw=1.0,
            label=et)
for a in (a1, a2):
    a.axvspan(60, 100, color="0.9", zorder=0)
    a.spines[["top", "right"]].set_visible(False)
a1.set_ylabel("Mb/s")
a1.set_ylim(0, 9)
a1.legend(fontsize=7, frameon=False, ncol=2, loc="lower center",
           bbox_to_anchor=(0.5, 1.0))
a2.set_ylabel("Búfer (s de vídeo)")
a2.set_xlabel("Tiempo (s)")
a2.set_xlim(0, dur)
a2.text(80, 27, "caída de red", ha="center", fontsize=7)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "25-abr.png"
fig.savefig(salida, dpi=300)
print(salida)
