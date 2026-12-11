"""Figura 24.2 — constelaciones 64-QAM recibidas en el laboratorio OFDM.

Repite tres casos de laboratorios/24_ofdm.py con 4 símbolos OFDM:
C/N = 20 dB, C/N = 30 dB y un eco de −6 dB fuera de la guarda
(C/N = 35 dB). Salida: png/24-constelaciones.png (300 ppp, grises).
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("lab24", REPO / "laboratorios" / "24_ofdm.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
casos = [("C/N = 20 dB", 20.0, None), ("C/N = 30 dB", 30.0, None),
         ("Eco −6 dB a 70 µs\n(fuera de la guarda de 56 µs)", 35.0, (0.5, int(1.25 * 512)))]
fig, axs = plt.subplots(1, 3, figsize=(4.7, 2.15))
for ax, (titulo, cn, eco) in zip(axs, casos):
    mer, ber, z, _ = lab.simular(cn, eco, n_simb=4)
    z = z.ravel()[:3000]
    ax.plot(z.real, z.imag, ".", ms=0.6, color="0.15")
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(titulo, fontsize=7)
    ax.set_xlabel(f"MER {mer:.1f} dB".replace(".", ","), fontsize=7)
fig.tight_layout(pad=0.4)
salida = Path(__file__).parent / "png" / "24-constelaciones.png"
fig.savefig(salida, dpi=300)
print(salida)
