"""Figura 20.2 — error de una LUT 3D frente al número de nodos.

ΔE*ab medio y percentil 99 (pantalla BT.1886 ideal) de las LUT de 17,
33 y 65 nodos del laboratorio 20, con interpolación trilineal y
tetraédrica, y una recta de pendiente −2 (error ∝ h²) de referencia.
Datos: resultados/20_lut_cdl.json. Salida: png/20-lut.png.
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
E = json.loads((REPO / "resultados" / "20_lut_cdl.json").read_text())["errores"]
ns = (17, 33, 65)
fig, ax = plt.subplots(figsize=(4.7, 2.5))
for interp, mk, g in (("trilineal", "o", "0.0"), ("tetraedrica", "s", "0.5")):
    ax.loglog(ns, [E[f"{n}_{interp}"]["de_medio"] for n in ns], mk + "-", color=g, mfc="white",
              lw=1, label=f"medio, {interp.replace('tetraedrica', 'tetraédrica')}")
    ax.loglog(ns, [E[f"{n}_{interp}"]["de_p99"] for n in ns], mk + ":", color=g, lw=1,
              label=f"percentil 99, {interp.replace('tetraedrica', 'tetraédrica')}")
ref = E["17_trilineal"]["de_medio"]
ax.loglog(ns, [ref * (16 / (n - 1)) ** 2 for n in ns], color="0.7", lw=3, alpha=0.6, label="∝ h² (referencia)")
ax.set_xticks(ns)
ax.set_xticklabels([str(n) for n in ns])
ax.minorticks_off()
ax.set_xlabel("nodos por eje")
ax.set_ylabel("ΔE₇₆")
ax.yaxis.set_major_formatter(lambda t, _: f"{t:g}".replace(".", ","))
ax.legend(frameon=False, fontsize=6, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "20-lut.png"
fig.savefig(salida, dpi=300)
print(salida)
