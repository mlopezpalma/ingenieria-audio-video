"""Ejercicios paramétricos del capítulo 20 (Corrección de color).

Uso: python ejercicios/cap20.py --alumno 12345678 [--soluciones]
     python ejercicios/cap20.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av import etalonaje as G  # noqa: E402
from libro_av.formato import bytes_, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"rgb": (0.8, 0.6, 0.3)},
    "p2": {"rgb": (0.4, 0.5, 0.6), "pendiente": 1.2, "desplazamiento": -0.03, "potencia": 1.1, "sat": 0.8},
    "p3": {"n": 33},
    "p4": {"x": 0.5, "lift": 0.05, "gamma": 1.2, "gain": 1.1},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"rgb": tuple(float(elegir(rng, (0.1, 0.2, 0.3, 0.5, 0.6, 0.8, 0.9))) for _ in range(3))}
    if eid == "p2":
        return {"rgb": tuple(float(elegir(rng, (0.2, 0.3, 0.4, 0.5, 0.6, 0.7))) for _ in range(3)),
                "pendiente": float(elegir(rng, (0.9, 1.1, 1.2))),
                "desplazamiento": float(elegir(rng, (-0.03, -0.01, 0.02))),
                "potencia": float(elegir(rng, (0.9, 1.1, 1.2))), "sat": float(elegir(rng, (0.8, 1.2, 1.3)))}
    if eid == "p3":
        return {"n": int(elegir(rng, (17, 33, 49, 65)))}
    if eid == "p4":
        return {"x": float(elegir(rng, (0.2, 0.5, 0.8))), "lift": float(elegir(rng, (0.0, 0.05, 0.1))),
                "gamma": float(elegir(rng, (0.8, 1.2, 1.5))), "gain": float(elegir(rng, (0.9, 1.0, 1.1)))}
    raise KeyError(eid)


def _t(v, dec=2):
    return "(" + ", ".join(es(c, dec) for c in v) + ")"


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un píxel tiene R'G'B' = {_t(d['rgb'])} (de 0 a 1, BT.709). a) Calcula Y', Cb y Cr. "
                f"b) Pásalos a códigos de 10 bits de rango estrecho. c) ¿Dónde lo verías en el monitor de forma "
                f"de onda y en el vectorscopio (ángulo y distancia al centro)?")
    if eid == "p2":
        return (f"Se aplica a R'G'B' = {_t(d['rgb'])} un CDL con pendiente {es(d['pendiente'], 2)}, "
                f"desplazamiento {es(d['desplazamiento'], 2)} y potencia {es(d['potencia'], 2)} en los tres "
                f"canales, y saturación {es(d['sat'], 2)}. a) Calcula el resultado tras la pendiente, el "
                f"desplazamiento y la potencia. b) Calcula la luma BT.709 y el resultado tras la saturación. "
                f"c) ¿Ha cambiado la luma con la saturación? ¿Por qué?")
    if eid == "p3":
        return (f"Una LUT 3D tiene {d['n']} nodos por eje. a) ¿Cuántos nodos tiene y cuántas líneas de datos "
                f"su archivo .cube? b) ¿Cuánto ocupa en memoria con tres valores de 32 bits por nodo? c) ¿Cuántos "
                f"códigos de 10 bits hay entre dos nodos consecutivos?")
    if eid == "p4":
        return (f"Con la formulación de lift, gamma y gain de este capítulo, y = (gain · (x + lift · (1 − x))) "
                f"elevado a 1/γ, calcula la salida para x = {es(d['x'], 2)} con lift = {es(d['lift'], 2)}, "
                f"γ = {es(d['gamma'], 2)} y gain = {es(d['gain'], 2)}. a) ¿Qué salida dan el negro (x = 0) "
                f"y el blanco (x = 1)? b) ¿Y el valor x dado? c) ¿Qué control mueve sobre todo cada zona?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan en soluciones/20.md."""
    if eid == "p1":
        ycc = C.rgb_a_ycbcr(np.array(d["rgb"]))
        cod = C.a_codigos(ycc, 10)
        ang = math.degrees(math.atan2(ycc[2], ycc[1])) % 360
        return {"y": es(ycc[0], 4), "cb": es(ycc[1], 4), "cr": es(ycc[2], 4),
                "cod_y": es(cod[0], 0), "cod_cb": es(cod[1], 0), "cod_cr": es(cod[2], 0),
                "angulo": es(ang, 1) + "°", "radio": es(math.hypot(ycc[1], ycc[2]), 3)}
    if eid == "p2":
        x = np.array(d["rgb"])
        sop = np.clip(x * d["pendiente"] + d["desplazamiento"], 0, 1) ** d["potencia"]
        luma = float(sop @ G.LUMA_709)
        out = G.cdl(x, (d["pendiente"],) * 3, (d["desplazamiento"],) * 3, (d["potencia"],) * 3, d["sat"])
        return {"sop": _t(sop, 3), "luma": es(luma, 4), "salida": _t(out, 3),
                "luma_salida": es(float(out @ G.LUMA_709), 4)}
    if eid == "p3":
        n = d["n"]
        return {"nodos": es(n ** 3, 0), "lineas": es(n ** 3, 0), "bytes": bytes_(n ** 3 * 3 * 4, 1),
                "codigos": es(1023 / (n - 1), 1)}
    if eid == "p4":
        f = lambda v: float(G.lift_gamma_gain(v, d["lift"], d["gamma"], d["gain"]))  # noqa: E731
        return {"negro": es(f(0.0), 3), "blanco": es(f(1.0), 3), "x": es(f(d["x"]), 3)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap20-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
