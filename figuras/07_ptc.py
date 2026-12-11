"""Figura 7.2 — curva de transferencia de fotones del sensor virtual del laboratorio 7.

Datos de resultados/07_sensor_ptc.json (laboratorios/07_sensor_ptc.py). Salida: png/07-ptc.png (300 ppp, grises).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados" / "07_sensor_ptc.json").read_text())
m = np.array(L["medias_dn"])
vt = np.array(L["varianzas_dn2"])
vu = np.array(L["varianza_una_imagen_dn2"])
fig, ax = plt.subplots(figsize=(4.7, 2.8))
ok = m > 0.5
ax.loglog(m[ok], vt[ok], "o", ms=3.2, mfc="black", mec="black", zorder=3, label="temporal: var(A − B)/2")
ax.loglog(m[ok], vu[ok], "s", ms=4.2, mfc="white", mec="0.35", zorder=2, label="una imagen (con la PRNU)")
mm = np.geomspace(1, m.max(), 200)
g, s2 = L["g_e_dn"], L["var_oscura_dn2"]
ax.loglog(mm, mm / g + s2, color="0.4", lw=0.9, label=f"ajuste: media/g + σ², g = {g:.2f} e⁻/DN".replace(".", ","))
ax.axhline(s2, color="0.6", lw=0.6, ls=":")
ax.text(1.2, s2 * 1.25, "suelo de lectura", fontsize=7, color="0.3")
ax.annotate("pozo lleno", xy=(m.max(), 1.0), xytext=(m.max() / 12, 3), fontsize=7,
            arrowprops={"arrowstyle": "->", "lw": 0.6})
ax.set_xlabel("Señal media (DN, sin el negro)")
ax.set_ylabel("Varianza (DN²)")
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.grid(color="0.88", lw=0.5, which="both")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "07-ptc.png"
fig.savefig(salida, dpi=300)
print(salida)
