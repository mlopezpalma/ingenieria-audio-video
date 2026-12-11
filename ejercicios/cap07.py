"""Ejercicios paramétricos del capítulo 7 (Cámaras y ópticas).

Uso: python ejercicios/cap07.py --alumno 12345678            # enunciados para ese estudiante
     python ejercicios/cap07.py --alumno 12345678 --soluciones   # y sus soluciones
     python ejercicios/cap07.py --libro --soluciones            # la versión impresa del libro
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import camaras as K  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
SENSORES = {"B4": ("2/3 de pulgada (B4, 16:9, 11 mm de diagonal)", K.formato_169(K.DIAG_B4_MM)),
            "FF": ("formato completo (36 × 24 mm)", K.FF_MM)}
LIBRO = {
    "p1": {"sensor": "B4", "focal": 10.0},
    "p2": {"focal": 50.0, "n": 2.8, "s": 3.0, "coc": 0.03},
    "p3": {"pozo": 15_000, "lectura": 3.0},
    "p4": {"lectura_ms": 15.0, "ancho_px": 3840, "alto_px": 2160, "cruce_s": 2.0, "fps": 50, "angulo": 180},
}


def grados(x: float) -> str:
    return es(x, 1) + "°"


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        s = elegir(rng, ("B4", "FF"))
        focos = (4.5, 8.0, 10.0, 25.0, 50.0, 100.0) if s == "B4" else (14.0, 24.0, 35.0, 50.0, 85.0, 135.0)
        return {"sensor": s, "focal": float(elegir(rng, focos))}
    if eid == "p2":
        return {"focal": float(elegir(rng, (25.0, 35.0, 50.0, 85.0))), "n": float(elegir(rng, (1.4, 2.0, 2.8, 4.0, 5.6, 8.0))),
                "s": float(elegir(rng, (1.5, 2.0, 3.0, 5.0))), "coc": 0.03}
    if eid == "p3":
        return {"pozo": int(elegir(rng, (6000, 10_000, 15_000, 30_000, 50_000))),
                "lectura": float(elegir(rng, (1.2, 2.0, 3.0, 5.0)))}
    if eid == "p4":
        return {"lectura_ms": float(elegir(rng, (8.0, 12.0, 15.0, 20.0, 30.0))), "ancho_px": 3840, "alto_px": 2160,
                "cruce_s": float(elegir(rng, (1.0, 2.0, 3.0, 4.0))), "fps": int(elegir(rng, (25, 50))),
                "angulo": int(elegir(rng, (90, 180, 270)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        nombre, _ = SENSORES[d["sensor"]]
        return (f"Una cámara con sensor de {nombre} lleva una óptica de {es(d['focal'], 1)} mm, enfocada al infinito. "
                f"a) Calcula el ancho y el alto de la imagen en el sensor. b) Calcula los ángulos de visión horizontal "
                f"y vertical. c) ¿Qué focal daría el mismo ángulo horizontal en el otro formato del capítulo?")
    if eid == "p2":
        return (f"Una óptica de {es(d['focal'], 0)} mm a f/{es(d['n'], 1)} enfoca a {es(d['s'], 1)} m en un sensor de "
                f"formato completo; usa un círculo de confusión de {es(d['coc'], 2)} mm. a) Calcula la distancia "
                f"hiperfocal. b) Calcula los límites cercano y lejano de la zona nítida y su profundidad. c) ¿Qué pasa "
                f"si cierras dos pasos?")
    if eid == "p3":
        return (f"Un píxel tiene un pozo lleno de {es(d['pozo'], 0)} e⁻ y un ruido de lectura de "
                f"{es(d['lectura'], 1)} e⁻ eficaces; desprecia la corriente de oscuridad. a) Calcula su rango "
                f"dinámico en pasos y en dB. b) Calcula la relación señal a ruido con el pozo lleno y con el 18 % del "
                f"pozo. c) ¿Con cuántos electrones la SNR vale 1?")
    if eid == "p4":
        return (f"Una cámara UHD ({d['ancho_px']} × {d['alto_px']}) con obturador de cortinilla lee el cuadro en "
                f"{es(d['lectura_ms'], 0)} ms y graba a {d['fps']} cuadros/s con un ángulo de {d['angulo']}°. En una "
                f"panorámica, un objeto cruza el cuadro de lado a lado en {es(d['cruce_s'], 0)} s. a) ¿A cuántos "
                f"píxeles por segundo se mueve? b) ¿Cuántos píxeles se desplaza la última fila respecto a la primera, "
                f"y cuánto se inclina un poste vertical? c) ¿Qué estela de movimiento deja el objeto en cada cuadro?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan también en soluciones/07.md."""
    if eid == "p1":
        _, (w, h) = SENSORES[d["sensor"]]
        hfov = K.campo_vision(w, d["focal"])
        otro = "FF" if d["sensor"] == "B4" else "B4"
        w2 = SENSORES[otro][1][0]
        return {"ancho": con(w, "mm", 2), "alto": con(h, "mm", 2), "hfov": grados(hfov),
                "vfov": grados(K.campo_vision(h, d["focal"])),
                "equivalente": con(d["focal"] * w2 / w, "mm", 1)}
    if eid == "p2":
        h = K.hiperfocal(d["focal"], d["n"], d["coc"])
        c, l = K.profundidad_campo(d["focal"], d["n"], d["s"], d["coc"])
        c2, l2 = K.profundidad_campo(d["focal"], 2 * d["n"], d["s"], d["coc"])
        fmt = lambda x: "infinito" if math.isinf(x) else con(x, "m", 2)  # noqa: E731
        return {"h": con(h, "m", 1), "cerca": con(c, "m", 2), "lejos": fmt(l),
                "prof": "infinita" if math.isinf(l) else con(l - c, "m", 2),
                "n2": "f/" + es(2 * d["n"], 1), "cerca2": con(c2, "m", 2), "lejos2": fmt(l2),
                "prof2": "infinita" if math.isinf(l2) else con(l2 - c2, "m", 2)}
    if eid == "p3":
        dr = K.rango_dinamico(d["pozo"], d["lectura"])
        return {"dr_pasos": con(dr, "pasos", 1), "dr_db": con(20 * math.log10(d["pozo"] / d["lectura"]), "dB", 1),
                "snr_pozo": es(float(K.snr(d["pozo"], d["lectura"])), 0),
                "snr_18": es(float(K.snr(0.18 * d["pozo"], d["lectura"])), 0),
                "snr_18_db": con(20 * math.log10(float(K.snr(0.18 * d["pozo"], d["lectura"]))), "dB", 1),
                "snr1": con((1 + math.sqrt(1 + 4 * d["lectura"] ** 2)) / 2, "e⁻", 1)}
    if eid == "p4":
        v = d["ancho_px"] / d["cruce_s"]
        sesgo = K.sesgo_cortinilla(v, d["lectura_ms"] / 1000)
        t = K.tiempo_obturador(d["angulo"], d["fps"])
        return {"v": con(v, "px/s", 0), "sesgo": con(sesgo, "px", 1),
                "inclinacion": grados(math.degrees(math.atan(sesgo / d["alto_px"]))),
                "t_exp": "1/" + es(1 / t, 0) + " s", "estela": con(K.desenfoque_movimiento(v, t), "px", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap07-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
