"""Figura 21.2 — velocidad de lectura de los subtítulos del laboratorio 21.

Lee resultados/21_subtitulos.json: caracteres por segundo de cada
subtítulo del ejemplo, con el límite de referencia de 15 caracteres/s.
Rayado: subtítulos con algún otro incumplimiento (longitud, líneas,
duración o separación). Salida: png/21-lectura.png.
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
L = json.loads((REPO / "resultados" / "21_subtitulos.json").read_text())
otros = {f["n"] for f in L["fallos"] if f["regla"] != "velocidad"}
fig, ax = plt.subplots(figsize=(4.7, 2.3))
for n, v in enumerate(L["cps"], 1):
    ax.bar(n, v, color="0.35" if v > 15 else "0.8", edgecolor="black", lw=0.5, width=0.7,
           hatch="////" if n in otros else None)
ax.axhline(15, color="black", lw=0.8, ls="--")
ax.text(0.4, 16.0, "límite de referencia: 15 caracteres/s", ha="left", fontsize=7)
ax.set_xticks(range(1, len(L["cps"]) + 1))
ax.set_xlim(0.3, len(L["cps"]) + 0.7)
ax.set_xlabel("Número de subtítulo")
ax.set_ylabel("Caracteres por segundo")
ax.set_ylim(0, 48)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "21-lectura.png"
fig.savefig(salida, dpi=300)
print(salida)
