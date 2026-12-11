"""Ejercicios paramétricos del capítulo 26 (IA en la producción
audiovisual).

Uso: python ejercicios/cap26.py --alumno 12345678 [--soluciones]
     python ejercicios/cap26.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av.formato import con, es, pc  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"N": 1250, "S": 41, "D": 12, "I": 9, "ppm": 160},
    "p2": {"minutos": 30, "ppm": 160, "wer": 0.06, "s_error": 8.0,
           "factor_manual": 5.0},
    "p3": {"snr_in": 0.0, "aten": 12.0, "g": 0.7},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        n = int(elegir(rng, (800, 1250, 2000, 3600)))
        return {"N": n, "S": int(rng.integers(n // 60, n // 15)),
                "D": int(rng.integers(n // 200, n // 50)),
                "I": int(rng.integers(n // 300, n // 60)),
                "ppm": int(elegir(rng, (130, 150, 160, 180)))}
    if eid == "p2":
        return {"minutos": int(elegir(rng, (10, 30, 45, 60))),
                "ppm": int(elegir(rng, (130, 150, 160, 180))),
                "wer": float(elegir(rng, (0.03, 0.06, 0.1, 0.15))),
                "s_error": float(elegir(rng, (5.0, 8.0, 12.0))),
                "factor_manual": float(elegir(rng, (4.0, 5.0, 6.0)))}
    if eid == "p3":
        return {"snr_in": float(elegir(rng, (-5.0, 0.0, 5.0))),
                "aten": float(elegir(rng, (6.0, 10.0, 12.0, 15.0))),
                "g": float(elegir(rng, (0.5, 0.7, 0.9, 1.2)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Al comparar una transcripción automática con la "
                f"referencia de {es(d['N'], 0)} palabras salen "
                f"{d['S']} sustituciones, {d['D']} borrados y {d['I']} "
                f"inserciones. a) Calcula la WER. b) ¿Cuántas palabras "
                f"de la referencia se reconocieron bien? c) Si el "
                f"locutor habla a {d['ppm']} palabras por minuto, "
                f"¿cuántos errores por minuto verá el espectador en "
                f"los subtítulos sin corregir?")
    if eid == "p2":
        return (f"Una redacción subtitula un programa de "
                f"{d['minutos']} min, hablado a {d['ppm']} palabras "
                f"por minuto. La IA da una WER del "
                f"{es(100 * d['wer'], 0)} % y corregir cada error "
                f"cuesta {es(d['s_error'], 0)} s. Transcribir a mano "
                f"cuesta {es(d['factor_manual'], 0)} veces la duración"
                f" del programa (supuesto). a) ¿Cuántos errores hay "
                f"que corregir? b) ¿Cuánto tiempo cuesta corregirlos, "
                f"más una escucha completa de revisión? c) ¿Qué "
                f"fracción del tiempo manual se ahorra?")
    if eid == "p3":
        return (f"Una voz se graba con ruido a una SNR de "
                f"{es(d['snr_in'], 0)} dB. Un separador entrega la voz"
                f" multiplicada por {es(d['g'], 1)} y atenúa el ruido "
                f"{es(d['aten'], 0)} dB más que la voz (supón el "
                f"residuo incorrelado con la voz). a) Calcula "
                f"la SI-SDR de la salida. b) Calcula la SNR «ingenua» "
                f"10·log₁₀(‖s‖²/‖ŝ − s‖²) sin reescalar. c) ¿Por qué "
                f"difieren y cuál mide mejor el separador?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; claves usadas en soluciones/26.md."""
    if eid == "p1":
        e = d["S"] + d["D"] + d["I"]
        return {"wer": pc(e / d["N"], 1),
                "bien": es(d["N"] - d["S"] - d["D"], 0),
                "por_min": es(e / d["N"] * d["ppm"], 1)}
    if eid == "p2":
        palabras = d["minutos"] * d["ppm"]
        err = palabras * d["wer"]
        t = err * d["s_error"] / 60 + d["minutos"]
        manual = d["factor_manual"] * d["minutos"]
        return {"palabras": es(palabras, 0), "errores": es(err, 0),
                "t_corr": con(t, "min", 0), "manual": con(manual, "min", 0),
                "ahorro": pc(1 - t / manual, 0)}
    if eid == "p3":
        si = d["snr_in"] + d["aten"]
        # ŝ = g·s + e, con ‖e‖² = g²·‖s‖²·10^(−si/10); ‖s‖² = 1
        pe = d["g"] ** 2 * 10 ** (-si / 10)
        ing = 10 * math.log10(1 / ((d["g"] - 1) ** 2 + pe))
        return {"si_sdr": con(si, "dB", 1), "ingenua": con(ing, "dB", 1),
                "dif": con(si - ing, "dB", 1)}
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
                                                    f"cap26-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
