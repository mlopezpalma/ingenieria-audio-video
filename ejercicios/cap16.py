"""Ejercicios paramétricos del capítulo 16 (Vídeo sobre IP).

Uso: python ejercicios/cap16.py --alumno 12345678 [--soluciones]
     python ejercicios/cap16.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import arq  # noqa: E402
from libro_av import videoip as V  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"ancho": 1920, "alto": 1080, "fps": 50, "bits": 10, "enlace": 25},
    "p2": {"ancho": 1920, "alto": 1080, "fps": 50, "bits": 10},
    "p3": {"p": 0.05, "rtt_ms": 60, "latencia_ms": 120},
}


def datos(eid: str, rng) -> dict:
    if eid in ("p1", "p2"):
        w, h = elegir(rng, ((1920, 1080), (3840, 2160)))
        d = {"ancho": w, "alto": h, "fps": elegir(rng, (25, 50, 60)), "bits": elegir(rng, (8, 10))}
        if eid == "p1":
            d["enlace"] = elegir(rng, (10, 25, 100))
        return d
    if eid == "p3":
        rtt = int(elegir(rng, (20, 40, 60, 100, 200)))
        return {"p": float(elegir(rng, (0.01, 0.02, 0.05, 0.1))), "rtt_ms": rtt,
                "latencia_ms": int(rtt * elegir(rng, (1.5, 2, 3, 4)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una cámara envía {d['ancho']}×{d['alto']} a {d['fps']} cuadros/s, 4:2:2 de {d['bits']} bits, por "
                f"ST 2110-20 en modo de empaquetado por bloques (1260 octetos de vídeo por paquete). a) ¿Cuántos "
                f"octetos ocupa una línea y cuántos paquetes un cuadro? b) Con RTP (12 B), cabecera de carga útil "
                f"(2 B más 6 B por segmento de línea), UDP (8 B), IPv4 (20 B), Ethernet (18 B) y 20 B de preámbulo "
                f"y separación, ¿qué tasa ocupa en el cable? c) ¿Cuántos flujos caben en un enlace de "
                f"{d['enlace']} Gb/s cargado al 90 %?")
    if eid == "p2":
        return (f"Un emisor estrecho (tipo N) de ST 2110-21 envía {d['ancho']}×{d['alto']} a {d['fps']} cuadros/s, "
                f"4:2:2 de {d['bits']} bits, en paquetes BPM. a) ¿Cada cuánto envía un paquete (TRS)? b) Calcula "
                f"TDRAIN y CMAX del modelo de compatibilidad de red. c) ¿A qué tasa transmite durante la parte "
                f"activa del cuadro, comparada con la media?")
    if eid == "p3":
        return (f"Un enlace por internet tiene un tiempo de ida y vuelta de {d['rtt_ms']} ms y pierde el "
                f"{es(100 * d['p'], 0)} % de los paquetes, al azar. Se usa SRT con una latencia de "
                f"{d['latencia_ms']} ms. a) ¿Cuántas oportunidades de reenvío caben en el plazo? b) Estima la "
                f"pérdida residual con el modelo del capítulo. c) ¿Qué latencia recomienda la documentación de SRT "
                f"y qué pérdida residual daría?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        n, srd = V.paquetes_cuadro(d["ancho"], d["alto"], "4:2:2", d["bits"])
        r = V.tasa(d["ancho"], d["alto"], d["fps"], "4:2:2", d["bits"])
        return {"linea": con(V.octetos_linea(d["ancho"], "4:2:2", d["bits"]), "B", 0),
                "paquetes": es(n, 0), "srd": es(srd, 0), "tasa": tasa(r, 3),
                "flujos": es(V.flujos(d["enlace"] * 1e9, r), 0)}
    if eid == "p2":
        n, _ = V.paquetes_cuadro(d["ancho"], d["alto"], "4:2:2", d["bits"])
        r = V.tasa(d["ancho"], d["alto"], d["fps"], "4:2:2", d["bits"])
        return {"paquetes": es(n, 0), "trs": con(V.trs(d["fps"], n) * 1e6, "µs", 3),
                "tdrain": con(V.tdrain(d["fps"], n) * 1e6, "µs", 3), "cmax": es(V.cmax("N", d["fps"], n), 0),
                "pico": tasa(V.tasa_pico(r), 3), "media": tasa(r, 3), "veces": es(1 / V.RACTIVE, 4)}
    if eid == "p3":
        lat, rtt = d["latencia_ms"] / 1000, d["rtt_ms"] / 1000
        return {"k": es(arq.oportunidades(lat, rtt), 0), "residual": pc(arq.perdida_residual(d["p"], lat, rtt), 3),
                "recomendada": con(4 * d["rtt_ms"], "ms", 0),
                "residual_rec": pc(arq.perdida_residual(d["p"], 4 * rtt, rtt), 4)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap16-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
