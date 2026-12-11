"""Ejercicios paramétricos del capítulo 2 (Acústica y psicoacústica).

Uso: python ejercicios/cap02.py --alumno 12345678 [--soluciones]
     python ejercicios/cap02.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import psicoacustica as A  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"p_pa": 0.2, "l1": 88.0, "l2": 85.0, "r1": 2.0, "r2": 8.0},
    "p2": {"azimut": 45, "radio_cm": 8.75, "t_c": 20.0},
    "p3": {"f_masc": 1000, "l_masc": 70.0, "f_sonda": 1300,
           "l_sonda": 45.0},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"p_pa": float(elegir(rng, (0.02, 0.05, 0.1, 0.2, 0.5,
                                            1.0, 2.0))),
                "l1": float(rng.integers(75, 96)),
                "l2": float(rng.integers(70, 96)),
                "r1": float(elegir(rng, (1.0, 2.0, 3.0))),
                "r2": float(elegir(rng, (6.0, 8.0, 12.0, 16.0, 20.0)))}
    if eid == "p2":
        return {"azimut": int(elegir(rng, (10, 20, 30, 45, 60, 75, 90))),
                "radio_cm": float(elegir(rng, (7.5, 8.0, 8.75, 9.5))),
                "t_c": float(elegir(rng, (0.0, 10.0, 20.0, 30.0)))}
    if eid == "p3":
        fm = int(elegir(rng, (500, 1000, 2000)))
        return {"f_masc": fm, "l_masc": float(elegir(rng, (50, 60, 70,
                                                           80))),
                "f_sonda": int(fm * elegir(rng, (0.7, 0.85, 1.15, 1.3,
                                                 1.5, 2.0))),
                "l_sonda": float(rng.integers(20, 56))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un sonómetro mide una presión eficaz de "
                f"{con(d['p_pa'], 'Pa', 2)}. a) ¿Qué nivel de presión "
                f"sonora es? b) Dos fuentes incoherentes dan, por "
                f"separado, {es(d['l1'], 0)} y {es(d['l2'], 0)} dB SPL en "
                f"el mismo punto. ¿Cuál es el nivel con las dos? c) La "
                f"primera fuente, que da {es(d['l1'], 0)} dB SPL a "
                f"{con(d['r1'], 'm', 0)}, es puntual y está en campo "
                f"libre. ¿Qué nivel da a {con(d['r2'], 'm', 0)}?")
    if eid == "p2":
        return (f"Modela la cabeza como una esfera de radio "
                f"{con(d['radio_cm'], 'cm', 2)} en aire a "
                f"{con(d['t_c'], '°C', 0)}. a) Calcula la velocidad del "
                f"sonido. b) Calcula la diferencia interaural de tiempo "
                f"de una fuente lejana a {d['azimut']}° del frente. "
                f"c) ¿Por encima de qué frecuencia es ambigua la fase "
                f"interaural para una fuente a 90°?")
    if eid == "p3":
        return (f"Un tono de {d['f_masc']} Hz a {es(d['l_masc'], 0)} dB "
                f"SPL suena a la vez que una sonda de {d['f_sonda']} Hz "
                f"a {es(d['l_sonda'], 0)} dB SPL. Usa el modelo de "
                f"enmascaramiento del capítulo (desfase de 10 dB). "
                f"a) ¿Cuántos Bark separan los dos tonos? b) ¿Cuál es el "
                f"umbral enmascarado de la sonda? c) ¿Se oye la sonda? "
                f"¿Con qué margen?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; las claves se usan en soluciones/02.md."""
    if eid == "p1":
        suma = A.suma_incoherente(d["l1"], d["l2"])
        lejos = A.nivel_a_distancia(d["l1"], d["r1"], d["r2"])
        return {"spl": con(float(A.nivel_spl(d["p_pa"])), "dB SPL", 1),
                "suma": con(float(suma), "dB SPL", 1),
                "sube": con(float(suma - max(d["l1"], d["l2"])), "dB", 1),
                "lejos": con(float(lejos), "dB SPL", 1)}
    if eid == "p2":
        c = A.velocidad_sonido(d["t_c"])
        a = d["radio_cm"] / 100
        itd = A.itd_esfera(math.radians(d["azimut"]), a, d["t_c"])
        return {"c": con(float(c), "m/s", 1),
                "itd": con(1e6 * float(itd), "µs", 0),
                "f_ambig": con(A.frecuencia_ambiguedad_itd(a, d["t_c"]),
                               "Hz", 0)}
    if eid == "p3":
        dz = A.bark(d["f_sonda"]) - A.bark(d["f_masc"])
        u = float(A.umbral_enmascarado(d["f_sonda"], d["f_masc"],
                                       d["l_masc"]))
        m = d["l_sonda"] - u
        return {"dz": con(float(dz), "Bark", 2), "umbral": con(u, "dB SPL", 1),
                "margen": con(m, "dB", 1),
                "oye": "sí" if m > 0 else "no"}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno,
                                                         f"cap02-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
