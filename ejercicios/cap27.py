"""Ejercicios paramétricos del capítulo 27 (Proyecto integrador).

Uso: python ejercicios/cap27.py --alumno 12345678 [--soluciones]
     python ejercicios/cap27.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import acustica as AC  # noqa: E402
from libro_av.formato import bytes_, con, es, tasa  # noqa: E402

# Apple ProRes 422 HQ a 1920×1080 (libro blanco, abril de 2022)
PRORES_HQ_1080 = {25: 184e6, 50: 367e6}

# tasa total de la escalera medida en el laboratorio 25 (vídeo y audio)
_L25 = Path(__file__).resolve().parents[1] / "resultados" / \
    "25_escalera_hls.json"
ESCALERA_LAB = sum(c["tasa_media_bps"] for c in
                   json.loads(_L25.read_text())["calidades"])

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"l": 5.0, "w": 4.0, "h": 2.8, "t_obj": 0.3,
           "alfa_sala": 0.06, "alfa_panel": 0.9, "s_panel": 0.72},
    "p2": {"tasa_video": 6e6, "tasa_audio": 128e3, "sobrecarga": 0.25,
           "margen": 2.0, "copias": 1},
    "p3": {"camaras": 2, "fps": 25, "horas": 1.5, "pistas": 4,
           "fs": 48_000, "bits": 24},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"l": float(elegir(rng, (4.0, 5.0, 6.0, 7.0))),
                "w": float(elegir(rng, (3.0, 3.5, 4.0, 4.5))),
                "h": float(elegir(rng, (2.6, 2.8, 3.0))),
                "t_obj": float(elegir(rng, (0.25, 0.3, 0.35))),
                "alfa_sala": float(elegir(rng, (0.04, 0.06, 0.08))),
                "alfa_panel": float(elegir(rng, (0.8, 0.9))),
                "s_panel": float(elegir(rng, (0.72, 0.6, 1.0)))}
    if eid == "p2":
        return {"tasa_video": float(elegir(rng, (3e6, 4.5e6, 6e6, 8e6))),
                "tasa_audio": float(elegir(rng, (96e3, 128e3, 192e3))),
                "sobrecarga": float(elegir(rng, (0.1, 0.25, 0.5))),
                "margen": float(elegir(rng, (1.5, 2.0))),
                "copias": int(elegir(rng, (1, 2)))}
    if eid == "p3":
        return {"camaras": int(rng.integers(1, 5)),
                "fps": int(elegir(rng, (25, 50))),
                "horas": float(elegir(rng, (0.5, 1.0, 1.5, 2.0))),
                "pistas": int(elegir(rng, (2, 4, 8))),
                "fs": 48_000, "bits": 24}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"El estudio es una sala de {es(d['l'], 1)} × "
                f"{es(d['w'], 1)} × {es(d['h'], 1)} m con un coeficiente "
                f"de absorción medio de {es(d['alfa_sala'], 2)} "
                f"(supuesto, a 1 kHz). Se quiere un tiempo de "
                f"reverberación de {es(d['t_obj'], 2)} s. a) Calcula el "
                f"tiempo de reverberación actual con la fórmula de "
                f"Sabine. b) ¿Qué área de absorción hace falta? c) "
                f"¿Cuántos paneles de {es(d['s_panel'], 2)} m² con "
                f"α = {es(d['alfa_panel'], 1)} hay que colgar? (Cada "
                f"panel tapa pared que ya absorbía.)")
    if eid == "p2":
        return (f"El estudio envía su programa por SRT a un "
                f"transcodificador en la nube: vídeo a "
                f"{tasa(d['tasa_video'], 1)} y audio a "
                f"{tasa(d['tasa_audio'], 0)}, con un "
                f"{es(100 * d['sobrecarga'], 0)} % de sobrecarga de "
                f"retransmisiones y cabeceras (supuesto) y "
                f"{d['copias']} envío(s) simultáneo(s). a) ¿Qué tasa "
                f"sale del estudio? b) Con un margen de "
                f"{es(d['margen'], 1)} veces, ¿qué subida contratada "
                f"hace falta? c) ¿Y si se codificara en el estudio la "
                f"escalera completa del laboratorio 25 "
                f"({tasa(ESCALERA_LAB, 2)} de vídeo y audio) con la "
                f"misma sobrecarga y margen?")
    if eid == "p3":
        return (f"Se graban {d['camaras']} cámaras aisladas en ProRes "
                f"422 HQ 1080p{d['fps']} (tasa objetivo de Apple: "
                f"{tasa(PRORES_HQ_1080[d['fps']], 0)}) durante "
                f"{es(d['horas'], 1)} h, más {d['pistas']} pistas de "
                f"audio PCM a 48 kHz y 24 bits. a) ¿Cuánto ocupa el "
                f"vídeo? b) ¿Y el audio? c) El original y dos copias "
                f"van en tres discos de 4 TB distintos: ¿cuántas "
                f"sesiones como esta caben antes de cambiarlos?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución ya formateada; claves usadas en soluciones/27.md."""
    if eid == "p1":
        v = d["l"] * d["w"] * d["h"]
        s = 2 * (d["l"] * d["w"] + d["l"] * d["h"] + d["w"] * d["h"])
        a0 = s * d["alfa_sala"]
        a_obj = AC.k_sabine() * v / d["t_obj"]
        n = math.ceil((a_obj - a0) / (d["s_panel"]
                                      * (d["alfa_panel"] - d["alfa_sala"])))
        return {"v": con(v, "m³", 1), "s": con(s, "m²", 1),
                "t0": con(AC.sabine(v, a0), "s", 2),
                "a_obj": con(a_obj, "m²", 1), "paneles": es(n, 0)}
    if eid == "p2":
        f = (1 + d["sobrecarga"]) * d["copias"]
        sale = (d["tasa_video"] + d["tasa_audio"]) * f
        esc = ESCALERA_LAB * f
        return {"sale": tasa(sale, 2), "subida": tasa(sale * d["margen"], 1),
                "escalera": tasa(esc * d["margen"], 1)}
    if eid == "p3":
        vb = (d["camaras"] * PRORES_HQ_1080[d["fps"]]
              * d["horas"] * 3600 / 8)
        ab = d["pistas"] * d["fs"] * d["bits"] * d["horas"] * 3600 / 8
        sesiones = math.floor(4e12 / (vb + ab))
        return {"video": bytes_(vb, 1), "audio": bytes_(ab, 2),
                "sesiones": es(sesiones, 0)}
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
                                                    f"cap27-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(
                f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
