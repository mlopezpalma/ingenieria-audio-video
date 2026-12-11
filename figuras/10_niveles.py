"""Figura 10.2 — diagrama de niveles de un canal con tres ganancias del previo.

Lee resultados/10_ganancia.json (laboratorio 10): nivel del tono, del
ruido acumulado y de recorte en cada etapa, en dBu.
Salida: png/10-niveles.png (300 ppp, 4,7 in de ancho, grises).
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
L = json.loads((REPO / "resultados" / "10_ganancia.json").read_text())
etapas = ["micrófono"] + [e["etapa"] for e in L["casos"]["50"]["diagrama"]]
x = range(len(etapas))
fig, ax = plt.subplots(figsize=(4.7, 2.9))
rec = [None, L["supuestos"]["recorte_previo_dbu"]] + \
    [L["supuestos"]["dbu_0dbfs"]] * 3
ax.step(list(x)[1:], rec[1:], where="mid", color="0.0", lw=1.6,
        label="recorte (0 dBFS = +18 dBu)")
for g, ls in (("30", ":"), ("50", "-"), ("66", "--")):
    d = L["casos"][g]["diagrama"]
    s = [L["nivel_micro_dbu"]] + [e["senal"] for e in d]
    n = [L["supuestos"]["ein_dbu"]] + [e["ruido"] for e in d]
    ax.plot(x, s, color="0.0", ls=ls, marker="o", ms=2.5, lw=1.0,
            label=f"tono, previo a {g} dB")
    ax.plot(x, n, color="0.55", ls=ls, marker="s", ms=2, lw=1.0)
ax.text(1.1, -108, "ruido acumulado (gris)", fontsize=6.5, color="0.4")
ax.set_xticks(list(x))
ax.set_xticklabels(etapas)
ax.set_ylabel("Nivel eficaz (dBu)")
ax.set_ylim(-135, 35)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
ax.legend(fontsize=6.2, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "10-niveles.png"
fig.savefig(salida, dpi=300)
print(salida)
