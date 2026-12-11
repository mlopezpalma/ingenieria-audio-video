"""Ejercicios paramétricos del capítulo 19 (Postproducción de sonido).

Uso: python ejercicios/cap19.py --alumno 12345678 [--soluciones]
     python ejercicios/cap19.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import postsonido as P  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"d": -26.0, "m": -29.0, "e": -31.0},
    "p2": {"i": -27.0, "tp": -2.0},
    "p3": {"t": 0.5},
    "p4": {"l": -24.0, "c": -20.0, "ls": -27.0},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {k: float(elegir(rng, (-34.0, -32.0, -30.0, -29.0, -28.0, -26.0, -25.0)))
                for k in ("d", "m", "e")}
    if eid == "p2":
        return {"i": float(elegir(rng, (-31.0, -29.5, -27.0, -25.0, -20.0, -18.5, -16.0))),
                "tp": float(elegir(rng, (-6.0, -4.0, -2.0, -1.5, -0.5)))}
    if eid == "p3":
        return {"t": float(elegir(rng, (0.25, 0.5, 0.75)))}
    if eid == "p4":
        return {k: float(elegir(rng, (-30.0, -27.0, -24.0, -22.0, -20.0, -18.0)))
                for k in ("l", "c", "ls")}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Los stems de un programa miden, por separado, {es(d['d'], 1)} LUFS (diálogo), "
                f"{es(d['m'], 1)} LUFS (música) y {es(d['e'], 1)} LUFS (efectos). Supón que son "
                f"incoherentes entre sí. a) ¿Qué sonoridad tendrá la mezcla? b) ¿Y la versión M&E (música "
                f"y efectos)? c) Si el diálogo se duplicara por error en dos pistas idénticas, ¿cuánto "
                f"subiría su nivel?")
    if eid == "p2":
        return (f"Una mezcla mide {es(d['i'], 1)} LUFS de sonoridad integrada y {es(d['tp'], 1)} dBTP de "
                f"pico verdadero. a) ¿Qué ganancia la lleva a −23 LUFS (EBU R 128) y qué pico verdadero "
                f"queda? ¿Hace falta un limitador para cumplir −1 dBTP? b) Repite para −18 LUFS, la "
                f"recomendación de AES TD1008 para programas de habla en streaming. c) ¿Por qué no "
                f"basta con subir la ganancia hasta que el pico llegue a −1 dBTP?")
    if eid == "p3":
        return (f"En un fundido cruzado entre dos señales del mismo nivel, en el instante t = "
                f"{es(d['t'], 2)} (de 0 a 1): a) ¿cuánto vale la suma, en dB, con un fundido de "
                f"amplitud constante (lineal) si las señales son coherentes (la misma toma) y si son "
                f"incoherentes? b) ¿Y con uno de potencia constante (seno y coseno)? c) ¿Qué ley usarías "
                f"para unir dos tomas de room tone distintas y cuál para un corte dentro de la misma toma?")
    if eid == "p4":
        return (f"En una mezcla 5.1 suenan a la vez, incoherentes entre sí, el canal L a "
                f"{es(d['l'], 1)} dBFS eficaces, el central a {es(d['c'], 1)} dBFS y el envolvente "
                f"izquierdo a {es(d['ls'], 1)} dBFS; el resto está en silencio. a) ¿Qué nivel tiene Lo en "
                f"la mezcla descendente de BS.775 (central y envolventes a −3 dB)? b) ¿Y Ro? c) ¿Qué "
                f"pasaría con un diálogo que estuviera a la vez en L, C y R (coherente)?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan en soluciones/19.md."""
    if eid == "p1":
        return {"mezcla": con(P.suma_niveles([d["d"], d["m"], d["e"]]), "LUFS", 1),
                "me": con(P.suma_niveles([d["m"], d["e"]]), "LUFS", 1),
                "doble": con(20 * math.log10(2), "dB", 1)}
    if eid == "p2":
        g23, g18 = -23 - d["i"], -18 - d["i"]
        return {"g23": con(g23, "dB", 1), "tp23": con(d["tp"] + g23, "dBTP", 1),
                "lim23": "sí" if d["tp"] + g23 > -1 else "no",
                "g18": con(g18, "dB", 1), "tp18": con(d["tp"] + g18, "dBTP", 1),
                "lim18": "sí" if d["tp"] + g18 > -1 else "no"}
    if eid == "p3":
        t = d["t"]
        return {"amp_coh": con(P.nivel_fundido(t, "amplitud", True), "dB", 2),
                "amp_inc": con(P.nivel_fundido(t, "amplitud", False), "dB", 2),
                "pot_coh": con(P.nivel_fundido(t, "potencia", True), "dB", 2),
                "pot_inc": con(P.nivel_fundido(t, "potencia", False), "dB", 2)}
    if eid == "p4":
        k = -3.0
        lo = P.suma_niveles([d["l"], d["c"] + k, d["ls"] + k])
        ro = P.suma_niveles([d["c"] + k])
        return {"lo": con(lo, "dBFS", 1), "ro": con(ro, "dBFS", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap19-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
