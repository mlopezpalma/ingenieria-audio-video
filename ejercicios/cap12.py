"""Ejercicios paramétricos del capítulo 12 (Sonoridad y medida).

Uso: python ejercicios/cap12.py --alumno 12345678 [--soluciones]
     python ejercicios/cap12.py --libro --soluciones

Las piezas de los ejercicios 12.5 y 12.8 son tramos de tono estéreo de
1 kHz: cada bloque de medida de un tramo tiene la sonoridad del tramo,
así que las puertas de BS.1770 y los percentiles de EBU Tech 3342 se
calculan con las duraciones, sin generar audio (salvo los bordes entre
tramos, que cambian la cifra en centésimas).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"i": -30.5, "tp": -6.0, "objetivo": -23.0},
    "p2": {"tramos": [(-50.0, 20), (-30.0, 30), (-20.0, 30)]},
    "p3": {"programa": -23.4, "anuncio": -22.9, "max_s": -17.2,
           "tp": -1.4},
}


def lufs(x: float, dec: int = 1) -> str:
    return con(x, "LUFS", dec)


def lu(x: float, dec: int = 1) -> str:
    return con(x, "LU", dec)


def _p(l):
    return 10 ** ((np.asarray(l, float) + 0.691) / 10)


def _l(p):
    return -0.691 + 10 * math.log10(p)


def integrada_tramos(tramos) -> tuple[float, float]:
    """(con puertas, sin puertas) para tramos [(nivel LUFS, s), …]."""
    niv = np.array([n for n, _ in tramos])
    dur = np.array([d for _, d in tramos], float)
    sin = _l(np.sum(dur * _p(niv)) / dur.sum())
    m = niv > -70
    rel = _l(np.sum(dur[m] * _p(niv[m])) / dur[m].sum()) - 10
    m &= niv > rel
    return _l(np.sum(dur[m] * _p(niv[m])) / dur[m].sum()), sin


def lra_tramos(tramos) -> float:
    """LRA de Tech 3342 con valores a corto plazo cada 0,1 s."""
    s = np.concatenate([np.full(int(d * 10), n) for n, d in tramos])
    s = s[s > -70]
    s = s[s > _l(np.mean(_p(s))) - 20]
    return float(np.percentile(s, 95) - np.percentile(s, 10))


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"i": float(elegir(rng, (-30.5, -27.2, -19.8, -16.4,
                                         -12.1, -9.6))),
                "tp": float(elegir(rng, (-6.0, -3.2, -1.5, -0.8, 0.4))),
                "objetivo": float(elegir(rng, (-23.0, -16.0, -14.0)))}
    if eid == "p2":
        a = float(elegir(rng, (-75.0, -55.0, -45.0, -40.0)))
        b = float(elegir(rng, (-35.0, -30.0, -28.0)))
        c = float(elegir(rng, (-23.0, -20.0, -18.0)))
        return {"tramos": [(a, int(elegir(rng, (10, 20, 40)))),
                           (b, int(elegir(rng, (20, 30, 40)))),
                           (c, int(elegir(rng, (10, 30, 50))))]}
    if eid == "p3":
        p = float(elegir(rng, (-23.8, -23.4, -23.0, -22.6)))
        return {"programa": p,
                "anuncio": round(p + float(elegir(rng, (-0.8, -0.3,
                                                        0.3, 0.6))), 1),
                "max_s": float(elegir(rng, (-19.5, -18.4, -17.2))),
                "tp": float(elegir(rng, (-2.0, -1.4, -0.6)))}
    raise KeyError(eid)


def _tramos(t) -> str:
    return "; ".join(f"{d} s a {lufs(n)}" for n, d in t)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una pieza mide {lufs(d['i'])} de sonoridad integrada y "
                f"{con(d['tp'], 'dBTP', 1)} de pico verdadero. Hay que "
                f"entregarla a {lufs(d['objetivo'])} con el pico "
                f"verdadero por debajo de −1 dBTP. a) ¿Qué ganancia hay "
                f"que aplicar? b) ¿Qué pico verdadero tendría después de "
                f"aplicarla? c) ¿Hace falta un limitador? ¿Cuántos "
                f"decibelios tendría que reducir el pico?")
    if eid == "p2":
        return (f"Un programa se compone de tres tramos de tono estéreo de "
                f"sonoridad constante: {_tramos(d['tramos'])}. a) Calcula "
                f"la sonoridad integrada con las puertas de BS.1770. "
                f"b) Calcula la media de energía sin puertas. c) ¿Qué "
                f"tramos quedan fuera de cada puerta y por qué?")
    if eid == "p3":
        return (f"En una emisión de TDT, el programa anterior a la pausa "
                f"mide {lufs(d['programa'])}. Un anuncio mide "
                f"{lufs(d['anuncio'])} de sonoridad integrada, "
                f"{lufs(d['max_s'])} de máximo a corto plazo y "
                f"{con(d['tp'], 'dBTP', 1)} de pico verdadero. a) ¿Cumple "
                f"EBU R 128 s1 (con la tolerancia de medida)? b) ¿Cumple "
                f"el artículo 121.4 de la Ley 13/2022 según los criterios "
                f"de la CNMC? c) ¿Qué corrección propones?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        g = d["objetivo"] - d["i"]
        tp = d["tp"] + g
        return {"ganancia": con(g, "dB", 1),
                "tp": con(tp, "dBTP", 1),
                "limitador": "sí" if tp > -1.0 else "no",
                "reducir": con(max(0.0, tp + 1.0), "dB", 1)}
    if eid == "p2":
        ig, sin = integrada_tramos(d["tramos"])
        niv = [n for n, _ in d["tramos"]]
        dur = [t for _, t in d["tramos"]]
        m = [n for n in niv if n > -70]
        rel = _l(sum(t * _p(n) for n, t in d["tramos"] if n > -70)
                 / sum(t for n, t in d["tramos"] if n > -70)) - 10
        fuera_abs = [lufs(n) for n in niv if n <= -70]
        fuera_rel = [lufs(n) for n in m if n <= rel]
        return {"i": lufs(ig), "sin": lufs(sin), "rel": lufs(rel),
                "fuera_abs": "; ".join(fuera_abs) or "ninguno",
                "fuera_rel": "; ".join(fuera_rel) or "ninguno",
                "dur": es(sum(dur), 0)}
    if eid == "p3":
        i_ok = abs(d["anuncio"] + 23.0) <= 0.2
        s_ok = d["max_s"] <= -18.0 + 0.2
        tp_ok = d["tp"] <= -1.0
        ley = d["anuncio"] <= d["programa"]
        return {"dif_i": lu(d["anuncio"] + 23.0), "i_ok": "sí" if i_ok
                else "no", "s_ok": "sí" if s_ok else "no",
                "tp_ok": "sí" if tp_ok else "no",
                "ley": "sí" if ley else "no",
                "dif_prog": lu(d["anuncio"] - d["programa"]),
                "exceso_s": lu(max(0.0, d["max_s"] + 18.0))}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap12-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
