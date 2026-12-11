"""Figura 22.1 — la clave lineal bien y mal interpretada.

Usa las imágenes sintéticas de laboratorios/22_mezclador_virtual.py:
arriba, el borde izquierdo del rótulo compuesto de tres formas; abajo,
la luminancia (códigos de 10 bits) a lo largo de una línea que cruza el
borde. Salida: png/22-clave.png (300 ppp, grises).
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from libro_av import directo as D  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("lab22", REPO / "laboratorios" / "22_mezclador_virtual.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
bg = lab.fondo()
relleno, clave = lab.rotulo()
fp = D.premultiplicar(relleno, clave)
casos = [("correcta", D.componer_premultiplicado(fp, clave, bg), "-", "0.0"),
         ("premultiplicado\ntratado como recto", D.componer_recto(fp, clave, bg), "--", "0.35"),
         ("recto tratado como\npremultiplicado", np.clip(D.componer_premultiplicado(relleno, clave, bg), 0, 1), ":", "0.5")]
fig = plt.figure(figsize=(4.7, 3.3))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.15])
fila = 230
for i, (nombre, img, ls, gris) in enumerate(casos):
    ax = fig.add_subplot(gs[0, i])
    y = D.rgb_a_ycbcr709(img)[..., 0]
    ax.imshow(y[180:250, 40:110], cmap="gray", vmin=0, vmax=1, interpolation="nearest")
    ax.axhline(fila - 180, color="white", lw=0.5, ls=":")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(nombre, fontsize=7)
ax = fig.add_subplot(gs[1, :])
x = np.arange(40, 110)
for nombre, img, ls, gris in casos:
    y10 = lab.y10(img)[fila, 40:110]
    ax.plot(x, y10, ls=ls, color=gris, lw=1.1, label=nombre.replace("\n", " "))
ax.set_xlabel("Columna de la imagen (píxel)")
ax.set_ylabel("Y' (código de 10 bits)")
ax.set_ylim(0, 1023)
ax.legend(fontsize=6.5, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(pad=0.5)
salida = Path(__file__).parent / "png" / "22-clave.png"
fig.savefig(salida, dpi=300)
print(salida)
