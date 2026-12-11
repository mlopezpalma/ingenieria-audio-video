"""Ejercicios paramétricos del capítulo 23 (Continuidad y emisión).

Uso: python ejercicios/cap23.py --alumno 12345678 [--soluciones]
     python ejercicios/cap23.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import continuidad as C  # noqa: E402
from libro_av.formato import bytes_, con, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
NOMBRE = {"integrada": "integrada", "corto_plazo": "corto plazo", "pico": "pico verdadero"}
LIBRO = {
    "p1": {"inicio": "21:30:00:00", "eventos": [("Informativo", "00:28:40:12"), ("Cortinilla", "00:00:05:00"),
                                                ("Bloque publicitario", "00:04:10:00"), ("Autopromoción", "00:00:30:00"),
                                                ("Película, parte 1", "00:41:17:13")]},
    "p2": {"bloques": [(18 * 3600 + 25 * 60, 360), (19 * 3600 + 10 * 60, 420), (20 * 3600 + 5 * 60, 480),
                       (21 * 3600 + 40 * 60, 540), (22 * 3600 + 35 * 60, 600), (23 * 3600 + 30 * 60, 540),
                       (23 * 3600 + 58 * 60, 300)], "autopromo_s": 90},
    "p3": {"integrada": -18.6, "corto_max": -14.9, "pico_tp": -3.2, "programa": -23.6},
    "p4": {"canales": 6, "tasa": 2.5e6, "dias": 90, "copias": 2},
}


def _tc(s: float) -> str:
    return C.cuadros_a_tc(round(s * 25))


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        h = int(rng.integers(18, 23))
        dur = [("Informativo", f"00:{int(rng.integers(20, 35)):02d}:{int(rng.integers(0, 60)):02d}:{int(rng.integers(0, 25)):02d}"),
               ("Cortinilla", "00:00:05:00"),
               ("Bloque publicitario", f"00:0{int(rng.integers(3, 7))}:{int(rng.integers(0, 6)) * 10:02d}:00"),
               ("Autopromoción", f"00:00:{int(rng.integers(2, 6)) * 10:02d}:00"),
               ("Película, parte 1", f"00:{int(rng.integers(35, 55)):02d}:{int(rng.integers(0, 60)):02d}:{int(rng.integers(0, 25)):02d}")]
        return {"inicio": f"{h:02d}:{int(elegir(rng, (0, 15, 30, 45))):02d}:00:00", "eventos": dur}
    if eid == "p2":
        n = int(rng.integers(5, 9))
        cuartos = sorted(rng.choice(np.arange(18 * 4, 24 * 4), n, replace=False))
        return {"bloques": [(int(q) * 900 + 60 * int(rng.integers(0, 4)),
                             int(elegir(rng, (300, 360, 420, 480, 540, 600, 660)))) for q in cuartos],
                "autopromo_s": int(elegir(rng, (60, 90, 120)))}
    if eid == "p3":
        i = round(float(rng.uniform(-21, -15)), 1)
        return {"integrada": i, "corto_max": round(i + float(rng.uniform(1.5, 6.5)), 1),
                "pico_tp": round(float(rng.uniform(-6, -0.5)), 1),
                "programa": round(float(rng.uniform(-24, -22.5)), 1)}
    if eid == "p4":
        return {"canales": int(rng.integers(2, 13)), "tasa": float(elegir(rng, (1e6, 1.5e6, 2e6, 2.5e6, 4e6))),
                "dias": int(elegir(rng, (30, 60, 90, 180, 365))), "copias": int(elegir(rng, (1, 2)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        lista = "; ".join(f"{n} ({t})" for n, t in d["eventos"])
        return (f"Una lista de emisión empieza a las {d['inicio']} (código de tiempo a 25 cuadros/s) con estos eventos "
                f"encadenados: {lista}. a) ¿A qué hora empieza cada evento? b) ¿A qué hora termina el último? "
                f"c) Si el informativo se alarga 1 min 12 s en directo, ¿a qué hora empieza la película?")
    if eid == "p2":
        b = "; ".join(f"{_tc(t)[:5]} ({s} s)" for t, s in d["bloques"])
        return (f"Entre las 18:00 y las 24:00, un canal emite estos bloques de anuncios (hora de inicio y duración): "
                f"{b}. Cada bloque incluye además {d['autopromo_s']} s de autopromoción, que no se cuentan en la "
                f"duración dada. a) ¿Cuántos minutos de publicidad computable suma la franja? b) ¿Cumple el límite "
                f"del artículo 137.1 de la Ley 13/2022 (72 min entre las 18:00 y las 24:00)? c) ¿Cuántos minutos "
                f"quedan libres, o cuántos sobran?")
    if eid == "p3":
        return (f"Un anuncio mide {es(d['integrada'], 1)} LUFS de sonoridad integrada, {es(d['corto_max'], 1)} LUFS "
                f"de sonoridad a corto plazo máxima y {es(d['pico_tp'], 1)} dBTP de pico verdadero. El programa "
                f"anterior mide {es(d['programa'], 1)} LUFS. a) ¿Qué ganancia lo lleva a −23 LUFS? b) ¿Cuánto miden "
                f"después el corto plazo máximo y el pico verdadero? ¿Cumple R 128 s1? c) ¿Cumple el artículo 121.4 "
                f"de la Ley 13/2022 frente al programa? ¿Qué ganancia haría falta para igualarlo?")
    if eid == "p4":
        return (f"Un centro de continuidad graba para su registro {d['canales']} canales sin parar, a "
                f"{es(d['tasa'] / 1e6, 1)} Mb/s cada uno, y conserva {d['dias']} días, "
                f"{'con una sola copia' if d['copias'] == 1 else 'con dos copias completas'}. a) ¿Cuánto ocupa un día de un canal? b) ¿Cuánto almacenamiento hace falta "
                f"en total, en TB (10¹² bytes)? c) ¿Cuántos discos de 20 TB, si se llenan como mucho al 80 %?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        duraciones = [t for _, t in d["eventos"]]
        h = C.horario(d["inicio"], duraciones)
        largo = list(duraciones)
        largo[0] = C.cuadros_a_tc(C.tc_a_cuadros(largo[0]) + 72 * 25)
        h2 = C.horario(d["inicio"], largo)
        return {"inicios": ", ".join(h[:-1]), "fin": h[-1], "pelicula": h[-2],
                "pelicula_tarde": h2[-2], "fin_tarde": h2[-1]}
    if eid == "p2":
        ev = [(t, s, "anuncio") for t, s in d["bloques"]] + [(t + s, d["autopromo_s"], "autopromocion")
                                                             for t, s in d["bloques"]]
        m = C.minutos_publicidad(ev)["18-24"]
        return {"minutos": con(m["minutos"], "min", 1), "cumple": "sí" if m["cumple"] else "no",
                "margen": con(abs(m["limite"] - m["minutos"]), "min", 1)}
    if eid == "p3":
        g = C.ganancia_a_objetivo(d["integrada"])
        st, tp = d["corto_max"] + g, d["pico_tp"] + g
        ok = C.cumple_r128_s1(-23.0, st, tp)
        g2 = d["programa"] - d["integrada"]
        return {"ganancia": con(g, "dB", 1), "corto": con(st, "LUFS", 1), "pico": con(tp, "dBTP", 1),
                "s1": "sí" if all(ok.values()) else "no (" + ", ".join(NOMBRE[k] for k, v in ok.items() if not v) + ")",
                "art121": "sí" if -23.0 <= d["programa"] else "no", "ganancia_programa": con(g2, "dB", 1)}
    if eid == "p4":
        dia = C.almacenamiento_registro(d["tasa"], 1)
        total = C.almacenamiento_registro(d["tasa"], d["dias"], d["canales"]) * d["copias"]
        return {"dia": bytes_(dia, 1), "total": bytes_(total, 1),
                "discos": es(-(-total // (0.8 * 20e12)), 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap23-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
