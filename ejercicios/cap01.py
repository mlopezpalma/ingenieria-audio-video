"""Ejercicios paramétricos del capítulo 1 (La cadena audiovisual).

Uso: python ejercicios/cap01.py --alumno 12345678            # enunciados para ese estudiante
     python ejercicios/cap01.py --alumno 12345678 --soluciones   # y sus soluciones (profesor o autocorrección)
     python ejercicios/cap01.py --libro --soluciones            # la versión impresa del libro
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, tasa  # noqa: E402

# Tasa objetivo de Apple ProRes 422 HQ a 1920×1080 (white paper «Apple ProRes», abril de 2022):
PRORES_HQ_1080 = {25: 184e6, 29.97: 220e6, 50: 367e6}

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"canales": 96, "fs": 48_000, "bits": 24, "horas": 1.5},
    "p2": {"ancho": 1920, "alto": 1080, "fps": 50, "a": ("4:2:2", 10), "b": ("4:2:0", 8)},
    "p3": {"camaras": 6, "horas": 8.0, "fps": 50, "margen": 0.3},
    "p4": {"fps": 50, "cuadros_camara": 1, "cuadros_mezclador": 1, "codificador_s": 0.8,
           "segmento_s": 6.0, "segmentos_bufer": 3, "red_s": 0.3},
}


def khz(fs: float) -> str:
    return con(fs / 1000, "kHz", 0 if fs % 1000 == 0 else 1)


def cuadros(n: int) -> str:
    return f"{n} cuadro" + ("" if n == 1 else "s")


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"canales": elegir(rng, (6, 16, 24, 48, 64, 96, 128)), "fs": elegir(rng, (44_100, 48_000)),
                "bits": elegir(rng, (16, 24)), "horas": float(elegir(rng, (0.5, 1.0, 1.5, 2.0, 3.0)))}
    if eid == "p2":
        a = elegir(rng, (("4:2:2", 10), ("4:4:4", 12), ("4:2:2", 12)))
        b = elegir(rng, (("4:2:0", 8), ("4:2:0", 10)))
        w, h = elegir(rng, ((1920, 1080), (3840, 2160), (1280, 720)))
        return {"ancho": w, "alto": h, "fps": elegir(rng, (25, 50, 60)), "a": a, "b": b}
    if eid == "p3":
        return {"camaras": int(rng.integers(2, 7)), "horas": float(elegir(rng, (2.0, 3.0, 4.0, 6.0, 8.0))),
                "fps": elegir(rng, (25, 29.97, 50)), "margen": float(elegir(rng, (0.2, 0.25, 0.3, 0.5)))}
    if eid == "p4":
        return {"fps": elegir(rng, (25, 50, 60)), "cuadros_camara": int(rng.integers(1, 3)),
                "cuadros_mezclador": int(rng.integers(1, 4)), "codificador_s": float(elegir(rng, (0.5, 0.8, 1.0, 1.5))),
                "segmento_s": float(elegir(rng, (2.0, 4.0, 6.0))), "segmentos_bufer": int(rng.integers(2, 4)),
                "red_s": float(elegir(rng, (0.1, 0.2, 0.3, 0.5)))}
    raise KeyError(eid)


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una grabación en directo lleva {d['canales']} canales de audio PCM a {khz(d['fs'])} y "
                f"{d['bits']} bits. a) Calcula su tasa binaria. b) Calcula cuánto ocupan {es(d['horas'], 1)} h "
                f"de grabación, en GB (10⁹ bytes). c) ¿Cuántos enlaces MADI hacen falta para llevar los canales "
                f"del escenario a la sala de control? (MADI: hasta 64 canales a 48 kHz, cada uno en una subtrama "
                f"de 32 bits.)")
    if eid == "p2":
        (ma, ba), (mb, bb) = d["a"], d["b"]
        return (f"Una señal de {d['ancho']}×{d['alto']} a {d['fps']} cuadros/s se graba en {ma} con {ba} bits y "
                f"se entrega en {mb} con {bb} bits, sin comprimir. a) Calcula la tasa de la imagen activa en los "
                f"dos casos. b) ¿Qué fracción de la tasa se ahorra con el submuestreo y la reducción de bits? "
                f"c) ¿Cuánto ocupa un minuto en cada caso?")
    if eid == "p3":
        return (f"Un rodaje de {d['camaras']} cámaras graba {es(d['horas'], 1)} h cada una en Apple ProRes 422 HQ "
                f"a 1920×1080 y {es(d['fps'], 2 if d['fps'] % 1 else 0)} cuadros/s progresivos (tasa objetivo del white paper "
                f"de Apple: {tasa(PRORES_HQ_1080[d['fps']], 0)}). a) ¿Cuánto ocupa el material? b) Con un margen "
                f"del {es(100 * d['margen'], 0)} % para copias y proxies, ¿cuántos discos de 8 TB hacen falta? "
                f"c) ¿Cuánto tarda la copia de seguridad a 250 MB/s sostenidos?")
    if eid == "p4":
        return (f"Supón una cadena de directo por streaming a {d['fps']} cuadros/s: la cámara retrasa "
                f"{cuadros(d['cuadros_camara'])}, el mezclador {cuadros(d['cuadros_mezclador'])}, el codificador "
                f"{es(d['codificador_s'], 1)} s, la red y la CDN {es(d['red_s'], 1)} s, y el reproductor espera a "
                f"tener {d['segmentos_bufer']} segmentos de {es(d['segmento_s'], 0)} s antes de empezar, más el "
                f"segmento que se está formando. a) Calcula la latencia total de extremo a extremo. b) ¿Qué "
                f"fracción se debe a los segmentos? c) ¿Qué latencia queda con segmentos de 1 s?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    """Solución numérica, ya formateada. Las claves se usan también en soluciones/01.md."""
    if eid == "p1":
        r = T.pcm(d["fs"], d["bits"], d["canales"])
        trampa = T.madi(48_000, 64) // (d["fs"] * d["bits"])   # el error típico: repartir bits, no subtramas
        return {"tasa": tasa(r, 3), "ocupa": bytes_(T.almacenamiento(r, 3600 * d["horas"]), 2),
                "enlaces": es(-(-d["canales"] // 64), 0), "trampa": es(trampa, 0)}
    if eid == "p2":
        (ma, ba), (mb, bb) = d["a"], d["b"]
        ra = T.video_activo(d["ancho"], d["alto"], d["fps"], ba, ma)
        rb = T.video_activo(d["ancho"], d["alto"], d["fps"], bb, mb)
        return {"tasa_a": tasa(ra, 3), "tasa_b": tasa(rb, 3), "ahorro": con(100 * (1 - rb / ra), "%", 1),
                "min_a": bytes_(T.almacenamiento(ra, 60), 1), "min_b": bytes_(T.almacenamiento(rb, 60), 1)}
    if eid == "p3":
        r = PRORES_HQ_1080[d["fps"]]
        total = T.almacenamiento(r, 3600 * d["horas"]) * d["camaras"]
        con_margen = total * (1 + d["margen"])
        discos = -(-con_margen // 8e12)
        return {"total": bytes_(total, 2), "con_margen": bytes_(con_margen, 2), "discos": es(discos, 0),
                "copia_h": con(total / 250e6 / 3600, "h", 1)}
    if eid == "p4":
        cuadros = (d["cuadros_camara"] + d["cuadros_mezclador"]) / d["fps"]
        seg = d["segmento_s"] * (d["segmentos_bufer"] + 1)
        total = cuadros + d["codificador_s"] + d["red_s"] + seg
        corto = cuadros + d["codificador_s"] + d["red_s"] + 1.0 * (d["segmentos_bufer"] + 1)
        return {"cuadros": con(1000 * cuadros, "ms", 0), "segmentos": con(seg, "s", 1), "total": con(total, "s", 1),
                "fraccion": con(100 * seg / total, "%", 0), "corto": con(corto, "s", 1)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap01-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
