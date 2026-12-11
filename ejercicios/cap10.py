"""Ejercicios paramétricos del capítulo 10 (Mesas y flujo de señal).

Uso: python ejercicios/cap10.py --alumno 12345678 [--soluciones]
     python ejercicios/cap10.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import mesa as M  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3")
LIBRO = {
    "p1": {"v": 1.228, "alineacion": 18.0},
    "p2": {"sens_mv": 2.0, "spl": 110.0, "pico_dbfs": -10.0,
           "alineacion": 18.0, "ein": -128.0},
    "p3": {"canales": 24, "ruido_dbfs": -100.0, "nivel_dbfs": -18.0},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"v": float(elegir(rng, (0.245, 0.775, 1.228, 2.0, 3.0,
                                        6.15))),
                "alineacion": float(elegir(rng, (18.0, 20.0, 24.0)))}
    if eid == "p2":
        return {"sens_mv": float(elegir(rng, (1.5, 2.0, 2.5, 10.0, 20.0,
                                              30.0))),
                "spl": float(elegir(rng, (94.0, 100.0, 110.0, 120.0))),
                "pico_dbfs": float(elegir(rng, (-12.0, -10.0, -6.0))),
                "alineacion": float(elegir(rng, (18.0, 20.0))),
                "ein": float(elegir(rng, (-130.0, -128.0, -125.0)))}
    if eid == "p3":
        return {"canales": int(elegir(rng, (8, 16, 24, 32, 48, 64))),
                "ruido_dbfs": float(elegir(rng, (-110.0, -100.0, -90.0))),
                "nivel_dbfs": float(elegir(rng, (-24.0, -20.0, -18.0)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una salida de línea da {con(d['v'], 'V', 3)} eficaces. "
                f"La instalación alinea 0 dBFS con +{es(d['alineacion'], 0)}"
                f" dBu. a) Expresa el nivel en dBu y en dBV. b) ¿A cuántos "
                f"dBFS corresponde? c) ¿Qué tensión eficaz da un tono a "
                f"0 dBFS en esa instalación?")
    if eid == "p2":
        return (f"Un micrófono de {con(d['sens_mv'], 'mV/Pa', 1)} recoge una "
                f"voz con picos equivalentes a un tono de "
                f"{con(d['spl'], 'dB SPL', 0)}. El previo tiene un ruido "
                f"equivalente de entrada de {con(d['ein'], 'dBu', 0)} y "
                f"el conversor alinea 0 dBFS con "
                f"+{es(d['alineacion'], 0)} dBu. a) ¿Qué nivel da el "
                f"micrófono, en dBu? b) ¿Qué ganancia debe dar el previo "
                f"para que los picos queden a {con(d['pico_dbfs'], 'dBFS', 0)}"
                f"? c) ¿Qué relación señal a ruido tiene el canal a la "
                f"salida del previo, si solo cuenta su ruido?")
    if eid == "p3":
        return (f"Una mezcla digital suma {d['canales']} canales en un bus. "
                f"Cada canal tiene un ruido de fondo de "
                f"{con(d['ruido_dbfs'], 'dBFS', 0)} y lleva un tono de "
                f"{con(d['nivel_dbfs'], 'dBFS', 0)}. a) ¿A qué nivel queda el "
                f"ruido del bus? b) ¿A qué nivel llega el bus si los tonos "
                f"son iguales y están en fase? ¿Y si son señales "
                f"independientes del mismo nivel? c) ¿Cuántos decibelios "
                f"hay que bajar los faders para que la suma coherente no "
                f"pase de −6 dBFS?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        n = M.dbu(d["v"])
        return {"dbu": con(n, "dBu", 1),
                "dbv": con(20 * math.log10(d["v"]), "dBV", 1),
                "dbfs": con(M.dbfs_de_dbu(n, d["alineacion"]), "dBFS", 1),
                "v0": con(M.v_dbu(d["alineacion"]), "V", 2)}
    if eid == "p2":
        n = M.dbu(M.v_micro(d["sens_mv"] / 1000, d["spl"]))
        g = d["pico_dbfs"] + d["alineacion"] - n
        return {"micro": con(n, "dBu", 1), "ganancia": con(g, "dB", 1),
                "snr": con(n - d["ein"], "dB", 1)}
    if eid == "p3":
        rb = d["ruido_dbfs"] + M.suma_bus(d["canales"], False)
        coh = d["nivel_dbfs"] + M.suma_bus(d["canales"], True)
        inc = d["nivel_dbfs"] + M.suma_bus(d["canales"], False)
        return {"ruido": con(rb, "dBFS", 1), "coherente": con(coh, "dBFS", 1),
                "incoherente": con(inc, "dBFS", 1),
                "bajar": con(max(0.0, coh + 6), "dB", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap10-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
