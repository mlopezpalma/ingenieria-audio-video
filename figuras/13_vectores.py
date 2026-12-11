"""Figura 13.2 — módulo del vector de energía rE frente al acimut de
la fuente con VBAP (0+5+0 y 4+7+0) y ambisonics en un anillo de 8
altavoces (laboratorio 13, libro_av.inmersivo).
Salida: png/13-vectores.png (300 ppp, 4,7 in, grises).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "laboratorios"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LAB = __import__("13_espacial")  # noqa: E402

plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(4.7, 3.0))
curvas = (("vbap_050", "VBAP en 0+5+0", "0", "-"),
          ("vbap_470", "VBAP en 4+7+0 (capa media)", "0.45", "-"),
          ("foa_maxre_8", "ambisonics orden 1 (max-rE), 8 altavoces",
           "0", ":"),
          ("hoa3_maxre_8", "ambisonics orden 3 (max-rE), 8 altavoces",
           "0.45", "--"))
for k, et, c, ls in curvas:
    alt, m, o, mr = LAB.METODOS[k]
    f = LAB.barrido(alt, m, o, mr)
    az = [((x["az"] + 180) % 360) - 180 for x in f]
    orden = sorted(range(len(az)), key=lambda i: az[i])
    ax.plot([az[i] for i in orden], [f[i]["re"] for i in orden],
            color=c, ls=ls, lw=1.1, label=et)
ax.set_xlim(-180, 180)
ax.set_xticks(range(-180, 181, 60))
ax.set_ylim(0, 1.05)
ax.set_xlabel("Acimut de la fuente (grados; 0 delante, +90 a la izquierda)")
ax.set_ylabel("|rE| (1 = fuente puntual)")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.legend(fontsize=7, frameon=False, loc="lower center", ncol=1,
          bbox_to_anchor=(0.5, 1.0))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
salida = Path(__file__).parent / "png" / "13-vectores.png"
fig.savefig(salida, dpi=300)
print(salida)
