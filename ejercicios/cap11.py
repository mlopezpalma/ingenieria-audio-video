"""Ejercicios paramétricos del capítulo 11 (Procesado de audio).

Uso: python ejercicios/cap11.py --alumno 12345678 [--soluciones]
     python ejercicios/cap11.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import dinamica as D  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"umbral": -18.0, "ratio": 3.0, "entrada": -6.0, "rodilla": 6.0},
    "p2": {"tau_ms": 10.0, "fs": 48_000},
    "p3": {"retardo_ms": 37.1, "t60": 2.0},
}


def dbfs(x: float, dec: int = 1) -> str:
    return con(x, "dBFS", dec)


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"umbral": float(elegir(rng, (-30.0, -24.0, -18.0, -12.0))),
                "ratio": float(elegir(rng, (2.0, 3.0, 4.0, 6.0, 10.0))),
                "entrada": float(elegir(rng, (-10.0, -6.0, -3.0, 0.0))),
                "rodilla": float(elegir(rng, (0.0, 4.0, 6.0, 10.0)))}
    if eid == "p2":
        return {"tau_ms": float(elegir(rng, (0.5, 1.0, 5.0, 10.0, 50.0,
                                             200.0))),
                "fs": int(elegir(rng, (44_100, 48_000, 96_000)))}
    if eid == "p3":
        return {"retardo_ms": float(elegir(rng, (29.7, 33.3, 37.1, 41.1,
                                                 43.7))),
                "t60": float(elegir(rng, (0.8, 1.2, 2.0, 3.0)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un compresor tiene el umbral en {dbfs(d['umbral'], 0)}, "
                f"una relación de {es(d['ratio'], 0)}:1 y una rodilla de "
                f"{con(d['rodilla'], 'dB', 0)}. a) ¿A qué nivel sale un "
                f"tono estable de {dbfs(d['entrada'], 0)} y cuánta "
                f"reducción de ganancia sufre? b) ¿Qué ganancia de "
                f"compensación devuelve ese tono a su nivel de entrada? "
                f"c) ¿Y a qué nivel sale un tono justo en el umbral?")
    if eid == "p2":
        return (f"El detector de un compresor es un filtro de un polo con "
                f"una constante de tiempo de {con(d['tau_ms'], 'ms', 1)} a "
                f"{con(d['fs'] / 1000, 'kHz', 1)}. a) Calcula su "
                f"coeficiente a = exp(−1/(τ fₛ)). b) ¿Cuántas muestras "
                f"tarda en recorrer el 63 % y el 90 % de un salto? "
                f"c) ¿Cuánto tiempo es eso?")
    if eid == "p3":
        return (f"Un peine realimentado de un reverberador de Schroeder "
                f"tiene un retardo de {con(d['retardo_ms'], 'ms', 1)} y debe "
                f"dar un T60 de {con(d['t60'], 's', 1)}. a) Calcula su "
                f"ganancia de realimentación. b) ¿Cuántos ecos por "
                f"segundo produce y cuánto cae cada eco? c) ¿Cuántos "
                f"picos tiene su respuesta en frecuencia entre 0 y 1 kHz?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        y = float(D.curva_estatica(d["entrada"], d["umbral"], d["ratio"],
                                   d["rodilla"]))
        yu = float(D.curva_estatica(d["umbral"], d["umbral"], d["ratio"],
                                    d["rodilla"]))
        return {"salida": dbfs(y), "gr": con(d["entrada"] - y, "dB", 1),
                "compensa": con(d["entrada"] - y, "dB", 1),
                "en_umbral": dbfs(yu)}
    if eid == "p2":
        a = D.coef(d["tau_ms"] / 1000, d["fs"])
        n63 = d["tau_ms"] / 1000 * d["fs"]
        n90 = n63 * math.log(10)
        return {"a": es(a, 6), "n63": es(n63, 0), "n90": es(n90, 0),
                "t63": con(d["tau_ms"], "ms", 1),
                "t90": con(d["tau_ms"] * math.log(10), "ms", 1)}
    if eid == "p3":
        g = D.g_peine(d["retardo_ms"] / 1000, d["t60"])
        return {"g": es(g, 3), "ecos": es(1000 / d["retardo_ms"], 1),
                "caida": con(-20 * math.log10(g), "dB", 2),
                "picos": es(math.floor(1000 * d["retardo_ms"] / 1000), 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap11-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
