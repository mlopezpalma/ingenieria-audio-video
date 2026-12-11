"""Ejercicios paramétricos del capítulo 3 (Audio digital).

Uso: python ejercicios/cap03.py --alumno 12345678 [--soluciones]
     python ejercicios/cap03.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import audio_digital as D  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"f": 30_000, "fs": 44_100},
    "p2": {"f": 20_000, "bits": 20},
    "p3": {"fs": 96_000, "bits": 24, "canales": 32, "horas": 2.0},
}


def khz(f):
    return con(f / 1000, "kHz", 0 if f % 1000 == 0 else 1)


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"f": int(elegir(rng, (25_000, 28_000, 30_000, 35_000,
                                      40_000, 50_000, 70_000))),
                "fs": int(elegir(rng, (32_000, 44_100, 48_000)))}
    if eid == "p2":
        return {"f": int(elegir(rng, (5_000, 10_000, 15_000, 20_000))),
                "bits": int(elegir(rng, (16, 18, 20, 24)))}
    if eid == "p3":
        return {"fs": int(elegir(rng, (44_100, 48_000, 96_000))),
                "bits": int(elegir(rng, (16, 24, 32))),
                "canales": int(elegir(rng, (2, 8, 16, 32, 64))),
                "horas": float(elegir(rng, (0.5, 1.0, 2.0, 3.0)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un tono de {khz(d['f'])} llega sin filtrar a un "
                f"conversor que muestrea a {khz(d['fs'])}. a) ¿En qué "
                f"frecuencia aparece? b) ¿Cae dentro de la banda audible "
                f"(hasta 20 kHz)? c) Si el filtro antialiasing deja pasar "
                f"hasta 20 kHz, ¿desde qué frecuencia tiene que atenuar "
                f"del todo para que nada se pliegue dentro de esa banda?")
    if eid == "p2":
        return (f"Un conversor de {d['bits']} bits reproduce un seno de "
                f"{khz(d['f'])} a fondo de escala. a) ¿Qué SNR ideal "
                f"tiene su cuantificación? b) ¿Qué jitter aleatorio "
                f"(desviación típica) deja la misma SNR? c) ¿Qué SNR deja "
                f"un jitter de 1 ns con esa señal?")
    if eid == "p3":
        return (f"Una grabación multipista tiene {d['canales']} canales "
                f"PCM a {khz(d['fs'])} y {d['bits']} bits, y dura "
                f"{es(d['horas'], 1)} h. a) ¿Cuánto ocupa? b) ¿Cuánto "
                f"dura como máximo un WAV/BWF con ese formato, si el "
                f"campo de tamaño RIFF es de 32 bits (4 GiB = 2³² B)? "
                f"c) ¿Cuántos archivos harían falta si no se usa RF64?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; las claves se usan en soluciones/03.md."""
    if eid == "p1":
        a = D.alias(d["f"], d["fs"])
        return {"alias": con(a / 1000, "kHz", 2),
                "oye": "sí" if a <= 20_000 else "no",
                "suprimir": con((d["fs"] - 20_000) / 1000, "kHz", 1)}
    if eid == "p2":
        snr = D.snr_ideal(d["bits"])
        sig = D.jitter_maximo(d["f"], snr)
        return {"snr": con(snr, "dB", 1),
                "sigma": con(sig * 1e12, "ps", 1 if sig < 1e-11 else 0),
                "snr_1ns": con(D.snr_jitter(d["f"], 1e-9), "dB", 1)}
    if eid == "p3":
        r = T.pcm(d["fs"], d["bits"], d["canales"])
        total = T.almacenamiento(r, 3600 * d["horas"])
        dur = D.duracion_max_wav(d["fs"], d["bits"], d["canales"])
        return {"tasa": con(r / 1e6, "Mb/s", 3), "ocupa": bytes_(total, 2),
                "max_min": con(dur / 60, "min", 1),
                "archivos": es(math.ceil(3600 * d["horas"] / dur), 0)}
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
                                                         f"cap03-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
