"""Laboratorio 8 — el color de cinco fuentes y la ley del cuadrado.

Parte A (colorimetría). Calcula, para cinco espectros, las
coordenadas (x, y), la temperatura de color correlacionada (por
McCamy y por búsqueda en el locus de Planck), la Duv, la eficacia
luminosa de la radiación y un indicador didáctico de reproducción
del color: cuánto se desplaza en (u, v) de 1960 el color de tres
muestras sintéticas respecto al que tienen con un cuerpo negro de
la misma CCT, tras igualar el blanco (ganancia por canal en XYZ).
No es el Ra de CIE 13.3 ni el Rf de CIE 224: solo enseña la idea.
Los espectros de los LED y las muestras son modelos sintéticos.

Parte B (fotometría). Ajusta la ley del inverso del cuadrado a unas
medidas de iluminancia frente a la distancia. Sin luxómetro, las
genera: una luminaria supuesta de 800 cd, 25 lx de luz ambiente,
un 2 % de error y lecturas redondeadas a 1 lx, con semilla fija.
Con medidas reales: --csv ARCHIVO con columnas distancia_m,lux.

Uso: python laboratorios/08_luz.py [--csv ARCHIVO]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from libro_av import fotometria as F  # noqa: E402

L = F.LAMBDA
SEMILLA = 2


def muestras() -> dict[str, np.ndarray]:
    """Reflectancias sintéticas (no son las de ninguna carta)."""
    sig = lambda c, w: 1 / (1 + np.exp(-(L - c) / w))  # noqa: E731
    return {"rojo": 0.05 + 0.6 * sig(600, 15),
            "piel": 0.15 + 0.35 * sig(580, 25),
            "verde": 0.05 + 0.45 * F.gaussiana(L, 530, 80)}


def led_rgb_igualado(t_k: float) -> np.ndarray:
    """LED de tres colores con pesos que dan el mismo (x, y) que un
    cuerpo negro de t_k: sistema lineal de 3 × 3 en XYZ."""
    bandas = [F.gaussiana(L, 630, 20), F.gaussiana(L, 530, 30),
              F.gaussiana(L, 460, 20)]
    m = np.array([F.xyz(b) for b in bandas]).T
    obj = np.array(F.xyz(F.planck(L, t_k)))
    pesos = np.linalg.solve(m, obj / obj[1])
    return sum(p * b for p, b in zip(pesos, bandas))


def fuentes() -> dict[str, np.ndarray]:
    return {
        "tungsteno_3200": F.planck(L, 3200),
        "luz_dia_5600": F.planck(L, 5600),
        "led_calido": F.gaussiana(L, 455, 20)
        + 1.3 * F.gaussiana(L, 590, 120),
        "led_frio": F.gaussiana(L, 455, 20)
        + 0.6 * F.gaussiana(L, 570, 140),
        "led_rgb": led_rgb_igualado(5600),
    }


def desplazamiento(fuente, referencia, r) -> float:
    """Δ(u, v) de 1960 de una muestra entre dos fuentes, tras
    igualar el blanco de la de prueba al de la referencia."""
    wf, wr = np.array(F.xyz(fuente)), np.array(F.xyz(referencia))
    xf = np.array(F.xyz(fuente * r)) * wr / wf
    xr = np.array(F.xyz(referencia * r))
    uf = F.uv_1960(xf[0] / xf.sum(), xf[1] / xf.sum())
    ur = F.uv_1960(xr[0] / xr.sum(), xr[1] / xr.sum())
    return float(np.hypot(uf[0] - ur[0], uf[1] - ur[1]))


def parte_a() -> dict:
    out = {}
    for nombre, s in fuentes().items():
        x, y = F.cromaticidad(s)
        t, duv = F.cct_duv(x, y)
        ref = F.planck(L, t)
        out[nombre] = {
            "x": round(x, 4), "y": round(y, 4),
            "cct_mccamy_k": round(F.cct_mccamy(x, y), 0),
            "cct_k": round(t, 0), "duv": round(duv, 4),
            "ler_lm_w": round(F.eficacia_radiacion(s), 1),
            "duv_muestras": {k: round(desplazamiento(s, ref, r), 4)
                             for k, r in muestras().items()}}
    return out


def ley_cuadrado(d, i_cd, e0):
    return i_cd / d ** 2 + e0


def parte_b(d=None, e=None, ambiente: float = 25.0) -> dict:
    if d is None:
        rng = np.random.default_rng(SEMILLA)
        d = np.arange(1.0, 6.01, 0.5)
        e = ley_cuadrado(d, 800.0, ambiente)
        e = np.round(e * (1 + 0.02 * rng.standard_normal(d.size)))
        fuente = f"virtual: 800 cd, {ambiente:g} lx de ambiente, 2 %"
    else:
        fuente = "medidas del usuario"
    pend, corte = np.polyfit(np.log10(d), np.log10(e), 1)
    # error relativo (un luxómetro da un % de la lectura): pesos 1/E
    (i_cd, e0), cov = curve_fit(ley_cuadrado, d, e, p0=(500, 0),
                                sigma=e)
    err = np.sqrt(np.diag(cov))
    return {"fuente": fuente, "distancias_m": d.tolist(),
            "lux": [float(v) for v in e],
            "exponente_loglog": round(float(pend), 3),
            "i_ajuste_cd": round(float(i_cd), 1),
            "i_error_cd": round(float(err[0]), 1),
            "ambiente_ajuste_lx": round(float(e0), 1),
            "ambiente_error_lx": round(float(err[1]), 1),
            "i_sin_ambiente_cd": round(float(np.mean(e * d ** 2)), 1)}


def ejecutar(csv: Path | None = None) -> dict:
    r = {"numpy": np.__version__, "parte_a": parte_a()}
    if csv is None:
        r["parte_b"] = parte_b()
        # ejercicio 7: la misma medida a oscuras
        r["parte_b_sin_ambiente"] = parte_b(ambiente=0.0)
    else:
        datos = np.loadtxt(csv, delimiter=",", skiprows=1)
        r["parte_b"] = parte_b(datos[:, 0], datos[:, 1])
    return r


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path)
    a = ap.parse_args(argv)
    r = ejecutar(a.csv)
    nombre = "08_luz.json" if a.csv is None else "08_luz_real.json"
    salida = REPO / "resultados" / nombre
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(salida)


if __name__ == "__main__":
    main()
