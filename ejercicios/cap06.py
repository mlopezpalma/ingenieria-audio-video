"""Ejercicios paramétricos del capítulo 6 (Micrófonos).

Uso: python ejercicios/cap06.py --alumno 12345678            # enunciados para ese estudiante
     python ejercicios/cap06.py --alumno 12345678 --soluciones   # y sus soluciones
     python ejercicios/cap06.py --libro --soluciones            # la versión impresa del libro
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import microfonos as M  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
NOMBRE = {v: k for k, v in M.PATRONES.items()}
LIBRO = {
    "p1": {"sens_mv_pa": 1.8, "spl": 88.0, "objetivo_dbu": 4.0},
    "p2": {"a": 0.366},
    "p3": {"frecs": [606.000, 606.500, 607.000, 608.200], "sep": 0.1},
    "p4": {"d1": 0.30, "d2": 0.90},
}


def mhz(f: float) -> str:
    return con(f, "MHz", 3)


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"sens_mv_pa": float(elegir(rng, (1.5, 1.8, 2.5, 8.0, 12.0, 20.0, 28.0))),
                "spl": float(elegir(rng, (74.0, 80.0, 88.0, 94.0, 100.0, 110.0))),
                "objetivo_dbu": float(elegir(rng, (0.0, 4.0)))}
    if eid == "p2":
        return {"a": float(elegir(rng, (0.7, 0.5, 0.366, 0.25, 0.0)))}
    if eid == "p3":
        base = float(elegir(rng, (470.0, 518.0, 606.0, 654.0)))
        pasos = sorted(rng.choice(np.arange(0, 241), 4, replace=False))
        return {"frecs": [round(base + 0.025 * int(p), 3) for p in pasos], "sep": 0.1}
    if eid == "p4":
        d1 = float(elegir(rng, (0.15, 0.2, 0.3, 0.4)))
        return {"d1": d1, "d2": round(d1 * float(elegir(rng, (1.5, 2.0, 3.0, 4.0))), 2)}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un micrófono tiene una sensibilidad de {es(d['sens_mv_pa'], 1)} mV/Pa. Una voz le llega con "
                f"{es(d['spl'], 0)} dB SPL. a) ¿Qué presión eficaz es, en Pa? b) ¿Qué tensión da el micrófono, en mV, "
                f"dBV y dBu? c) ¿Cuánta ganancia necesita el preamplificador para dejar la señal a "
                f"{es(d['objetivo_dbu'], 0)} dBu? d) Expresa la sensibilidad en dB respecto a 1 V/Pa.")
    if eid == "p2":
        return (f"Un micrófono tiene un diagrama de primer orden P(θ) = a + (1 − a)·cos θ con a = "
                f"{es(d['a'], 3)}. a) ¿Cuánto atenúa, en dB, a 90° y a 180°? b) ¿En qué ángulo tiene su nulo, si "
                f"lo tiene? c) Calcula su índice de directividad y su factor de distancia frente a un "
                f"omnidireccional.")
    if eid == "p3":
        fs = ", ".join(mhz(f) for f in d["frecs"])
        return (f"Un equipo de cuatro micrófonos inalámbricos usa las portadoras {fs}. a) Calcula los productos de "
                f"intermodulación de tercer orden. b) ¿Cuáles caen a menos de {es(1000 * d['sep'], 0)} kHz de una "
                f"portadora? c) ¿Qué portadora cambiarías primero?")
    if eid == "p4":
        return (f"Dos micrófonos omnidireccionales captan a la misma persona, a {es(d['d1'], 2)} m y "
                f"{es(d['d2'], 2)} m, y se suman en la mesa con la misma ganancia. a) ¿Qué retardo hay entre las "
                f"dos señales? b) ¿En qué frecuencias caen los tres primeros mínimos del filtro en peine? c) ¿Qué "
                f"diferencia de nivel hay entre las dos señales y cuánto se hunden los mínimos? Supón campo libre "
                f"y c = 343 m/s.")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan también en soluciones/06.md."""
    if eid == "p1":
        p = M.spl_a_pa(d["spl"])
        v = M.tension_salida(d["sens_mv_pa"], d["spl"])
        return {"pa": con(p, "Pa", 3), "mv": con(1000 * v, "mV", 2), "dbv": con(M.dbv(v), "dBV", 1),
                "dbu": con(M.dbu(v), "dBu", 1), "ganancia": con(d["objetivo_dbu"] - M.dbu(v), "dB", 1),
                "sens_db": con(M.sensibilidad_db(d["sens_mv_pa"]), "dB", 1)}
    if eid == "p2":
        a = d["a"]
        nulo = M.angulo_nulo(a)
        return {"a90": "nulo" if nulo == 90 else con(float(M.polar_db(90, a, -99)), "dB", 1),
                "a180": ("nulo" if nulo == 180 else con(float(M.polar_db(180, a, -99)), "dB", 1)),
                "nulo": "no tiene" if nulo is None else es(nulo, 0) + "°",
                "di": con(M.indice_directividad(a), "dB", 1), "dist": es(M.factor_distancia(a), 2)}
    if eid == "p3":
        ims = M.intermodulacion(d["frecs"])
        malos = M.conflictos(d["frecs"], d["sep"])
        # la que, al quitarla, deja menos conflictos entre las demás
        peor = None
        if malos:
            peor = min(d["frecs"], key=lambda f: (
                len(M.conflictos([x for x in d["frecs"] if x != f], d["sep"])), -f))
        return {"n_productos": es(len(ims), 0),
                "productos": "; ".join(mhz(v) for v, _ in ims),
                "conflictos": ("ninguno" if not malos else
                               "; ".join(f"{mhz(v)} ({o}) "
                                         + ("cae encima de" if abs(v - x) < 1e-9 else "junto a")
                                         + f" {mhz(x)}" for x, v, o in malos)),
                "cambiar": "ninguna" if peor is None else mhz(peor)}
    if eid == "p4":
        dt = abs(d["d2"] - d["d1"]) / M.C_AIRE
        n = M.peine_notches(d["d1"], d["d2"], 3)
        dif = M.diferencia_nivel_distancias(d["d1"], d["d2"])
        mx, mn = M.peine_profundidad(dif)
        return {"dt": con(1000 * dt, "ms", 2), "n1": con(n[0], "Hz", 0), "n2": con(n[1], "Hz", 0),
                "n3": con(n[2], "Hz", 0), "dif": con(dif, "dB", 1), "max": con(mx, "dB", 1),
                "min": con(mn, "dB", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap06-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
