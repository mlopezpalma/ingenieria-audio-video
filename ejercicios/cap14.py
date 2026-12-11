"""Ejercicios paramétricos del capítulo 14 (Interfaces clásicas y sincronismo).

Uso: python ejercicios/cap14.py --alumno 12345678 [--soluciones]
     python ejercicios/cap14.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import codigo_tiempo as C  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import con, es, tasa  # noqa: E402

# Interfaces SDI (fuentes verificadas: ST 292-1, ST 424, ST 2081-1, ST 2082-1), en b/s
SDI = {"HD-SDI": 1.485e9, "3G-SDI": 2.97e9, "6G-SDI": 5.94e9, "12G-SDI": 11.88e9}
# Muestras totales por línea de la trama 1080 (ST 274), 1125 líneas; UHD = 4 tramas 1080
MUESTRAS_LINEA = {24: 2750, 25: 2640, 50: 2640, 30: 2200, 60: 2200}
FPS = {"23,976": Fraction(24000, 1001), "24": Fraction(24), "25": Fraction(25), "29,97": Fraction(30000, 1001),
       "50": Fraction(50), "59,94": Fraction(60000, 1001)}

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"tc": (1, 23, 45, 12), "horas": 24},
    "p2": {"alto": 2160, "fps": 50, "entrelazado": False},
    "p3": {"fs": 48_000, "fps": "29,97"},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        m = int(rng.integers(0, 60))
        f = int(rng.integers(2 if m % 10 else 0, 30))
        return {"tc": (int(rng.integers(0, 24)), m, 0 if f < 2 else int(rng.integers(0, 60)), f),
                "horas": int(elegir(rng, (1, 8, 12, 24)))}
    if eid == "p2":
        alto = elegir(rng, (1080, 2160))
        fps = elegir(rng, (24, 25, 30, 50, 60))
        return {"alto": alto, "fps": fps, "entrelazado": bool(alto == 1080 and fps in (25, 30) and rng.random() < 0.5)}
    if eid == "p3":
        return {"fs": elegir(rng, (48_000, 96_000)), "fps": elegir(rng, tuple(FPS))}
    raise KeyError(eid)


def formato(d) -> str:
    if d["entrelazado"]:
        return f"1080i{2 * d['fps']}"
    return f"{d['alto']}p{d['fps']}"


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        h, m, s, f = d["tc"]
        return (f"Un programa grabado a 29,97 cuadros/s con código de tiempo de cuadro perdido (drop frame) "
                f"marca {C.texto(h, m, s, f, True)}. a) ¿Qué número de cuadro es, contando desde 00:00:00;00? "
                f"b) ¿Cuánto tiempo real ha pasado desde 00:00:00;00? c) Si se hubiera usado código sin cuadro "
                f"perdido, ¿cuánto se habría separado del reloj de pared tras {d['horas']} h?")
    if eid == "p2":
        return (f"Hay que llevar una señal {formato(d)} en 4:2:2 y 10 bits por SDI. a) Calcula la tasa del SDI "
                f"con la trama completa (1125 líneas por trama 1080; UHD son cuatro tramas 1080). b) ¿Qué "
                f"interfaz de un solo cable basta (HD, 3G, 6G o 12G-SDI)? c) ¿Cuántos cables de 3G-SDI harían "
                f"falta?")
    if eid == "p3":
        return (f"Un sistema muestrea el audio a {es(d['fs'] / 1000, 0)} kHz, sincronizado con un vídeo de "
                f"{d['fps']} cuadros/s. a) ¿Cuántas muestras de audio hay por cuadro de vídeo? b) Si no es un "
                f"número entero, ¿cada cuántos cuadros se repite la secuencia, y cuántas muestras lleva? c) ¿Qué "
                f"tasa tiene la línea AES3 que lleva ese audio en estéreo?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        n = C.a_cuadros(*d["tc"], base=30, drop=True)
        real = n * 1001 / 30000
        hh, r = divmod(real, 3600)
        mm, ss = divmod(r, 60)
        return {"cuadro": es(n, 0), "real_s": con(real, "s", 3),
                "real_hms": f"{int(hh)} h {int(mm)} min {es(ss, 3)} s",
                "deriva": con(C.deriva(d["horas"]), "s", 1),
                "deriva_cuadros": es(C.deriva(d["horas"]) * 30000 / 1001, 0)}
    if eid == "p2":
        cps = d["fps"] / 2 if d["entrelazado"] else d["fps"]
        base = d["fps"] if not d["entrelazado"] else 2 * d["fps"]
        r = T.sdi_trama(MUESTRAS_LINEA[base], 1125, cps) * (4 if d["alto"] == 2160 else 1)
        uno = next((k for k, v in SDI.items() if v >= r * (1 - 1e-9)), "ninguno")
        return {"tasa": tasa(r, 3), "interfaz": uno, "cables_3g": es(-(-r // SDI["3G-SDI"]), 0)}
    if eid == "p3":
        q = Fraction(d["fs"]) / FPS[d["fps"]]
        return {"por_cuadro": es(float(q), 1 if q.denominator > 1 else 0), "secuencia": es(q.denominator, 0),
                "muestras_seq": es(q.numerator, 0), "aes3": tasa(T.aes3(d["fs"]), 3)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap14-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
