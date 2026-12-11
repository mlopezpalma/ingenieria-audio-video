"""Ejercicios paramétricos del capítulo 18 (Edición no lineal y gestión de medios).

Uso: python ejercicios/cap18.py --alumno 12345678 [--soluciones]
     python ejercicios/cap18.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import medios as M  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, tasa  # noqa: E402

# Tasas objetivo de ProRes (libro blanco de Apple, abril de 2022), en b/s:
PRORES = {("1080", 25): {"proxy": 38e6, "hq": 184e6},
          ("1080", 50): {"proxy": 76e6, "hq": 367e6},
          ("UHD", 25): {"proxy": 151e6, "hq": 737e6},
          ("UHD", 50): {"proxy": 303e6, "hq": 1475e6}}

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"formato": "UHD", "fps": 25, "camaras": 3, "dias": 4, "horas_dia": 5.0},
    "p2": {"tc": "01:23:45:12", "tc_df": "01:23:45;12"},
    "p3": {"puestos": 8, "flujos": 4, "formato": "UHD", "fps": 25, "margen": 0.3},
    "p4": {"tb": 120.0, "generacion": "LTO-9", "copias": 2},
}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"formato": elegir(rng, ("1080", "UHD")), "fps": elegir(rng, (25, 50)),
                "camaras": int(rng.integers(2, 6)), "dias": int(rng.integers(2, 8)),
                "horas_dia": float(elegir(rng, (3.0, 4.0, 5.0, 6.0)))}
    if eid == "p2":
        h, m, s, f = (int(rng.integers(0, 3)), int(rng.integers(0, 60)),
                      int(rng.integers(0, 60)), int(rng.integers(2, 25)))
        tc = f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"
        return {"tc": tc, "tc_df": tc[:8] + ";" + tc[9:]}
    if eid == "p3":
        return {"puestos": int(rng.integers(3, 13)), "flujos": int(elegir(rng, (1, 2, 4, 9))),
                "formato": elegir(rng, ("1080", "UHD")), "fps": elegir(rng, (25, 50)),
                "margen": float(elegir(rng, (0.2, 0.3, 0.5)))}
    if eid == "p4":
        return {"tb": float(elegir(rng, (40.0, 80.0, 120.0, 250.0, 400.0))),
                "generacion": elegir(rng, ("LTO-9", "LTO-10")), "copias": int(elegir(rng, (2, 3)))}
    raise KeyError(eid)


def _fmt(d):
    return ("1920×1080" if d["formato"] == "1080" else "3840×2160") + f" a {d['fps']}p"


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        hq = PRORES[(d["formato"], d["fps"])]
        return (f"Un documental se rueda con {d['camaras']} cámaras durante {d['dias']} días, "
                f"{es(d['horas_dia'], 1)} h de grabación por cámara y día, en ProRes 422 HQ {_fmt(d)} "
                f"({tasa(hq['hq'], 0)} según Apple). Los proxies son ProRes 422 Proxy a 1920×1080 y la misma "
                f"cadencia ({tasa(PRORES[('1080', d['fps'])]['proxy'], 0)}). a) ¿Cuánto ocupa el material de "
                f"cámara? b) ¿Y los proxies? c) ¿Qué fracción del original ocupan los proxies?")
    if eid == "p2":
        return (f"a) ¿Qué número de cuadro corresponde al código de tiempo {d['tc']} a 25 cuadros/s? "
                f"b) ¿Y a {d['tc_df']} en 29,97 cuadros/s con cuadro perdido? c) ¿Y al mismo "
                f"código a 30 cuadros/s sin cuadro perdido? Explica la diferencia.")
    if eid == "p3":
        hq = PRORES[(d["formato"], d["fps"])]["hq"]
        return (f"Una sala de edición tiene {d['puestos']} puestos que reproducen, cada uno, hasta {d['flujos']} "
                f"flujos de ProRes 422 HQ {_fmt(d)} ({tasa(hq, 0)}) a la vez (edición multicámara). "
                f"a) ¿Qué ancho de banda de lectura necesita el almacenamiento compartido, con un margen del "
                f"{es(100 * d['margen'], 0)} %? b) ¿Cabe en un enlace de 10 Gb/s (1,25 GB/s)? c) ¿Y si los "
                f"puestos editan con ProRes 422 Proxy a 1920×1080 ({tasa(PRORES[('1080', d['fps'])]['proxy'], 0)})?")
    if eid == "p4":
        cap, vel = M.LTO[d["generacion"]]
        return (f"Hay que archivar {es(d['tb'], 0)} TB de material en cintas {d['generacion']} "
                f"({bytes_(cap, 0)} y {es(vel / 1e6, 0)} MB/s nativos), con {d['copias']} copias en lugares "
                f"distintos. a) ¿Cuántas cintas hacen falta? b) ¿Cuánto tarda en escribirse una copia con una "
                f"sola unidad a la tasa nativa? c) ¿Por qué no conviene contar con la compresión de la cinta "
                f"para el vídeo ya comprimido?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan en soluciones/18.md."""
    if eid == "p1":
        seg = d["camaras"] * d["dias"] * d["horas_dia"] * 3600
        hq = T.almacenamiento(PRORES[(d["formato"], d["fps"])]["hq"], seg)
        px = T.almacenamiento(PRORES[("1080", d["fps"])]["proxy"], seg)
        return {"horas": con(seg / 3600, "h", 0), "hq": bytes_(hq, 1), "proxy": bytes_(px, 1),
                "fraccion": con(100 * px / hq, "%", 1)}
    if eid == "p2":
        return {"n25": es(M.tc_a_cuadros(d["tc"], 25), 0),
                "ndf_df": es(M.tc_a_cuadros(d["tc_df"], 30, True), 0),
                "n30": es(M.tc_a_cuadros(d["tc"], 30), 0),
                "dif": es(M.tc_a_cuadros(d["tc"], 30) - M.tc_a_cuadros(d["tc_df"], 30, True), 0)}
    if eid == "p3":
        hq = M.flujos_simultaneos(d["puestos"], d["flujos"], PRORES[(d["formato"], d["fps"])]["hq"],
                                  d["margen"])
        px = M.flujos_simultaneos(d["puestos"], d["flujos"], PRORES[("1080", d["fps"])]["proxy"],
                                  d["margen"])
        return {"hq": con(hq / 1e9, "GB/s", 2), "hq_cabe": "sí" if hq <= 1.25e9 else "no",
                "hq_enlaces": es(-(-hq // 1.25e9), 0), "proxy": con(px / 1e6, "MB/s", 0),
                "proxy_cabe": "sí" if px <= 1.25e9 else "no"}
    if eid == "p4":
        n, h = M.cintas(d["tb"] * 1e12, d["generacion"], d["copias"])
        return {"cintas": es(n, 0), "horas": con(h, "h", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap18-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
