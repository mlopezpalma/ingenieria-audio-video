"""Ejercicios paramétricos del capítulo 25 (Streaming).

Uso: python ejercicios/cap25.py --alumno 12345678 [--soluciones]
     python ejercicios/cap25.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import streaming as S  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"seg_s": 6.0, "n_bufer": 3, "cod_s": 1.0, "red_s": 0.5,
           "parte_s": 0.5, "n_partes": 3},
    "p2": {"espectadores": 150_000, "tasa_media": 3.5e6,
           "acierto": 0.97, "puerto": 10e9},
    "p3": {"bufer_s": 18.0, "tasa": 3.0e6, "capacidad": 1.2e6,
           "baja": 0.8e6},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"seg_s": float(elegir(rng, (2.0, 4.0, 6.0, 10.0))),
                "n_bufer": int(rng.integers(2, 4)),
                "cod_s": float(elegir(rng, (0.5, 1.0, 2.0))),
                "red_s": float(elegir(rng, (0.2, 0.5, 1.0))),
                "parte_s": float(elegir(rng, (0.2, 0.33, 0.5, 1.0))),
                "n_partes": int(rng.integers(2, 6))}
    if eid == "p2":
        return {"espectadores": int(elegir(rng, (20_000, 80_000,
                                                 150_000, 500_000))),
                "tasa_media": float(elegir(rng, (2.0e6, 3.5e6, 5e6))),
                "acierto": float(elegir(rng, (0.9, 0.95, 0.97, 0.99))),
                "puerto": float(elegir(rng, (10e9, 25e9, 100e9)))}
    if eid == "p3":
        return {"bufer_s": float(elegir(rng, (8.0, 12.0, 18.0, 30.0))),
                "tasa": float(elegir(rng, (2.0e6, 3.0e6, 4.5e6))),
                "capacidad": float(elegir(rng, (0.6e6, 1.0e6,
                                                1.2e6, 1.5e6))),
                "baja": float(elegir(rng, (0.4e6, 0.5e6, 0.8e6)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un directo se sirve en HLS con segmentos de "
                f"{es(d['seg_s'], 0)} s; el reproductor arranca con "
                f"{d['n_bufer']} segmentos en el búfer, el codificador "
                f"retrasa {es(d['cod_s'], 1)} s y la red y la CDN "
                f"{es(d['red_s'], 1)} s. a) Calcula la latencia. b) Con "
                f"LL-HLS, partes de {es(d['parte_s'], 2)} s y "
                f"{d['n_partes']} partes en el búfer, ¿qué latencia "
                f"queda? c) ¿Cuántas veces se reduce?")
    if eid == "p2":
        return (f"Un partido lo ven {es(d['espectadores'], 0)} personas"
                f" a una tasa media de {tasa(d['tasa_media'], 1)}. La "
                f"CDN sirve desde la caché del borde el "
                f"{es(100 * d['acierto'], 0)} % de los bytes. a) ¿Qué "
                f"tasa total sale de la CDN? b) ¿Qué tasa llega al "
                f"origen? c) ¿Cuántos puertos de "
                f"{tasa(d['puerto'], 0)} necesitaría el origen si "
                f"sirviera solo, sin CDN, cargados al 80 %?")
    if eid == "p3":
        return (f"Un reproductor tiene {es(d['bufer_s'], 0)} s de "
                f"vídeo en el búfer y descarga la calidad de "
                f"{tasa(d['tasa'], 1)} cuando la red cae a "
                f"{tasa(d['capacidad'], 1)}. a) ¿A qué ritmo se vacía "
                f"el búfer, en segundos de vídeo por segundo? b) ¿Cuánto"
                f" tarda en pararse la imagen si no cambia de calidad? "
                f"c) Si baja a la calidad de {tasa(d['baja'], 0)}, "
                f"¿se vacía o se llena, y a qué ritmo?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; claves usadas en soluciones/25.md."""
    if eid == "p1":
        a = S.latencia_segmentos(d["seg_s"], d["n_bufer"], d["cod_s"],
                                 d["red_s"])
        b = S.latencia_partes(d["parte_s"], d["n_partes"], d["cod_s"],
                              d["red_s"])
        return {"clasica": con(a, "s", 1), "baja": con(b, "s", 2),
                "veces": es(a / b, 1)}
    if eid == "p2":
        tot, org = S.trafico_cdn(d["espectadores"], d["tasa_media"],
                                 d["acierto"])
        return {"salida": tasa(tot, 1), "origen": tasa(org, 1),
                "puertos": es(math.ceil(tot / (0.8 * d["puerto"])), 0)}
    if eid == "p3":
        v = 1 - d["capacidad"] / d["tasa"]      # s de vídeo por s
        w = d["capacidad"] / d["baja"] - 1
        return {"ritmo": con(v, "s/s", 2),
                "paron": con(d["bufer_s"] / v, "s", 1),
                "llena": ("se llena" if w > 0 else "se vacía"),
                "ritmo_baja": con(abs(w), "s/s", 2)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid,
                                             rng_de(a.alumno,
                                                    f"cap25-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
