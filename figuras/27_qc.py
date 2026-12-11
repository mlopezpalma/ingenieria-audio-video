"""Figura 27.2 — sonoridad y pico verdadero de las dos entregas.

Datos: resultados/27_control_calidad.json (laboratorio 27).
Salida: png/27-qc.png (300 ppp, 4,7 in, grises).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av.formato import con  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
Q = json.loads((REPO / "resultados" / "27_control_calidad.json")
               .read_text())
E = Q["especificacion"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.7, 2.2))
xs = [0, 1]
for a, clave, obj, tol, uni in (
        (a1, "I", E["sonoridad_lufs"], E["tolerancia_lu"], "LUFS"),
        (a2, "TP", E["pico_dbtp"], None, "dBTP")):
    vals = [Q[v]["medidas"]["sonoridad"][clave] for v in ("v1", "v2")]
    if tol:
        a.axhspan(obj - tol, obj + tol, color="0.8", zorder=0)
        a.axhline(obj, color="0.3", lw=0.6, ls="--")
    else:
        a.axhspan(obj, 2, color="0.8", zorder=0, hatch="///", fc="none",
                  ec="0.6", lw=0)
        a.axhline(obj, color="0.3", lw=0.6, ls="--")
    a.plot(xs, vals, "o", color="black", ms=5)
    for x, v in zip(xs, vals):
        a.annotate(con(v, uni, 1), (x, v), xytext=(7, -3),
                   textcoords="offset points", fontsize=7)
    a.set_xticks(xs)
    a.set_xticklabels(["v1 (rechazada)", "v2 (aceptada)"])
    a.set_xlim(-0.5, 1.9)
    a.spines[["top", "right"]].set_visible(False)
    a.yaxis.set_major_formatter(
        lambda v, _: f"{v:.0f}".replace("-", "−"))
    a.set_xticklabels(["v1\n(rechazada)", "v2\n(aceptada)"])
a1.set_ylabel("Sonoridad integrada (LUFS)")
a1.set_ylim(-26, -8)
a1.set_yticks(range(-26, -7, 3))
a1.text(-0.45, -22.2, "−23 ± 0,2 LU", ha="left", fontsize=7)
a2.set_ylabel("Pico verdadero (dBTP)")
a2.set_ylim(-14, 2)
a2.set_yticks(range(-14, 3, 2))
a2.text(1.85, -2.3, "límite: −1 dBTP", ha="right", fontsize=7)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "27-qc.png"
fig.savefig(salida, dpi=300)
print(salida)
