"""Ejercicios paramétricos del capítulo 9 (Acústica de salas y diseño de estudios).

Uso: python ejercicios/cap09.py --alumno 12345678 [--soluciones]
     python ejercicios/cap09.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import acustica as A  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"l": 8.0, "w": 6.0, "h": 3.5, "alfa": 0.25},
    "p2": {"l": 5.6, "w": 4.2, "h": 2.7, "t60": 0.3},
    "p3": {"m": 12.5, "d_mm": 70, "f": 500},
}


def m(x: float, dec: int = 1) -> str:
    return con(x, "m", dec)


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"l": float(elegir(rng, (6.0, 7.0, 8.0, 9.0, 10.0))),
                "w": float(elegir(rng, (4.5, 5.0, 5.5, 6.0))),
                "h": float(elegir(rng, (2.8, 3.0, 3.5, 4.0))),
                "alfa": float(elegir(rng, (0.15, 0.2, 0.25, 0.3, 0.4)))}
    if eid == "p2":
        return {"l": float(elegir(rng, (4.2, 4.8, 5.0, 5.6, 6.0))),
                "w": float(elegir(rng, (3.3, 3.6, 4.0, 4.2))),
                "h": float(elegir(rng, (2.4, 2.5, 2.7, 3.0))),
                "t60": float(elegir(rng, (0.25, 0.3, 0.35, 0.4)))}
    if eid == "p3":
        return {"m": float(elegir(rng, (10.0, 12.5, 15.0, 20.0))),
                "d_mm": int(elegir(rng, (50, 70, 100, 150))),
                "f": int(elegir(rng, (250, 500, 1000)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una sala rectangular mide {m(d['l'])} × {m(d['w'])} × "
                f"{m(d['h'])} y todas sus superficies tienen un coeficiente "
                f"de absorción medio de {es(d['alfa'], 2)} a 500 Hz. "
                f"a) Calcula su volumen, su superficie y su área de "
                f"absorción. b) Calcula el tiempo de reverberación con "
                f"Sabine y con Eyring. c) ¿Qué diferencia relativa hay "
                f"entre las dos y cuál usarías?")
    if eid == "p2":
        return (f"Una sala de control mide {m(d['l'])} × {m(d['w'])} × "
                f"{m(d['h'])} y tiene un tiempo de reverberación de "
                f"{con(d['t60'], 's', 2)}. a) Calcula las frecuencias de "
                f"los tres primeros modos axiales de cada dimensión. "
                f"b) ¿Cuántos modos hay por debajo de 100 Hz y cuál es la "
                f"menor separación entre dos modos axiales? ¿Coincide alguno? "
                f"c) Calcula la frecuencia de Schroeder y di por debajo de "
                f"qué frecuencia mandan los modos.")
    if eid == "p3":
        return (f"Un tabique de placa de yeso tiene {con(d['m'], 'kg/m²', 1)}"
                f" por hoja. a) Con la ley de masa, calcula el aislamiento "
                f"en incidencia normal de una hoja a {d['f']} Hz y el de una"
                f" hoja doble de masa (dos placas pegadas). b) Con las dos "
                f"hojas separadas por una cámara de aire de {d['d_mm']} mm, "
                f"calcula la frecuencia de resonancia masa-aire-masa. "
                f"c) ¿Por qué la cámara mejora el aislamiento por encima de "
                f"esa frecuencia y lo empeora cerca de ella?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        v = d["l"] * d["w"] * d["h"]
        s = sum(A.caja(d["l"], d["w"], d["h"]).values())
        a = s * d["alfa"]
        ts, te = A.sabine(v, a), A.eyring(v, s, d["alfa"])
        return {"v": con(v, "m³", 1), "s": con(s, "m²", 1),
                "a": con(a, "m²", 1), "sabine": con(ts, "s", 2),
                "eyring": con(te, "s", 2),
                "dif": con(100 * (ts / te - 1), "%", 0)}
    if eid == "p2":
        dims = (d["l"], d["w"], d["h"])
        ax = [[n * A.C / (2 * x) for n in (1, 2, 3)] for x in dims]
        mods = A.modos(*dims, 100)
        axf = sorted(f for f, _, t in A.modos(*dims, 200)
                     if t == "axial")
        dif = [b - a for a, b in zip(axf, axf[1:])]
        coinc = sorted({round(b, 1) for a, b in zip(axf, axf[1:])
                        if b - a < 1.0})
        sep = min(x for x in dif if x >= 1.0)
        v = d["l"] * d["w"] * d["h"]
        r = {f"ax_{k}": "; ".join(con(f, "Hz", 1) for f in fs)
             for k, fs in zip("lwh", ax)}
        r.update({"n100": es(len(mods), 0), "sep": con(sep, "Hz", 1),
                  "coinc": ("; ".join(con(f, "Hz", 1) for f in coinc)
                            or "ninguna por debajo de 200 Hz"),
                  "fs": con(A.f_schroeder(d["t60"], v), "Hz", 0)})
        return r
    if eid == "p3":
        r1 = A.ley_de_masa(d["m"], d["f"])
        r2 = A.ley_de_masa(2 * d["m"], d["f"])
        dd = d["d_mm"] / 1000
        f0 = (1 / (2 * math.pi)) * math.sqrt(
            A.RHO * A.C ** 2 * (2 * d["m"]) / (d["m"] ** 2 * dd))
        return {"r1": con(r1, "dB", 1), "r2": con(r2, "dB", 1),
                "mas": con(r2 - r1, "dB", 1), "f0": con(f0, "Hz", 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap09-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
