"""Figura 15.1 — eficiencia de un flujo AES67 / ST 2110-30 según los
canales y el tiempo de paquete (L24, 48 kHz), con libro_av.aoip.
Salida: png/15-eficiencia.png (300 ppp, 4,7 in, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from libro_av import aoip  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.7, 2.3))
estilos = {1e-3: ("1 ms (nivel A)", "0.1", "-", "o"),
           125e-6: ("125 µs (niveles B y C)", "0.5", "--", "s")}
for t, (et, c, ls, mk) in estilos.items():
    tope = aoip.max_canales(48_000, t)
    ch = [n for n in (1, 2, 4, 8, 16, 32, 64) if n <= tope]
    ef = [100 * aoip.eficiencia(48_000, t, n) for n in ch]
    r = [aoip.tasa_flujo(48_000, t, n) / 1e6 for n in ch]
    a1.plot(ch, ef, ls=ls, marker=mk, color=c, ms=3, lw=1, label=et)
    a2.plot(ch, r, ls=ls, marker=mk, color=c, ms=3, lw=1, label=et)
for a in (a1, a2):
    a.set_xscale("log", base=2)
    a.set_xticks([1, 2, 4, 8, 16, 32, 64])
    a.set_xticklabels(["1", "2", "4", "8", "16", "32", "64"])
    a.set_xlabel("Canales por flujo")
    a.spines[["top", "right"]].set_visible(False)
    a.grid(alpha=0.3, lw=0.4)
a1.set_ylabel("Audio / bits en el cable (%)")
a1.set_ylim(0, 100)
a2.set_ylabel("Tasa en el cable (Mb/s)")
a2.set_yscale("log")
a2.set_yticks([2, 5, 10, 20, 50, 100])
a2.yaxis.set_major_formatter(lambda v, _: f"{v:g}")
a2.yaxis.set_minor_formatter(lambda v, _: "")
a1.legend(fontsize=7, frameon=False, loc="lower right")
fig.tight_layout()
salida = Path(__file__).parent / "png" / "15-eficiencia.png"
fig.savefig(salida, dpi=300)
print(salida)
