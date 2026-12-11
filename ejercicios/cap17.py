"""Ejercicios paramétricos del capítulo 17 (Compresión y códecs).

Uso: python ejercicios/cap17.py --alumno 12345678 [--soluciones]
     python ejercicios/cap17.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import compresion as K  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, tasa  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"ancho": 1920, "alto": 1080, "fps": 50, "tasa": 8e6},
    "p2": {"bits": 8, "ecm": 12.0},
    "p3": {"fps": 50, "b": 3, "lookahead": 40, "gop_s": 2.0},
    "p4": {"escalera": [6e6, 3.5e6, 1.8e6, 0.8e6], "horas": 2.0,
           "audio": 128e3},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        w, h = elegir(rng, ((1280, 720), (1920, 1080), (3840, 2160)))
        return {"ancho": w, "alto": h, "fps": elegir(rng, (25, 30, 50, 60)),
                "tasa": float(elegir(rng, (2e6, 4e6, 6e6, 8e6, 12e6, 16e6, 25e6)))}
    if eid == "p2":
        return {"bits": elegir(rng, (8, 10)),
                "ecm": float(elegir(rng, (1.5, 3.0, 6.5, 12.0, 25.0, 40.0)))}
    if eid == "p3":
        return {"fps": elegir(rng, (25, 30, 50, 60)), "b": int(rng.integers(0, 4)),
                "lookahead": int(elegir(rng, (0, 10, 20, 40, 60))),
                "gop_s": float(elegir(rng, (1.0, 2.0, 4.0)))}
    if eid == "p4":
        alta = float(elegir(rng, (4.5e6, 6e6, 8e6)))
        return {"escalera": [alta, alta * 0.6, alta * 0.3, alta * 0.13],
                "horas": float(elegir(rng, (0.5, 1.0, 1.5, 2.0))),
                "audio": float(elegir(rng, (96e3, 128e3, 192e3)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un flujo H.264 de {d['ancho']}×{d['alto']} a {d['fps']} cuadros/s se emite a "
                f"{tasa(d['tasa'], 1)}. a) ¿Cuántos bits por píxel y cuadro gasta? b) ¿Qué relación de "
                f"compresión tiene frente al mismo vídeo sin comprimir en 4:2:0 de 8 bits? c) ¿Cuántos "
                f"bits por píxel tendría la señal original?")
    if eid == "p2":
        return (f"Una copia de un vídeo de {d['bits']} bits tiene, en la luminancia, un error cuadrático "
                f"medio de {es(d['ecm'], 1)} (en unidades de código al cuadrado) frente al original. "
                f"a) Calcula su PSNR. b) ¿Cuánto bajaría la PSNR si el ECM se duplicara? c) ¿Qué ECM "
                f"daría 40 dB?")
    if eid == "p3":
        return (f"Un codificador trabaja a {d['fps']} cuadros/s con {d['b']} cuadros B seguidos entre "
                f"referencias, un análisis anticipado (lookahead) de {d['lookahead']} cuadros y un cuadro "
                f"IDR cada {es(d['gop_s'], 0)} s. a) ¿Qué retardo mínimo añade la reordenación de los B? "
                f"b) ¿Y el análisis anticipado? c) ¿Cuántos cuadros tiene el GOP y cuánto tarda, como "
                f"mucho, un espectador que cambia de canal en ver la primera imagen completa?")
    if eid == "p4":
        esc = ", ".join(tasa(x, 1) for x in d["escalera"])
        return (f"Una plataforma codifica un programa de {es(d['horas'], 1)} h en una escalera de cuatro "
                f"calidades de vídeo ({esc}), cada una con un audio de {tasa(d['audio'], 0)}. a) ¿Cuánto "
                f"ocupa cada calidad y cuánto el conjunto? b) ¿Qué fracción del total es la calidad más "
                f"alta? c) ¿Cuánto tarda en subirse el conjunto a la CDN por un enlace de 1 Gb/s "
                f"aprovechado al 80 %?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan en soluciones/17.md."""
    if eid == "p1":
        b = K.bpp(d["tasa"], d["ancho"], d["alto"], d["fps"])
        bruto = T.video_activo(d["ancho"], d["alto"], d["fps"], 8, "4:2:0")
        return {"bpp": es(b, 3), "relacion": es(bruto / d["tasa"], 0) + ":1",
                "bpp_bruto": es(8 * 1.5, 0)}
    if eid == "p2":
        p = K.psnr_de_ecm(d["ecm"], d["bits"])
        e40 = (2 ** d["bits"] - 1) ** 2 / 10 ** 4
        return {"psnr": con(p, "dB", 2), "baja": con(10 * math.log10(2), "dB", 2),
                "ecm_40": es(e40, 2)}
    if eid == "p3":
        rb = K.retardo_reordenacion(d["b"], d["fps"])
        la = d["lookahead"] / d["fps"]
        return {"reorden": con(1000 * rb, "ms", 0), "lookahead": con(1000 * la, "ms", 0),
                "gop": es(round(d["gop_s"] * d["fps"]), 0), "zapping": con(d["gop_s"], "s", 1)}
    if eid == "p4":
        seg = 3600 * d["horas"]
        cada = [T.almacenamiento(v + d["audio"], seg) for v in d["escalera"]]
        tot = sum(cada)
        r = {f"q{i + 1}": bytes_(c, 2) for i, c in enumerate(cada)}
        r.update({"total": bytes_(tot, 2), "fraccion": con(100 * cada[0] / tot, "%", 0),
                  "subida": con(tot * 8 / (0.8 * 1e9) / 60, "min", 1)})
        return r
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap17-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
