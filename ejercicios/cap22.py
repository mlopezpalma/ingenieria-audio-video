"""Ejercicios paramétricos del capítulo 22 (Producción en directo).

Uso: python ejercicios/cap22.py --alumno 12345678 [--soluciones]
     python ejercicios/cap22.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import directo as D  # noqa: E402
from libro_av import tasas as T  # noqa: E402
from libro_av.formato import bytes_, con, es, tasa  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
LIBRO = {
    "p1": {"km": 600, "fps": 50, "cuadros_camara": 1, "cod_ms": 2.0, "red_ms": 1.0, "cuadros_mezclador": 1},
    "p2": {"fps": 150, "real_s": 4.0, "salida": 50, "tasa": 600e6, "canales": 8, "horas": 3.0},
    "p3": {"camaras": 12, "formato": (1920, 1080, 50), "comp": 10, "cab": 0.05, "enlace": 10e9},
    "p4": {"relleno": 0.92, "alfa": 0.5, "fondo": 0.20},
}
FORMATOS = ((1920, 1080, 50), (1920, 1080, 25), (3840, 2160, 50))


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"km": int(elegir(rng, (100, 300, 600, 900, 1200))), "fps": elegir(rng, (25, 50)),
                "cuadros_camara": int(rng.integers(0, 2)), "cod_ms": float(elegir(rng, (0.5, 1.0, 2.0, 5.0))),
                "red_ms": float(elegir(rng, (0.5, 1.0, 2.0))), "cuadros_mezclador": int(rng.integers(1, 3))}
    if eid == "p2":
        return {"fps": elegir(rng, (100, 150, 200, 300)), "real_s": float(elegir(rng, (2.0, 3.0, 4.0, 5.0))),
                "salida": 50, "tasa": float(elegir(rng, (400e6, 600e6, 800e6))),
                "canales": int(elegir(rng, (4, 6, 8, 12))), "horas": float(elegir(rng, (2.0, 3.0, 4.0)))}
    if eid == "p3":
        return {"camaras": int(rng.integers(6, 25)), "formato": elegir(rng, FORMATOS),
                "comp": int(elegir(rng, (1, 4, 8, 10, 15))), "cab": 0.05, "enlace": float(elegir(rng, (10e9, 25e9, 100e9)))}
    if eid == "p4":
        return {"relleno": round(float(rng.uniform(0.6, 1.0)), 2), "alfa": round(float(rng.uniform(0.2, 0.8)), 2),
                "fondo": round(float(rng.uniform(0.05, 0.5)), 2)}
    raise KeyError(eid)


def _cuadros(n: int) -> str:
    return f"{n} cuadro" + ("" if n == 1 else "s")


def _fmt(f):
    w, h, fps = f
    return f"{h}p{fps}" if w != 3840 else f"2160p{fps}"


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"Una producción remota lleva las cámaras de un estadio a un control a {d['km']} km por fibra "
                f"(índice de grupo 1,4682). A {d['fps']} cuadros/s, la cámara retrasa "
                f"{_cuadros(d['cuadros_camara'])}; cada codificador y cada decodificador JPEG XS, {es(d['cod_ms'], 1)} ms (supuesto); "
                f"la red, {es(d['red_ms'], 1)} ms en cada sentido; el mezclador, {_cuadros(d['cuadros_mezclador'])}. "
                f"a) Calcula el retardo de propagación en un sentido. b) ¿Cuánto tarda la imagen de la cámara en "
                f"salir del mezclador? c) El programa vuelve al estadio por el mismo camino para el monitor del "
                f"presentador: ¿qué retardo ve el presentador entre lo que hace y lo que ve en el monitor?")
    if eid == "p2":
        return (f"Una cámara de alta cadencia graba a {d['fps']} cuadros/s y se emite a {d['salida']} cuadros/s. "
                f"a) ¿Cuántas veces más lenta se ve la acción, y cuánto dura en antena una jugada de "
                f"{es(d['real_s'], 0)} s? b) Con el obturador abierto la mitad del periodo de cuadro (180°), "
                f"¿cuánto dura la exposición y cuántos pasos de luz se pierden frente a la misma cámara a "
                f"{d['salida']} cuadros/s? c) Un servidor de repetición graba {d['canales']} canales a "
                f"{tasa(d['tasa'], 0)} cada uno durante {es(d['horas'], 0)} h: ¿cuánto almacenamiento necesita?")
    if eid == "p3":
        w, h, fps = d["formato"]
        comp = "sin comprimir (ST 2110-20)" if d["comp"] == 1 else f"comprimidas {d['comp']}:1 con JPEG XS (supuesto)"
        return (f"Una producción remota envía {d['camaras']} cámaras {_fmt(d['formato'])} 4:2:2 de 10 bits "
                f"{comp}, con un {es(100 * d['cab'], 0)} % de cabeceras, por enlaces de {tasa(d['enlace'], 0)} "
                f"cargados como mucho al 90 %. a) ¿Qué tasa ocupa cada cámara? b) ¿Y todas juntas? c) ¿Cuántos "
                f"enlaces hacen falta, y cuántos con la protección de ST 2022-7, que duplica cada flujo por una "
                f"segunda red?")
    if eid == "p4":
        return (f"Un mezclador recibe de un generador de gráficos un relleno de luminancia {es(d['relleno'], 2)} "
                f"(valor normalizado, 0 = negro y 1 = blanco) premultiplicado por una clave α = {es(d['alfa'], 2)} "
                f"en un píxel de borde; el fondo vale {es(d['fondo'], 2)}. a) Calcula la salida correcta. b) Calcula "
                f"la salida si el mezclador trata el relleno como recto. c) Expresa el error en códigos de 10 bits "
                f"de rango estrecho (876 códigos entre el negro y el blanco).")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        prop = D.retardo_fibra(d["km"])
        cuadro = 1 / d["fps"]
        ida = d["cuadros_camara"] * cuadro + 2 * d["cod_ms"] / 1e3 + d["red_ms"] / 1e3 + prop
        salida = ida + d["cuadros_mezclador"] * cuadro
        vuelta = salida + 2 * d["cod_ms"] / 1e3 + d["red_ms"] / 1e3 + prop
        return {"prop": con(prop * 1e3, "ms", 2), "salida": con(salida * 1e3, "ms", 1),
                "vuelta": con(vuelta * 1e3, "ms", 1), "vuelta_cuadros": es(vuelta / cuadro, 1)}
    if eid == "p2":
        f = D.factor_lento(d["fps"], d["salida"])
        exp = 1 / (2 * d["fps"])
        return {"factor": es(f, 0 if f == int(f) else 1), "antena": con(D.duracion_repeticion(d["real_s"], d["fps"], d["salida"]), "s", 0),
                "exposicion": con(exp * 1e3, "ms", 2), "pasos": es(math.log2(d["fps"] / d["salida"]), 2),
                "almacen": bytes_(D.almacenamiento_repeticion(d["tasa"], d["canales"], d["horas"]), 2)}
    if eid == "p3":
        w, h, fps = d["formato"]
        uno = T.video_activo(w, h, fps, 10, "4:2:2") / d["comp"] * (1 + d["cab"])
        total = uno * d["camaras"]
        enlaces = math.ceil(total / (0.9 * d["enlace"]))
        if uno > 0.9 * d["enlace"]:
            enlaces = d["camaras"] * math.ceil(uno / (0.9 * d["enlace"]))
        return {"una": tasa(uno, 2), "total": tasa(total, 2), "enlaces": es(enlaces, 0), "enlaces_2022": es(2 * enlaces, 0)}
    if eid == "p4":
        a, F, B = d["alfa"], d["relleno"], d["fondo"]
        bien = F * a + B * (1 - a)
        mal = F * a * a + B * (1 - a)
        return {"bien": es(bien, 3), "mal": es(mal, 3), "error": con(876 * (mal - bien), "códigos", 0),
                "bien_cod": es(D.a_codigos_10bit(bien), 0), "mal_cod": es(D.a_codigos_10bit(mal), 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap22-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
