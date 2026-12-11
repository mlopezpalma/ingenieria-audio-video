"""Ejercicios paramétricos del capítulo 4 (Vídeo y color).

Uso: python ejercicios/cap04.py --alumno 12345678 [--soluciones]
     python ejercicios/cap04.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import color as C  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, tasa  # noqa: E402

IDS = ("p1", "p2", "p3")
NOMBRE = {"bt601": "BT.601", "bt709": "BT.709", "bt2020": "BT.2020"}
LIBRO = {
    "p1": {"rgb": (0.75, 0.75, 0.0), "matriz": "bt709", "bits": 10},
    "p2": {"escena": 0.18, "lw": 100.0},
    "p3": {"ancho": 1920, "alto": 1080, "fps": 50, "muestreo": "4:2:2",
           "bits": 10},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        v = [0.0, 0.25, 0.5, 0.75, 1.0]
        return {"rgb": tuple(float(elegir(rng, v)) for _ in range(3)),
                "matriz": elegir(rng, ("bt601", "bt709", "bt2020")),
                "bits": int(elegir(rng, (8, 10, 12)))}
    if eid == "p2":
        return {"escena": float(elegir(rng, (0.01, 0.05, 0.18, 0.5, 0.9))),
                "lw": float(elegir(rng, (100.0, 120.0, 160.0)))}
    if eid == "p3":
        w, h = elegir(rng, ((1280, 720), (1920, 1080), (3840, 2160)))
        return {"ancho": w, "alto": h, "fps": int(elegir(rng, (25, 50, 60))),
                "muestreo": elegir(rng, ("4:4:4", "4:2:2", "4:2:0")),
                "bits": int(elegir(rng, (8, 10, 12)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        r, g, b = (es(x, 2) for x in d["rgb"])
        return (f"Un píxel tiene R' = {r}, G' = {g} y B' = {b}. a) Calcula "
                f"Y', Cb y Cr con los coeficientes de {NOMBRE[d['matriz']]}. "
                f"b) Calcula sus códigos de {d['bits']} bits en rango "
                f"estrecho. c) ¿Dónde cae en el vectorscopio (ángulo y "
                f"módulo de Cb, Cr)?")
    if eid == "p2":
        return (f"Una cámara capta un gris que refleja el "
                f"{es(100 * d['escena'], 0)} % de la luz (luz de escena "
                f"relativa L = {es(d['escena'], 2)}). a) ¿Qué señal E' da "
                f"la OETF de BT.709? b) ¿Qué luminancia da un monitor "
                f"BT.1886 de {es(d['lw'], 0)} cd/m² de blanco y negro "
                f"perfecto? c) ¿Qué fracción del blanco del monitor es, "
                f"y por qué no es {es(d['escena'], 2)}?")
    if eid == "p3":
        return (f"Una señal de {d['ancho']}×{d['alto']} a {d['fps']} "
                f"cuadros/s progresivos se transporta en {d['muestreo']} "
                f"con {d['bits']} bits. a) ¿Cuántas muestras de Cb hay "
                f"por línea y cuántas líneas con Cb por cuadro? b) Calcula "
                f"la tasa de la imagen activa. c) ¿Qué fracción ahorra "
                f"frente a 4:4:4 con los mismos bits?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; las claves se usan en soluciones/04.md."""
    if eid == "p1":
        ycc = C.rgb_a_ycbcr(d["rgb"], C.KRKB[d["matriz"]])
        cod = C.a_codigos(ycc, d["bits"])
        ang = math.degrees(math.atan2(ycc[2], ycc[1])) % 360
        mod = math.hypot(ycc[1], ycc[2])
        return {"y": es(ycc[0], 4), "cb": es(ycc[1], 4), "cr": es(ycc[2], 4),
                "codigos": " / ".join(str(int(c)) for c in cod),
                "angulo": es(ang, 1) + "°" if mod > 1e-9 else "sin ángulo",
                "modulo": es(mod, 3)}
    if eid == "p2":
        e = float(C.oetf_709(d["escena"]))
        lum = float(C.eotf_1886(e, d["lw"]))
        dec = 1 if lum >= 1 else 3
        return {"e": es(e, 3), "lum": con(lum, "cd/m²", dec),
                "frac": con(100 * lum / d["lw"], "%", dec)}
    if eid == "p3":
        m = T.MUESTREO[d["muestreo"]]
        cb_linea = d["ancho"] // (1 if d["muestreo"] == "4:4:4" else 2)
        lineas = d["alto"] // (2 if d["muestreo"] == "4:2:0" else 1)
        r = T.video_activo(d["ancho"], d["alto"], d["fps"], d["bits"],
                           d["muestreo"])
        return {"cb_linea": es(cb_linea, 0), "lineas_cb": es(lineas, 0),
                "tasa": tasa(r, 3), "ahorro": con(100 * (1 - m / 3), "%", 1)}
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
                                                         f"cap04-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
