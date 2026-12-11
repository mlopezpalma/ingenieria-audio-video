"""Laboratorio 5 — niveles HDR, metadatos y escalones de cuantificación.

Laboratorio virtual, solo con Python y libro_av.color:
  1. señal PQ y HLG (y código de 10 bits en rango estrecho) de unas
     luminancias de referencia, con el blanco de 203 cd/m² de BT.2408;
  2. una secuencia sintética de 48 cuadros, graduada en PQ (luz de
     pantalla en cd/m²), con un cielo, un objeto gris y un brillo
     especular que se mueve, más un destello en un cuadro; se calculan
     MaxCLL y MaxFALL (CTA-861.3-A) y cuántos píxeles pasan del blanco
     de referencia;
  3. el escalón entre códigos consecutivos de un gris, en ΔE ITP
     (BT.2124), con PQ de 10 y 12 bits y con una curva de potencia 2,4
     de 10 bits estirada hasta 1000 cd/m².
Escribe resultados/05_hdr.json (o 05_hdr_destello<N>.json).

Uso: python laboratorios/05_hdr.py [--destello 1500]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import color as C  # noqa: E402

REFERENCIAS = [0.1, 1, 10, 100, 203, 1000, 4000, 10000]   # cd/m²
BLANCO_REF = 203.0          # cd/m², UIT-R BT.2408 (fuentes verificadas)
ALTO, ANCHO, CUADROS = 90, 160, 48


def cod10(e):
    """Código de 10 bits en rango estrecho de una señal 0..1."""
    return int(round((219 * float(e) + 16) * 4))


def niveles():
    filas = []
    for L in REFERENCIAS:
        e_pq = float(C.pq_inversa(L))
        fila = {"cdm2": L, "pq": e_pq, "pq_cod": cod10(e_pq)}
        if L <= 1000:
            e_h = float(C.hlg_inversa_gris(L, 1000.0))
            fila.update({"hlg": e_h, "hlg_cod": cod10(e_h)})
        filas.append(fila)
    return filas


def secuencia(destello=1500.0, semilla=7):
    """Cuadros RGB en cd/m² (luz de pantalla, gama BT.2020)."""
    rng = np.random.default_rng(semilla)
    y = np.linspace(0, 1, ALTO)[:, None]
    x = np.linspace(0, 1, ANCHO)[None, :]
    cielo = 100 + 200 * (1 - y) * np.ones_like(x)        # 100 a 300
    for k in range(CUADROS):
        img = np.empty((ALTO, ANCHO, 3))
        img[..., 0] = 0.8 * cielo
        img[..., 1] = 0.9 * cielo
        img[..., 2] = cielo
        suelo = y[:, 0] > 0.6
        img[suelo] = 20.0                                # suelo oscuro
        img[40:70, 60:100] = BLANCO_REF * 0.5            # objeto gris
        cx = int(20 + 120 * k / (CUADROS - 1))           # brillo móvil
        img[20:24, cx:cx + 4] = (900.0, 950.0, 1000.0)
        img += rng.normal(0, 1.0, img.shape)             # ruido
        if k == 30:                          # destello en el cielo
            img[:36] = np.maximum(img[:36], destello)
        yield np.clip(img, 0, 10_000)


def metadatos(destello=1500.0):
    cll, fall = C.maxcll_maxfall(secuencia(destello))
    sobre = []
    for c in secuencia(destello):
        sobre.append(float(np.mean(np.max(c, axis=-1) > BLANCO_REF)))
    medias = [float(np.mean(np.max(c, axis=-1)))
              for c in secuencia(destello)]
    fall_sin = max(m for k, m in enumerate(medias) if k != 30)
    return {"maxcll": cll, "maxfall": fall,
            "maxfall_sin_destello": fall_sin,
            "fraccion_sobre_blanco_media": float(np.mean(sobre))}


def escalones():
    """ΔE ITP entre dos códigos consecutivos de un gris."""
    def ditp(l1, l2):
        a = C.rgb2020_a_ictcp(np.full(3, l1))
        b = C.rgb2020_a_ictcp(np.full(3, l2))
        return float(C.delta_e_itp(a, b))
    filas = []
    for L in (0.1, 1.0, 10.0, 100.0, 1000.0):
        f = {"cdm2": L}
        for bits in (10, 12):
            n = 2 ** bits - 1
            c = round(float(C.pq_inversa(L)) * n)
            f[f"pq{bits}"] = ditp(float(C.pq_eotf(c / n)),
                                  float(C.pq_eotf((c + 1) / n)))
        n = 1023
        c = round((L / 1000.0) ** (1 / 2.4) * n)
        f["gamma10_1000"] = ditp(1000 * (c / n) ** 2.4,
                                 1000 * ((c + 1) / n) ** 2.4)
        f["gamma10_rel"] = ((c + 1) / c) ** 2.4 - 1
        c = round(float(C.pq_inversa(L)) * 1023)
        f["pq10_rel"] = float(C.pq_eotf((c + 1) / 1023)
                              / C.pq_eotf(c / 1023)) - 1
        filas.append(f)
    return filas


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--destello", type=float, default=1500.0)
    a = ap.parse_args(argv)
    r = {"numpy": np.__version__, "destello_cdm2": a.destello,
         "metadatos": metadatos(a.destello)}
    if a.destello == 1500.0:
        r["niveles"] = niveles()
        r["escalones"] = escalones()
        nombre = "05_hdr.json"
    else:
        nombre = f"05_hdr_destello{a.destello:.0f}.json"
    (REPO / "resultados" / nombre).write_text(json.dumps(r, indent=1))
    print(json.dumps(r["metadatos"], indent=1))


if __name__ == "__main__":
    main()
