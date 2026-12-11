"""Figura 16.3 — pérdida residual de una retransmisión con plazo
frente a la latencia (en múltiplos del RTT): simulación del modelo
del capítulo (líneas, resultados/16_arq.json) y medidas con FFmpeg y
SRT a través del proxy (puntos, resultados/16_srt_real.json).
Salida: png/16-arq.png (300 ppp, 4,7 in, grises).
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
A = json.loads((REPO / "resultados" / "16_arq.json").read_text())["arq"]
real = REPO / "resultados" / "16_srt_real.json"
B = json.loads(real.read_text())["pruebas"] if real.exists() else {}
PISO = 1e-5
fig, ax = plt.subplots(figsize=(4.7, 2.7))
estilos = {0.02: ("0.6", "o"), 0.05: ("0.3", "s"), 0.1: ("0", "^")}
for p, ls in ((0.01, ":"), (0.02, "-"), (0.05, "-"), (0.1, "-"),
              (0.2, "--")):
    pts = sorted((v["latencia_s"] / v["rtt_s"], v["residual"])
                 for k, v in A.items() if v["p"] == p)
    c = estilos.get(p, ("0.45", None))[0]
    ax.plot([x for x, _ in pts], [max(y, PISO) for _, y in pts],
            color=c, ls=ls, lw=1, label=f"p = {round(100 * p)} %")
for k, v in B.items():
    if v["p"] in estilos:
        c, mk = estilos[v["p"]]
        ax.plot(v["latencia_s"] / v["rtt_s"], max(v["residual"], PISO),
                marker=mk, color=c, ms=4.5, mfc="white", ls="none")
ax.plot([], [], "ko", mfc="white", ms=4, ls="none",
        label="medido con SRT")
ax.set_yscale("log")
ax.set_ylim(PISO * 0.7, 0.4)
ax.set_xlabel("Latencia de SRT / RTT")
ax.set_ylabel("Pérdida residual")
ax.yaxis.set_major_formatter(lambda v, _: {1e-5: "0,001 %", 1e-4: "0,01 %",
                                           1e-3: "0,1 %", 1e-2: "1 %",
                                           1e-1: "10 %"}.get(v, ""))
ax.text(6.05, PISO, "0", va="center", fontsize=7)
ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "16-arq.png"
fig.savefig(salida, dpi=300)
print(salida)
