"""Figura 18.2 — sincronizar dos cámaras por correlación cruzada.

Reproduce la parte B del laboratorio 18 (señales deterministas).
Arriba: envolvente del sonido de las dos cámaras. Abajo: correlación
cruzada normalizada alrededor del máximo.
Salida: png/18-sincro.png (300 ppp, 4,7 in de ancho, grises).
"""
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "laboratorios"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

lab = import_module("18_proxies_sincro")
plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
FS, D = lab.FS, lab.DESFASE_REAL
rng = np.random.default_rng(81)
n = int(12 * FS)
x = lab.escena(12 + D)
a = x[:n] + 0.01 * rng.normal(size=n)
b = 0.4 * signal.sosfilt(signal.butter(4, 3000, fs=FS, output="sos"), x)
b = np.concatenate((np.zeros(int(round(D * FS))), b))[:n] + 0.02 * rng.normal(size=n)


def env(s):
    k = FS // 100
    return np.sqrt(np.convolve(s ** 2, np.ones(k) / k, "same"))


c = signal.correlate(b, a, mode="full", method="fft")
lags = (np.arange(len(c)) - (n - 1)) / FS
c = c / np.max(np.abs(c))
fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.7, 2.9))
t = np.arange(n) / FS
a1.plot(t[::40], env(a)[::40] / env(a).max(), color="0.0", lw=0.7, label="cámara A")
a1.plot(t[::40], -env(b)[::40] / env(b).max(), color="0.5", lw=0.7, label="cámara B (invertida)")
a1.set_xlim(0, 6)
a1.set_xlabel("tiempo (s)")
a1.set_yticks([])
a1.legend(frameon=False, fontsize=6.5, loc="upper right", ncol=2)
sel = (lags > D - 0.2) & (lags < D + 0.2)
a2.plot(lags[sel], c[sel], color="black", lw=0.8)
k = int(np.argmax(c))
a2.annotate(f"máximo: {lags[k]:.4f} s".replace(".", ","), (lags[k], c[k]),
            (lags[k] + 0.05, 0.75), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
a2.set_xlabel("retardo de B respecto a A (s)")
a2.set_ylabel("correlación")
for ax in (a1, a2):
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "18-sincro.png"
fig.savefig(salida, dpi=300)
print(salida)
