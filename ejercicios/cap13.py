"""Ejercicios paramétricos del capítulo 13 (Audio inmersivo).

Uso: python ejercicios/cap13.py --alumno 12345678 [--soluciones]
     python ejercicios/cap13.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import inmersivo as I  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, tasa  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"capas": (4, 7, 0), "lfe": 1, "orden": 3, "fs": 48_000, "bits": 24},
    "p2": {"apertura": 30, "fuente": 10},
    "p3": {"az": 40, "radio_cm": 8.75},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"capas": elegir(rng, ((0, 5, 0), (2, 5, 0), (4, 5, 0), (4, 7, 0), (9, 10, 3))),
                "lfe": int(elegir(rng, (1, 2))), "orden": int(rng.integers(1, 6)),
                "fs": elegir(rng, (48_000, 96_000)), "bits": 24}
    if eid == "p2":
        ap = int(elegir(rng, (30, 45, 60)))
        return {"apertura": ap, "fuente": int(rng.integers(-ap + 1, ap))}
    if eid == "p3":
        return {"az": int(rng.integers(5, 86)), "radio_cm": float(elegir(rng, (7.5, 8.0, 8.75, 9.0)))}
    raise KeyError(eid)


def capas(c) -> str:
    return "+".join(str(x) for x in c)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una producción se entrega en {capas(d['capas'])} con {d['lfe']} canal(es) LFE y, además, en "
                f"ambisonics de orden {d['orden']}, todo en PCM a {es(d['fs'] / 1000, 0)} kHz y {d['bits']} bits. "
                f"a) ¿Cuántos canales tiene cada versión? b) ¿Qué tasa ocupa cada una sin comprimir? c) ¿Cuántos "
                f"flujos AES67 de 8 canales hacen falta para cada una (a 96 kHz, de 4 canales)?")
    if eid == "p2":
        return (f"Dos altavoces están a ±{d['apertura']}° y una fuente se panoramiza con VBAP a {d['fuente']}° "
                f"(positivo a la izquierda). a) Calcula las ganancias de los dos altavoces con potencia total 1. "
                f"b) ¿Cuántos decibelios más alto suena el altavoz más cercano? c) ¿Hacia dónde apunta el vector "
                f"de velocidad, y qué módulo tiene el de energía?")
    if eid == "p3":
        return (f"Una fuente lejana está a {d['az']}° de acimut en el plano horizontal. a) Con una cabeza "
                f"esférica de {es(d['radio_cm'], 2)} cm de radio y c = 343 m/s, calcula la diferencia interaural "
                f"de tiempo (fórmula de Woodworth). b) ¿Cuántas muestras son a 48 kHz? c) ¿Qué otro acimut del "
                f"plano horizontal da la misma diferencia, y cómo los distingue el oído?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        n = sum(d["capas"]) + d["lfe"]
        a = I.canales_ambisonics(d["orden"])
        por_flujo = 8 if d["fs"] == 48_000 else 4
        return {"canales": es(n, 0), "ambi": es(a, 0),
                "tasa": tasa(T.pcm(d["fs"], d["bits"], n), 3), "tasa_ambi": tasa(T.pcm(d["fs"], d["bits"], a), 3),
                "flujos": es(math.ceil(n / por_flujo), 0), "flujos_ambi": es(math.ceil(a / por_flujo), 0)}
    if eid == "p2":
        alt = np.radians([d["apertura"], -d["apertura"]])
        g = I.vbap_2d(d["fuente"], alt)
        rv, drv, re, dre = I.vectores(g, alt)
        g1, g2 = g
        mayor, menor = max(g1, g2), max(min(g1, g2), 1e-12)
        return {"g_izq": es(g1, 3), "g_der": es(g2, 3), "db": con(20 * math.log10(mayor / menor), "dB", 1),
                "dir_rv": es(drv, 1) + "°", "re": es(re, 3), "dir_re": es(dre, 1) + "°"}
    if eid == "p3":
        itd = I.itd_woodworth(d["az"], d["radio_cm"] / 100)
        return {"itd": con(itd * 1e6, "µs", 0), "muestras": es(itd * 48_000, 1), "espejo": es(180 - d["az"], 0) + "°"}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap13-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
