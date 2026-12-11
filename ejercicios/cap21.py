"""Ejercicios paramétricos del capítulo 21 (Gráficos, subtítulos y accesibilidad).

Uso: python ejercicios/cap21.py --alumno 12345678 [--soluciones]
     python ejercicios/cap21.py --libro --soluciones
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ejercicios.comun import elegir, rng_de  # noqa: E402
from libro_av import accesibilidad as A  # noqa: E402
from libro_av.formato import con, es  # noqa: E402

IDS = ("p1", "p2", "p3", "p4")
TIPOS = {"publico_abierto": "un servicio público de televisión lineal en abierto",
         "privado_abierto": "una cadena privada de televisión lineal en abierto",
         "acceso_condicional": "un canal lineal de acceso condicional (de pago)"}
LIBRO = {
    "p1": {"tipo": "privado_abierto", "horas": 168},
    "p2": {"texto": "El temporal ha cortado tres carreteras\nen el norte de la provincia.", "duracion": 2.72},
    "p3": {"texto": (255, 255, 255), "fondo": (128, 128, 128)},
    "p4": {"ancho": 1920, "alto": 1080},
}
FRASES = ("Los servicios de emergencia\npiden no viajar esta noche.",
          "La previsión para mañana\nanuncia temperaturas más bajas.",
          "Conectamos con nuestra compañera\nen el puerto de montaña.",
          "El partido se reanudará\ndentro de quince minutos.")
COLORES = {"blanco": (255, 255, 255), "amarillo": (255, 255, 0), "gris claro": (200, 200, 200),
           "negro": (0, 0, 0), "gris medio": (128, 128, 128), "azul oscuro": (40, 70, 160),
           "rojo": (200, 30, 30)}


def datos(eid: str, rng) -> dict:
    if eid == "p1":
        return {"tipo": elegir(rng, tuple(TIPOS)), "horas": int(elegir(rng, (84, 112, 140, 168)))}
    if eid == "p2":
        return {"texto": elegir(rng, FRASES), "duracion": round(float(rng.uniform(1.6, 4.5)), 2)}
    if eid == "p3":
        nombres = list(COLORES)
        i, j = rng.choice(len(nombres), 2, replace=False)
        return {"texto": COLORES[nombres[int(i)]], "fondo": COLORES[nombres[int(j)]]}
    if eid == "p4":
        w, h = elegir(rng, ((1280, 720), (1920, 1080), (3840, 2160)))
        return {"ancho": w, "alto": h}
    raise KeyError(eid)


def _nombre(rgb):
    return next((k for k, v in COLORES.items() if tuple(v) == tuple(rgb)), str(tuple(rgb)))


def enunciado(eid: str, d: dict) -> str:
    if eid == "p1":
        return (f"{TIPOS[d['tipo']].capitalize()} emite {d['horas']} h de programas a la semana. Con los artículos "
                f"102 y 103 de la Ley 13/2022: a) ¿cuántas horas semanales debe subtitular como mínimo? b) ¿cuántas "
                f"horas de programas con lengua de signos y cuántas audiodescritas? c) si una hora subtitulada en "
                f"directo exige 4 h de trabajo de un subtitulador y una grabada, 6 h (supuestos), y la mitad de lo "
                f"subtitulado es en directo, ¿cuántas horas de trabajo semanal son?")
    if eid == "p2":
        lineas = " / ".join(d["texto"].split("\n"))
        return (f"Un subtítulo dice «{lineas}» (dos líneas) y está {es(d['duracion'], 2)} s en pantalla. a) ¿Cuántos "
                f"caracteres tiene, con espacios y sin el salto de línea, y a qué velocidad hay que leerlo? b) ¿Cumple "
                f"el límite de 15 caracteres por segundo y el de 37 caracteres por línea? c) ¿Cuánto debería durar como "
                f"mínimo para leerse a 15 caracteres por segundo?")
    if eid == "p3":
        return (f"Un rótulo lleva texto {_nombre(d['texto'])} {tuple(d['texto'])} sobre un fondo {_nombre(d['fondo'])} "
                f"{tuple(d['fondo'])}, en sRGB de 8 bits. a) Calcula la luminancia relativa de cada color según WCAG 2.2. "
                f"b) Calcula la razón de contraste. c) ¿Cumple 4,5:1 (texto normal) y 3:1 (texto grande)?")
    if eid == "p4":
        return (f"Una producción en {d['ancho']} × {d['alto']} píxeles debe respetar las zonas seguras de EBU R 95 "
                f"(acción al 3,5 % y gráficos al 5 % de cada borde). a) ¿Qué rectángulo ocupa la zona segura de "
                f"gráficos (origen, ancho y alto en píxeles)? b) ¿Y la de acción? c) ¿Qué fracción del área de la "
                f"imagen queda dentro de la zona de gráficos?")
    raise KeyError(eid)


def resolver(eid: str, d: dict) -> dict:
    if eid == "p1":
        frac, signos, ad = A.OBLIGACIONES[d["tipo"]]
        sub = frac * d["horas"]
        trabajo = sub / 2 * 4 + sub / 2 * 6
        return {"subtitulado": con(sub, "h", 1), "signos": con(signos, "h", 0) if signos else "incorporación gradual",
                "ad": con(ad, "h", 0), "trabajo": con(trabajo, "h", 0)}
    if eid == "p2":
        s = A.Subtitulo(0.0, d["duracion"], d["texto"])
        largo = max(len(l) for l in d["texto"].split("\n"))
        return {"caracteres": es(s.caracteres, 0), "cps": con(s.cps, "caracteres/s", 1),
                "cumple_cps": "sí" if s.cps <= A.CPS_MAX else "no", "linea": es(largo, 0),
                "cumple_linea": "sí" if largo <= A.CARACTERES_LINEA else "no",
                "minima": con(A.duracion_minima(s.caracteres), "s", 2)}
    if eid == "p3":
        lt, lf = A.luminancia_relativa(d["texto"]), A.luminancia_relativa(d["fondo"])
        c = A.contraste(d["texto"], d["fondo"])
        return {"l_texto": es(lt, 3), "l_fondo": es(lf, 3), "razon": es(c, 2) + ":1",
                "normal": "sí" if c >= 4.5 else "no", "grande": "sí" if c >= 3 else "no"}
    if eid == "p4":
        g = A.zona_segura(d["ancho"], d["alto"], 0.05)
        a = A.zona_segura(d["ancho"], d["alto"], 0.035)
        return {"graficos": f"({g[0]}, {g[1]}), {g[2]} × {g[3]}", "accion": f"({a[0]}, {a[1]}), {a[2]} × {a[3]}",
                "area": con(100 * g[2] * g[3] / (d["ancho"] * d["alto"]), "%", 0)}
    raise KeyError(eid)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--alumno")
    g.add_argument("--libro", action="store_true")
    ap.add_argument("--soluciones", action="store_true")
    a = ap.parse_args(argv)
    for eid in IDS:
        d = LIBRO[eid] if a.libro else datos(eid, rng_de(a.alumno, f"cap21-{eid}"))
        print(f"**{eid}.** {enunciado(eid, d)}\n")
        if a.soluciones:
            print("   Solución: " + "; ".join(f"{k} = {v}" for k, v in resolver(eid, d).items()) + "\n")


if __name__ == "__main__":
    main()
