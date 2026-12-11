"""Ejercicios paramétricos del capítulo 15 (Audio sobre IP).

Uso: python ejercicios/cap15.py --alumno 12345678 [--soluciones]
     python ejercicios/cap15.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import aoip, ptp  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"canales": 8, "fs": 48_000, "t_ms": 1.0, "bits": 24, "enlace_gbps": 1},
    "p2": {"t1": 1000.000000000, "t2": 1000.000052300, "t3": 1000.000310000,
           "t4": 1000.000284700, "asim_us": 1.6},
    "p3": {"t_ms": 1.0, "desfase_ms": 2.0, "emision_us": 150, "saltos": 3, "bufer_dsp": 64},
}


def ms(x: float) -> str:
    return con(x, "ms", 3 if x % 1 else 0)


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        fs = elegir(rng, (48_000, 96_000))
        t = elegir(rng, (1.0, 0.125)) if fs == 48_000 else 0.125
        return {"canales": int(elegir(rng, (2, 4, 8))), "fs": fs, "t_ms": t,
                "bits": int(elegir(rng, (16, 24))), "enlace_gbps": int(elegir(rng, (1, 10)))}
    if eid == "p2":
        d_ms = float(rng.uniform(20, 80)) * 1e-6
        d_sm = d_ms + float(rng.uniform(-3, 3)) * 1e-6
        th = float(rng.uniform(-50, 50)) * 1e-6
        t1 = 2000.0
        t3 = t1 + float(rng.uniform(200, 400)) * 1e-6 + th
        return {"t1": t1, "t2": round(t1 + d_ms + th, 9), "t3": round(t3, 9),
                "t4": round(t3 - th + d_sm, 9), "asim_us": round(abs(d_ms - d_sm) * 1e6, 1)}
    if eid == "p3":
        t = elegir(rng, (1.0, 0.25, 0.125))
        return {"t_ms": t, "desfase_ms": float(elegir(rng, (0.5, 1.0, 2.0, 3.0))) + t,
                "emision_us": int(elegir(rng, (50, 100, 150, 250))),
                "saltos": int(rng.integers(2, 5)), "bufer_dsp": int(elegir(rng, (32, 64, 128)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un flujo AES67 lleva {d['canales']} canales L{d['bits']} a {es(d['fs'] / 1000, 0)} kHz con "
                f"paquetes de {ms(d['t_ms'])}. a) ¿Cuántas muestras por canal y cuántos bytes de audio lleva cada "
                f"paquete? b) Con cabeceras RTP (12 B), UDP (8 B), IPv4 (20 B) y Ethernet con FCS (18 B), más "
                f"20 B de preámbulo y separación en el cable, ¿qué tasa ocupa el flujo y qué fracción es audio? "
                f"c) ¿Cuántos flujos caben en un enlace de {d['enlace_gbps']} Gb/s cargado como mucho al 75 %?")
    if eid == "p2":
        return (f"Un esclavo PTP registra un intercambio con marcas t1 = {es(d['t1'], 9)} s y t4 = "
                f"{es(d['t4'], 9)} s (reloj del maestro), y t2 = {es(d['t2'], 9)} s y t3 = {es(d['t3'], 9)} s "
                f"(reloj del esclavo). a) Calcula el retardo medio del camino y el desfase del esclavo. b) Si "
                f"el camino de ida es {es(d['asim_us'], 1)} µs más largo que el de vuelta, ¿qué error deja en el "
                f"desfase? c) ¿Cuántas muestras de audio a 48 kHz es ese error?")
    if eid == "p3":
        return (f"Un receptor AES67 tiene un desfase de enlace de {ms(d['desfase_ms'])} con paquetes de "
                f"{ms(d['t_ms'])}; el emisor tarda {d['emision_us']} µs en emitir cada paquete lleno. a) ¿Qué "
                f"variación de retardo de red admite? b) La señal cruza {d['saltos']} tramos de red con ese "
                f"desfase y una mesa que procesa bloques de {d['bufer_dsp']} muestras a 48 kHz (un bloque de "
                f"entrada y uno de salida). ¿Qué latencia acumula? c) ¿A qué distancia en el aire equivale, "
                f"con c = 343 m/s?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        t = d["t_ms"] / 1000
        n = aoip.muestras_paquete(d["fs"], t)
        b = aoip.carga(d["fs"], t, d["canales"], d["bits"])
        r = aoip.tasa_flujo(d["fs"], t, d["canales"], d["bits"])
        return {"muestras": es(n, 0), "audio_b": con(b, "B", 0),
                "trama_b": con(aoip.trama(d["fs"], t, d["canales"], d["bits"], cable=True), "B", 0),
                "tasa": tasa(r, 3), "eficiencia": pc(aoip.eficiencia(d["fs"], t, d["canales"], d["bits"]), 1),
                "flujos": es(aoip.flujos_en_enlace(d["enlace_gbps"] * 1e9, d["fs"], t, d["canales"],
                                                   d["bits"]), 0)}
    if eid == "p2":
        o, dl = ptp.offset_retardo(d["t1"], d["t2"], d["t3"], d["t4"])
        e = d["asim_us"] * 1e-6 / 2
        return {"retardo": con(dl * 1e6, "µs", 2), "desfase": con(o * 1e6, "µs", 2),
                "error": con(e * 1e6, "µs", 2), "muestras": es(e * 48_000, 3)}
    if eid == "p3":
        t, dlo = d["t_ms"] / 1000, d["desfase_ms"] / 1000
        margen = aoip.margen_red(t, dlo, d["emision_us"] * 1e-6)
        dsp = 2 * d["bufer_dsp"] / 48_000
        total = d["saltos"] * dlo + dsp
        return {"margen": con(margen * 1000, "ms", 3), "dsp": con(dsp * 1000, "ms", 2),
                "total": con(total * 1000, "ms", 2), "metros": con(343 * total, "m", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap15-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
