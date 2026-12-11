"""Ejercicios paramétricos del capítulo 8 (Iluminación).

Uso: python ejercicios/cap08.py --alumno 12345678            # enunciados para ese estudiante
     python ejercicios/cap08.py --alumno 12345678 --soluciones   # y sus soluciones
     python ejercicios/cap08.py --libro --soluciones            # la versión impresa del libro
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import fotometria as F  # noqa: E402
from libro_av.formato import con, es, tasa  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"cd": 2500.0, "d": 3.0, "angulo": 30.0, "rho": 0.18},
    "p2": {"principal": 1200.0, "relleno": 400.0, "objetivo": 3.0},
    "p3": {"aparatos": 40, "canales": 16, "ranuras_universo": 512},
    "p4": {"universos": 24, "hz": 44, "primero": 1},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"cd": float(elegir(rng, (800.0, 1500.0, 2500.0, 5000.0, 12_000.0))),
                "d": float(elegir(rng, (2.0, 2.5, 3.0, 4.0, 5.0, 6.0))),
                "angulo": float(elegir(rng, (0.0, 15.0, 30.0, 45.0, 60.0))),
                "rho": float(elegir(rng, (0.18, 0.5, 0.9)))}
    if eid == "p2":
        return {"principal": float(elegir(rng, (600.0, 800.0, 1000.0, 1200.0, 2000.0))),
                "relleno": float(elegir(rng, (150.0, 200.0, 300.0, 400.0, 600.0))),
                "objetivo": float(elegir(rng, (2.0, 3.0, 4.0, 8.0)))}
    if eid == "p3":
        return {"aparatos": int(elegir(rng, (12, 24, 40, 60, 96))), "canales": int(elegir(rng, (4, 8, 13, 16, 24, 37))),
                "ranuras_universo": 512}
    if eid == "p4":
        return {"universos": int(elegir(rng, (4, 8, 16, 24, 64, 128))), "hz": int(elegir(rng, (30, 40, 44))),
                "primero": int(elegir(rng, (1, 100, 255, 256, 1000)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una luminaria con una intensidad de {es(d['cd'], 0)} cd en la dirección del sujeto está a "
                f"{es(d['d'], 1)} m. La luz llega a la cara con un ángulo de {es(d['angulo'], 0)}° respecto a la normal. "
                f"a) Calcula la iluminancia en la cara. b) ¿Y si la luz incidiera perpendicular? c) Calcula la "
                f"luminancia de una carta mate de reflectancia {es(d['rho'], 2)} colocada en ese punto, perpendicular "
                f"a la luz.")
    if eid == "p2":
        return (f"En un primer plano, la luz principal da {es(d['principal'], 0)} lx en el lado iluminado de la cara "
                f"y el relleno, {es(d['relleno'], 0)} lx en los dos lados. a) Calcula la relación de contraste entre "
                f"el lado iluminado y el de sombra, en veces y en pasos. b) ¿Qué iluminancia de relleno daría una "
                f"relación de {es(d['objetivo'], 0)}:1 con la misma principal? c) ¿Cuántos pasos más oscura queda la "
                f"sombra?")
    if eid == "p3":
        return (f"Un plató tiene {d['aparatos']} luminarias LED que ocupan {d['canales']} canales DMX cada una "
                f"(universos de {d['ranuras_universo']} ranuras; un aparato no puede quedar partido entre dos "
                f"universos). a) ¿Cuántos universos hacen falta? b) ¿Cuánto dura un paquete DMX con todas las "
                f"ranuras de un universo, con BREAK de 176 µs y MAB de 12 µs? ¿Qué refresco máximo da? c) ¿Y si "
                f"el último universo solo transmite las ranuras que usa?")
    if eid == "p4":
        return (f"Una consola envía {d['universos']} universos por sACN, cada uno a {d['hz']} paquetes/s con las 512 "
                f"ranuras. a) ¿Cuántos bytes ocupa la carga UDP de cada paquete y cuántos en el cable Ethernet? "
                f"b) ¿Qué tasa total ocupa en la red? c) ¿A qué dirección de multidifusión va el universo "
                f"{d['primero']} y a cuál el {d['primero'] + d['universos'] - 1}?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan también en soluciones/08.md."""
    if eid == "p1":
        e = F.iluminancia(d["cd"], d["d"], d["angulo"])
        e0 = F.iluminancia(d["cd"], d["d"])
        return {"lux": con(e, "lx", 0), "lux_normal": con(e0, "lx", 0),
                "luminancia": con(F.luminancia_lambert(d["rho"], e0), "cd/m²", 1)}
    if eid == "p2":
        r, p = F.relacion_contraste(d["principal"], d["relleno"])
        relleno = d["principal"] / (d["objetivo"] - 1)
        return {"relacion": es(r, 1) + ":1", "pasos": con(p, "pasos", 2), "relleno_obj": con(relleno, "lx", 0),
                "pasos_obj": con(math.log2(d["objetivo"]), "pasos", 2)}
    if eid == "p3":
        por_universo = d["ranuras_universo"] // d["canales"]
        universos = -(-d["aparatos"] // por_universo)
        ultimo = (d["aparatos"] - (universos - 1) * por_universo) * d["canales"]
        return {"por_universo": es(por_universo, 0), "universos": es(universos, 0),
                "trama": con(F.dmx_trama_us(512) / 1000, "ms", 2), "hz": con(F.dmx_refresco(512), "Hz", 1),
                "ranuras_ultimo": es(ultimo, 0), "trama_corta": con(F.dmx_trama_us(ultimo) / 1000, "ms", 2),
                "hz_corto": con(F.dmx_refresco(ultimo), "Hz", 0)}
    if eid == "p4":
        carga = F.sacn_bytes(512)
        cable = F.ethernet_bytes(carga)
        return {"carga": con(carga, "bytes", 0), "cable": con(cable, "bytes", 0),
                "tasa": tasa(cable * 8 * d["hz"] * d["universos"], 2),
                "ip_primero": F.sacn_multidifusion(d["primero"]),
                "ip_ultimo": F.sacn_multidifusion(d["primero"] + d["universos"] - 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap08-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
