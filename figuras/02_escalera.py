"""Figura 2.2 — una escalera 2-abajo 1-arriba del oyente virtual para la
sonda de 1200 Hz (resultados/02_enmascaramiento.json, clave pista_1200).

Salida: png/02-escalera.png (300 ppp, 4,7 in, grises).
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
L = json.loads((REPO / "resultados" / "02_enmascaramiento.json").read_text())
pista = L["pista_1200"]
s = [x for x in L["sondas"] if x["f_hz"] == 1200][0]
fig, ax = plt.subplots(figsize=(4.7, 2.3))
n = range(1, len(pista) + 1)
ax.plot(n, [p[0] for p in pista], color="0.6", lw=0.8, zorder=1)
for k, (nivel, ok) in enumerate(pista, 1):
    ax.plot(k, nivel, "o" if ok else "x", ms=3.5, mfc="black" if ok else "none",
            mec="black", color="black", zorder=2)
ax.axhline(s["verdadero_db"], color="black", ls="--", lw=0.8)
ax.text(1, s["verdadero_db"] - 1.8, "umbral verdadero del oyente", ha="left", fontsize=7)
ax.plot([], [], "o", color="black", ms=3.5, label="acierto")
ax.plot([], [], "x", color="black", ms=3.5, label="fallo")
ax.set_xlabel("Ensayo")
ax.set_ylabel("Nivel de la sonda (dB SPL)")
ax.legend(fontsize=7, frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "02-escalera.png"
fig.savefig(salida, dpi=300)
print(salida)
