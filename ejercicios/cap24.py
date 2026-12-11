"""Ejercicios paramétricos del capítulo 24 (Transmisión).

Uso: python ejercicios/cap24.py --alumno 12345678 [--soluciones]
     python ejercicios/cap24.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import transmision as T  # noqa: E402
from libro_av.formato import con, es, pc, tasa  # noqa: E402

# Es/N0 ideal en AWGN para PER = 10⁻⁷, trama normal (EN 302 307-1 V1.4.1, tabla 13)
ESN0_S2 = {("QPSK", "3/4"): 4.03, ("8PSK", "2/3"): 6.62, ("8PSK", "3/4"): 7.91,
           ("8PSK", "5/6"): 9.35, ("16APSK", "3/4"): 10.21}
FRAC = {1 / 4: "1/4", 1 / 8: "1/8", 1 / 16: "1/16", 1 / 32: "1/32",
        1 / 2: "1/2", 2 / 3: "2/3", 3 / 4: "3/4", 5 / 6: "5/6", 7 / 8: "7/8"}

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"mod": "64-QAM", "cr": 2 / 3, "gi": 1 / 4},
    "p2": {"rs": 27.5e6, "mod": "8PSK", "cr": "2/3", "rolloff": 0.20, "hd": 8e6},
    "p3": {"pire": 52.0, "d_km": 38_500, "f_ghz": 11.7, "gt": 14.0, "rs": 27.5e6, "rolloff": 0.20,
           "mod": "8PSK", "cr": "2/3", "lluvia": 3.0},
    "p4": {"kbps": 72, "prot": "3-A"},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"mod": elegir(rng, ("16-QAM", "64-QAM")), "cr": elegir(rng, (1 / 2, 2 / 3, 3 / 4, 5 / 6)),
                "gi": elegir(rng, (1 / 4, 1 / 8, 1 / 16, 1 / 32))}
    if eid == "p2":
        return {"rs": elegir(rng, (22e6, 27.5e6, 30e6)), "mod": elegir(rng, ("QPSK", "8PSK")),
                "cr": elegir(rng, ("3/4", "5/6")), "rolloff": elegir(rng, (0.20, 0.25, 0.35)),
                "hd": elegir(rng, (6e6, 8e6, 10e6))}
    if eid == "p3":
        mod, cr = elegir(rng, tuple(ESN0_S2))
        return {"pire": float(elegir(rng, (48.0, 50.0, 52.0, 54.0))), "d_km": int(elegir(rng, (37_500, 38_500, 39_500))),
                "f_ghz": float(elegir(rng, (11.2, 11.7, 12.2))), "gt": float(elegir(rng, (12.0, 14.0, 16.0))),
                "rs": elegir(rng, (22e6, 27.5e6, 30e6)), "rolloff": 0.20, "mod": mod, "cr": cr,
                "lluvia": float(elegir(rng, (2.0, 3.0, 4.0)))}
    if eid == "p4":
        return {"kbps": int(elegir(rng, (48, 56, 64, 72, 80, 96))), "prot": elegir(rng, ("2-A", "3-A", "4-A"))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Un múltiplex DVB-T en modo 8k (6048 portadoras de datos, Tu = 896 µs) usa {d['mod']}, código "
                f"{FRAC[d['cr']]} e intervalo de guarda {FRAC[d['gi']]}. a) Calcula su tasa útil tras el "
                f"Reed-Solomon (204, 188). b) ¿Cuánto dura la guarda? c) ¿Qué distancia máxima puede haber "
                f"entre dos emisores de una red de frecuencia única para que el eco llegue dentro de la guarda?")
    if eid == "p2":
        return (f"Un transpondedor de satélite emite DVB-S2 a {es(d['rs'] / 1e6, 1)} Mbaudios con {d['mod']} "
                f"{d['cr']}, sin pilotos y con factor de caída {es(d['rolloff'], 2)}. a) Calcula la eficiencia "
                f"en bits útiles por símbolo y la tasa útil. b) ¿Qué ancho de banda ocupa? c) ¿Cuántos "
                f"programas de {tasa(d['hd'], 0)} caben (supuesto: sin otros servicios)?")
    if eid == "p3":
        return (f"Un satélite geoestacionario emite con una PIRE de {es(d['pire'], 0)} dBW a {es(d['f_ghz'], 1)} GHz "
                f"hacia una antena a {es(d['d_km'], 0)} km con G/T = {es(d['gt'], 0)} dB/K. La señal es DVB-S2 "
                f"{d['mod']} {d['cr']} a {es(d['rs'] / 1e6, 1)} Mbaudios (ruido en un ancho igual a la velocidad "
                f"de símbolo). a) Calcula la pérdida de espacio libre. b) Calcula C/N en cielo despejado. c) Con "
                f"el Es/N0 ideal de la tabla 13 de EN 302 307-1 ({es(ESN0_S2[(d['mod'], d['cr'])], 2)} dB), "
                f"¿qué margen queda, y queda margen con {es(d['lluvia'], 0)} dB de atenuación por lluvia?")
    if eid == "p4":
        return (f"Un múltiple DAB+ lleva servicios de {d['kbps']} kb/s con protección EEP {d['prot']}. a) ¿Cuántas "
                f"unidades de capacidad (CU) ocupa cada uno? b) ¿Cuántos caben en los 864 CU del múltiple? "
                f"c) ¿Qué tasa queda para el audio HE-AAC de cada servicio tras el Reed-Solomon (120, 110)?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        r = T.dvbt_tasa(d["mod"], d["cr"], d["gi"])
        g = T.guarda_s(896e-6, d["gi"])
        return {"tasa": tasa(r, 2), "guarda": con(g * 1e6, "µs", 0), "sfn": con(T.distancia_sfn(g) / 1e3, "km", 1)}
    if eid == "p2":
        eta = T.dvbs2_eficiencia(d["mod"], d["cr"])
        r = d["rs"] * eta
        return {"eta": con(eta, "b/símbolo", 3), "tasa": tasa(r, 2),
                "ancho": con(T.ancho_ocupado(d["rs"], d["rolloff"]) / 1e6, "MHz", 1),
                "programas": es(math.floor(r / d["hd"]), 0)}
    if eid == "p3":
        L = T.perdida_espacio_libre(d["d_km"] * 1e3, d["f_ghz"] * 1e9)
        cn = T.cn_satelite(d["pire"], L, d["gt"], d["rs"])
        m = cn - ESN0_S2[(d["mod"], d["cr"])]
        return {"perdida": con(L, "dB", 1), "cn": con(cn, "dB", 1), "margen": con(m, "dB", 1),
                "margen_lluvia": con(m - d["lluvia"], "dB", 1)}
    if eid == "p4":
        cu = T.dab_cu(d["kbps"], d["prot"])
        return {"cu": es(cu, 0), "servicios": es(T.DAB_CU // cu, 0),
                "audio": tasa(T.dabplus_audio(d["kbps"]), 1),
                "sobra": es(T.DAB_CU - (T.DAB_CU // cu) * cu, 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap24-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
