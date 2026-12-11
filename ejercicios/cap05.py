"""Ejercicios paramétricos del capítulo 5 (HDR y gama amplia).

Uso: python ejercicios/cap05.py --alumno 12345678 [--soluciones]
     python ejercicios/cap05.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"cdm2": 1000.0},
    "p2": {"senal": 0.75, "lw": 2000.0},
    "p3": {"cuadros": [(420.0, 95.0), (1180.0, 160.0), (760.0, 310.0),
                       (300.0, 120.0)], "tv": 600.0},
}


def cod(e: float, bits: int) -> int:
    return int(round((219 * e + 16) * 2 ** (bits - 8)))


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"cdm2": float(elegir(rng, (0.05, 0.5, 5.0, 50.0, 203.0,
                                           500.0, 1000.0, 2000.0)))}
    if eid == "p2":
        return {"senal": float(elegir(rng, (0.5, 0.6, 0.75, 0.9, 1.0))),
                "lw": float(elegir(rng, (400.0, 600.0, 1000.0, 1500.0,
                                         2000.0)))}
    if eid == "p3":
        cs = [(float(rng.integers(200, 4001)), float(rng.integers(40, 401)))
              for _ in range(4)]
        return {"cuadros": cs, "tv": float(elegir(rng, (400.0, 600.0,
                                                        1000.0)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un píxel gris debe verse a {es(d['cdm2'], 2 if d['cdm2'] < 1 else 0)} "
                f"cd/m² en una pantalla PQ. a) ¿Qué señal E' le "
                f"corresponde? b) ¿Qué código tiene en 10 y en 12 bits, "
                f"rango estrecho? c) ¿Qué luminancia da el código "
                f"siguiente de 10 bits, y qué cambio relativo es?")
    if eid == "p2":
        return (f"Una señal HLG de un gris vale E' = {es(d['senal'], 2)}. "
                f"Se muestra en un monitor de {es(d['lw'], 0)} cd/m² de "
                f"pico y negro perfecto. a) ¿Qué exponente tiene el OOTF? "
                f"b) ¿Qué luminancia da? c) ¿Qué daría en un monitor de "
                f"1000 cd/m²? ¿Por qué no es proporcional al pico?")
    if eid == "p3":
        filas = "; ".join(f"cuadro {k + 1}: pico {es(p, 0)} y media "
                          f"{es(m, 0)} cd/m²"
                          for k, (p, m) in enumerate(d["cuadros"]))
        return (f"Una pieza HDR tiene cuatro cuadros con estos valores de "
                f"max(R, G, B): {filas}. a) ¿Cuánto valen MaxCLL y "
                f"MaxFALL? b) ¿Qué cuadro decide cada uno? c) Un "
                f"televisor llega a {es(d['tv'], 0)} cd/m². ¿Tendrá que "
                f"comprimir los brillos? ¿Cuántos cuadros superan su pico?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; las claves se usan en soluciones/05.md."""
    if eid == "p1":
        e = float(C.pq_inversa(d["cdm2"]))
        c10 = cod(e, 10)
        sig = float(C.pq_eotf(((c10 + 1) / 4 - 16) / 219))
        lum = float(C.pq_eotf((c10 / 4 - 16) / 219))
        dec = 3 if sig < 1 else 2 if sig < 100 else 1
        return {"e": es(e, 4), "c10": es(c10, 0), "c12": es(cod(e, 12), 0),
                "siguiente": con(sig, "cd/m²", dec),
                "rel": con(100 * (sig / lum - 1), "%", 2)}
    if eid == "p2":
        g = C.hlg_gamma(d["lw"])
        L = float(C.hlg_eotf_gris(d["senal"], d["lw"]))
        L1 = float(C.hlg_eotf_gris(d["senal"], 1000.0))
        return {"gamma": es(g, 3), "lum": con(L, "cd/m²", 0),
                "lum_1000": con(L1, "cd/m²", 0),
                "rel": es(L / L1, 2), "rel_pico": es(d["lw"] / 1000, 2)}
    if eid == "p3":
        picos = [p for p, _ in d["cuadros"]]
        medias = [m for _, m in d["cuadros"]]
        return {"maxcll": con(max(picos), "cd/m²", 0),
                "maxfall": con(max(medias), "cd/m²", 0),
                "cuadro_cll": es(picos.index(max(picos)) + 1, 0),
                "cuadro_fall": es(medias.index(max(medias)) + 1, 0),
                "sobre_tv": es(sum(p > d["tv"] for p in picos), 0)}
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
                                                         f"cap05-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
