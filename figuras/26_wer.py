"""Figura 26.2 — WER de dos modelos Whisper frente a la SNR.

Datos: resultados/26_transcripcion.json (laboratorio 26).
Salida: png/26-wer.png (300 ppp, 4,7 in, grises).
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
L = json.loads((REPO / "resultados" / "26_transcripcion.json").read_text())
P = {(p["modelo"], p["snr_db"]): p for p in L["pruebas"]}
SNR = [-5, 0, 5, 10, 20, None]
xs = list(range(len(SNR)))
etq = [("−5" if s == -5 else str(s)) if s is not None else "sin\nruido"
       for s in SNR]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.7, 2.3),
                             gridspec_kw={"width_ratios": [1, 1.25]})
for mod, est in (("tiny", ("0.0", "-o")), ("small", ("0.45", "--s"))):
    col, ls = est
    a1.plot(xs, [100 * P[(mod, s)]["wer"] for s in SNR], ls,
            color=col, ms=3.5, lw=1, label=f"Whisper {mod}")
a1.set_xticks(xs)
a1.set_xticklabels(etq, fontsize=7)
a1.set_xlabel("SNR con ruido rosa (dB)")
a1.set_ylabel("WER (%)")
a1.legend(fontsize=7, frameon=False)
a1.grid(True, color="0.85", lw=0.5)
w = 0.38
for j, (mod, dx) in enumerate((("tiny", -w / 2), ("small", w / 2))):
    base = [0] * len(SNR)
    for e, gris in (("S", "0.25"), ("D", "0.6"), ("I", "white")):
        v = [P[(mod, s)][e] for s in SNR]
        a2.bar([x + dx for x in xs], v, w, bottom=base, color=gris,
               edgecolor="black", lw=0.5,
               label={"S": "sustituciones", "D": "borrados",
                      "I": "inserciones"}[e] if j == 0 else None)
        base = [b + x for b, x in zip(base, v)]
    for x, b in zip(xs, base):
        a2.text(x + dx, b + 0.6, mod[0], ha="center", fontsize=7)
a2.set_xticks(xs)
a2.set_xticklabels(etq, fontsize=7)
a2.set_xlabel("SNR (dB); t = tiny, s = small")
a2.set_ylabel(f"Errores (de {L['palabras_ref']} palabras)")
a2.legend(fontsize=7, frameon=False)
for a in (a1, a2):
    a.spines[["top", "right"]].set_visible(False)
a1.yaxis.set_major_formatter(lambda v, _: es(v, 0))
fig.tight_layout()
salida = Path(__file__).parent / "png" / "26-wer.png"
fig.savefig(salida, dpi=300)
print(salida)
